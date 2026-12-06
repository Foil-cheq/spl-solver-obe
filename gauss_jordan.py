"""
gauss_jordan.py - Logika matematika: Eliminasi Gauss-Jordan (OBE) dengan pecahan eksak.

Semua perhitungan memakai fractions.Fraction sehingga TIDAK ada pembulatan.
Modul ini tidak bergantung pada Streamlit supaya mudah diuji.
"""
import re
from dataclasses import dataclass, field
from fractions import Fraction

PARAM_NAMES = ["t", "s", "u", "v"]
COLOR_PIVOT = "#1c7ed6"    # biru  : baris pivot
COLOR_TARGET = "#e8590c"   # oranye: baris yang sedang diubah
MAX_DIGITS = 12

_NUM_RE = re.compile(r"^[+-]?(\d+/\d+|\d+\.\d+|\d+\.?|\.\d+)$")


# ================================================================= parsing
def parse_frac(text) -> Fraction:
    """
    Ubah teks ('3', '-1/2', '0.25', '0,5') menjadi Fraction.
    Melempar ValueError dengan pesan yang jelas bila tidak valid.
    """
    s = str(text).strip().replace("−", "-").replace(",", ".")
    s = re.sub(r"\s+", "", s)
    if not s:
        raise ValueError("kotak masih kosong")
    if len(s) > 30 or not _NUM_RE.match(s):
        raise ValueError("bukan bilangan yang valid (gunakan bulat, pecahan a/b, atau desimal)")
    try:
        q = Fraction(s)
    except ZeroDivisionError:
        raise ValueError("penyebut pecahan tidak boleh 0")
    if len(str(abs(q.numerator))) > MAX_DIGITS or len(str(q.denominator)) > MAX_DIGITS:
        raise ValueError(f"bilangan terlalu besar (maksimal {MAX_DIGITS} digit)")
    return q


# ================================================================= format
def ltx(q) -> str:
    """Fraction -> LaTeX (\\frac{a}{b} bila bukan bulat)."""
    q = Fraction(q)
    if q.denominator == 1:
        return str(q.numerator)
    sign = "-" if q < 0 else ""
    return f"{sign}\\frac{{{abs(q.numerator)}}}{{{q.denominator}}}"


def txt(q) -> str:
    """Fraction -> teks biasa (5/7, -3/7, 2)."""
    q = Fraction(q)
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def _cf(f) -> str:
    """Koefisien untuk teks biasa: '' bila 1, '(a/b)' bila pecahan."""
    f = Fraction(f)
    if f == 1:
        return ""
    return str(f.numerator) if f.denominator == 1 else f"({txt(f)})"


def lin_latex(terms) -> str:
    """terms = [(koefisien, simbol)], simbol '' = konstanta. [(2,''),(-1,'t')] -> 2 - t"""
    out = ""
    for coef, sym in terms:
        coef = Fraction(coef)
        if coef == 0:
            continue
        mag = abs(coef)
        body = ltx(mag) if sym == "" else ("" if mag == 1 else ltx(mag)) + sym
        if out == "":
            out = ("-" if coef < 0 else "") + body
        else:
            out += (" - " if coef < 0 else " + ") + body
    return out or "0"


def var_names(n):
    return ["x", "y", "z"][:n]


def equation_latex(row, n):
    return f"{lin_latex(list(zip(row[:n], var_names(n))))} = {ltx(row[n])}"


def row_tuple(row, n) -> str:
    """Baris augmented sebagai (a, b | c)."""
    left = ",\\,".join(ltx(v) for v in row[:n])
    return rf"\left({left} \;\middle|\; {ltx(row[n])}\right)"


def matrix_latex(M, n, hl=None, pivot=None) -> str:
    """Matriks augmented. hl={indeks_baris: warna}; pivot=(baris,kolom) dikotaki."""
    spec = "c" * n + "|c"

    def cell(i, j, v):
        s = ltx(v)
        if pivot is not None and (i, j) == tuple(pivot):
            s = r"\boxed{" + s + "}"
        if hl and i in hl:
            s = r"{\color{" + hl[i] + "}" + s + "}"
        return s

    body = r" \\ ".join(" & ".join(cell(i, j, v) for j, v in enumerate(row)) for i, row in enumerate(M))
    return rf"\left[\begin{{array}}{{{spec}}} {body} \end{{array}}\right]"


def mat_text(M, n) -> str:
    cells = [[txt(v) for v in row] for row in M]
    w = max(len(c) for row in cells for c in row)
    lines = []
    for row in cells:
        left = "  ".join(c.rjust(w) for c in row[:n])
        lines.append(f"[ {left} | {row[n].rjust(w)} ]")
    return "\n".join(lines)


# ================================================================= struktur hasil
@dataclass
class Step:
    kind: str                 # 'awal' | 'kolom' | 'op' | 'note'
    desc: str = ""            # kalimat singkat: "Baris 2 dikurangi 3 kali baris 1"
    why: str = ""             # alasan / tujuan langkah
    notation: str = ""        # LaTeX: R_2 \leftarrow R_2 - 3R_1
    plain: str = ""           # teks biasa dari notasi
    calc: str = ""            # LaTeX: rincian hitung tiap entri
    matrix: list = None       # matriks SESUDAH langkah
    op: tuple = None          # ('swap',i,j) | ('scale',i,f) | ('elim',i,r,f)  (untuk uji ulang)
    hl: dict = None
    pivot: tuple = None
    col: int = None


@dataclass
class Result:
    n: int
    m: int
    steps: list = field(default_factory=list)
    rref: list = field(default_factory=list)
    pivots: list = field(default_factory=list)       # [(baris, kolom)]
    free_cols: list = field(default_factory=list)
    kind: str = ""                                   # 'unik' | 'banyak' | 'tidak ada'
    bad_rows: list = field(default_factory=list)     # baris [0 ... 0 | c], c != 0
    rank_a: int = 0
    rank_aug: int = 0
    particular: list = field(default_factory=list)
    param_vecs: list = field(default_factory=list)   # [(nama, vektor)]

    @property
    def n_ops(self):
        return sum(1 for s in self.steps if s.kind == "op")


def _copy(M):
    return [r[:] for r in M]


# ================================================================= Gauss-Jordan
def solve(aug, n) -> Result:
    """
    aug : matriks augmented (list of list Fraction), m baris, n+1 kolom.
    n   : jumlah variabel.

    Untuk tiap kolom c (kiri ke kanan):
      1. cari pivot: baris r bila entrinya != 0, jika tidak tukar dengan baris di bawahnya;
      2. normalisasi: bagi baris pivot dengan nilai pivot sehingga pivot = 1;
      3. eliminasi: nolkan semua entri lain di kolom c (atas DAN bawah).
    """
    M = _copy(aug)
    m = len(M)
    names = var_names(n)
    res = Result(n=n, m=m)
    res.steps.append(Step("awal", "Matriks augmented awal [A | b]", matrix=_copy(M)))

    r = 0
    for c in range(n):
        nm = names[c]
        if r >= m:
            res.steps.append(Step(
                "note", col=c,
                desc=f"Kolom {c+1} ({nm}): semua baris sudah dipakai sebagai pivot, sehingga {nm} tidak punya pivot dan menjadi variabel bebas."))
            continue

        entries = ", ".join(txt(M[i][c]) for i in range(r, m))
        p = r if M[r][c] != 0 else next((i for i in range(r + 1, m) if M[i][c] != 0), None)
        if p is None:
            head = (f"Entri kolom {c+1} dari baris {r+1} sampai {m} adalah {entries}: semuanya 0, "
                    f"sehingga tidak ada pivot di kolom ini.")
        elif p == r:
            head = (f"Entri kolom {c+1} dari baris {r+1} sampai {m} adalah {entries}. "
                    f"Entri baris {r+1} bernilai {txt(M[r][c])} ≠ 0, maka dipakai sebagai pivot.")
        else:
            head = (f"Entri kolom {c+1} dari baris {r+1} sampai {m} adalah {entries}. "
                    f"Entri baris {r+1} bernilai 0 sehingga belum bisa jadi pivot.")
        res.steps.append(Step("kolom", f"Kolom {c+1} — variabel {nm}", head, col=c))

        if p is None:
            res.steps.append(Step(
                "note", col=c,
                desc=f"Kolom {c+1} tidak memiliki pivot (tidak ada baris yang bisa ditukar). "
                     f"Variabel {nm} menjadi variabel bebas, dan kita lanjut ke kolom berikutnya tanpa pindah baris."))
            continue

        ops_before = res.n_ops

        # --- 1. tukar baris bila pivot 0
        if p != r:
            M[r], M[p] = M[p], M[r]
            res.steps.append(Step(
                "op", col=c,
                desc=f"Tukar baris {r+1} dengan baris {p+1}",
                why=(f"Entri baris {r+1} kolom {c+1} bernilai 0, tidak bisa jadi pivot. Baris {p+1} (di bawahnya) "
                     f"punya entri tak nol di kolom ini, jadi kedua baris ditukar. Menukar baris tidak mengubah solusi."),
                notation=rf"R_{{{r+1}}} \leftrightarrow R_{{{p+1}}}",
                plain=f"R{r+1} ↔ R{p+1}",
                matrix=_copy(M), op=("swap", r, p),
                hl={r: COLOR_TARGET, p: COLOR_TARGET}))

        # --- 2. normalisasi pivot menjadi 1
        if M[r][c] != 1:
            f = M[r][c]
            old = M[r][:]
            M[r] = [v / f for v in M[r]]
            fq = f"({txt(f)})" if f < 0 or f.denominator != 1 else txt(f)
            res.steps.append(Step(
                "op", col=c,
                desc=f"Baris {r+1} dibagi {fq}",
                why=(f"Tujuan: membuat pivot baris {r+1} kolom {c+1} menjadi 1. Pivot saat ini {txt(f)}, "
                     f"maka seluruh baris dibagi {txt(f)} (hasil {txt(f)} ÷ {txt(f)} = 1)."),
                notation=rf"R_{{{r+1}}} \leftarrow {lin_latex([(1 / f, f'R_{{{r+1}}}')])}",
                plain=f"R{r+1} ← R{r+1} ÷ {fq}",
                calc=rf"{row_tuple(old, n)} \div {ltx(f) if f.denominator == 1 and f > 0 else chr(92) + 'left(' + ltx(f) + chr(92) + 'right)'} = {row_tuple(M[r], n)}",
                matrix=_copy(M), op=("scale", r, f),
                hl={r: COLOR_PIVOT}, pivot=(r, c)))

        # --- 3. eliminasi seluruh entri lain di kolom c
        for i in range(m):
            if i == r or M[i][c] == 0:
                continue
            f = M[i][c]
            old = M[i][:]
            piv = M[r][:]
            M[i] = [a - f * b for a, b in zip(old, piv)]
            arah = "di atas" if i < r else "di bawah"
            if f > 0:
                k = "" if f == 1 else f"{txt(f)} kali "
                desc = f"Baris {i+1} dikurangi {k}baris {r+1}"
                plain = f"R{i+1} ← R{i+1} − {_cf(f)}R{r+1}"
                calc = (rf"{row_tuple(old, n)} - {'' if f == 1 else ltx(f) + chr(92) + ','}{row_tuple(piv, n)} = {row_tuple(M[i], n)}")
            else:
                g = -f
                k = "" if g == 1 else f"{txt(g)} kali "
                desc = f"Baris {i+1} ditambah {k}baris {r+1}"
                plain = f"R{i+1} ← R{i+1} + {_cf(g)}R{r+1}"
                calc = (rf"{row_tuple(old, n)} + {'' if g == 1 else ltx(g) + chr(92) + ','}{row_tuple(piv, n)} = {row_tuple(M[i], n)}")
            res.steps.append(Step(
                "op", col=c, desc=desc,
                why=(f"Tujuan: membuat entri baris {i+1} kolom {c+1} (nilainya {txt(f)}, {arah} pivot) menjadi 0, "
                     f"memakai pivot 1 di baris {r+1}: {txt(f)} − {txt(f)} × 1 = 0."),
                notation=rf"R_{{{i+1}}} \leftarrow {lin_latex([(1, f'R_{{{i+1}}}'), (-f, f'R_{{{r+1}}}')])}",
                plain=plain, calc=calc, matrix=_copy(M), op=("elim", i, r, f),
                hl={r: COLOR_PIVOT, i: COLOR_TARGET}, pivot=(r, c)))

        if res.n_ops == ops_before:
            res.steps.append(Step(
                "note", col=c,
                desc=f"Kolom {c+1} sudah berbentuk kolom pivot (satu angka 1 dan sisanya 0), sehingga tidak perlu OBE."))
        res.pivots.append((r, c))
        r += 1

    res.rref = M
    pivcols = {c for _, c in res.pivots}
    res.free_cols = [c for c in range(n) if c not in pivcols]
    res.bad_rows = [i for i in range(m) if all(v == 0 for v in M[i][:n]) and M[i][n] != 0]
    res.rank_a = len(res.pivots)
    res.rank_aug = res.rank_a + (1 if res.bad_rows else 0)

    if res.bad_rows:
        res.kind = "tidak ada"
        return res

    res.kind = "banyak" if res.free_cols else "unik"
    x0 = [Fraction(0)] * n
    for (row, col) in res.pivots:
        x0[col] = M[row][n]
    res.particular = x0
    for k, fc in enumerate(res.free_cols):
        vec = [Fraction(0)] * n
        vec[fc] = Fraction(1)
        for (row, col) in res.pivots:
            vec[col] = -M[row][fc]
        res.param_vecs.append((PARAM_NAMES[k], vec))
    return res


def replay_steps(aug, res: Result):
    """Uji ulang: terapkan tiap operasi pada matriks sebelumnya, harus sama dengan matriks tersimpan."""
    cur = _copy(aug)
    for s in res.steps:
        if s.kind != "op":
            continue
        kind = s.op[0]
        if kind == "swap":
            _, i, j = s.op
            cur[i], cur[j] = cur[j], cur[i]
        elif kind == "scale":
            _, i, f = s.op
            assert f != 0
            cur[i] = [v / f for v in cur[i]]
        else:
            _, i, r, f = s.op
            assert i != r
            cur[i] = [a - f * b for a, b in zip(cur[i], cur[r])]
        if cur != s.matrix:
            return False
    return cur == res.rref


# ================================================================= penyajian solusi
def _solution_terms(res, j):
    return [(res.particular[j], "")] + [(vec[j], p) for p, vec in res.param_vecs]


def solution_latex(res: Result):
    return [f"{nm} = {lin_latex(_solution_terms(res, j))}" for j, nm in enumerate(var_names(res.n))]


def solution_text(res: Result) -> str:
    if res.kind == "tidak ada":
        return "Tidak ada solusi"
    parts = []
    for j, nm in enumerate(var_names(res.n)):
        s = ""
        for coef, sym in _solution_terms(res, j):
            if coef == 0:
                continue
            mag = abs(coef)
            body = txt(mag) if sym == "" else ("" if mag == 1 else txt(mag)) + sym
            s = (("-" if coef < 0 else "") + body) if s == "" else s + (" - " if coef < 0 else " + ") + body
        parts.append(f"{nm} = {s or '0'}")
    return ", ".join(parts)


# ================================================================= verifikasi
def verify_point(x, equations, n):
    """Substitusi titik x ke tiap persamaan asli (nilai eksak)."""
    out = []
    for i, row in enumerate(equations):
        lhs = sum(row[j] * x[j] for j in range(n))
        terms = [f"{ltx(row[j])}\\cdot\\left({ltx(x[j])}\\right)" for j in range(n) if row[j] != 0]
        subst = " + ".join(terms).replace("+ -", "- ") if terms else "0"
        out.append(dict(no=i + 1, latex=subst, lhs=lhs, rhs=row[n], ok=(lhs == row[n]),
                        original=equation_latex(row, n)))
    return out


def verify_symbolic(res: Result, equations):
    """Solusi banyak: bagian konstanta harus = b dan koefisien tiap parameter harus 0."""
    n = res.n
    out = []
    for i, row in enumerate(equations):
        const = sum(row[j] * res.particular[j] for j in range(n))
        pc = [(p, sum(row[j] * vec[j] for j in range(n))) for p, vec in res.param_vecs]
        ok = const == row[n] and all(v == 0 for _, v in pc)
        out.append(dict(no=i + 1, const=const, rhs=row[n], params=pc, ok=ok))
    return out


def particular_point(res: Result, value=1):
    x = res.particular[:]
    for _, vec in res.param_vecs:
        x = [a + value * b for a, b in zip(x, vec)]
    return x


# ================================================================= laporan teks
def report_text(eqs, n, res: Result) -> str:
    names = var_names(n)
    L = ["PENYELESAIAN SPL DENGAN ELIMINASI GAUSS-JORDAN (OBE)", "=" * 52, "", "Sistem persamaan:"]
    for i, row in enumerate(eqs):
        parts = []
        for c, nm in zip(row[:n], names):
            if c == 0:
                continue
            body = (_cf(abs(c)) if abs(c) != 1 else "") + nm
            parts.append(("- " if c < 0 else ("+ " if parts else "")) + body)
        L.append(f"  ({i+1}) {' '.join(parts) or '0'} = {txt(row[n])}")
    L += ["", "Matriks augmented awal:", mat_text(res.steps[0].matrix, n), "", "Langkah OBE:"]
    k = 0
    for s in res.steps[1:]:
        if s.kind == "kolom":
            L += ["", f"--- {s.desc} ---", f"    {s.why}"]
        elif s.kind == "note":
            L.append(f"    Catatan: {s.desc}")
        else:
            k += 1
            L += [f"  Langkah {k}: {s.desc}   [{s.plain}]", f"    Alasan: {s.why}"]
            L += ["    " + ln for ln in mat_text(s.matrix, n).split("\n")]
    L += ["", "Matriks akhir (RREF):", mat_text(res.rref, n), "",
          f"Rank koefisien = {res.rank_a}, rank augmented = {res.rank_aug}, jumlah variabel = {n}", "",
          "HASIL: " + {"unik": "Solusi tunggal", "banyak": "Solusi banyak", "tidak ada": "Tidak ada solusi"}[res.kind]]
    if res.kind != "tidak ada":
        L.append("  " + solution_text(res))
        if res.kind == "banyak":
            L.append("  (parameter bebas: bilangan real sebarang)")
    return "\n".join(L)
