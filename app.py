"""
Gauss-Jordan — Penyelesaian SPL dengan Operasi Baris Elementer (OBE)
Quiz 3 Matematika Dasar (RL118) · Kasus A

Jalankan:  streamlit run app.py
"""
from fractions import Fraction

import streamlit as st

from gauss_jordan import (
    COLOR_PIVOT, COLOR_TARGET, equation_latex, ltx, matrix_latex, parse_frac,
    particular_point, report_text, solution_latex, solution_text, solve, txt, var_names,
    verify_point, verify_symbolic,
)

st.set_page_config(page_title="Gauss-Jordan", page_icon=":material/calculate:", layout="wide")

MAXN, MAXM = 3, 4

EXAMPLES = {
    "Contoh dari soal": [
        ("Solusi tunggal", "Dua garis berpotongan di satu titik.", 2, [[1, 2, 5], [3, -1, 1]]),
        ("Solusi banyak", "Persamaan kedua kelipatan yang pertama.", 2, [[1, 1, 2], [2, 2, 4]]),
        ("Tidak ada solusi", "Ruas kiri sama, ruas kanan berbeda.", 2, [[1, 1, 1], [1, 1, 2]]),
    ],
    "Kasus uji wajib": [
        ("Hasil pecahan", "Solusi tidak bulat, harus tetap eksak.", 2, [[2, 1, 1], [1, -3, 2]]),
        ("Tiga variabel", "Sistem 3×3 dengan solusi bulat.", 3, [[1, 1, 1, 6], [2, -1, 1, 3], [1, 2, -1, 2]]),
    ],
    "Kasus khusus": [
        ("Pivot nol", "Entri pertama baris 1 bernilai 0, perlu tukar baris.", 3, [[0, 1, 1, 3], [1, 1, 0, 2], [1, 0, 1, 1]]),
        ("Satu parameter", "Tiga variabel, rank 2.", 3, [[1, 1, 1, 3], [1, -1, 1, 1], [2, 0, 2, 4]]),
        ("Dua parameter", "Semua persamaan kelipatan satu sama lain.", 3, [[1, 1, 1, 3], [2, 2, 2, 6], [3, 3, 3, 9]]),
        ("Tidak ada solusi (3 variabel)", "Dua persamaan saling bertentangan.", 3, [[1, 1, 1, 1], [2, 2, 2, 3], [1, 0, 0, 0]]),
        ("2 persamaan, 3 variabel", "Persamaan lebih sedikit dari variabel.", 3, [[1, 1, 1, 3], [1, -1, 0, 1]]),
    ],
}
DEFAULT = (2, [[1, 2, 5], [3, -1, 1]])

# ------------------------------------------------------------------ CSS
st.markdown(
    """
<style>
.block-container{padding-top:2rem;max-width:1200px}
.hero{display:flex;gap:1.2rem;align-items:center;padding:1.3rem 1.6rem;border-radius:18px;
      background:linear-gradient(135deg,#0f766e 0%,#1d4ed8 100%);color:#fff;margin-bottom:1.2rem}
.hero h1{margin:0;padding:0;font-size:1.85rem;line-height:1.2;color:#fff !important}
.hero p{margin:.35rem 0 0;opacity:.93;font-size:1rem;color:#fff}
.hero svg{flex:none}
.badge{display:inline-block;padding:.22rem .85rem;border-radius:999px;font-weight:600;font-size:.92rem}
.b-green{background:rgba(34,197,94,.16);color:#16a34a;border:1px solid rgba(34,197,94,.55)}
.b-blue{background:rgba(59,130,246,.16);color:#2563eb;border:1px solid rgba(59,130,246,.55)}
.b-red{background:rgba(239,68,68,.16);color:#dc2626;border:1px solid rgba(239,68,68,.55)}
.legend{display:flex;gap:1.4rem;flex-wrap:wrap;font-size:.92rem;margin:.3rem 0 .8rem}
.dot{display:inline-block;width:.8rem;height:.8rem;border-radius:3px;margin-right:.4rem;vertical-align:-1px}
.stTabs [data-baseweb="tab"]{font-weight:600}
</style>
""",
    unsafe_allow_html=True,
)

HERO_SVG = """
<svg width="64" height="64" viewBox="0 0 64 64" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">
<path d="M18 8H9v48h9"/><path d="M46 8h9v48h-9"/>
<circle cx="24" cy="22" r="2.2" fill="#fff"/><circle cx="40" cy="22" r="2.2" fill="#fff"/>
<circle cx="24" cy="42" r="2.2" fill="#fff"/><circle cx="40" cy="42" r="2.2" fill="#fff"/>
<path d="M30 32h4" /></svg>
"""
st.markdown(
    f"""<div class="hero">{HERO_SVG}<div>
<h1>Gauss-Jordan</h1>
<p>Menyelesaikan sistem persamaan linear dengan <b>Eliminasi Gauss-Jordan</b> (Operasi Baris Elementer):
setiap langkah dijelaskan, hasil berupa pecahan eksak, dan jawaban diperiksa dengan substitusi.</p></div></div>""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------ state
def load_rows(n, rows):
    st.session_state["n_var"] = n
    st.session_state["n_eq"] = len(rows)
    for i in range(MAXM):
        for j in range(MAXN):
            st.session_state[f"a_{i}_{j}"] = "0"
        st.session_state[f"b_{i}"] = "0"
    for i, row in enumerate(rows):
        for j in range(n):
            st.session_state[f"a_{i}_{j}"] = str(row[j])
        st.session_state[f"b_{i}"] = str(row[n])


def reset_all():
    load_rows(*DEFAULT)


if "init" not in st.session_state:
    st.session_state["init"] = True
    load_rows(*DEFAULT)

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.header(":material/tune: Pengaturan")
    st.radio("Jumlah variabel", [2, 3], key="n_var", horizontal=True,
             format_func=lambda v: f"{v} variabel ({', '.join(var_names(v))})")
    st.selectbox("Jumlah persamaan", [2, 3, 4], key="n_eq")
    st.button("Kembalikan ke contoh awal", icon=":material/restart_alt:", on_click=reset_all, use_container_width=True)
    st.divider()
    st.subheader(":material/visibility: Tampilan langkah")
    show_calc = st.toggle("Rincian hitung tiap entri", value=True,
                          help="Menampilkan perhitungan baris lama → baris baru, entri demi entri.")
    show_color = st.toggle("Sorot baris dengan warna", value=True)
    st.divider()
    st.markdown(
        "**Tips mengisi**\n\n"
        "- Boleh bilangan bulat, pecahan (`1/2`), atau desimal (`0.5` / `0,5`).\n"
        "- Variabel yang tidak muncul diisi `0`.\n"
        "- Tekan **Enter** setelah mengetik agar hasil diperbarui."
    )

n, m = st.session_state["n_var"], st.session_state["n_eq"]
names = var_names(n)

with st.expander("Cara menggunakan aplikasi", icon=":material/help:"):
    c1, c2, c3 = st.columns(3)
    c1.markdown("**1. Isi sistem**\n\nPilih jumlah variabel dan persamaan di sidebar, lalu isi koefisien dan konstanta. "
                "Atau buka *Contoh & kasus uji* dan klik salah satunya.")
    c2.markdown("**2. Baca hasil**\n\nJenis solusi (tunggal / banyak / tidak ada) dan nilai variabelnya langsung tampil di bagian *Hasil*.")
    c3.markdown("**3. Pelajari langkahnya**\n\nBuka tab *Langkah OBE* untuk melihat setiap operasi baris beserta alasannya, "
                "lalu tab *Verifikasi* untuk memeriksa jawaban.")

# ------------------------------------------------------------------ contoh & kasus uji
KIND_BADGE = {"unik": ":green[:material/check_circle: Solusi tunggal]",
              "banyak": ":blue[:material/all_inclusive: Solusi banyak]",
              "tidak ada": ":red[:material/block: Tidak ada solusi]"}
CARD_BODY_HEIGHT = 320  # tinggi isi kartu contoh (px) agar semua kartu sama besar
with st.expander("Contoh & kasus uji: klik untuk memilih", icon=":material/science:"):
    st.caption("Klik **Gunakan contoh ini** untuk mengisi kotak input otomatis. Angkanya tetap bisa Anda ubah.")
    for tab, (group, items) in zip(st.tabs(list(EXAMPLES)), EXAMPLES.items()):
        with tab:
            for start in range(0, len(items), 3):
                for col, (title, note, en, rows) in zip(st.columns(3), items[start:start + 3]):
                    frows = [[Fraction(v) for v in r] for r in rows]
                    r_ex = solve(frows, en)
                    with col, st.container(border=True):
                        with st.container(height=CARD_BODY_HEIGHT, border=False):
                            st.markdown(f"**{title}**")
                            st.caption(note)
                            st.latex(r"\small \begin{cases} " + r" \\ ".join(equation_latex(r, en) for r in frows) + r" \end{cases}")
                            st.markdown(f"{KIND_BADGE[r_ex.kind]}")
                            if r_ex.kind != "tidak ada":
                                st.caption(solution_text(r_ex).replace(", ", "  ·  "))
                        st.button("Gunakan contoh ini", key=f"ex_{group}_{title}", icon=":material/arrow_forward:",
                                  on_click=load_rows, args=(en, rows), use_container_width=True)

# ------------------------------------------------------------------ 1. input
st.subheader(":material/edit_note: 1. Masukkan sistem persamaan")
with st.container(border=True):
    st.caption("Bentuk umum setiap persamaan:  koef₁·x + koef₂·y + koef₃·z = konstanta")
    hdr = st.columns([1.1] + [1] * (n + 1))
    hdr[0].markdown("&nbsp;")
    for j in range(n):
        hdr[j + 1].markdown(f"**koefisien ${names[j]}$**")
    hdr[n + 1].markdown("**konstanta ($=$)**")
    for i in range(m):
        cols = st.columns([1.1] + [1] * (n + 1))
        cols[0].markdown(f"<div style='padding-top:.5rem'><b>Persamaan {i+1}</b></div>", unsafe_allow_html=True)
        for j in range(n):
            cols[j + 1].text_input(f"koef {names[j]} persamaan {i+1}", key=f"a_{i}_{j}", label_visibility="collapsed")
        cols[n + 1].text_input(f"konstanta persamaan {i+1}", key=f"b_{i}", label_visibility="collapsed")

eqs, errors = [], []
for i in range(m):
    row = []
    for j in list(range(n)) + ["b"]:
        key = f"b_{i}" if j == "b" else f"a_{i}_{j}"
        lbl = "konstanta" if j == "b" else f"koefisien {names[j]}"
        try:
            row.append(parse_frac(st.session_state[key]))
        except ValueError as e:
            errors.append(f"Persamaan {i+1}, {lbl}: “{st.session_state[key]}” — {e}.")
            row.append(None)
    eqs.append(row)

if errors:
    st.error("Input belum valid, perbaiki dulu:\n\n" + "\n".join(f"- {e}" for e in errors), icon=":material/error:")
    st.stop()

res = solve(eqs, n)

pv1, pv2 = st.columns([3, 2], gap="large")
with pv1:
    st.markdown("**Sistem persamaan**")
    st.latex(r"\begin{cases} " + r" \\ ".join(equation_latex(r, n) for r in eqs) + r" \end{cases}")
with pv2:
    st.markdown("**Matriks augmented** $[A \\mid b]$")
    st.latex(matrix_latex(res.steps[0].matrix, n))
st.caption("Matriks augmented: koefisien tiap persamaan menjadi satu baris; garis tegak memisahkan koefisien (kiri) dari konstanta (kanan).")

# ------------------------------------------------------------------ 2. hasil
st.subheader(":material/emoji_events: 2. Hasil")
BADGE = {
    "unik": ("b-green", "Solusi tunggal"),
    "banyak": ("b-blue", "Solusi banyak (tak hingga)"),
    "tidak ada": ("b-red", "Tidak ada solusi"),
}
with st.container(border=True):
    top, dl = st.columns([4, 1])
    cls, label = BADGE[res.kind]
    top.markdown(f"<span class='badge {cls}'>{label}</span>", unsafe_allow_html=True)
    dl.download_button("Unduh langkah", data=report_text(eqs, n, res), file_name="langkah_gauss_jordan.txt",
                       mime="text/plain", icon=":material/download:", use_container_width=True)

    if res.kind == "unik":
        st.markdown("Setiap variabel mempunyai pivot, sehingga hanya ada **satu** nilai yang memenuhi semua persamaan:")
        st.latex(r"\begin{cases} " + r" \\ ".join(solution_latex(res)) + r" \end{cases}")
        pt = r",\,".join(ltx(v) for v in res.particular)
        st.latex(rf"({', '.join(names)}) = \left({pt}\right)")
    elif res.kind == "banyak":
        fv = ", ".join(f"{names[c]}" for c in res.free_cols)
        st.markdown(f"Sistem konsisten tetapi variabel **{fv}** tidak punya pivot (bebas), sehingga ada **tak hingga banyak** solusi. "
                    "Misalkan " + ", ".join(f"${names[c]} = {p}$" for c, (p, _) in zip(res.free_cols, res.param_vecs)) +
                    " (parameter = bilangan real sebarang):")
        st.latex(r"\begin{cases} " + r" \\ ".join(solution_latex(res)) + r" \end{cases}")
    else:
        i = res.bad_rows[0]
        st.markdown("Pada matriks akhir muncul baris yang mustahil dipenuhi:")
        st.latex(rf"{matrix_latex([res.rref[i]], n)} \;\Longrightarrow\; 0 = {ltx(res.rref[i][n])}")
        st.markdown("Ruas kiri bernilai 0 tetapi ruas kanan tidak, jadi **tidak ada nilai variabel yang memenuhi semua persamaan sekaligus**.")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Rank koefisien (A)", res.rank_a)
    k2.metric("Rank augmented [A|b]", res.rank_aug)
    k3.metric("Jumlah variabel", n)
    k4.metric("Jumlah operasi baris", res.n_ops)

# ------------------------------------------------------------------ 3. penjelasan
st.subheader(":material/school: 3. Penjelasan lengkap")
tab_obe, tab_read, tab_ver, tab_konsep = st.tabs([
    ":material/format_list_numbered: Langkah OBE",
    ":material/lightbulb: Membaca hasil",
    ":material/fact_check: Verifikasi",
    ":material/menu_book: Konsep dasar",
])

# ---------------- tab langkah
with tab_obe:
    st.markdown(
        "Kita mengubah matriks augmented menjadi **bentuk eselon baris tereduksi (RREF)**: tiap pivot bernilai **1** dan semua entri lain "
        "di kolom pivot bernilai **0**. Setiap langkah di bawah tidak mengubah himpunan solusi."
    )
    if show_color:
        st.markdown(
            f"<div class='legend'><span><span class='dot' style='background:{COLOR_PIVOT}'></span>baris pivot</span>"
            f"<span><span class='dot' style='background:{COLOR_TARGET}'></span>baris yang sedang diubah / ditukar</span>"
            f"<span>[ ] kotak = entri pivot</span></div>", unsafe_allow_html=True)

    k = 0
    for s in res.steps:
        if s.kind == "awal":
            with st.container(border=True):
                a, b = st.columns([5, 6])
                a.markdown("**Keadaan awal**")
                a.caption("Ini matriks augmented dari sistem yang Anda masukkan.")
                b.latex(matrix_latex(s.matrix, n))
        elif s.kind == "kolom":
            st.markdown(f"#### :material/view_column: {s.desc}")
            st.caption(s.why)
        elif s.kind == "note":
            st.info(s.desc, icon=":material/info:")
        else:
            k += 1
            with st.container(border=True):
                a, b = st.columns([5, 6])
                with a:
                    st.markdown(f"**Langkah {k}.** {s.desc}")
                    st.latex(s.notation)
                    st.caption(s.why)
                with b:
                    st.latex(matrix_latex(s.matrix, n, s.hl if show_color else None, s.pivot if show_color else None))
                if show_calc and s.calc:
                    st.markdown("<small>Rincian hitung per entri (baris lama → baris baru):</small>", unsafe_allow_html=True)
                    st.latex(s.calc)

    st.markdown("#### :material/flag: Hasil akhir: matriks RREF")
    with st.container(border=True):
        st.latex(matrix_latex(res.rref, n))
        if res.n_ops == 0:
            st.caption("Matriks awal sudah berbentuk RREF, sehingga tidak diperlukan OBE.")
        st.caption("Pivot (angka 1 utama) pada: " + (", ".join(f"baris {r+1} kolom {c+1} ({names[c]})" for r, c in res.pivots) or "tidak ada") + ".")

# ---------------- tab membaca hasil
with tab_read:
    st.markdown("##### Matriks akhir dibaca sebagai persamaan")
    st.markdown("Setiap baris RREF adalah satu persamaan yang sudah disederhanakan:")
    sol = solution_latex(res) if res.kind != "tidak ada" else []
    for i, row in enumerate(res.rref):
        piv = next((c for r, c in res.pivots if r == i), None)
        with st.container(border=True):
            a, b = st.columns([2, 3])
            a.latex(rf"\text{{Baris }}{i+1}:\;\; {equation_latex(row, n)}")
            if i in res.bad_rows:
                b.markdown(f":red[:material/block: Mustahil:] $0 = {ltx(row[n])}$, padahal {ltx(row[n])} bukan 0.")
            elif piv is None:
                b.markdown(":gray[:material/horizontal_rule: Baris nol] ($0=0$): persamaan ini kombinasi dari persamaan lain sehingga tidak menambah informasi.")
            elif res.kind == "tidak ada":
                b.markdown(f"Baris pivot untuk **{names[piv]}** (baris ini sendiri tidak bermasalah; kontradiksinya ada di baris lain).")
            else:
                if res.kind == "unik":
                    b.latex(rf"\Rightarrow\;\; {sol[piv]}")
                else:
                    b.markdown(f"Dipakai untuk menyatakan **{names[piv]}** (variabel pivot):")
                    b.latex(rf"\Rightarrow\;\; {sol[piv]}")
    if res.kind == "banyak":
        for c, (p, _) in zip(res.free_cols, res.param_vecs):
            st.markdown(f"- Variabel **{names[c]}** tidak punya pivot → bebas, dimisalkan ${names[c]} = {p}$.")

    st.markdown("##### Mengapa jenisnya begitu? (uji rank)")
    r_a, r_b = res.rank_a, res.rank_aug
    ok = ":green[:material/check_circle:]"
    no = ":gray[:material/radio_button_unchecked:]"
    st.markdown(
        f"Rank koefisien $= {r_a}$, rank augmented $= {r_b}$, jumlah variabel $= {n}$.\n\n"
        f"- {ok if r_a < r_b else no} Jika rank koefisien **<** rank augmented → **tidak ada solusi**\n"
        f"- {ok if r_a == r_b == n else no} Jika rank koefisien = rank augmented = jumlah variabel → **solusi tunggal**\n"
        f"- {ok if (r_a == r_b and r_b < n) else no} Jika rank koefisien = rank augmented < jumlah variabel → **solusi banyak** "
        f"(jumlah parameter = {n} − {r_a} = {n - r_a})"
    )

    st.markdown("##### Arti geometris")
    obj = "garis" if n == 2 else "bidang"
    if res.kind == "tidak ada":
        geo = f"Tidak ada satu titik pun yang dilalui oleh semua {obj} sekaligus"
        geo += " (misalnya garis-garis sejajar)." if n == 2 else " (bidang-bidangnya tidak memiliki titik persekutuan)."
    elif res.kind == "unik":
        geo = f"Semua {obj} berpotongan di tepat satu titik, yaitu titik solusi."
    else:
        d = n - r_a
        if n == 2:
            geo = ("Semua garis berimpit (sama), sehingga setiap titik pada garis itu adalah solusi." if d == 1
                   else "Semua persamaan berbentuk 0 = 0, jadi setiap titik di bidang adalah solusi.")
        else:
            geo = {1: "Bidang-bidang berpotongan pada sebuah **garis**; titik-titik pada garis itu adalah solusinya (1 parameter).",
                   2: "Semua bidang berimpit menjadi **satu bidang**; semua titik pada bidang itu adalah solusinya (2 parameter).",
                   3: "Semua persamaan berbentuk 0 = 0, jadi setiap titik di ruang adalah solusi (3 parameter)."}[d]
    st.info(geo, icon=":material/category:")

# ---------------- tab verifikasi
with tab_ver:
    if res.kind == "tidak ada":
        st.info("Sistem tidak memiliki solusi, sehingga tidak ada nilai yang dapat disubstitusikan. "
                "Sebagai gantinya, kontradiksinya sudah ditunjukkan pada baris mustahil di bagian Hasil.", icon=":material/info:")
    else:
        all_ok = True
        if res.kind == "unik":
            st.markdown("Substitusikan solusi ke **setiap persamaan asli** (bukan ke matriks hasil OBE). "
                        "Ruas kiri harus sama dengan konstanta di ruas kanan.")
            point = res.particular
            st.latex(rf"({', '.join(names)}) = \left({r',\,'.join(ltx(v) for v in point)}\right)")
        else:
            st.markdown("##### a) Pemeriksaan simbolik (berlaku untuk semua nilai parameter)")
            st.markdown("Substitusikan bentuk parametrik ke setiap persamaan asli. Agar benar untuk **semua** parameter, "
                        "bagian konstanta harus sama dengan ruas kanan dan koefisien tiap parameter harus 0.")
            sym = verify_symbolic(res, eqs)
            for v in sym:
                all_ok &= v["ok"]
                with st.container(border=True):
                    c1, c2 = st.columns([5, 1])
                    pstr = ", ".join(f"koefisien ${p}$ = {txt(c)}" for p, c in v["params"])
                    c1.markdown(f"**Persamaan {v['no']}**: ${equation_latex(eqs[v['no']-1], n)}$ → bagian konstanta = {txt(v['const'])} "
                                f"(ruas kanan {txt(v['rhs'])}); {pstr}.")
                    c2.markdown(":green[:material/check_circle: Benar]" if v["ok"] else ":red[:material/cancel: Salah]")
            point = particular_point(res, 1)
            st.markdown("##### b) Contoh numerik")
            st.markdown("Ambil semua parameter $=1$, yaitu " +
                        ", ".join(f"${nm}={ltx(v)}$" for nm, v in zip(names, point)) + ", lalu substitusikan:")

        for v in verify_point(point, eqs, n):
            all_ok &= v["ok"]
            with st.container(border=True):
                c1, c2 = st.columns([5, 1])
                with c1:
                    st.markdown(f"**Persamaan {v['no']}**: ${v['original']}$")
                    cmp_ = "=" if v["ok"] else r"\neq"
                    st.latex(rf"{v['latex']} = {ltx(v['lhs'])} \;{cmp_}\; {ltx(v['rhs'])}")
                c2.markdown(":green[:material/check_circle: Benar]" if v["ok"] else ":red[:material/cancel: Salah]")
        if all_ok:
            st.success("Semua persamaan asli terpenuhi. Solusi terverifikasi.", icon=":material/verified:")
        else:
            st.error("Ada persamaan yang tidak terpenuhi.", icon=":material/error:")

# ---------------- tab konsep
with tab_konsep:
    with st.expander("1. Matriks augmented", icon=":material/grid_on:", expanded=True):
        st.markdown("Setiap persamaan menjadi satu baris. Koefisien variabel ditulis di kiri garis tegak, konstanta di kanan.")
        st.latex(r"\begin{cases} x+2y=5 \\ 3x-y=1 \end{cases} \;\Longleftrightarrow\; "
                 r"\left[\begin{array}{cc|c} 1 & 2 & 5 \\ 3 & -1 & 1 \end{array}\right]")
    with st.expander("2. Tiga jenis Operasi Baris Elementer (OBE)", icon=":material/swap_vert:", expanded=True):
        st.markdown(
            "Ketiga operasi ini **tidak mengubah solusi** sistem:\n\n"
            "1. **Tukar dua baris**: $R_i \\leftrightarrow R_j$\n"
            "2. **Kalikan/bagi satu baris** dengan bilangan tidak nol: $R_i \\leftarrow kR_i$\n"
            "3. **Tambahkan kelipatan satu baris ke baris lain**: $R_i \\leftarrow R_i + kR_j$ "
            "(\"baris 2 dikurangi 3 kali baris 1\" berarti $R_2 \\leftarrow R_2 - 3R_1$)"
        )
    with st.expander("3. Eliminasi Gauss-Jordan", icon=":material/stairs:"):
        st.markdown(
            "Untuk setiap kolom dari kiri ke kanan:\n\n"
            "1. **Cari pivot**. Bila entri pivot 0, tukar dengan baris di bawahnya yang tidak nol.\n"
            "2. **Jadikan pivot = 1** dengan membagi barisnya.\n"
            "3. **Nolkan entri lain di kolom itu**, baik di bawah maupun di atas pivot.\n\n"
            "Hasil akhir disebut **RREF**. Pada Gauss biasa, entri di atas pivot tidak dinolkan; itulah beda utamanya dengan Gauss-Jordan."
        )
    with st.expander("4. Menentukan jenis solusi", icon=":material/rule:"):
        st.markdown(
            "- Ada baris $[0\\ 0\\ \\cdots\\ 0 \\mid c]$ dengan $c \\neq 0$ → **tidak ada solusi** (contoh: $0 = 2$).\n"
            "- Semua variabel punya pivot → **solusi tunggal**.\n"
            "- Ada variabel tanpa pivot (variabel bebas) dan tidak ada baris mustahil → **solusi banyak**; "
            "variabel bebas dimisalkan dengan parameter ($t$, $s$, ...), lalu variabel pivot dinyatakan dalam parameter itu."
        )
    with st.expander("5. Mengapa pecahan eksak?", icon=":material/pin:"):
        st.markdown(
            "Aplikasi memakai bilangan pecahan (`fractions.Fraction` pada Python), bukan desimal. Contoh $x = \\frac{5}{7}$ tidak berubah menjadi "
            "$0{,}714285\\ldots$, sehingga verifikasi substitusi menghasilkan kesamaan yang **tepat**, bukan perkiraan."
        )
    with st.expander("6. Kapan input ditolak?", icon=":material/block:"):
        st.markdown(
            "Kotak kosong, huruf/simbol selain angka, penyebut 0 (mis. `3/0`), atau bilangan terlalu besar (lebih dari 12 digit) "
            "akan ditolak dengan pesan yang menunjukkan kotak mana yang salah."
        )

st.divider()
st.caption("Matematika Dasar (RL118) · Quiz 3 · Kasus A: Gauss-Jordan (OBE). Perhitungan eksak dengan fractions.Fraction.")
