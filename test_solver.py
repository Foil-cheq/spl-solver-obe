"""
test_solver.py
==============
Pengujian otomatis untuk solver.py (Matriks & SPL Solver dengan OBE).

Cara menjalankan (pilih salah satu):
    python test_solver.py          # tanpa pustaka tambahan
    python -m pytest -v            # jika pytest terpasang

Tujuh kasus uji utama (K1-K7) sama dengan yang dibahas di MANUAL_DAN_LAPORAN.md.
Selain mencocokkan hasil yang diharapkan, setiap kasus diperiksa ulang secara
MANDIRI (substitusi dengan Fraction di dalam berkas ini, tidak memakai fungsi
verifikasi milik solver.py) sehingga hasil solver tidak sekadar "membandingkan
dirinya dengan dirinya sendiri".
"""

from __future__ import annotations

import sys
from fractions import Fraction as F

from solver import (
    HasilSPL,
    format_ekspresi,
    format_pecahan,
    parse_angka,
    selesaikan_spl,
)

# --------------------------------------------------------------------------
# Data kasus uji: (koefisien, konstanta, jenis, solusi_teks yang diharapkan)
# --------------------------------------------------------------------------
K1 = ([[2, 1], [1, -3]], [1, 2], "tunggal", ["x = 5/7", "y = \u22123/7"])
K2 = ([[1, 1, 1], [2, -1, 1], [1, 2, -1]], [6, 3, 2], "tunggal", ["x = 1", "y = 2", "z = 3"])
K3 = ([[1, 1], [2, 2]], [2, 4], "banyak", ["x = 2 \u2212 t", "y = t"])
K4 = ([[1, 1], [1, 1]], [1, 2], "tidak_ada", [])
K5 = ([[0, 1], [1, 1]], [3, 5], "tunggal", ["x = 2", "y = 3"])
K6 = (
    [[1, 1, 1], [1, 1, 2], [2, 2, 3]],
    [3, 5, 8],
    "banyak",
    ["x = 1 \u2212 t", "y = t", "z = 2"],
)
K7 = (
    [["1/2", "1/3"], ["1/4", "-3/2"]],
    ["1", "1/2"],
    "tunggal",
    ["x = 2", "y = 0"],
)


# --------------------------------------------------------------------------
# Alat bantu pemeriksaan mandiri
# --------------------------------------------------------------------------
def _nilai_variabel(hasil: HasilSPL, nilai_parameter: dict) -> dict:
    """Hitung nilai tiap variabel untuk pilihan nilai parameter tertentu."""
    nilai = {}
    for nama, ekspr in hasil.solusi.items():
        total = ekspr.konstanta
        for param, koef in ekspr.koefisien.items():
            total += koef * nilai_parameter[param]
        nilai[nama] = total
    return nilai


def _cek_substitusi_mandiri(A, b, hasil: HasilSPL) -> None:
    """Substitusikan solusi ke SETIAP persamaan asli memakai Fraction murni.

    Untuk solusi banyak, dicoba beberapa nilai parameter (termasuk pecahan).
    """
    pilihan = [F(0), F(1), F(-2), F(3, 7)]
    daftar_param = hasil.parameter
    kombinasi = [{}]
    for param in daftar_param:
        kombinasi = [dict(k, **{param: v}) for k in kombinasi for v in pilihan]
    for param_nilai in kombinasi:
        nilai = _nilai_variabel(hasil, param_nilai)
        urut = [nilai[nv] for nv in hasil.nama_variabel]
        for baris, konst in zip(A, b):
            kiri = sum(F(a) * v for a, v in zip(baris, urut))
            assert kiri == F(konst), (
                f"Substitusi gagal pada {baris} | {konst} dengan parameter {param_nilai}: "
                f"ruas kiri = {kiri}"
            )


def _uji_kasus(kasus) -> HasilSPL:
    A, b, jenis, solusi_teks = kasus
    hasil = selesaikan_spl(A, b)
    assert hasil.jenis == jenis, f"Jenis solusi salah: {hasil.jenis}, seharusnya {jenis}"
    assert hasil.solusi_teks == solusi_teks, f"Solusi salah: {hasil.solusi_teks}"
    if jenis == "tidak_ada":
        assert hasil.solusi == {} and hasil.verifikasi == []
        assert hasil.semua_benar is None
        assert "tidak memiliki solusi" in hasil.alasan
    else:
        _cek_substitusi_mandiri(A, b, hasil)
        assert hasil.semua_benar is True
        assert len(hasil.verifikasi) == len(A)
        assert all(v.benar for v in hasil.verifikasi)
    return hasil


# --------------------------------------------------------------------------
# Tujuh kasus uji utama
# --------------------------------------------------------------------------
def test_k1_kasus_wajib_2_variabel_hasil_pecahan():
    hasil = _uji_kasus(K1)
    assert hasil.solusi["x"].konstanta == F(5, 7)
    assert hasil.solusi["y"].konstanta == F(-3, 7)


def test_k2_kasus_wajib_3_variabel():
    hasil = _uji_kasus(K2)
    assert [hasil.solusi[v].konstanta for v in "xyz"] == [1, 2, 3]
    # Matriks akhir harus berupa matriks identitas | (1, 2, 3)
    assert hasil.matriks_akhir == [[1, 0, 0, 1], [0, 1, 0, 2], [0, 0, 1, 3]]


def test_k3_solusi_banyak_persamaan_kelipatan():
    hasil = _uji_kasus(K3)
    assert hasil.parameter == ["t"]
    assert hasil.kolom_bebas == [1]  # y adalah variabel bebas
    assert hasil.peringkat == 1


def test_k4_tidak_ada_solusi():
    hasil = _uji_kasus(K4)
    assert "0 = 1" in hasil.alasan
    assert hasil.judul_jenis == "Tidak Ada Solusi"


def test_k5_pivot_nol_tukar_baris():
    hasil = _uji_kasus(K5)
    tukar = [l for l in hasil.langkah if l.jenis == "tukar"]
    assert len(tukar) == 1
    assert tukar[0].keterangan.startswith("Tukar Baris 1 dengan Baris 2")
    assert tukar[0].notasi == "R1 \u2194 R2"


def test_k6_pivot_nol_tanpa_baris_pengganti_variabel_bebas():
    hasil = _uji_kasus(K6)  # tidak boleh menimbulkan error
    assert hasil.kolom_bebas == [1]
    bebas = [l for l in hasil.langkah if l.jenis == "variabel_bebas"]
    assert len(bebas) == 1
    assert "tidak ada baris yang dapat ditukar" in bebas[0].keterangan
    assert "variabel bebas" in bebas[0].keterangan
    # tidak ada langkah tukar, karena memang tidak ada baris yang bisa ditukar
    assert not [l for l in hasil.langkah if l.jenis == "tukar"]


def test_k7_koefisien_pecahan():
    hasil = _uji_kasus(K7)
    assert hasil.persamaan_asli == ["(1/2)x + (1/3)y = 1", "(1/4)x \u2212 (3/2)y = 1/2"]


# --------------------------------------------------------------------------
# Pengujian tambahan: kasus khusus dan kekuatan program
# --------------------------------------------------------------------------
def test_kolom_pertama_seluruhnya_nol_menjadi_variabel_bebas():
    # 0x + y = 1 dan 0x + 2y = 2  ->  x bebas, y = 1
    hasil = selesaikan_spl([[0, 1], [0, 2]], [1, 2])
    assert hasil.jenis == "banyak"
    assert hasil.solusi_teks == ["x = t", "y = 1"]
    assert hasil.kolom_bebas == [0]
    _cek_substitusi_mandiri([[0, 1], [0, 2]], [1, 2], hasil)


def test_tidak_ada_solusi_3_variabel():
    hasil = selesaikan_spl([[1, 1, 1], [1, 1, 1], [1, -1, 0]], [1, 2, 0])
    assert hasil.jenis == "tidak_ada"


def test_solusi_banyak_dua_parameter():
    # Semua persamaan kelipatan satu sama lain -> 2 variabel bebas (t dan s)
    A, b = [[1, 1, 1], [2, 2, 2], [3, 3, 3]], [3, 6, 9]
    hasil = selesaikan_spl(A, b)
    assert hasil.jenis == "banyak"
    assert hasil.parameter == ["t", "s"]
    assert hasil.solusi_teks == ["x = 3 \u2212 t \u2212 s", "y = t", "z = s"]
    _cek_substitusi_mandiri(A, b, hasil)


def test_spl_nol_semua_menjadi_solusi_banyak_tanpa_error():
    hasil = selesaikan_spl([[0, 0], [0, 0]], [0, 0])
    assert hasil.jenis == "banyak"
    assert hasil.solusi_teks == ["x = t", "y = s"]


def test_hasil_selalu_pecahan_eksak_bukan_desimal():
    hasil = selesaikan_spl(K1[0], K1[1])
    for langkah in hasil.langkah:
        for baris in langkah.matriks:
            assert all(isinstance(v, F) for v in baris)
    assert isinstance(hasil.solusi["x"].konstanta, F)
    # 5/7 tidak dapat diwakili tepat oleh float; pastikan tidak ada pembulatan
    assert hasil.solusi["x"].konstanta * 7 == 5


def test_langkah_awal_dan_akhir_serta_keterangan_obe():
    hasil = selesaikan_spl(K2[0], K2[1])
    assert hasil.langkah[0].jenis == "awal"
    assert hasil.langkah[-1].jenis == "akhir"
    keterangan = [l.keterangan for l in hasil.langkah]
    assert any(k.startswith("Baris 2 dikurangi 2 kali Baris 1") for k in keterangan)
    assert any(k.startswith("Baris 3 dikurangi Baris 1") for k in keterangan)
    # nomor langkah berurutan dari 0
    assert [l.nomor for l in hasil.langkah] == list(range(len(hasil.langkah)))


def test_keterangan_ditambah_untuk_pengali_negatif():
    # x + y = 3 dan -2x + y = 0 -> eliminasi memakai faktor negatif ("ditambah")
    hasil = selesaikan_spl([[1, 1], [-2, 1]], [3, 0])
    assert any("ditambah 2 kali Baris 1" in l.keterangan for l in hasil.langkah)
    assert hasil.solusi_teks == ["x = 1", "y = 2"]


def test_masukan_tidak_boleh_memengaruhi_data_asli():
    A = [[2, 1], [1, -3]]
    b = [1, 2]
    selesaikan_spl(A, b)
    assert A == [[2, 1], [1, -3]] and b == [1, 2]


# --------------------------------------------------------------------------
# Validasi masukan dan pemformatan
# --------------------------------------------------------------------------
def test_parse_angka_valid():
    assert parse_angka("3") == 3
    assert parse_angka("-2") == -2
    assert parse_angka("\u22122") == -2          # tanda minus matematis
    assert parse_angka("1/2") == F(1, 2)
    assert parse_angka(" -3/4 ") == F(-3, 4)
    assert parse_angka("0.5") == F(1, 2)
    assert parse_angka("0,5") == F(1, 2)          # koma desimal gaya Indonesia
    assert parse_angka(7) == 7
    assert parse_angka(0.25) == F(1, 4)


def _harus_galat(fungsi, potongan_pesan: str) -> None:
    try:
        fungsi()
    except ValueError as e:
        assert potongan_pesan in str(e), f"Pesan galat tidak sesuai: {e}"
    else:
        raise AssertionError("Seharusnya terjadi ValueError, tetapi tidak.")


def test_parse_angka_tidak_valid_pesan_indonesia():
    _harus_galat(lambda: parse_angka(""), "tidak boleh kosong")
    _harus_galat(lambda: parse_angka("abc"), "bukan bilangan yang valid")
    _harus_galat(lambda: parse_angka("1/0"), "Penyebut pecahan tidak boleh nol")
    _harus_galat(lambda: parse_angka("1/2/3"), "bukan bilangan yang valid")


def test_validasi_bentuk_spl():
    _harus_galat(lambda: selesaikan_spl([], []), "minimal satu persamaan")
    _harus_galat(lambda: selesaikan_spl([[1], [2]], [1, 2]), "2 atau 3")
    _harus_galat(lambda: selesaikan_spl([[1, 1, 1, 1]], [1]), "2 atau 3")
    _harus_galat(lambda: selesaikan_spl([[1, 1], [1]], [1, 2]), "jumlah koefisien yang sama")
    _harus_galat(lambda: selesaikan_spl([[1, 1], [1, 2]], [1]), "jumlah persamaan")


def test_format_pecahan_dan_ekspresi():
    assert format_pecahan(F(5, 7)) == "5/7"
    assert format_pecahan(F(-3, 7)) == "\u22123/7"
    assert format_pecahan(F(4, 2)) == "2"
    assert format_pecahan(F(0)) == "0"
    assert format_ekspresi(F(2), {"t": F(-1)}) == "2 \u2212 t"
    assert format_ekspresi(F(0), {"t": F(1)}) == "t"
    assert format_ekspresi(F(1, 2), {"s": F(3, 2)}) == "1/2 + (3/2)s"
    assert format_ekspresi(F(0), {}) == "0"


# --------------------------------------------------------------------------
# Penjalan mandiri (python test_solver.py)
# --------------------------------------------------------------------------
def _jalankan_semua() -> int:
    daftar = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    gagal = 0
    print("=" * 70)
    print("PENGUJIAN OTOMATIS solver.py")
    print("=" * 70)
    for nama, fungsi in daftar:
        try:
            fungsi()
        except Exception as e:  # noqa: BLE001 - tampilkan semua jenis kegagalan
            gagal += 1
            print(f"GAGAL  {nama}\n       -> {type(e).__name__}: {e}")
        else:
            print(f"LULUS  {nama}")
    print("-" * 70)
    print(f"Total: {len(daftar)} pengujian | Lulus: {len(daftar) - gagal} | Gagal: {gagal}")
    print("=" * 70)
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(_jalankan_semua())
