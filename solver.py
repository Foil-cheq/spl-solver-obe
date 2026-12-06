"""
solver.py
=========
Logika matematika untuk aplikasi "Matriks & SPL Solver (OBE)".

Modul ini TIDAK bergantung pada Streamlit sehingga mudah diuji dan dijelaskan:
  - menerima koefisien SPL 2 atau 3 variabel,
  - menyelesaikannya dengan eliminasi Gauss-Jordan (Operasi Baris Elementer / OBE),
  - mencatat setiap langkah beserta keterangannya dalam Bahasa Indonesia,
  - menentukan jenis solusi (tunggal / banyak / tidak ada),
  - memverifikasi solusi dengan substitusi ke setiap persamaan awal.

Seluruh perhitungan memakai `fractions.Fraction` sehingga hasilnya berupa
pecahan eksak (tidak ada pembulatan desimal).

Tiga jenis OBE yang digunakan:
  1. Menukar dua baris                      (R_i <-> R_j)
  2. Mengalikan/membagi baris dengan k != 0 (R_i -> k R_i)
  3. Menambah/mengurangi baris dengan kelipatan baris lain (R_i -> R_i - k R_j)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Union

# --------------------------------------------------------------------------
# Konstanta
# --------------------------------------------------------------------------
MINUS = "\u2212"  # tanda minus matematis (−)
NAMA_VARIABEL = ("x", "y", "z")
NAMA_PARAMETER = ("t", "s", "r")

Angka = Union[int, float, str, Fraction]
Matriks = List[List[Fraction]]


# --------------------------------------------------------------------------
# Struktur data hasil
# --------------------------------------------------------------------------
@dataclass
class Langkah:
    """Satu langkah proses eliminasi beserta kondisi matriks setelahnya."""

    nomor: int
    jenis: str          # awal | tukar | skala | eliminasi | variabel_bebas | akhir
    keterangan: str     # penjelasan dalam Bahasa Indonesia
    notasi: str         # notasi singkat, mis. "R2 → R2 − 3R1"
    matriks: Matriks    # salinan matriks augmented setelah langkah ini


@dataclass
class EkspresiLinear:
    """Bentuk  konstanta + k1*param1 + k2*param2 + ...  (untuk solusi banyak)."""

    konstanta: Fraction = Fraction(0)
    koefisien: Dict[str, Fraction] = field(default_factory=dict)

    def __str__(self) -> str:
        return format_ekspresi(self.konstanta, self.koefisien)


@dataclass
class VerifikasiPersamaan:
    """Hasil substitusi solusi ke satu persamaan asli."""

    nomor: int
    persamaan: str      # persamaan asli, mis. "2x + y = 1"
    substitusi: str     # ruas kiri setelah disubstitusi
    hasil_kiri: str     # nilai ruas kiri setelah disederhanakan
    ruas_kanan: str     # nilai ruas kanan
    benar: bool


@dataclass
class HasilSPL:
    """Seluruh keluaran penyelesaian SPL."""

    nama_variabel: List[str]
    persamaan_asli: List[str]
    langkah: List[Langkah]
    jenis: str                         # "tunggal" | "banyak" | "tidak_ada"
    judul_jenis: str                   # "Solusi Tunggal" dst.
    alasan: str                        # penjelasan penentuan jenis solusi
    solusi: Dict[str, EkspresiLinear]  # kosong jika tidak ada solusi
    solusi_teks: List[str]             # mis. ["x = 5/7", "y = −3/7"]
    parameter: List[str]               # mis. ["t"]
    catatan_parameter: str             # mis. "t adalah bilangan real sebarang."
    kolom_pivot: List[int]             # kolom pivot untuk tiap baris pivot (indeks dari 0)
    kolom_bebas: List[int]             # kolom variabel bebas (indeks dari 0)
    peringkat: int                     # banyak pivot
    verifikasi: List[VerifikasiPersamaan]
    semua_benar: Optional[bool]        # None jika tidak ada solusi (tidak ada yang diverifikasi)

    @property
    def matriks_akhir(self) -> Matriks:
        return self.langkah[-1].matriks


# --------------------------------------------------------------------------
# Pembacaan & pemformatan angka
# --------------------------------------------------------------------------
def parse_angka(nilai: Angka) -> Fraction:
    """Ubah masukan (int, float, teks seperti '1/2', '-3', '0.5', '2,5') menjadi Fraction.

    Menimbulkan ValueError berpesan Bahasa Indonesia jika masukan tidak valid.
    """
    if isinstance(nilai, Fraction):
        return nilai
    if isinstance(nilai, bool):
        raise ValueError("Masukan harus berupa bilangan, bukan nilai benar/salah.")
    if isinstance(nilai, int):
        return Fraction(nilai)
    if isinstance(nilai, float):
        if nilai != nilai or nilai in (float("inf"), float("-inf")):
            raise ValueError("Masukan harus berupa bilangan yang terhingga.")
        return Fraction(str(nilai))
    if isinstance(nilai, str):
        asli = nilai.strip()
        teks = asli.replace(MINUS, "-").replace(",", ".").replace(" ", "")
        if not teks:
            raise ValueError(
                "Kotak isian tidak boleh kosong. Isi dengan bilangan, "
                "misalnya 3, -2, 0.5, atau 1/2."
            )
        if len(teks) > 30:
            raise ValueError("Masukan terlalu panjang. Gunakan bilangan yang lebih sederhana.")
        try:
            return Fraction(teks)
        except ZeroDivisionError:
            raise ValueError("Penyebut pecahan tidak boleh nol (contoh yang salah: 1/0).") from None
        except ValueError:
            raise ValueError(
                f"Masukan '{asli}' bukan bilangan yang valid. Gunakan bilangan bulat, "
                "desimal, atau pecahan, misalnya 3, -2, 0.5, atau 1/2."
            ) from None
    raise ValueError("Jenis masukan tidak dikenali. Gunakan bilangan bulat, desimal, atau pecahan.")


def format_pecahan(nilai: Fraction) -> str:
    """Fraction -> teks: 5/7, −3/7, 2, 0."""
    badan = str(abs(nilai.numerator))
    if nilai.denominator != 1:
        badan += f"/{nilai.denominator}"
    return f"{MINUS}{badan}" if nilai < 0 else badan


def pecahan_latex(nilai: Fraction) -> str:
    """Fraction -> LaTeX: \\frac{5}{7}, -\\frac{3}{7}, 2."""
    if nilai.denominator == 1:
        return str(nilai.numerator)
    tanda = "-" if nilai < 0 else ""
    return f"{tanda}\\frac{{{abs(nilai.numerator)}}}{{{nilai.denominator}}}"


def _teks_suku(koef_mutlak: Fraction, nama: str) -> str:
    """Teks suku tanpa tanda, mis. 'y', '3y', '(1/2)y'."""
    if koef_mutlak == 1:
        return nama
    if koef_mutlak.denominator == 1:
        return f"{koef_mutlak.numerator}{nama}"
    return f"({format_pecahan(koef_mutlak)}){nama}"


def format_ekspresi(konstanta: Fraction, koefisien: Dict[str, Fraction]) -> str:
    """Susun teks 'konstanta + k1 p1 + k2 p2', mis. '2 − t' atau '1/2 + (3/2)s'."""
    bagian: List[tuple] = []  # (negatif?, teks tanpa tanda)
    suku = [(nama, k) for nama, k in koefisien.items() if k != 0]
    if konstanta != 0 or not suku:
        bagian.append((konstanta < 0, format_pecahan(abs(konstanta))))
    for nama, k in suku:
        bagian.append((k < 0, _teks_suku(abs(k), nama)))
    hasil = ""
    for indeks, (negatif, teks) in enumerate(bagian):
        if indeks == 0:
            hasil = (MINUS if negatif else "") + teks
        else:
            hasil += f" {MINUS if negatif else '+'} {teks}"
    return hasil


def format_persamaan(koef: Sequence[Fraction], konstanta: Fraction, nama: Sequence[str]) -> str:
    """Mis. [2, 1], 1 -> '2x + y = 1'."""
    ruas_kiri = format_ekspresi(Fraction(0), {nama[j]: koef[j] for j in range(len(koef))})
    return f"{ruas_kiri} = {format_pecahan(konstanta)}"


def matriks_ke_latex(matriks: Matriks, jumlah_variabel: int) -> str:
    """Matriks augmented dalam LaTeX (dengan garis pemisah sebelum kolom konstanta)."""
    format_kolom = "c" * jumlah_variabel + "|c"
    isi = r" \\ ".join(" & ".join(pecahan_latex(v) for v in baris) for baris in matriks)
    return r"\left[\begin{array}{" + format_kolom + "} " + isi + r" \end{array}\right]"


def matriks_ke_teks(matriks: Matriks, jumlah_variabel: int) -> str:
    """Matriks augmented sebagai teks rata, mis. '[ 1   2 |  5 ]'."""
    sel = [[format_pecahan(v) for v in baris] for baris in matriks]
    lebar = max(len(s) for baris in sel for s in baris)
    garis = []
    for baris in sel:
        kiri = "  ".join(s.rjust(lebar) for s in baris[:jumlah_variabel])
        kanan = baris[jumlah_variabel].rjust(lebar)
        garis.append(f"[ {kiri} | {kanan} ]")
    return "\n".join(garis)


# --------------------------------------------------------------------------
# Eliminasi Gauss-Jordan
# --------------------------------------------------------------------------
def _salin(matriks: Matriks) -> Matriks:
    return [baris[:] for baris in matriks]


def _kelipatan(k: Fraction) -> str:
    """Teks pengali pada notasi: 1 -> '', 3 -> '3', 1/2 -> '(1/2)'."""
    if k == 1:
        return ""
    if k.denominator == 1:
        return str(k.numerator)
    return f"({format_pecahan(k)})"


def _catatan_baris(M: Matriks, i: int, n: int) -> str:
    """Catatan tambahan jika baris i menjadi baris nol atau kontradiktif."""
    if any(v != 0 for v in M[i][:n]):
        return ""
    c = M[i][n]
    if c == 0:
        return (
            f" Akibatnya Baris {i + 1} menjadi 0 = 0 (baris nol), tanda bahwa persamaan "
            "tersebut berlebih karena merupakan kombinasi dari persamaan lainnya."
        )
    return (
        f" Akibatnya Baris {i + 1} menjadi 0 = {format_pecahan(c)} dengan "
        f"{format_pecahan(c)} \u2260 0, pernyataan yang mustahil (kontradiksi)."
    )


def eliminasi_gauss_jordan(augmented: Matriks, jumlah_variabel: int, nama: Sequence[str]):
    """Jalankan Gauss-Jordan pada matriks augmented.

    Mengembalikan (daftar_langkah, kolom_pivot, kolom_bebas).
    kolom_pivot[r] = kolom pivot pada baris ke-r; kolom_bebas = kolom tanpa pivot.

    Penanganan pivot 0:
      * Jika ada baris di bawahnya dengan elemen kolom tidak nol -> ditukar.
      * Jika seluruh elemen kolom itu (dari baris pivot ke bawah) nol -> TIDAK error:
        kolom ditandai sebagai variabel bebas, lalu lanjut ke kolom berikutnya.
    """
    M = _salin(augmented)
    m, n = len(M), jumlah_variabel
    langkah: List[Langkah] = []

    def catat(jenis: str, keterangan: str, notasi: str = "") -> None:
        langkah.append(Langkah(len(langkah), jenis, keterangan, notasi, _salin(M)))

    catat("awal", "Matriks augmented awal (koefisien variabel di kiri garis, konstanta di kanan garis).")

    kolom_pivot: List[int] = []
    kolom_bebas: List[int] = []
    p = 0  # baris pivot yang sedang dicari

    for kol in range(n):
        nk, nv = kol + 1, nama[kol]

        # Semua baris sudah terpakai sebagai baris pivot.
        if p >= m:
            kolom_bebas.append(kol)
            catat(
                "variabel_bebas",
                f"Kolom {nk} ({nv}): seluruh baris sudah memiliki pivot, sehingga tidak ada "
                f"baris yang dapat menjadi pivot. Variabel {nv} ditandai sebagai variabel bebas "
                "(parameter).",
            )
            continue

        # Cari baris (dari baris pivot ke bawah) dengan elemen kolom tidak nol.
        baris_cari = next((r for r in range(p, m) if M[r][kol] != 0), None)

        if baris_cari is None:
            rentang = f"Baris {p + 1} sampai Baris {m}" if p + 1 < m else f"Baris {p + 1}"
            kolom_bebas.append(kol)
            catat(
                "variabel_bebas",
                f"Kolom {nk} ({nv}): pivot pada Baris {p + 1} bernilai 0 dan seluruh elemen "
                f"kolom ini pada {rentang} juga bernilai 0, sehingga tidak ada baris yang dapat "
                f"ditukar. Variabel {nv} ditandai sebagai variabel bebas (parameter), proses "
                "dilanjutkan ke kolom berikutnya.",
            )
            continue

        # Pivot 0 tetapi ada baris di bawahnya yang bisa ditukar.
        if baris_cari != p:
            M[p], M[baris_cari] = M[baris_cari], M[p]
            catat(
                "tukar",
                f"Tukar Baris {p + 1} dengan Baris {baris_cari + 1}, karena pivot Kolom {nk} pada "
                f"Baris {p + 1} bernilai 0 sedangkan Baris {baris_cari + 1} bernilai "
                f"{format_pecahan(M[p][kol])}.",
                f"R{p + 1} \u2194 R{baris_cari + 1}",
            )

        # Jadikan pivot bernilai 1.
        pivot = M[p][kol]
        if pivot != 1:
            M[p] = [v / pivot for v in M[p]]
            tambahan = ""
            if pivot.denominator != 1:
                tambahan = f" (sama dengan dikalikan {format_pecahan(1 / pivot)})"
            notasi_pembagi = format_pecahan(pivot)
            if pivot < 0 or pivot.denominator != 1:
                notasi_pembagi = f"({notasi_pembagi})"
            catat(
                "skala",
                f"Baris {p + 1} dibagi {format_pecahan(pivot)}{tambahan} agar pivot Kolom {nk} "
                "menjadi 1.",
                f"R{p + 1} \u2192 R{p + 1} \u00f7 {notasi_pembagi}",
            )

        # Nolkan elemen lain pada kolom ini (di atas dan di bawah pivot).
        for i in range(m):
            if i == p:
                continue
            f = M[i][kol]
            if f == 0:
                continue
            M[i] = [a - f * b for a, b in zip(M[i], M[p])]
            besar = abs(f)
            if f > 0:
                ket = (
                    f"Baris {i + 1} dikurangi "
                    + (f"{format_pecahan(besar)} kali " if besar != 1 else "")
                    + f"Baris {p + 1}"
                )
                notasi = f"R{i + 1} \u2192 R{i + 1} {MINUS} {_kelipatan(besar)}R{p + 1}"
            else:
                ket = (
                    f"Baris {i + 1} ditambah "
                    + (f"{format_pecahan(besar)} kali " if besar != 1 else "")
                    + f"Baris {p + 1}"
                )
                notasi = f"R{i + 1} \u2192 R{i + 1} + {_kelipatan(besar)}R{p + 1}"
            ket += f" (menolkan elemen Kolom {nk} pada Baris {i + 1}).{_catatan_baris(M, i, n)}"
            catat("eliminasi", ket, notasi)

        kolom_pivot.append(kol)
        p += 1

    catat(
        "akhir",
        "Matriks akhir dalam bentuk eselon baris tereduksi (hasil eliminasi Gauss-Jordan).",
    )
    return langkah, kolom_pivot, kolom_bebas


# --------------------------------------------------------------------------
# Verifikasi substitusi
# --------------------------------------------------------------------------
def _koef_teks(a: Fraction) -> str:
    """Koefisien (nilai mutlak) untuk teks substitusi: 2, atau (1/2)."""
    a = abs(a)
    return str(a.numerator) if a.denominator == 1 else f"({format_pecahan(a)})"


def verifikasi_solusi(
    koefisien: List[List[Fraction]],
    konstanta: List[Fraction],
    solusi: Dict[str, EkspresiLinear],
    nama: Sequence[str],
) -> List[VerifikasiPersamaan]:
    """Substitusikan solusi ke tiap persamaan asli.

    Untuk solusi banyak, substitusi dilakukan secara simbolik terhadap parameter:
    persamaan dinyatakan terpenuhi jika konstanta ruas kiri = ruas kanan dan
    seluruh koefisien parameter menjadi 0 (berlaku untuk semua nilai parameter).
    """
    hasil: List[VerifikasiPersamaan] = []
    for i, (baris, b) in enumerate(zip(koefisien, konstanta)):
        total_konst = Fraction(0)
        total_koef: Dict[str, Fraction] = {}
        potongan = ""
        pertama = True
        for j, a in enumerate(baris):
            if a == 0:
                continue
            ekspr = solusi[nama[j]]
            total_konst += a * ekspr.konstanta
            for param, k in ekspr.koefisien.items():
                total_koef[param] = total_koef.get(param, Fraction(0)) + a * k
            suku = f"{_koef_teks(a)}({ekspr})"
            if pertama:
                potongan = (MINUS if a < 0 else "") + suku
                pertama = False
            else:
                potongan += f" {MINUS if a < 0 else '+'} {suku}"
        if pertama:
            potongan = "0"
        total_koef = {p: k for p, k in total_koef.items() if k != 0}
        benar = total_konst == b and not total_koef
        hasil.append(
            VerifikasiPersamaan(
                nomor=i + 1,
                persamaan=format_persamaan(baris, b, nama),
                substitusi=potongan,
                hasil_kiri=format_ekspresi(total_konst, total_koef),
                ruas_kanan=format_pecahan(b),
                benar=benar,
            )
        )
    return hasil


# --------------------------------------------------------------------------
# Fungsi utama
# --------------------------------------------------------------------------
def selesaikan_spl(koefisien: Sequence[Sequence[Angka]], konstanta: Sequence[Angka]) -> HasilSPL:
    """Selesaikan SPL 2 atau 3 variabel dengan eliminasi Gauss-Jordan.

    Parameter
    ---------
    koefisien : daftar baris koefisien, mis. [[2, 1], [1, -3]]
    konstanta : ruas kanan tiap persamaan, mis. [1, 2]

    Nilai boleh berupa int, float, Fraction, atau teks ('1/2', '-3', '0.5').
    Menimbulkan ValueError (pesan Bahasa Indonesia) jika masukan tidak valid.
    """
    if not koefisien:
        raise ValueError("SPL harus memiliki minimal satu persamaan.")
    n = len(koefisien[0])
    if n not in (2, 3):
        raise ValueError("Jumlah variabel harus 2 atau 3.")
    if any(len(baris) != n for baris in koefisien):
        raise ValueError("Setiap persamaan harus memiliki jumlah koefisien yang sama.")
    if len(konstanta) != len(koefisien):
        raise ValueError("Jumlah konstanta (ruas kanan) harus sama dengan jumlah persamaan.")

    A = [[parse_angka(v) for v in baris] for baris in koefisien]
    b = [parse_angka(v) for v in konstanta]
    m = len(A)
    nama = list(NAMA_VARIABEL[:n])

    augmented: Matriks = [A[i][:] + [b[i]] for i in range(m)]
    persamaan_asli = [format_persamaan(A[i], b[i], nama) for i in range(m)]

    langkah, kolom_pivot, kolom_bebas = eliminasi_gauss_jordan(augmented, n, nama)
    akhir = langkah[-1].matriks
    peringkat = len(kolom_pivot)

    # --- Klasifikasi jenis solusi -----------------------------------------
    baris_kontradiksi = [
        i for i in range(m) if all(v == 0 for v in akhir[i][:n]) and akhir[i][n] != 0
    ]

    solusi: Dict[str, EkspresiLinear] = {}
    solusi_teks: List[str] = []
    parameter: List[str] = []
    catatan_parameter = ""

    if baris_kontradiksi:
        jenis, judul = "tidak_ada", "Tidak Ada Solusi"
        rincian = "; ".join(
            f"Baris {i + 1} menjadi 0 = {format_pecahan(akhir[i][n])}" for i in baris_kontradiksi
        )
        alasan = (
            f"Pada matriks akhir terdapat baris yang seluruh koefisiennya 0 tetapi ruas kanannya "
            f"tidak 0 ({rincian}). Pernyataan ini mustahil benar, artinya persamaan-persamaan "
            "dalam SPL saling bertentangan, sehingga SPL tidak memiliki solusi."
        )
    else:
        parameter = [NAMA_PARAMETER[k] for k in range(len(kolom_bebas))]
        param_kolom = dict(zip(kolom_bebas, parameter))
        for j in range(n):
            if j in param_kolom:
                solusi[nama[j]] = EkspresiLinear(Fraction(0), {param_kolom[j]: Fraction(1)})
            else:
                r = kolom_pivot.index(j)
                koef = {
                    param_kolom[bb]: -akhir[r][bb]
                    for bb in kolom_bebas
                    if akhir[r][bb] != 0
                }
                solusi[nama[j]] = EkspresiLinear(akhir[r][n], koef)
        solusi_teks = [f"{nv} = {solusi[nv]}" for nv in nama]

        if not kolom_bebas:
            jenis, judul = "tunggal", "Solusi Tunggal"
            alasan = (
                f"Setiap variabel memiliki pivot (peringkat = {peringkat} = jumlah variabel) dan "
                "tidak ada baris yang kontradiktif, sehingga SPL memiliki tepat satu solusi."
            )
        else:
            jenis, judul = "banyak", "Solusi Banyak (Tak Hingga)"
            nama_bebas = ", ".join(nama[k] for k in kolom_bebas)
            alasan = (
                f"Peringkat matriks ({peringkat}) lebih kecil daripada jumlah variabel ({n}) dan "
                "tidak ada baris yang kontradiktif. Variabel bebas: "
                f"{nama_bebas}, dinyatakan sebagai parameter {', '.join(parameter)}. "
                "Setiap pilihan nilai parameter menghasilkan satu solusi, sehingga solusinya "
                "tak hingga banyak."
            )
            catatan_parameter = f"{', '.join(parameter)} adalah bilangan real sebarang."

    # --- Verifikasi -------------------------------------------------------
    if jenis == "tidak_ada":
        verifikasi: List[VerifikasiPersamaan] = []
        semua_benar: Optional[bool] = None
    else:
        verifikasi = verifikasi_solusi(A, b, solusi, nama)
        semua_benar = all(v.benar for v in verifikasi)

    return HasilSPL(
        nama_variabel=nama,
        persamaan_asli=persamaan_asli,
        langkah=langkah,
        jenis=jenis,
        judul_jenis=judul,
        alasan=alasan,
        solusi=solusi,
        solusi_teks=solusi_teks,
        parameter=parameter,
        catatan_parameter=catatan_parameter,
        kolom_pivot=kolom_pivot,
        kolom_bebas=kolom_bebas,
        peringkat=peringkat,
        verifikasi=verifikasi,
        semua_benar=semua_benar,
    )
