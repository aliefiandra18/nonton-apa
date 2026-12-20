# Nonton Apa? 🎬

[![Backend Tests](https://github.com/aliefiandra18/nonton-apa/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/aliefiandra18/nonton-apa/actions)

Aplikasi pemilihan film untuk ditonton bersama. Pengguna dapat membuat room, mengundang teman melalui kode, mengusulkan film, dan menentukan pilihan lewat voting.

Proyek pribadi ini saya kembangkan untuk mempelajari pengembangan backend dengan FastAPI, perancangan database relasional, autentikasi token, pengujian otomatis, dan deployment aplikasi.

## Demo online

| Bagian | Tautan |
|---|---|
| Aplikasi web | [Buka Nonton Apa?](https://nonton-apa-web.vercel.app/) |
| Dokumentasi API | [Swagger UI](https://nonton-apa-three.vercel.app/docs) |
| Kesehatan API | [Health endpoint](https://nonton-apa-three.vercel.app/kesehatan) |
| Pengujian otomatis | [GitHub Actions](https://github.com/aliefiandra18/nonton-apa/actions) |

### Cara mencoba

1. Buka aplikasi dan buat room menggunakan nama percobaan.
2. Bagikan kode room kepada teman.
3. Anggota lain bergabung menggunakan kode tersebut.
4. Tambahkan usulan film.
5. Setiap anggota memilih satu film.
6. Lihat hasil perolehan suara.

Untuk mencoba sebagai dua anggota sendiri, gunakan jendela browser biasa dan jendela samaran agar sesi keduanya terpisah.

Token diterima dan digunakan otomatis oleh frontend. Pengguna tidak perlu menyalin token saat menggunakan web.

## Tampilan aplikasi

### Beranda

Halaman untuk membuat room baru atau bergabung menggunakan kode.

![Beranda Nonton Apa?](docs/images/beranda.png)

### Room dan usulan film

Daftar film menampilkan judul, nama pengusul, dan tombol untuk memilih.

![Daftar film dan tombol voting](docs/images/room.png)

### Hasil voting

Perolehan suara ditampilkan melalui jumlah suara, persentase, dan batang visual. Film yang mendapat suara tertinggi ditandai, termasuk ketika hasilnya seri.

![Hasil perolehan suara](docs/images/hasil-voting.png)

## Fitur

### Room dan anggota

- Membuat room dengan kode unik sepanjang enam karakter.
- Host otomatis tercatat sebagai anggota pertama.
- Bergabung ke room menggunakan kode.
- Mencegah penggunaan nama yang sama dalam satu room.
- Memberikan token berbeda untuk setiap keanggotaan.

### Usulan film

- Mengusulkan film sebagai anggota yang terautentikasi.
- Melihat daftar film dan nama pengusul.
- Menolak judul duplikat dalam room yang sama.
- Mengambil identitas pengusul dari token.

### Voting dan hasil

- Membatasi setiap anggota menjadi satu pilihan per room.
- Memastikan film pilihan berasal dari room yang sama.
- Menampilkan film yang belum mendapat suara.
- Mengurutkan hasil berdasarkan suara terbanyak.
- Menampilkan kondisi seri tanpa menetapkan pemenang tunggal.
- Menghitung persentase berdasarkan total suara yang sudah masuk.

### Antarmuka web

- Tampilan responsif untuk layar komputer dan ponsel.
- Formulir membuat room, bergabung, dan mengusulkan film.
- Pengiriman Bearer token secara otomatis.
- Penyimpanan sesi melalui `sessionStorage`.
- Pembaruan hasil setelah voting sendiri.
- Tombol pembaruan daftar film dan hasil suara.

Nama anggota dan judul film diperiksa tanpa membedakan huruf besar dan kecil serta mengabaikan spasi di awal dan akhir.

Nama atau judul yang sama tetap diperbolehkan pada room berbeda.

## Teknologi

| Bagian | Teknologi |
|---|---|
| Bahasa backend | Python 3.12 |
| Framework API | FastAPI |
| Validasi input | Pydantic |
| ORM | SQLAlchemy |
| Driver PostgreSQL | Psycopg |
| Database | PostgreSQL |
| Migrasi | Alembic |
| Frontend | HTML, CSS, JavaScript |
| Komunikasi frontend–backend | Fetch API |
| Database lokal | PostgreSQL 17 melalui Docker Compose |
| Pengujian | pytest dan FastAPI TestClient |
| Continuous integration | GitHub Actions |
| Hosting frontend | Vercel |
| Hosting backend | Vercel Functions |
| Database online | Neon |

Versi dependensi Python tercatat dalam `requirements.txt`.

## Alur aplikasi

Saat pengguna mengirim usulan atau voting:

1. Frontend mengirim permintaan HTTPS beserta Bearer token.
2. Backend memeriksa token dan keanggotaan room.
3. Backend memvalidasi input dan aturan aplikasi.
4. Perubahan disimpan ke PostgreSQL dalam transaksi.
5. Respons dikirim kembali untuk memperbarui tampilan.

Data room, anggota, usulan, dan suara tersimpan di database sehingga tidak bergantung pada memori server.

## Menjalankan secara lokal

Contoh perintah berikut menggunakan Windows PowerShell.

### Prasyarat

- Python 3.12.
- Git.
- Docker Desktop dengan Docker Compose.
- Browser modern.

### 1. Clone repository

```powershell
git clone https://github.com/aliefiandra18/nonton-apa.git
Set-Location nonton-apa
```

### 2. Buat virtual environment

```powershell
py -3.12 -m venv .venv
```

### 3. Pasang dependensi

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Perintah dalam panduan ini langsung memakai Python dari `.venv`, sehingga aktivasi environment tidak wajib.

### 4. Siapkan konfigurasi lokal

```powershell
Copy-Item .env.example .env
```

Sesuaikan konfigurasi di `.env`:

```dotenv
POSTGRES_DB=nonton_apa
POSTGRES_USER=nonton_app
POSTGRES_PASSWORD=ganti_password_lokal
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5434

DATABASE_URL=

CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500
```

Ganti password sebelum pertama kali membuat database Docker.

Jika `DATABASE_URL` diisi, aplikasi akan menggunakannya sebagai prioritas. Untuk pengembangan dengan Docker, biarkan nilainya kosong.

File `.env` dikecualikan dari Git.

### 5. Jalankan PostgreSQL

Pastikan Docker Desktop sudah berjalan.

```powershell
docker compose up -d db
docker compose ps
```

Tunggu sampai database berstatus `healthy`.

Database lokal menggunakan alamat `127.0.0.1:5434`. Data disimpan dalam Docker volume.

### 6. Terapkan migrasi lokal

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

### 7. Jalankan backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Alamat backend lokal:

- Dokumentasi API: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/kesehatan

### 8. Tentukan backend untuk frontend

Versi frontend yang dipublikasikan menggunakan backend online.

Untuk menjalankan seluruh aplikasi secara lokal, ubah konfigurasi di `frontend/app.js`:

```javascript
const API_BASE = "http://127.0.0.1:8000";
const KUNCI_SESI = "nonton-apa:lokal:sesi:v1";
```

Untuk kembali menggunakan backend online:

```javascript
const API_BASE = "https://nonton-apa-three.vercel.app";
const KUNCI_SESI = "nonton-apa:online:sesi:v1";
```

Kunci sesi dipisahkan agar token dan kode room lokal tidak tertukar dengan data online.

Pastikan konfigurasi mengarah ke backend online sebelum memublikasikan frontend.

### 9. Jalankan frontend

Buka terminal kedua dari folder proyek:

```powershell
.\.venv\Scripts\python.exe -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

Buka:

http://127.0.0.1:5500

Gunakan server HTTP tersebut untuk membuka frontend.

## Daftar endpoint

| Method | Endpoint | Fungsi | Bearer token |
|---|---|---|---|
| GET | `/kesehatan` | Memeriksa respons aplikasi | Tidak |
| POST | `/rooms` | Membuat room dan token host | Tidak |
| POST | `/rooms/{kode}/join` | Bergabung dan mendapatkan token | Tidak |
| POST | `/rooms/{kode}/films` | Mengusulkan film | Ya |
| GET | `/rooms/{kode}/films` | Melihat daftar film | Tidak |
| POST | `/rooms/{kode}/votes` | Memilih film | Ya |
| GET | `/rooms/{kode}/results` | Melihat hasil voting | Tidak |

Dokumentasi dan schema lengkap tersedia melalui `/docs`.

### Contoh membuat room

`POST /rooms`

```json
{
  "nama_host": "Alip"
}
```

Bentuk respons:

```json
{
  "kode": "ABC234",
  "nama_host": "Alip",
  "token_anggota": "<token anggota>"
}
```

Kode dan token dibuat oleh aplikasi.

### Contoh autentikasi

Endpoint usulan film dan voting menggunakan header:

```http
Authorization: Bearer <token anggota>
```

Pada Swagger UI, klik **Authorize** dan masukkan token tanpa awalan `Bearer`.

### Contoh usulan film

`POST /rooms/{kode}/films`

```json
{
  "judul": "Your Name"
}
```

Nama pengusul diambil dari token.

### Contoh voting

`POST /rooms/{kode}/votes`

```json
{
  "film_id": 1
}
```

Gunakan ID dari respons usulan atau daftar film. ID film tidak selalu dimulai dari `1` untuk setiap room.

### Respons penolakan

| Status | Contoh kondisi |
|---|---|
| 401 | Token tidak diberikan atau tidak valid |
| 403 | Token anggota digunakan untuk room lain |
| 404 | Room atau film tujuan tidak ditemukan |
| 409 | Nama atau judul duplikat, atau anggota sudah voting |
| 422 | Input tidak memenuhi validasi |

## Rancangan database

| Tabel | Data utama |
|---|---|
| `rooms` | Kode room dan nama host |
| `anggota` | Nama anggota, room, dan hash token |
| `film` | Judul film, room, dan anggota pengusul |
| `voting` | Room, anggota pemilih, dan film pilihan |
| `alembic_version` | Revisi migrasi yang telah diterapkan |

Constraint database menjaga:

- Keunikan nama anggota dalam satu room.
- Keunikan judul film dalam satu room.
- Keunikan hash token anggota.
- Satu voting per anggota dalam satu room.
- Kesesuaian room antara pengusul dan film.
- Kesesuaian room antara pemilih dan film pilihannya.

Room dan host disimpan dalam satu transaksi agar keduanya berhasil dibuat bersama.

## Autentikasi dan sesi

- Token dibuat menggunakan `secrets.token_urlsafe(32)`.
- Database menyimpan hash SHA-256 token.
- Token asli diberikan melalui respons ketika anggota dibuat.
- Identitas pengusul dan pemilih ditentukan dari token.
- Field nama pada body usulan film dan voting ditolak.
- Frontend menyimpan sesi dalam `sessionStorage`.
- Refresh pada tab yang sama mempertahankan sesi.
- `sessionStorage` bukan mekanisme login permanen dan umumnya berakhir ketika tab ditutup.

Token adalah kredensial anggota. Token tidak boleh dimasukkan ke URL, screenshot publik, atau repository.

CORS membatasi origin browser yang diizinkan mengakses API. Pemeriksaan token tetap dilakukan oleh backend.

## Pengujian otomatis

Pengujian memakai PostgreSQL terpisah bernama `nonton_apa_test`.

### 1. Buat database pengujian

Pastikan database Docker berjalan:

```powershell
docker compose exec db sh -c 'createdb -U "$POSTGRES_USER" nonton_apa_test'
```

Cukup jalankan sekali. Jika database sudah ada, lanjutkan ke migrasi.

### 2. Terapkan migrasi ke database pengujian

Biarkan `.env` lokal menggunakan database Docker dan `DATABASE_URL` kosong.

Jalankan seluruh blok berikut di PowerShell:

```powershell
@'
import os
import subprocess
import sys

from database import url_database

env_test = os.environ.copy()
env_test.pop("DATABASE_URL", None)
env_test["POSTGRES_DB"] = "nonton_apa_test"

subprocess.run(
    [sys.executable, "-m", "alembic", "upgrade", "head"],
    env=env_test,
    check=True,
)
'@ | .\.venv\Scripts\python.exe -
```

### 3. Jalankan pengujian

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Tersedia **21 kasus pengujian**, meliputi:

- Alur room, anggota, usulan film, dan voting.
- Film tanpa suara, urutan peringkat, serta hasil seri.
- Penolakan data duplikat.
- Pembatasan akses dan film antar-room.
- Validasi input.
- Penerbitan token yang berbeda untuk setiap anggota.
- Penolakan token kosong, palsu, atau skema autentikasi yang salah.
- Penolakan identitas anggota yang dikirim melalui body.

Fixture mengganti dependency database aplikasi dengan sesi pengujian. Setiap pengujian menggunakan transaksi yang dibatalkan setelah selesai.

Nomor sequence ID PostgreSQL tetap dapat bertambah meskipun transaksi dibatalkan.

Pengujian memakai `TestClient`, sehingga Uvicorn tidak perlu berjalan. Database Docker tetap harus tersedia.

Pengujian ini mencakup backend. Tampilan dan interaksi browser diuji secara manual.

## Continuous integration

GitHub Actions berjalan pada:

- Setiap push.
- Pull request.
- Pemicu manual melalui `workflow_dispatch`.

Workflow melakukan:

1. Checkout kode.
2. Menyiapkan Python 3.12.
3. Menjalankan PostgreSQL 17 sementara.
4. Memasang dan memeriksa dependensi.
5. Menerapkan migrasi.
6. Memeriksa kesesuaian model dan migrasi.
7. Menjalankan pengujian backend.

Konfigurasi tersedia di `.github/workflows/tests.yml`.

## Deployment Vercel dan Neon

Frontend dan backend menggunakan dua project Vercel dari repository GitHub yang sama.

### Backend FastAPI

| Pengaturan | Nilai |
|---|---|
| Root Directory | Root repository, `./` |
| Application Preset | FastAPI |
| Runtime | Python |
| Build dan install | Menggunakan pengaturan preset |
| Database | Neon PostgreSQL |

Backend dijalankan sebagai Vercel Function.

Environment variable backend:

| Variable | Kegunaan |
|---|---|
| `DATABASE_URL` | Connection string Neon beserta parameter TLS |
| `CORS_ORIGINS` | Daftar origin frontend yang diizinkan, dipisahkan koma |

Contoh bentuk `CORS_ORIGINS`:

```text
http://127.0.0.1:5500,http://localhost:5500,https://domain-frontend.vercel.app
```

Gunakan domain frontend yang sebenarnya, tanpa slash di akhir.

`DATABASE_URL` disimpan sebagai secret pada project backend. Nilainya tidak dimasukkan ke repository atau project frontend.

Setelah mengubah environment variable, lakukan redeploy agar konfigurasi diterapkan.

### Migrasi Neon

Struktur database online dibuat menggunakan riwayat migrasi Alembic yang sama dengan lingkungan lokal.

Skrip `migrasi_neon.py` menerima connection string melalui prompt tersembunyi, memeriksa tujuan koneksi, lalu menerapkan migrasi:

```powershell
.\.venv\Scripts\python.exe .\migrasi_neon.py
```

Gunakan direct connection Neon beserta parameter TLS yang disediakan.

Skrip mengatur koneksi hanya dalam proses Python tersebut. File `.env` lokal tidak ditulis ulang.

Migrasi dijalankan secara manual saat diperlukan, terpisah dari penanganan permintaan API. Deployment ulang backend tidak otomatis menerapkan migrasi.

### Frontend

| Pengaturan | Nilai |
|---|---|
| Root Directory | `frontend` |
| Application Preset | Other |
| Build Command | Kosong |
| Output Directory | `.` |
| Install Command | Tidak diperlukan |
| Environment variable database | Tidak digunakan |

Frontend mengarah ke domain backend melalui `API_BASE` di `frontend/app.js`.

Domain frontend Production didaftarkan pada `CORS_ORIGINS` backend.

### Pemisahan lingkungan

- Pengembangan lokal menggunakan PostgreSQL Docker.
- Pengujian menggunakan `nonton_apa_test`.
- Aplikasi online menggunakan Neon.
- Kredensial database Production dipasang pada environment Production backend.
- Preview yang membutuhkan database perlu dikonfigurasi dengan database terpisah.

## File utama

| Lokasi | Fungsi |
|---|---|
| `main.py` | Endpoint, schema API, dependency database, dan autentikasi |
| `database.py` | Pemilihan konfigurasi koneksi dan pembuat sesi |
| `models.py` | Model tabel SQLAlchemy |
| `keamanan.py` | Pembuatan token dan hash |
| `migrasi_neon.py` | Skrip migrasi manual ke Neon |
| `alembic/` | Konfigurasi dan riwayat migrasi |
| `frontend/index.html` | Struktur halaman web |
| `frontend/style.css` | Tampilan responsif |
| `frontend/app.js` | Interaksi pengguna dan komunikasi dengan API |
| `tests/conftest.py` | Fixture database dan TestClient |
| `tests/test_alur.py` | Pengujian alur dan aturan aplikasi |
| `compose.yaml` | PostgreSQL lokal |
| `.env.example` | Contoh konfigurasi |
| `.python-version` | Penentuan seri Python |
| `requirements.txt` | Versi dependensi Python |
| `.github/workflows/tests.yml` | Workflow GitHub Actions |
| `docs/images/` | Screenshot aplikasi |

## Keputusan teknis

### PostgreSQL dan constraint

Aturan penting ditegakkan juga pada database. Pemeriksaan pada endpoint memberikan pesan yang jelas, sedangkan constraint melindungi integritas data, termasuk ketika permintaan duplikat masuk bersamaan.

### Transaksi

Pembuatan room dan host dilakukan dalam satu transaksi. Jika salah satunya gagal, perubahan transaksi dibatalkan.

### Token per keanggotaan

Token digunakan untuk menghubungkan tindakan pengguna dengan anggota pada room tertentu. Pengguna tidak dapat menentukan identitas pengusul atau pemilih hanya dengan mengirim nama.

### Penyimpanan permanen

Room dan voting tersimpan di PostgreSQL. Data tetap tersedia setelah proses backend berhenti atau dimulai ulang.

### Frontend tanpa framework

HTML, CSS, dan JavaScript digunakan untuk menyediakan demo yang mudah dicoba, sambil mempertahankan fokus proyek pada backend.

### Pengujian dengan PostgreSQL

Pengujian menggunakan jenis database yang sama dengan aplikasi agar relasi, constraint, dan perilaku transaksi ikut diuji.

## Batasan saat ini

- Token belum memiliki kedaluwarsa, rotasi, atau fitur pencabutan.
- Belum tersedia pemulihan token yang hilang.
- Anggota belum bisa mengganti pilihan setelah voting.
- Daftar film dan hasil voting dapat dibaca tanpa token jika kode room diketahui.
- Pembaruan dari anggota lain masih membutuhkan tombol muat ulang atau refresh halaman.
- Belum tersedia rate limiting.
- Daftar film belum menggunakan pagination.
- Belum tersedia pengujian browser otomatis.
- Lingkungan demo menggunakan layanan dengan batas pemakaian dan kemungkinan cold start.

## Rencana pengembangan

- Menambahkan masa berlaku dan pencabutan token.
- Memisahkan endpoint, schema, dan logika aplikasi ke beberapa modul.
- Menambahkan pagination serta rate limiting.
- Menambahkan pengujian browser otomatis.
- Memperbaiki pengelolaan sesi dan navigasi antar-room.
- Mengevaluasi pembaruan hasil secara otomatis.

## Pengembang

**Aliefiandra Akbar Syahputra**

Mahasiswa Teknik Informatika yang berfokus mempelajari pengembangan backend.

[Profil GitHub](https://github.com/aliefiandra18)