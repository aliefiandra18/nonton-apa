import pytest


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def buat_room(client, nama="Alip"):
    respons = client.post("/rooms", json={"nama_host": nama})
    assert respons.status_code == 201, respons.text
    return respons.json()


def gabung(client, kode, nama):
    respons = client.post(
        f"/rooms/{kode}/join",
        json={"nama": nama},
    )
    assert respons.status_code == 201, respons.text
    return respons.json()


def usulkan(client, room, token, judul="Your Name"):
    respons = client.post(
        f"/rooms/{room}/films",
        json={"judul": judul},
        headers=headers(token),
    )
    assert respons.status_code == 201, respons.text
    return respons.json()


def test_alur_lengkap(client):
    room = buat_room(client)
    kode = room["kode"]
    budi = gabung(client, kode, "Budi")
    citra = gabung(client, kode, "Citra")

    assert budi["jumlah_anggota"] == 2
    assert citra["jumlah_anggota"] == 3

    film_a = usulkan(client, kode, room["token_anggota"])
    film_b = usulkan(
        client, kode, budi["token_anggota"], "Interstellar"
    )

    respons = client.get(f"/rooms/{kode}/films")
    assert respons.status_code == 200
    assert respons.json() == [
        {
            "id": film_a["id"],
            "judul": "Your Name",
            "nama_pengusul": "Alip",
        },
        {
            "id": film_b["id"],
            "judul": "Interstellar",
            "nama_pengusul": "Budi",
        },
    ]

    awal = client.get(f"/rooms/{kode}/results").json()
    assert awal["jumlah_anggota"] == 3
    assert awal["total_suara"] == 0
    assert [f["jumlah_suara"] for f in awal["hasil"]] == [0, 0]

    pilihan = [
        (room, film_b, "Alip"),
        (budi, film_a, "Budi"),
        (citra, film_b, "Citra"),
    ]

    for nomor, (anggota, film, nama) in enumerate(pilihan, 1):
        respons = client.post(
            f"/rooms/{kode}/votes",
            json={"film_id": film["id"]},
            headers=headers(anggota["token_anggota"]),
        )
        assert respons.status_code == 201, respons.text
        assert respons.json() == {
            "kode": kode,
            "nama": nama,
            "film_id": film["id"],
        }

        respons = client.get(f"/rooms/{kode}/results")
        assert respons.status_code == 200
        hasil = respons.json()
        assert hasil["total_suara"] == nomor

        if nomor == 1:
            assert [
                (f["film_id"], f["jumlah_suara"])
                for f in hasil["hasil"]
            ] == [(film_b["id"], 1), (film_a["id"], 0)]

        if nomor == 2:
            assert [f["jumlah_suara"] for f in hasil["hasil"]] == [1, 1]
            assert [f["film_id"] for f in hasil["hasil"]] == sorted(
                [film_a["id"], film_b["id"]]
            )

    assert [
        (f["film_id"], f["jumlah_suara"])
        for f in hasil["hasil"]
    ] == [(film_b["id"], 2), (film_a["id"], 1)]


def test_duplikat_ditolak(client):
    room = buat_room(client)
    kode = room["kode"]
    auth = headers(room["token_anggota"])

    respons = client.post(
        f"/rooms/{kode}/join", json={"nama": " ALIP "}
    )
    assert respons.status_code == 409

    film = usulkan(client, kode, room["token_anggota"])

    respons = client.post(
        f"/rooms/{kode}/films",
        json={"judul": " your name "},
        headers=auth,
    )
    assert respons.status_code == 409

    for status in [201, 409]:
        respons = client.post(
            f"/rooms/{kode}/votes",
            json={"film_id": film["id"]},
            headers=auth,
        )
        assert respons.status_code == status, respons.text

    hasil = client.get(f"/rooms/{kode}/results").json()
    assert hasil["jumlah_anggota"] == 1
    assert hasil["total_suara"] == 1
    assert len(client.get(f"/rooms/{kode}/films").json()) == 1


def test_batas_antar_room(client):
    a = buat_room(client, "Alip")
    b = buat_room(client, "Budi")
    film_a = usulkan(client, a["kode"], a["token_anggota"])

    kosong = client.get(f"/rooms/{b['kode']}/results").json()
    assert kosong["hasil"] == []
    assert kosong["total_suara"] == 0

    # Token Budi tidak berlaku untuk room Alip.
    for akhiran, body in [
        ("films", {"judul": "Interstellar"}),
        ("votes", {"film_id": film_a["id"]}),
    ]:
        respons = client.post(
            f"/rooms/{a['kode']}/{akhiran}",
            json=body,
            headers=headers(b["token_anggota"]),
        )
        assert respons.status_code == 403

    # Judul sama boleh diusulkan di room berbeda.
    film_b = usulkan(client, b["kode"], b["token_anggota"])

    # Token benar untuk room B, tetapi film berasal dari room A.
    respons = client.post(
        f"/rooms/{b['kode']}/votes",
        json={"film_id": film_a["id"]},
        headers=headers(b["token_anggota"]),
    )
    assert respons.status_code == 404

    hasil = client.get(f"/rooms/{b['kode']}/results").json()
    assert hasil["total_suara"] == 0

    respons = client.post(
        f"/rooms/{b['kode']}/votes",
        json={"film_id": film_b["id"]},
        headers=headers(b["token_anggota"]),
    )
    assert respons.status_code == 201


@pytest.mark.parametrize(
    "method,akhiran,body",
    [
        ("POST", "join", {"nama": "Budi"}),
        ("POST", "films", {"judul": "Your Name"}),
        ("GET", "films", None),
        ("POST", "votes", {"film_id": 1}),
        ("GET", "results", None),
    ],
)
def test_room_tidak_ada(client, method, akhiran, body):
    room = buat_room(client)
    opsi = {"headers": headers(room["token_anggota"])}
    if body is not None:
        opsi["json"] = body

    respons = client.request(
        method, f"/rooms/TIDAKADA/{akhiran}", **opsi
    )
    assert respons.status_code == 404


@pytest.mark.parametrize("nama", ["", "   "])
def test_nama_kosong(client, nama):
    respons = client.post("/rooms", json={"nama_host": nama})
    assert respons.status_code == 422


@pytest.mark.parametrize("film_id", [0, -1])
def test_id_film_tidak_positif(client, film_id):
    room = buat_room(client)
    respons = client.post(
        f"/rooms/{room['kode']}/votes",
        json={"film_id": film_id},
        headers=headers(room["token_anggota"]),
    )
    assert respons.status_code == 422


def test_token_berbeda_dan_tidak_diberikan_ulang(client):
    room = buat_room(client)
    budi = gabung(client, room["kode"], "Budi")

    assert room["token_anggota"]
    assert budi["token_anggota"]
    assert room["token_anggota"] != budi["token_anggota"]
    assert "token_hash" not in room
    assert "token_hash" not in budi

    respons = client.post(
        f"/rooms/{room['kode']}/join",
        json={"nama": "BUDI"},
    )
    assert respons.status_code == 409
    assert "token_anggota" not in respons.json()


@pytest.mark.parametrize(
    "akhiran,body",
    [
        ("films", {"judul": "Your Name"}),
        ("votes", {"film_id": 1}),
    ],
)
@pytest.mark.parametrize(
    "authorization",
    [None, "Bearer token-palsu", "Basic abc"],
)
def test_autentikasi_wajib(client, akhiran, body, authorization):
    room = buat_room(client)
    auth = (
        {} if authorization is None
        else {"Authorization": authorization}
    )

    respons = client.post(
        f"/rooms/{room['kode']}/{akhiran}",
        json=body,
        headers=auth,
    )
    assert respons.status_code == 401
    assert respons.headers["www-authenticate"] == "Bearer"

    hasil = client.get(f"/rooms/{room['kode']}/results").json()
    assert hasil["total_suara"] == 0
    assert hasil["hasil"] == []


@pytest.mark.parametrize(
    "akhiran,body",
    [
        (
            "films",
            {"judul": "Your Name", "nama_pengusul": "Budi"},
        ),
        (
            "votes",
            {"film_id": 1, "nama": "Budi"},
        ),
    ],
)
def test_nama_di_body_ditolak(client, akhiran, body):
    room = buat_room(client)

    respons = client.post(
        f"/rooms/{room['kode']}/{akhiran}",
        json=body,
        headers=headers(room["token_anggota"]),
    )
    assert respons.status_code == 422