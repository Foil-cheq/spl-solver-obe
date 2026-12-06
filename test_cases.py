"""Uji otomatis: bandingkan hasil aplikasi dengan hasil hitung manual."""
from fractions import Fraction as F
from gauss_jordan import solve, solution_text, verify_point, verify_symbolic, particular_point, replay_steps

CASES = [
    # (nama, n, augmented, hasil manual)
    ("x+2y=5; 3x−y=1", 2, [[1,2,5],[3,-1,1]], "x = 1, y = 2"),
    ("2x+y=1; x−3y=2", 2, [[2,1,1],[1,-3,2]], "x = 5/7, y = -3/7"),
    ("x+y+z=6; 2x−y+z=3; x+2y−z=2", 3, [[1,1,1,6],[2,-1,1,3],[1,2,-1,2]], "x = 1, y = 2, z = 3"),
    ("x+y=2; 2x+2y=4", 2, [[1,1,2],[2,2,4]], "x = 2 - t, y = t"),
    ("x+y=1; x+y=2", 2, [[1,1,1],[1,1,2]], "Tidak ada solusi"),
    ("y+z=3; x+y=2; x+z=1 (pivot nol)", 3, [[0,1,1,3],[1,1,0,2],[1,0,1,1]], "x = 0, y = 2, z = 1"),
    ("x+y+z=3; x−y+z=1; 2x+2z=4", 3, [[1,1,1,3],[1,-1,1,1],[2,0,2,4]], "x = 2 - t, y = 1, z = t"),
    ("x+y+z=3; 2x+2y+2z=6; 3x+3y+3z=9", 3, [[1,1,1,3],[2,2,2,6],[3,3,3,9]], "x = 3 - t - s, y = t, z = s"),
    ("x+y+z=3; x−y=1 (2 persamaan, 3 variabel)", 3, [[1,1,1,3],[1,-1,0,1]], "x = 2 - 1/2t, y = 1 - 1/2t, z = t"),
    ("x+y+z=1; 2x+2y+2z=3; x=0 (3 variabel)", 3, [[1,1,1,1],[2,2,2,3],[1,0,0,0]], "Tidak ada solusi"),
]

if __name__ == "__main__":
    allok = True
    for name, n, aug, manual in CASES:
        A = [[F(v) for v in r] for r in aug]
        res = solve(A, n)
        got = solution_text(res)
        # verifikasi substitusi
        if res.kind == "unik":
            ver = all(v["ok"] for v in verify_point(res.particular, A, n))
        elif res.kind == "banyak":
            ver = all(v["ok"] for v in verify_symbolic(res, A)) and all(v["ok"] for v in verify_point(particular_point(res), A, n))
        else:
            ver = True
        ver = ver and replay_steps(A, res)
        status = "LULUS" if got == manual and ver else "GAGAL"
        allok &= status == "LULUS"
        print(f"[{status}] {name:42s} manual: {manual:28s} aplikasi: {got}")
    print("SEMUA LULUS" if allok else "ADA YANG GAGAL")
