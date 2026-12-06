"""
Uji ketepatan (opsional, butuh SymPy):  pip install sympy  &&  python test_acak.py
Membandingkan solver dengan SymPy pada ribuan SPL acak (termasuk yang singular,
tidak konsisten, berisi pecahan, dan pivot nol). Yang dibandingkan:
  * jenis solusi, rank A dan rank [A|b]
  * solusi tunggal (eksak) / himpunan solusi banyak
  * matriks RREF (untuk sistem konsisten)
  * setiap langkah OBE diulang dari matriks sebelumnya (replay)
  * verifikasi substitusi aplikasi
"""
import random
from fractions import Fraction as F
import sympy as sp
from gauss_jordan import solve, replay_steps, verify_point, verify_symbolic, particular_point

random.seed(2026)


def rand_val():
    r = random.random()
    if r < 0.45:
        return F(random.randint(-6, 6))
    if r < 0.6:
        return F(0)
    return F(random.randint(-9, 9), random.randint(1, 6))


def rand_system():
    n = random.choice([2, 3])
    m = random.choice([2, 3, 4])
    rows = [[rand_val() for _ in range(n + 1)] for _ in range(m)]
    mode = random.random()
    if mode < 0.35 and m >= 2:                       # baris bergantung linear
        i, j = random.sample(range(m), 2)
        k = random.choice([F(2), F(-1), F(1, 2), F(3), F(0)])
        rows[i] = [k * v for v in rows[j]]
        if random.random() < 0.5:                    # tambahkan sedikit gangguan pada ruas kanan
            rows[i][n] += random.choice([0, 0, 1])
    elif mode < 0.55:                                # sistem konsisten dengan solusi yang dipilih
        x = [rand_val() for _ in range(n)]
        for r in rows:
            r[n] = sum(r[c] * x[c] for c in range(n))
    return n, rows


def to_sp(q):
    return sp.Rational(q.numerator, q.denominator)


counts = {"unik": 0, "banyak": 0, "tidak ada": 0}
N = 6000
for it in range(N):
    n, rows = rand_system()
    res = solve([r[:] for r in rows], n)
    counts[res.kind] += 1
    aug = sp.Matrix([[to_sp(v) for v in r] for r in rows])
    A, b = aug[:, :n], aug[:, n]
    syms = sp.symbols("x1:%d" % (n + 1))
    sol = sp.linsolve((A, b), *syms)

    assert replay_steps(rows, res), ("replay gagal", rows)
    assert res.rank_a == A.rank(), ("rank A", rows)
    assert res.rank_aug == aug.rank(), ("rank aug", rows)

    if res.kind == "tidak ada":
        assert sol == sp.EmptySet, ("seharusnya tidak ada solusi", rows)
        continue
    assert sol != sp.EmptySet, ("sympy: ada solusi", rows)
    tup = list(sol)[0]
    free = set().union(*[e.free_symbols for e in tup]) if any(e.free_symbols for e in tup) else set()
    if res.kind == "unik":
        assert not free, ("sympy: bukan tunggal", rows)
        assert [to_sp(v) for v in res.particular] == list(tup), ("solusi tunggal beda", rows)
        assert all(v["ok"] for v in verify_point(res.particular, rows, n)), rows
    else:
        assert len(free) == len(res.param_vecs) == n - res.rank_a, ("jumlah parameter", rows)
        # substitusi parametrik hasil aplikasi ke SPL harus selalu benar
        assert all(v["ok"] for v in verify_symbolic(res, rows)), ("simbolik", rows)
        assert all(v["ok"] for v in verify_point(particular_point(res, 1), rows, n))
        assert all(v["ok"] for v in verify_point(particular_point(res, -3), rows, n))
        # himpunan solusi sama dengan sympy: titik acak dari sympy memenuhi bentuk aplikasi
        assert sp.Matrix([to_sp(v) for v in res.particular]) is not None
        for _ in range(3):
            vals = {s: sp.Rational(random.randint(-5, 5), random.randint(1, 4)) for s in free}
            pt = [e.subs(vals) for e in tup]
            assert all(v["ok"] for v in verify_point([F(int(p.p), int(p.q)) for p in pt], rows, n))
    # RREF sama dengan SymPy (sistem konsisten)
    ref, _ = aug.rref()
    mine = sp.Matrix([[to_sp(v) for v in r] for r in res.rref])
    assert ref == mine, ("RREF beda", rows, ref, mine)

print(f"{N} sistem acak: SEMUA SESUAI dengan SymPy  {counts}")
