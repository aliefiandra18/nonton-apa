const API_BASE = "https://nonton-apa-three.vercel.app";
const KUNCI_SESI = "nonton-apa:online:sesi:v1";

const pintu = document.querySelector("#pintu");
const ruang = document.querySelector("#room");
const pesan = document.querySelector("#pesan");
const formBuat = document.querySelector("#form-buat");
const formGabung = document.querySelector("#form-gabung");

let sesi = null;
let sedangProses = false;
let nomorPemuatanFilm = 0;
let nomorPemuatanHasil = 0;

function tampilkanPesan(teks, error = false) {
  pesan.textContent = teks;
  pesan.dataset.error = String(error);
}

function tampilkanRoom(data) {
  sesi = data;

  document.querySelector("#kode-aktif").textContent = data.kode;
  document.querySelector("#anggota-aktif").textContent = data.nama;

  pintu.hidden = true;
  ruang.hidden = false;

  perbaruiTombolVoting();
  muatFilm();
  muatHasil();
}

function simpanSesi(data) {
  tampilkanRoom(data);

  try {
    sessionStorage.setItem(KUNCI_SESI, JSON.stringify(data));
    tampilkanPesan("Berhasil masuk. Siap pilih tontonan bareng!");
  } catch {
    tampilkanPesan(
      "Room berhasil dibuka. Jangan muat ulang halaman karena browser tidak dapat menyimpan sesi.",
      true
    );
  }
}

function aturLoading(aktif) {
  sedangProses = aktif;

  document.querySelectorAll("button[type='submit']").forEach((tombol) => {
    tombol.disabled = aktif;
  });

  perbaruiTombolVoting();
}

async function kirimData(path, body) {
  let respons;

  try {
    respons = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error(
      "Belum bisa terhubung ke server. Pastikan backend sudah berjalan."
    );
  }

  const data = await respons.json().catch(() => null);

  if (!respons.ok) {
    let detail = data?.detail;

    if (Array.isArray(detail)) {
      detail = detail.map((item) => item.msg).join("; ");
    }

    throw new Error(
      typeof detail === "string"
        ? detail
        : `Permintaan gagal (${respons.status}).`
    );
  }

  if (!data?.kode || !data?.token_anggota) {
    throw new Error("Respons server belum sesuai. Coba periksa backend.");
  }

  return data;
}

async function prosesRoom(path, body) {
  if (sedangProses) return;

  aturLoading(true);
  tampilkanPesan("Sedang menyiapkan room...");

  try {
    const data = await kirimData(path, body);

    simpanSesi({
      kode: data.kode,
      nama: data.nama ?? data.nama_host,
      token_anggota: data.token_anggota,
    });
  } catch (error) {
    tampilkanPesan(error.message, true);
  } finally {
    aturLoading(false);
  }
}

formBuat.addEventListener("submit", (event) => {
  event.preventDefault();

  const nama = formBuat.elements.namedItem("nama_host").value.trim();

  if (!nama) {
    tampilkanPesan("Nama tidak boleh kosong.", true);
    return;
  }

  prosesRoom("/rooms", { nama_host: nama });
});

formGabung.addEventListener("submit", (event) => {
  event.preventDefault();

  const kode = formGabung.elements.namedItem("kode").value.trim().toUpperCase();
  const nama = formGabung.elements.namedItem("nama").value.trim();

  if (!nama || kode.length !== 6) {
    tampilkanPesan("Isi nama dan kode room sebanyak 6 karakter.", true);
    return;
  }

  prosesRoom(`/rooms/${encodeURIComponent(kode)}/join`, { nama });
});

try {
  const tersimpan = JSON.parse(sessionStorage.getItem(KUNCI_SESI));

  if (
    tersimpan &&
    ["kode", "nama", "token_anggota"].every(
      (kolom) =>
        typeof tersimpan[kolom] === "string" &&
        tersimpan[kolom].length > 0
    )
  ) {
    tampilkanRoom(tersimpan);
  }
} catch {
  // Jika sesi tidak dapat dibaca, tampilkan formulir awal.
}

async function apiRoom(path, body = null) {
  if (!sesi) {
    throw new Error("Masuk ke room terlebih dahulu.");
  }

  const opsi = { method: "GET" };

  if (body !== null) {
    opsi.method = "POST";
    opsi.headers = {
      "Content-Type": "application/json",
      Authorization: `Bearer ${sesi.token_anggota}`,
    };
    opsi.body = JSON.stringify(body);
  }

  let respons;

  try {
    respons = await fetch(
      `${API_BASE}/rooms/${encodeURIComponent(sesi.kode)}${path}`,
      opsi
    );
  } catch {
    throw new Error(
      "Belum bisa terhubung ke server. Pastikan backend berjalan."
    );
  }

  const data = await respons.json().catch(() => null);

  if (!respons.ok) {
    let detail = data?.detail;

    if (Array.isArray(detail)) {
      detail = detail.map((item) => item.msg).join("; ");
    }

    const error = new Error(
      typeof detail === "string"
        ? detail
        : `Permintaan gagal (${respons.status}).`
    );
    error.status = respons.status;
    throw error;
  }

  return data;
}

function perbaruiTombolVoting() {
  const sudahVoting = sesi?.sudah_voting === true;

  document.querySelector("#status-voting").textContent = sudahVoting
    ? "Pilihanmu sudah tersimpan. Setiap anggota hanya bisa memilih sekali."
    : "Pilih satu film favoritmu. Pilihan belum bisa diubah setelah dikirim.";

  document.querySelectorAll("button[data-vote]").forEach((tombol) => {
    const pilihanSendiri =
      Number(tombol.dataset.vote) === sesi?.pilihan_film_id;

    tombol.disabled = sedangProses || sudahVoting;

    tombol.textContent = pilihanSendiri
      ? "Pilihanmu"
      : sudahVoting
        ? "Voting selesai"
        : "Pilih film";

    tombol.closest(".kartu-film").classList.toggle(
      "dipilih",
      pilihanSendiri
    );
  });
}

function tandaiSudahVoting(filmId = null) {
  sesi.sudah_voting = true;

  if (filmId !== null) {
    sesi.pilihan_film_id = filmId;
  }

  try {
    sessionStorage.setItem(KUNCI_SESI, JSON.stringify(sesi));
  } catch {
    // Sesi aktif tetap tersedia di memori halaman.
  }

  perbaruiTombolVoting();
}

function tampilkanDaftarFilm(filmFilm) {
  const daftar = document.querySelector("#daftar-film");
  daftar.replaceChildren();

  for (const film of filmFilm) {
    const kartu = document.createElement("li");
    kartu.className = "kartu-film";

    const judul = document.createElement("h4");
    judul.textContent = film.judul;

    const pengusul = document.createElement("p");
    pengusul.textContent = `Diusulkan oleh ${film.nama_pengusul}`;

    const tombol = document.createElement("button");
    tombol.type = "button";
    tombol.className = "sekunder";
    tombol.dataset.vote = String(film.id);
    tombol.addEventListener("click", () => votingFilm(film.id));

    kartu.append(judul, pengusul, tombol);
    daftar.append(kartu);
  }

  perbaruiTombolVoting();
}

async function muatFilm() {
  if (!sesi) return;

  const nomor = ++nomorPemuatanFilm;
  const statusFilm = document.querySelector("#status-film");
  const tombolMuat = document.querySelector("#muat-ulang-film");

  statusFilm.textContent = "Memuat pilihan film...";
  tombolMuat.disabled = true;

  try {
    const filmFilm = await apiRoom("/films");

    // Abaikan respons lama jika ada permintaan yang lebih baru.
    if (nomor !== nomorPemuatanFilm) return;

    if (!Array.isArray(filmFilm)) {
      throw new Error("Daftar film dari server belum sesuai.");
    }

    tampilkanDaftarFilm(filmFilm);

    statusFilm.textContent = filmFilm.length
      ? `${filmFilm.length} film diusulkan.`
      : "Belum ada usulan. Jadilah yang pertama!";
  } catch (error) {
    if (nomor !== nomorPemuatanFilm) return;

    statusFilm.textContent = "Daftar film belum berhasil diperbarui.";
    tampilkanPesan(error.message, true);
  } finally {
    if (nomor === nomorPemuatanFilm) {
      tombolMuat.disabled = false;
    }
  }
}

async function votingFilm(filmId) {
  if (!sesi || sedangProses || sesi.sudah_voting) return;

  aturLoading(true);
  tampilkanPesan("Mengirim pilihanmu...");

  try {
    const hasil = await apiRoom("/votes", { film_id: filmId });

    tandaiSudahVoting(hasil.film_id);
    tampilkanPesan("Pilihan tersimpan. Terima kasih sudah ikut voting!");
    await muatHasil();
  } catch (error) {
    if (error.status === 409) {
      tandaiSudahVoting();
      await muatHasil();
    } else {
      tampilkanPesan(error.message, true);
    }
  } finally {
    aturLoading(false);
  }
}

document.querySelector("#form-film").addEventListener("submit", async (event) => {
  event.preventDefault();

  if (!sesi || sedangProses) return;

  const form = event.currentTarget;
  const judul = form.elements.namedItem("judul").value.trim();

  if (!judul) {
    tampilkanPesan("Judul film tidak boleh kosong.", true);
    return;
  }

  aturLoading(true);
  tampilkanPesan("Menyimpan usulan film...");

  try {
    await apiRoom("/films", { judul });

    form.reset();
    tampilkanPesan("Usulan film berhasil ditambahkan.");
    await Promise.all([muatFilm(), muatHasil()]);
  } catch (error) {
    tampilkanPesan(error.message, true);
  } finally {
    aturLoading(false);
  }
});

document.querySelector("#muat-ulang-film").addEventListener("click", () => {
  if (!sedangProses) {
    muatFilm();
  }
});

function tampilkanHasil(data) {
  const daftar = document.querySelector("#hasil-suara");
  const ringkasan = document.querySelector("#ringkasan-hasil");
  const statusHasil = document.querySelector("#status-hasil");

  daftar.replaceChildren();

  ringkasan.textContent =
    `${data.total_suara} dari ${data.jumlah_anggota} anggota sudah memilih.`;

  const suaraTerbanyak = data.hasil[0]?.jumlah_suara ?? 0;

  const filmTeratas = suaraTerbanyak > 0
    ? data.hasil.filter(
        (film) => film.jumlah_suara === suaraTerbanyak
      )
    : [];

  if (data.hasil.length === 0) {
    statusHasil.textContent =
      "Belum ada film. Tambahkan usulan untuk memulai.";
  } else if (data.total_suara === 0) {
    statusHasil.textContent =
      "Belum ada suara. Pilih film favoritmu!";
  } else if (filmTeratas.length > 1) {
    statusHasil.textContent =
      `Seri! ${filmTeratas.length} film berbagi posisi teratas ` +
      `dengan masing-masing ${suaraTerbanyak} suara.`;
  } else {
    statusHasil.textContent =
      `Sementara unggul: ${filmTeratas[0].judul}.`;
  }

  for (const film of data.hasil) {
    const teratas =
      suaraTerbanyak > 0 &&
      film.jumlah_suara === suaraTerbanyak;

    const kartu = document.createElement("li");
    kartu.className = "kartu-hasil";
    kartu.classList.toggle("teratas", teratas);

    if (teratas) {
      const penanda = document.createElement("span");
      penanda.className = "penanda-teratas";
      penanda.textContent = filmTeratas.length > 1
        ? "Seri di posisi teratas"
        : "Suara terbanyak";

      kartu.append(penanda);
    }

    const judul = document.createElement("h4");
    judul.textContent = film.judul;

    const persentase = data.total_suara > 0
      ? Math.round(
          (film.jumlah_suara / data.total_suara) * 100
        )
      : 0;

    const angka = document.createElement("p");
    angka.className = "angka-suara";
    angka.textContent =
      `${film.jumlah_suara} suara · ${persentase}%`;

    const batang = document.createElement("progress");
    batang.className = "batang-suara";
    batang.max = Math.max(data.total_suara, 1);
    batang.value = film.jumlah_suara;
    batang.setAttribute(
      "aria-label",
      `${film.judul}: ${film.jumlah_suara} dari ` +
      `${data.total_suara} suara`
    );

    kartu.append(judul, angka, batang);
    daftar.append(kartu);
  }
}

async function muatHasil() {
  if (!sesi) return;

  const nomor = ++nomorPemuatanHasil;
  const tombol = document.querySelector("#muat-ulang-hasil");
  const statusHasil = document.querySelector("#status-hasil");

  tombol.disabled = true;
  statusHasil.dataset.error = "false";
  statusHasil.textContent = "Memuat hasil voting...";

  try {
    const data = await apiRoom("/results");

    if (nomor !== nomorPemuatanHasil) return;

    if (!data || !Array.isArray(data.hasil)) {
      throw new Error("Respons hasil voting belum sesuai.");
    }

    tampilkanHasil(data);
  } catch (error) {
    if (nomor !== nomorPemuatanHasil) return;

    statusHasil.dataset.error = "true";
    statusHasil.textContent =
      `Hasil belum berhasil diperbarui. ${error.message}`;
  } finally {
    if (nomor === nomorPemuatanHasil) {
      tombol.disabled = false;
    }
  }
}

document.querySelector("#muat-ulang-hasil").addEventListener("click", () => {
  if (!sedangProses) {
    muatHasil();
  }
});