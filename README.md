# Nonton Apa? 🎬

[![Backend Tests](https://github.com/aliefiandra18/nonton-apa/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/aliefiandra18/nonton-apa/actions/workflows/tests.yml)

Backend aplikasi untuk menentukan film yang akan ditonton bersama. Pengguna dapat membuat room, mengundang teman melalui kode room, mengusulkan film, dan memilih film melalui voting.

Proyek pribadi ini saya kembangkan untuk mempelajari pembuatan REST API, perancangan database relasional, autentikasi berbasis token, dan pengujian otomatis.

## Fitur

- Membuat room dengan kode unik.
- Bergabung ke room menggunakan kode.
- Mendapatkan token anggota saat membuat atau bergabung ke room.
- Mengusulkan film dan melihat daftar usulan.
- Melakukan voting, dengan batas satu pilihan per anggota dalam satu room.
- Melihat perolehan suara yang diurutkan dari jumlah terbanyak.
- Menampilkan film tanpa suara dan hasil voting yang seri.
- Menyimpan data di PostgreSQL agar tetap tersedia setelah server restart.

Nama anggota dan judul film diperiksa tanpa membedakan huruf besar dan kecil. Nama yang sama maupun judul yang sama tetap diperbolehkan pada room berbeda.

## Teknologi

| Bagian | Teknologi |
|---|---|
| Bahasa | Python 3.12 |
| Framework API | FastAPI |
| Validasi data | Pydantic |
| Database | PostgreSQL 17 |
| ORM dan driver | SQLAlchemy dan Psycopg |
| Migrasi database | Alembic |
| Lingkungan database lokal | Docker Compose |
| Pengujian | pytest dan FastAPI TestClient |
| Continuous integration | GitHub Actions |

Versi dependensi yang digunakan tercatat dalam `requirements.txt`.

## Menjalankan secara lokal

Contoh perintah berikut menggunakan Windows PowerShell.

### 1. Clone repository

```powershell
git clone https://github.com/aliefiandra18/nonton-apa.git
Set-Location nonton-apa
```

### 2. Buat virtual environment

Pastikan Python 3.12 sudah terpasang.

```powershell
py -3.12 -m venv .venv
```

### 3. Pasang dependensi

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Perintah dalam dokumentasi ini langsung menggunakan Python dari `.venv`, sehingga aktivasi environment tidak wajib.

### 4. Siapkan konfigurasi

```powershell
Copy-Item .env.example .env
```

Buka `.env`, lalu sesuaikan password sebelum menjalankan database:

```dotenv
POSTGRES_DB=nonton_apa
POSTGRES_USER=nonton_app
POSTGRES_PASSWORD=ganti_password_lokal
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5434
```

File `.env` dikecualikan dari Git. Gunakan `.env.example` sebagai referensi konfigurasi.

### 5. Jalankan PostgreSQL

Pastikan Docker Desktop sudah berjalan.

```powershell
docker compose up -d db
docker compose ps
```

Tunggu sampai status database menunjukkan `healthy`.

Database dapat diakses dari komputer lokal melalui `127.0.0.1:5434`. Data disimpan dalam Docker volume.

### 6. Terapkan migrasi

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

### 7. Jalankan server

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Alamat aplikasi:

- Dokumentasi interaktif: http://127.0.0.1:8000/docs
- Pemeriksaan kesehatan: http://127.0.0.1:8000/kesehatan

## Contoh penggunaan

### 1. Buat room

Kirim `POST /rooms`:

```json
{
  "nama_host": "Alip"
}
```

Contoh bentuk respons:

```json
{
  "kode": "ABC234",
  "nama_host": "Alip",
  "token_anggota": "<token milik Alip>"
}
```

Kode room dan token dibuat oleh aplikasi. Simpan token untuk permintaan yang membutuhkan autentikasi.

### 2. Gabungkan anggota lain

Kirim `POST /rooms/ABC234/join`:

```json
{
  "nama": "Budi"
}
```

Anggota yang berhasil bergabung mendapatkan token sendiri.

### 3. Gunakan token

Untuk mengusulkan film dan melakukan voting, kirim header:

```http
Authorization: Bearer <token_anggota>
```

Pada `/docs`, klik **Authorize**, lalu masukkan token saja tanpa awalan `Bearer`.

### 4. Usulkan film

Kirim `POST /rooms/ABC234/films`:

```json
{
  "judul": "Your Name"
}
```

Nama pengusul diambil dari identitas pemilik token.

### 5. Lakukan voting

Kirim `POST /rooms/ABC234/votes`:

```json
{
  "film_id": 1
}
```

Gunakan ID film dari respons usulan atau daftar film. ID tidak selalu dimulai dari `1` untuk setiap room.

### 6. Lihat hasil

Kirim `GET /rooms/ABC234/results`.

Respons berisi jumlah anggota, total suara, dan perolehan setiap film. Jika suara seri, film ditampilkan berdasarkan ID terkecil tanpa menetapkan satu pemenang.

Ganti `ABC234` dengan kode room yang dibuat aplikasi.

## Daftar endpoint

| Method | Endpoint | Fungsi | Bearer token |
|---|---|---|---|
| GET | `/kesehatan` | Memeriksa respons aplikasi | Tidak |
| POST | `/rooms` | Membuat room dan token host | Tidak |
| POST | `/rooms/{kode}/join` | Bergabung dan mendapatkan token | Tidak |
| POST | `/rooms/{kode}/films` | Mengusulkan film | Ya |
| GET | `/rooms/{kode}/films` | Melihat daftar film | Tidak |
| POST | `/rooms/{kode}/votes` | Memilih film | Ya |
| GET | `/rooms/{kode}/results` | Melihat perolehan suara | Tidak |

Contoh respons penolakan:

| Status | Kondisi |
|---|---|
| 401 | Token tidak tersedia atau tidak valid |
| 403 | Token anggota digunakan untuk room lain |
| 404 | Room atau film tujuan tidak ditemukan |
| 409 | Nama atau judul duplikat, atau anggota sudah voting |
| 422 | Input tidak memenuhi validasi |

## Rancangan database

| Tabel | Data utama |
|---|---|
| `rooms` | Kode room dan nama host |
| `anggota` | Identitas anggota, room, dan hash token |
| `film` | Judul film, room, dan anggota pengusul |
| `voting` | Room, anggota pemilih, dan film pilihan |

Constraint database digunakan untuk menjaga:

- Keunikan nama anggota dalam satu room.
- Keunikan judul film dalam satu room.
- Satu voting per anggota dalam satu room.
- Kesesuaian room antara film dan pengusul.
- Kesesuaian room antara pemilih dan film pilihan.

## Autentikasi anggota

Token dibuat menggunakan `secrets.token_urlsafe(32)`. Database menyimpan hash SHA-256 token, sedangkan token asli diberikan melalui respons saat anggota dibuat.

Identitas pengusul dan pemilih diambil dari token. Field nama pada body usulan film dan voting ditolak.

Token berlaku untuk satu keanggotaan dalam satu room. Token asli tidak dapat diambil kembali melalui endpoint yang tersedia.

## Pengujian otomatis

Pengujian menggunakan database terpisah bernama `nonton_apa_test`.

### 1. Buat database pengujian

Dari folder proyek:

```powershell
docker compose exec db sh -c 'createdb -U "$POSTGRES_USER" nonton_apa_test'
```

Cukup jalankan sekali. Jika database sudah ada, lanjutkan ke migrasi.

### 2. Terapkan migrasi ke database pengujian

Jalankan seluruh blok berikut di PowerShell:

```powershell
@'
import os
import subprocess
import sys

from database import url_database

env_test = os.environ.copy()
env_test["POSTGRES_DB"] = "nonton_apa_test"

subprocess.run(
    [sys.executable, "-m", "alembic", "upgrade", "head"],
    env=env_test,
    check=True,
)
'@ | .\.venv\Scripts\python.exe -
```

Nama database diganti hanya untuk proses migrasi tersebut. Konfigurasi `.env` tetap digunakan untuk database aplikasi.

### 3. Jalankan tes

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Saat dokumentasi ini dibuat, tersedia **21 kasus pengujian** yang mencakup:

- Alur membuat room, bergabung, mengusulkan film, dan voting.
- Hasil nol suara, peringkat suara, serta kondisi seri.
- Penolakan nama, judul, dan voting duplikat.
- Pembatasan akses dan pilihan film antar-room.
- Validasi input.
- Penerbitan token anggota yang berbeda.
- Penolakan token kosong, token palsu, dan skema autentikasi yang salah.
- Penolakan pengiriman nama melalui body usulan film dan voting.

Setiap pengujian menggunakan transaksi yang dibatalkan setelah selesai. Nomor sequence ID PostgreSQL tetap dapat bertambah.

Uvicorn tidak perlu dijalankan selama pengujian. PostgreSQL harus tetap berjalan.

## GitHub Actions

Workflow berjalan pada setiap push dan pull request, serta dapat dijalankan manual.

Tahap pemeriksaannya:

1. Menyiapkan Python 3.12 dan PostgreSQL 17 sementara.
2. Memasang dan memeriksa dependensi.
3. Menerapkan migrasi ke database kosong.
4. Memeriksa kesesuaian model dengan migrasi.
5. Menjalankan seluruh pengujian.

Hasil terbaru dapat dilihat pada [tab Actions](https://github.com/aliefiandra18/nonton-apa/actions).

## File utama

| Lokasi | Fungsi |
|---|---|
| `main.py` | Endpoint, model input dan respons, serta dependency autentikasi |
| `database.py` | Konfigurasi koneksi dan sesi database |
| `models.py` | Model tabel SQLAlchemy |
| `keamanan.py` | Pembuatan token dan hash token |
| `alembic/` | Konfigurasi dan riwayat migrasi |
| `tests/` | Fixture dan pengujian otomatis |
| `compose.yaml` | Konfigurasi PostgreSQL lokal |
| `.env.example` | Contoh konfigurasi environment |
| `.github/workflows/tests.yml` | Workflow pengujian GitHub Actions |

## Keputusan teknis

- **PostgreSQL** digunakan untuk menyimpan data secara permanen dan menegakkan relasi serta constraint.
- **Transaksi database** menjaga agar room dan host tersimpan bersama.
- **Constraint unik** menjadi perlindungan tambahan terhadap permintaan duplikat yang masuk bersamaan.
- **Token anggota** digunakan agar tindakan pengguna tidak bergantung pada nama yang dikirim melalui body.
- **Migrasi Alembic** mencatat perubahan struktur database.
- **Database pengujian terpisah** menjaga pemisahan data pengembangan dan pengujian.

## Batasan saat ini

- Token belum memiliki kedaluwarsa, rotasi, atau fitur pencabutan.
- Belum tersedia pemulihan token yang hilang.
- Daftar film dan hasil voting dapat diakses tanpa token jika kode room diketahui.
- Belum tersedia pembatasan jumlah permintaan atau rate limiting.
- Daftar film belum menggunakan pagination.
- Aplikasi berfokus pada backend dan belum memiliki antarmuka pengguna khusus.

## Rencana pengembangan

- Menambahkan pengelolaan masa berlaku dan pencabutan token.
- Memisahkan endpoint, schema, dan logika aplikasi ke beberapa modul.
- Menambahkan pagination dan pembatasan permintaan.
- Menyediakan demo online melalui HTTPS.

## Pengembang

**Aliefiandra Akbar Syahputra**

[GitHub](https://github.com/aliefiandra18)