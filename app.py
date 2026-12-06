"""
app.py
======
Antarmuka web (Streamlit) untuk "Matriks & SPL Solver (OBE)".
QUIZ 3 Matematika Dasar (RL118) - Studi Kasus A.

Cara menjalankan:
    pip install -r requirements.txt
    streamlit run app.py

Seluruh logika matematika berada di solver.py; berkas ini hanya mengurus
tampilan, pembacaan masukan, dan penyajian hasil.
"""

from __future__ import annotations

import streamlit as st

from solver import (
    NAMA_VARIABEL,
    HasilSPL,
    matriks_ke_latex,
    parse_angka,
    selesaikan_spl,
)

# --------------------------------------------------------------------------
# Konfigurasi halaman
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Matriks & SPL Solver (OBE)",
    page_icon="🧮",
    layout="wide",
)

# --------------------------------------------------------------------------
# Data contoh untuk tombol "Muat Contoh"
# --------------------------------------------------------------------------
CONTOH = {
    "Kasus uji wajib 1: 2 variabel (hasil pecahan)": {
        "n": 2,
        "A": [["2", "1"], ["1", "-3"]],
        "b": ["1", "2"],
        "info": "SPL: 2x + y = 1 dan x − 3y = 2. Hasil yang diharapkan: x = 5/7 dan y = −3/7 (solusi tunggal).",
    },
    "Kasus uji wajib 2: 3 variabel": {
        "n": 3,
        "A": [["1", "1", "1"], ["2", "-1", "1"], ["1", "2", "-1"]],
        "b": ["6", "3", "2"],
        "info": "SPL: x + y + z = 6; 2x − y + z = 3; x + 2y − z = 2. Hasil yang diharapkan: x = 1, y = 2, z = 3 (solusi tunggal).",
    },
    "Solusi banyak (persamaan kedua kelipatan pertama)": {
        "n": 2,
        "A": [["1", "1"], ["2", "2"]],
        "b": ["2", "4"],
        "info": "SPL: x + y = 2 dan 2x + 2y = 4. Hasil yang diharapkan: x = 2 − t dan y = t (solusi banyak).",
    },
    "Tidak ada solusi (ruas kiri sama, ruas kanan berbeda)": {
        "n": 2,
        "A": [["1", "1"], ["1", "1"]],
        "b": ["1", "2"],
        "info": "SPL: x + y = 1 dan x + y = 2. Hasil yang diharapkan: tidak ada solusi.",
    },
    "Pivot bernilai 0 (tukar baris)": {
        "n": 2,
        "A": [["0", "1"], ["1", "1"]],
        "b": ["3", "5"],
        "info": "SPL: y = 3 dan x + y = 5. Pivot Baris 1 bernilai 0, sehingga baris harus ditukar. Hasil yang diharapkan: x = 2 dan y = 3.",
    },
    "Pivot 0 tanpa baris pengganti (variabel bebas), 3 variabel": {
        "n": 3,
        "A": [["1", "1", "1"], ["1", "1", "2"], ["2", "2", "3"]],
        "b": ["3", "5", "8"],
        "info": "SPL: x + y + z = 3; x + y + 2z = 5; 2x + 2y + 3z = 8. Kolom y tidak memiliki pivot, sehingga y menjadi variabel bebas. Hasil yang diharapkan: x = 1 − t, y = t, z = 2.",
    },
}
NAMA_CONTOH = list(CONTOH.keys())

JUDUL_LANGKAH = {
    "tukar": "Menukar baris",
    "skala": "Menjadikan pivot bernilai 1",
    "eliminasi": "Eliminasi (menolkan elemen pada kolom pivot)",
    "variabel_bebas": "Kolom tanpa pivot (variabel bebas)",
}


# --------------------------------------------------------------------------
# Pengelolaan isian (session_state)
# --------------------------------------------------------------------------
def isi_isian(n: int, A: list, b: list) -> None:
    """Isi kotak isian dari data; kotak yang tidak terpakai dikosongkan."""
    st.session_state["jumlah_variabel"] = n
    for i in range(3):
        for j in range(3):
            st.session_state[f"a_{i}_{j}"] = ""
        st.session_state[f"b_{i}"] = ""
    for i, baris in enumerate(A):
        for j, nilai in enumerate(baris):
            st.session_state[f"a_{i}_{j}"] = nilai
        st.session_state[f"b_{i}"] = b[i]


def muat_contoh() -> None:
    contoh = CONTOH[st.session_state["contoh_dipilih"]]
    isi_isian(contoh["n"], contoh["A"], contoh["b"])


def kosongkan_isian() -> None:
    isi_isian(st.session_state.get("jumlah_variabel", 2), [], [])


if "sudah_diinisialisasi" not in st.session_state:
    st.session_state["contoh_dipilih"] = NAMA_CONTOH[0]
    muat_contoh()
    st.session_state["sudah_diinisialisasi"] = True


# --------------------------------------------------------------------------
# Bilah samping: petunjuk
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("Petunjuk Penggunaan")
    st.markdown(
        """
1. Pilih jumlah variabel (2 atau 3).
2. Isi koefisien dan konstanta setiap persamaan, atau pilih **Muat Contoh**.
3. Klik **Hitung dan Tampilkan Langkah**.
4. Baca langkah OBE, jenis solusi, dan hasil verifikasi di bagian bawah.
        """
    )
    st.subheader("Format masukan")
    st.markdown(
        """
Setiap kotak boleh berisi:
- bilangan bulat: `3`, `-2`
- pecahan: `1/2`, `-3/4`
- desimal: `0.5` atau `0,5`

Kotak yang kosong **tidak** dianggap 0. Tulis `0` jika koefisiennya nol.
        """
    )
    st.subheader("Tiga jenis OBE")
    st.markdown(
        """
1. **Menukar** dua baris: Rᵢ ↔ Rⱼ
2. **Mengalikan atau membagi** baris dengan bilangan k ≠ 0: Rᵢ → k·Rᵢ
3. **Menambah atau mengurangi** baris dengan kelipatan baris lain: Rᵢ → Rᵢ − k·Rⱼ
        """
    )
    st.caption("Seluruh perhitungan memakai pecahan eksak (modul fractions), tanpa pembulatan.")


# --------------------------------------------------------------------------
# Judul
# --------------------------------------------------------------------------
st.title("Matriks & SPL Solver (OBE)")
st.write(
    "Aplikasi ini menyelesaikan sistem persamaan linear (SPL) dua atau tiga variabel "
    "dengan **eliminasi Gauss-Jordan** melalui Operasi Baris Elementer (OBE). "
    "Setiap langkah ditampilkan beserta keterangannya, dan hasilnya diverifikasi dengan substitusi."
)

# --------------------------------------------------------------------------
# Bagian 1: contoh
# --------------------------------------------------------------------------
st.subheader("1. Muat contoh (opsional)")
kolom_contoh = st.columns([3, 1], vertical_alignment="bottom")
kolom_contoh[0].selectbox("Pilih contoh SPL", NAMA_CONTOH, key="contoh_dipilih")
kolom_contoh[1].button("Muat Contoh", on_click=muat_contoh, use_container_width=True)
st.caption(CONTOH[st.session_state["contoh_dipilih"]]["info"])

# --------------------------------------------------------------------------
# Bagian 2: input SPL
# --------------------------------------------------------------------------
st.subheader("2. Masukkan SPL")
n = st.radio(
    "Jumlah variabel",
    [2, 3],
    key="jumlah_variabel",
    horizontal=True,
    format_func=lambda v: "2 variabel (x, y)" if v == 2 else "3 variabel (x, y, z)",
)
nama = list(NAMA_VARIABEL[:n])

lebar = [1.2] + [1] * n + [1.4]
kepala = st.columns(lebar)
kepala[0].markdown("**Persamaan**")
for j in range(n):
    kepala[j + 1].markdown(f"**Koefisien {nama[j]}**")
kepala[n + 1].markdown("**Konstanta (ruas kanan)**")

for i in range(n):
    baris_kolom = st.columns(lebar, vertical_alignment="center")
    baris_kolom[0].markdown(f"Persamaan {i + 1}")
    for j in range(n):
        baris_kolom[j + 1].text_input(
            f"Koefisien {nama[j]} pada persamaan {i + 1}",
            key=f"a_{i}_{j}",
            placeholder="0",
            label_visibility="collapsed",
        )
    baris_kolom[n + 1].text_input(
        f"Konstanta ruas kanan persamaan {i + 1}",
        key=f"b_{i}",
        placeholder="0",
        label_visibility="collapsed",
    )

tombol = st.columns([2, 1, 3])
hitung = tombol[0].button("Hitung dan Tampilkan Langkah", type="primary", use_container_width=True)
tombol[1].button("Kosongkan", on_click=kosongkan_isian, use_container_width=True)


# --------------------------------------------------------------------------
# Pembacaan masukan
# --------------------------------------------------------------------------
def baca_masukan(jumlah: int):
    """Baca seluruh kotak isian. Mengembalikan (A, b, daftar_galat)."""
    nama_var = NAMA_VARIABEL[:jumlah]
    galat = []
    A, b = [], []
    for i in range(jumlah):
        baris = []
        for j in range(jumlah):
            try:
                baris.append(parse_angka(st.session_state.get(f"a_{i}_{j}", "")))
            except ValueError as e:
                galat.append(f"Persamaan {i + 1}, koefisien {nama_var[j]}: {e}")
                baris.append(None)
        A.append(baris)
        try:
            b.append(parse_angka(st.session_state.get(f"b_{i}", "")))
        except ValueError as e:
            galat.append(f"Persamaan {i + 1}, konstanta ruas kanan: {e}")
            b.append(None)
    return A, b, galat


# --------------------------------------------------------------------------
# Penyajian hasil
# --------------------------------------------------------------------------
def tampilkan_hasil(hasil: HasilSPL, jumlah: int) -> None:
    st.divider()
    st.header("Hasil Penyelesaian")

    # 1. SPL yang dimasukkan
    st.subheader("Langkah 0: SPL dan matriks augmented awal")
    st.markdown("**SPL yang dimasukkan:**")
    st.code("\n".join(hasil.persamaan_asli), language=None)
    st.markdown("**Matriks augmented awal** (koefisien di kiri garis, konstanta di kanan garis):")
    st.latex(matriks_ke_latex(hasil.langkah[0].matriks, jumlah))

    # 2. Langkah OBE
    st.subheader("Langkah eliminasi Gauss-Jordan (OBE)")
    langkah_obe = hasil.langkah[1:-1]
    if not langkah_obe:
        st.info("Matriks awal sudah berbentuk eselon baris tereduksi, sehingga tidak ada OBE yang diperlukan.")
    for l in langkah_obe:
        with st.container(border=True):
            st.markdown(f"**Langkah {l.nomor}: {JUDUL_LANGKAH.get(l.jenis, '')}**")
            if l.jenis == "variabel_bebas":
                st.warning(l.keterangan)
            else:
                st.write(l.keterangan)
                if l.notasi:
                    st.caption(f"Notasi OBE: {l.notasi}")
            st.latex(matriks_ke_latex(l.matriks, jumlah))

    st.markdown("**Matriks akhir** (bentuk eselon baris tereduksi):")
    st.latex(matriks_ke_latex(hasil.matriks_akhir, jumlah))

    # 3. Jenis solusi
    st.subheader("Jenis solusi dan hasil")
    if hasil.jenis == "tunggal":
        st.success(f"**{hasil.judul_jenis}**")
    elif hasil.jenis == "banyak":
        st.info(f"**{hasil.judul_jenis}**")
    else:
        st.error(f"**{hasil.judul_jenis}**")
    st.write(hasil.alasan)

    if hasil.jenis == "tunggal":
        kolom_hasil = st.columns(jumlah)
        for k, nv in enumerate(hasil.nama_variabel):
            kolom_hasil[k].metric(label=nv, value=str(hasil.solusi[nv]))
    elif hasil.jenis == "banyak":
        st.code("\n".join(hasil.solusi_teks), language=None)
        st.write(hasil.catatan_parameter)

    # 4. Verifikasi
    st.subheader("Verifikasi: substitusi ke persamaan awal")
    if hasil.jenis == "tidak_ada":
        st.info("Verifikasi substitusi tidak dilakukan karena SPL ini tidak memiliki solusi.")
        return

    if hasil.jenis == "banyak":
        st.caption(
            "Karena solusinya memuat parameter, substitusi dilakukan terhadap parameter itu. "
            "Persamaan terpenuhi jika ruas kiri sama dengan ruas kanan untuk setiap nilai parameter."
        )
    tabel = [
        {
            "No": v.nomor,
            "Persamaan awal": v.persamaan,
            "Substitusi": v.substitusi,
            "Ruas kiri": v.hasil_kiri,
            "Ruas kanan": v.ruas_kanan,
            "Status": "✓ Benar" if v.benar else "✗ Salah",
        }
        for v in hasil.verifikasi
    ]
    st.table(tabel)
    if hasil.semua_benar:
        st.success(f"Semua {len(tabel)} persamaan terpenuhi: solusi terbukti benar.")
    else:
        st.error("Ada persamaan yang tidak terpenuhi. Mohon periksa kembali masukan Anda.")


# --------------------------------------------------------------------------
# Eksekusi
# --------------------------------------------------------------------------
if hitung:
    A, b, galat = baca_masukan(n)
    if galat:
        st.error("Masukan belum valid. Mohon perbaiki hal berikut:")
        for pesan in galat:
            st.markdown(f"- {pesan}")
    else:
        try:
            hasil_spl = selesaikan_spl(A, b)
        except ValueError as e:
            st.error(f"Terjadi kesalahan: {e}")
        else:
            tampilkan_hasil(hasil_spl, n)

st.divider()
st.caption("QUIZ 3 · Matematika Dasar (RL118) · Studi Kasus A: Matriks & SPL Solver (OBE)")
