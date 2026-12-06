# Manual dan Laporan: Matriks & SPL Solver (OBE)

**QUIZ 3 · Matematika Dasar (RL118) · Studi Kasus A**

| | |
|---|---|
| **Judul aplikasi** | Matriks & SPL Solver (OBE) |
| **Anggota kelompok** | 1. [Nama Anggota 1] <br> 2. [Nama Anggota 2] |
| **Teknologi** | Python, Streamlit, modul `fractions` (pecahan eksak) |

---

## 1. Deskripsi Singkat

Aplikasi ini menyelesaikan **sistem persamaan linear (SPL) dua atau tiga variabel** dengan **eliminasi Gauss-Jordan** melalui Operasi Baris Elementer (OBE). Pengguna memasukkan koefisien melalui kotak isian, lalu aplikasi menampilkan setiap langkah OBE beserta keterangannya, menentukan jenis solusi, menampilkan hasil dalam pecahan eksak, dan memverifikasi hasil dengan substitusi ke setiap persamaan awal.

Aplikasi tidak menampilkan jawaban contoh yang tetap: semua hasil dihitung ulang dari masukan yang diubah pengguna.

## 2. Daftar Fitur

| No | Fitur | Keterangan |
|----|-------|------------|
| 1 | Input koefisien SPL 2 atau 3 variabel | Kotak isian interaktif untuk koefisien dan konstanta. Menerima bilangan bulat (`3`), pecahan (`1/2`), dan desimal (`0.5` atau `0,5`). |
| 2 | Matriks *augmented* dan langkah OBE | Matriks awal, lalu setiap OBE ditampilkan dengan keterangan, misalnya "Baris 2 dikurangi 3 kali Baris 1", disertai notasi `R2 → R2 − 3R1` dan matriks setelah langkah tersebut. |
| 3 | Penanganan pivot bernilai 0 | Jika ada baris di bawahnya yang elemennya tidak nol, baris ditukar (disertai alasan). Jika seluruh elemen kolom dari baris pivot ke bawah nol, program **tidak error**: kolom ditandai sebagai variabel bebas, dijelaskan kepada pengguna, lalu proses lanjut ke kolom berikutnya. |
| 4 | Penentuan jenis solusi otomatis | **Solusi tunggal**, **solusi banyak** (dengan parameter `t`, `s`, `r`), atau **tidak ada solusi** beserta alasannya. |
| 5 | Hasil pecahan eksak | Seluruh perhitungan memakai `fractions.Fraction`, tanpa pembulatan desimal. |
| 6 | Verifikasi substitusi | Solusi disubstitusikan kembali ke setiap persamaan awal; ditampilkan dalam tabel dengan status benar atau salah. Untuk solusi banyak, substitusi dilakukan terhadap parameter. |
| 7 | Muat Contoh | Enam contoh siap pakai (dua kasus wajib, solusi banyak, tidak ada solusi, dua kasus pivot 0) untuk memudahkan demonstrasi. |
| 8 | Validasi masukan | Kotak kosong, teks bukan bilangan, dan penyebut nol ditolak dengan pesan berbahasa Indonesia yang menunjuk kotak yang salah. |

**Batasan:** jumlah variabel 2 atau 3 sesuai ketentuan tugas. Banyak persamaan sama dengan banyak variabel pada antarmuka (modul `solver.py` sendiri dapat menerima banyak persamaan yang berbeda).

## 3. Struktur Berkas

```
spl-solver-obe/
├── app.py                  # Antarmuka Streamlit (input, tampilan langkah, hasil, verifikasi)
├── solver.py               # Logika murni: Gauss-Jordan, Fraction, klasifikasi solusi, verifikasi
├── test_solver.py          # Pengujian otomatis (19 pengujian)
├── requirements.txt        # Dependensi (streamlit)
├── MANUAL_DAN_LAPORAN.md   # Dokumen ini
└── SCRIPT_VIDEO_DEMO.md    # Naskah video demonstrasi
```

## 4. Instalasi dan Cara Menjalankan

**Prasyarat:** Python 3.9 atau lebih baru dan `pip`. Aplikasi berjalan di laptop secara offline setelah dependensi terpasang.

1. Buka terminal pada folder proyek (`spl-solver-obe`).
2. *(Disarankan)* Buat lingkungan virtual:
   - macOS atau Linux:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   - Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
3. Pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan aplikasi:
   ```bash
   streamlit run app.py
   ```
5. Browser akan terbuka otomatis. Jika tidak, buka alamat **http://localhost:8501**.

Untuk menghentikan aplikasi, tekan `Ctrl + C` di terminal.

**Menjalankan pengujian otomatis:**

```bash
python test_solver.py
```

(atau `python -m pytest -v` jika `pytest` terpasang).

## 5. Petunjuk Penggunaan

1. **Pilih jumlah variabel:** 2 variabel (x, y) atau 3 variabel (x, y, z).
2. **Isi kotak isian.** Setiap baris adalah satu persamaan: kotak koefisien untuk tiap variabel, dan satu kotak konstanta (ruas kanan). Tulis `0` jika koefisiennya nol; kotak kosong dianggap belum diisi.
   - Contoh: `2x + y = 1` ditulis dengan koefisien x = `2`, y = `1`, konstanta = `1`.
3. *(Opsional)* **Muat contoh:** pilih salah satu contoh pada kotak pilihan, lalu klik **Muat Contoh**. Kotak isian terisi otomatis.
4. Klik **Hitung dan Tampilkan Langkah**.
5. **Baca hasil** dari atas ke bawah:
   - SPL yang dimasukkan dan matriks *augmented* awal,
   - langkah-langkah OBE (setiap langkah memuat keterangan, notasi, dan matriks),
   - matriks akhir (bentuk eselon baris tereduksi),
   - jenis solusi beserta alasannya dan nilai solusinya,
   - tabel verifikasi substitusi.
6. Klik **Kosongkan** untuk mengosongkan seluruh isian.

## 6. Dasar Teori Singkat

**Matriks *augmented*.** SPL `a₁₁x + a₁₂y = b₁` dan `a₂₁x + a₂₂y = b₂` ditulis sebagai matriks `[ a₁₁ a₁₂ | b₁ ; a₂₁ a₂₂ | b₂ ]`.

**Tiga jenis OBE** (tidak mengubah himpunan penyelesaian SPL):
1. Menukar dua baris: `Rᵢ ↔ Rⱼ`.
2. Mengalikan atau membagi baris dengan bilangan `k ≠ 0`: `Rᵢ → k·Rᵢ`.
3. Menambah atau mengurangi baris dengan kelipatan baris lain: `Rᵢ → Rᵢ − k·Rⱼ`.

**Eliminasi Gauss-Jordan.** Untuk setiap kolom variabel dari kiri ke kanan: (a) cari pivot tidak nol pada baris pivot atau di bawahnya, tukar baris jika perlu; (b) jadikan pivot bernilai 1; (c) nolkan seluruh elemen lain pada kolom itu (di atas dan di bawah pivot). Hasil akhirnya adalah bentuk eselon baris tereduksi.

**Penentuan jenis solusi dari matriks akhir:**

| Kondisi pada matriks akhir | Jenis solusi |
|---|---|
| Ada baris `[0 0 … 0 \| c]` dengan `c ≠ 0` (artinya `0 = c`) | **Tidak ada solusi** |
| Tidak ada baris kontradiktif, dan setiap kolom variabel memiliki pivot | **Solusi tunggal** |
| Tidak ada baris kontradiktif, tetapi ada kolom variabel tanpa pivot | **Solusi banyak**: variabel pada kolom tanpa pivot menjadi variabel bebas (parameter `t`, `s`, `r`) |

**Pivot bernilai 0.** Jika elemen pivot 0 dan ada baris di bawahnya dengan elemen kolom tidak nol, kedua baris ditukar. Jika seluruh elemen kolom itu dari baris pivot ke bawah nol, tidak ada baris yang dapat ditukar; kolom tersebut menjadi variabel bebas dan proses dilanjutkan ke kolom berikutnya.

**Verifikasi.** Nilai variabel disubstitusikan ke ruas kiri setiap persamaan awal, lalu dibandingkan dengan ruas kanannya.

## 7. Kasus Uji

Terdapat **7 kasus uji** (minimal yang diminta: 5). Kolom **Hasil Aplikasi** diperoleh dengan memasukkan input yang sama ke aplikasi (semua kasus tersedia pada tombol **Muat Contoh**, kecuali K7 yang diketik manual) dan dicocokkan otomatis oleh `test_solver.py`.

### 7.1 Ringkasan

| No | Jenis kasus | Input | Hasil Manual | Hasil Aplikasi | Status |
|----|-------------|-------|--------------|----------------|--------|
| K1 | Kasus wajib PDF (2 variabel, pecahan) | `2x + y = 1`; `x − 3y = 2` | x = 5/7, y = −3/7 | Solusi tunggal: x = 5/7, y = −3/7 | ✅ Sesuai |
| K2 | Kasus wajib PDF (3 variabel) | `x + y + z = 6`; `2x − y + z = 3`; `x + 2y − z = 2` | x = 1, y = 2, z = 3 | Solusi tunggal: x = 1, y = 2, z = 3 | ✅ Sesuai |
| K3 | Solusi banyak | `x + y = 2`; `2x + 2y = 4` | x = 2 − t, y = t | Solusi banyak: x = 2 − t, y = t | ✅ Sesuai |
| K4 | Tidak ada solusi | `x + y = 1`; `x + y = 2` | Tidak ada solusi (0 = 1) | Tidak ada solusi (Baris 2 menjadi 0 = 1) | ✅ Sesuai |
| K5 | Pivot 0, ada baris untuk ditukar | `0x + y = 3`; `x + y = 5` | x = 2, y = 3 | Solusi tunggal: x = 2, y = 3 (ada langkah tukar baris) | ✅ Sesuai |
| K6 | Pivot 0, tanpa baris pengganti (variabel bebas) | `x + y + z = 3`; `x + y + 2z = 5`; `2x + 2y + 3z = 8` | x = 1 − t, y = t, z = 2 | Solusi banyak: x = 1 − t, y = t, z = 2 (y ditandai variabel bebas) | ✅ Sesuai |
| K7 | Koefisien pecahan | `(1/2)x + (1/3)y = 1`; `(1/4)x − (3/2)y = 1/2` | x = 2, y = 0 | Solusi tunggal: x = 2, y = 0 | ✅ Sesuai |

> Pada K5, aplikasi menuliskan persamaan pertama sebagai `y = 3` (suku `0x` tidak ditampilkan), namun koefisien x yang dimasukkan tetap `0`.

### 7.2 Pembahasan Tiap Kasus

#### K1: Kasus wajib PDF, dua variabel dengan hasil pecahan

**Input:** `2x + y = 1` dan `x − 3y = 2`. Matriks *augmented*: `[ 2 1 | 1 ; 1 −3 | 2 ]`.

**Langkah hitung manual singkat (OBE):**
1. `R1 → R1 ÷ 2` menghasilkan `[ 1 1/2 | 1/2 ]`.
2. `R2 → R2 − R1` menghasilkan `[ 0 −7/2 | 3/2 ]`.
3. `R2 → R2 ÷ (−7/2)` menghasilkan `[ 0 1 | −3/7 ]`, sehingga y = −3/7.
4. `R1 → R1 − (1/2)R2` menghasilkan `[ 1 0 | 1/2 + 3/14 ] = [ 1 0 | 5/7 ]`, sehingga x = 5/7.

**Hasil manual:** x = 5/7, y = −3/7.

**Hasil aplikasi:** Solusi tunggal, x = 5/7, y = −3/7. Aplikasi menampilkan 4 langkah OBE yang sama dengan langkah manual di atas.

**Verifikasi substitusi:**
- `2(5/7) + (−3/7) = 10/7 − 3/7 = 1` ✓
- `5/7 − 3(−3/7) = 5/7 + 9/7 = 2` ✓

**Status:** ✅ Sesuai. Hasil berupa pecahan eksak, sesuai kasus wajib pada soal.

#### K2: Kasus wajib PDF, tiga variabel

**Input:** `x + y + z = 6`, `2x − y + z = 3`, `x + 2y − z = 2`.

**Langkah hitung manual singkat (eliminasi dan substitusi, sebagai pembanding OBE):**
1. Jumlahkan persamaan 1 dan 2: `3x + 2z = 9`.
2. Kalikan persamaan 2 dengan 2 lalu jumlahkan dengan persamaan 3: `4x − 2y + 2z + x + 2y − z = 6 + 2`, yaitu `5x + z = 8`.
3. Dari `5x + z = 8` diperoleh `z = 8 − 5x`. Substitusi ke `3x + 2z = 9`: `3x + 16 − 10x = 9`, sehingga `x = 1` dan `z = 3`.
4. Dari persamaan 1: `y = 6 − 1 − 3 = 2`.

**Hasil manual:** x = 1, y = 2, z = 3.

**Hasil aplikasi:** Solusi tunggal, x = 1, y = 2, z = 3. Aplikasi menjalankan 8 langkah OBE dan menghasilkan matriks akhir `[ 1 0 0 | 1 ; 0 1 0 | 2 ; 0 0 1 | 3 ]`. Langkah awalnya adalah `R2 → R2 − 2R1` dan `R3 → R3 − R1`.

**Verifikasi substitusi:**
- `1 + 2 + 3 = 6` ✓
- `2(1) − 2 + 3 = 3` ✓
- `1 + 2(2) − 3 = 2` ✓

**Status:** ✅ Sesuai.

#### K3: Solusi banyak

**Input:** `x + y = 2` dan `2x + 2y = 4`. Persamaan kedua adalah 2 kali persamaan pertama.

**Langkah hitung manual singkat:**
1. `R2 → R2 − 2R1` menghasilkan `[ 0 0 | 0 ]`, yaitu baris nol (persamaan kedua berlebih).
2. Tersisa satu persamaan `x + y = 2` untuk dua variabel. Kolom y tidak memiliki pivot, sehingga y adalah variabel bebas: misalkan `y = t`.
3. Maka `x = 2 − t`.

**Hasil manual:** x = 2 − t, y = t, dengan t bilangan real sebarang.

**Hasil aplikasi:** Solusi banyak, x = 2 − t dan y = t. Aplikasi memberi catatan "Baris 2 menjadi 0 = 0 (baris nol)" dan menandai y sebagai variabel bebas.

**Verifikasi substitusi (terhadap parameter):**
- `(2 − t) + t = 2` ✓ untuk semua t
- `2(2 − t) + 2t = 4` ✓ untuk semua t

**Status:** ✅ Sesuai.

#### K4: Tidak ada solusi

**Input:** `x + y = 1` dan `x + y = 2`. Ruas kiri sama, ruas kanan berbeda.

**Langkah hitung manual singkat:**
1. `R2 → R2 − R1` menghasilkan `[ 0 0 | 1 ]`.
2. Baris tersebut berarti `0x + 0y = 1`, yaitu `0 = 1`, yang tidak mungkin benar. Persamaan-persamaan saling bertentangan.

**Hasil manual:** Tidak ada solusi.

**Hasil aplikasi:** Tidak ada solusi. Alasan yang ditampilkan: Baris 2 pada matriks akhir menjadi `0 = 1` (koefisien semua 0, ruas kanan tidak 0). Aplikasi tidak menjalankan verifikasi substitusi dan menampilkan keterangan bahwa verifikasi tidak dilakukan karena SPL tidak memiliki solusi.

**Status:** ✅ Sesuai.

#### K5: Pivot bernilai 0 dan ada baris yang dapat ditukar

**Input:** `0x + y = 3` dan `x + y = 5`. Matriks *augmented*: `[ 0 1 | 3 ; 1 1 | 5 ]`. Elemen pivot pertama bernilai 0.

**Langkah hitung manual singkat:**
1. Pivot Kolom 1 pada Baris 1 bernilai 0, sedangkan Baris 2 bernilai 1. Lakukan `R1 ↔ R2`: `[ 1 1 | 5 ; 0 1 | 3 ]`.
2. Pivot sudah bernilai 1. Lakukan `R1 → R1 − R2`: `[ 1 0 | 2 ; 0 1 | 3 ]`.

**Hasil manual:** x = 2, y = 3.

**Hasil aplikasi:** Solusi tunggal, x = 2, y = 3. Langkah pertama aplikasi: "Tukar Baris 1 dengan Baris 2, karena pivot Kolom 1 pada Baris 1 bernilai 0 sedangkan Baris 2 bernilai 1", disusul `R1 → R1 − R2`.

**Verifikasi substitusi:** `3 = 3` ✓ dan `2 + 3 = 5` ✓.

**Status:** ✅ Sesuai.

#### K6: Pivot bernilai 0 tanpa baris pengganti (variabel bebas)

**Input:** `x + y + z = 3`, `x + y + 2z = 5`, `2x + 2y + 3z = 8`.

**Langkah hitung manual singkat:**
1. `R2 → R2 − R1` menghasilkan `[ 0 0 1 | 2 ]`. `R3 → R3 − 2R1` menghasilkan `[ 0 0 1 | 2 ]`.
2. Pada Kolom 2, pivot di Baris 2 bernilai 0 dan elemen Baris 2 serta Baris 3 pada kolom ini juga 0. **Tidak ada baris yang dapat ditukar**, sehingga y menjadi variabel bebas dan proses berlanjut ke Kolom 3.
3. Pada Kolom 3, pivot Baris 2 sudah 1. `R1 → R1 − R2` menghasilkan `[ 1 1 0 | 1 ]`, dan `R3 → R3 − R2` menghasilkan `[ 0 0 0 | 0 ]` (baris nol).
4. Matriks akhir: `[ 1 1 0 | 1 ; 0 0 1 | 2 ; 0 0 0 | 0 ]`. Misalkan `y = t`. Maka `x = 1 − t` dan `z = 2`.

**Hasil manual:** x = 1 − t, y = t, z = 2.

**Hasil aplikasi:** Solusi banyak, x = 1 − t, y = t, z = 2. Aplikasi tidak error dan menampilkan keterangan: "Kolom 2 (y): pivot pada Baris 2 bernilai 0 dan seluruh elemen kolom ini pada Baris 2 sampai Baris 3 juga bernilai 0, sehingga tidak ada baris yang dapat ditukar. Variabel y ditandai sebagai variabel bebas (parameter), proses dilanjutkan ke kolom berikutnya."

**Verifikasi substitusi (terhadap parameter):**
- `(1 − t) + t + 2 = 3` ✓
- `(1 − t) + t + 2(2) = 5` ✓
- `2(1 − t) + 2t + 3(2) = 8` ✓

**Status:** ✅ Sesuai.

#### K7: Koefisien pecahan

**Input:** `(1/2)x + (1/3)y = 1` dan `(1/4)x − (3/2)y = 1/2`. Kotak diisi dengan `1/2`, `1/3`, `1`, `1/4`, `-3/2`, `1/2`.

**Langkah hitung manual singkat:**
1. Kalikan persamaan 1 dengan 6: `3x + 2y = 6`. Kalikan persamaan 2 dengan 4: `x − 6y = 2`.
2. Dari persamaan kedua, `x = 2 + 6y`. Substitusi ke persamaan pertama: `3(2 + 6y) + 2y = 6`, yaitu `20y = 0`, sehingga `y = 0` dan `x = 2`.

**Hasil manual:** x = 2, y = 0.

**Hasil aplikasi:** Solusi tunggal, x = 2, y = 0, dengan 4 langkah OBE (misalnya `R1 → R1 ÷ (1/2)`, yaitu dikalikan 2).

**Verifikasi substitusi:**
- `(1/2)(2) + (1/3)(0) = 1` ✓
- `(1/4)(2) − (3/2)(0) = 1/2` ✓

**Status:** ✅ Sesuai.

### 7.3 Pengujian Otomatis

Berkas `test_solver.py` memuat **19 pengujian** yang seluruhnya lulus: tujuh pengujian untuk K1 sampai K7, serta pengujian tambahan (kolom pertama seluruhnya nol, SPL 3 variabel tanpa solusi, solusi banyak dengan dua parameter, SPL nol semua, memastikan hasil berupa `Fraction` bukan desimal, penulisan keterangan OBE, validasi masukan, dan pemformatan).

Setiap kasus uji juga diperiksa ulang secara **mandiri** di dalam `test_solver.py`: solusi disubstitusikan ke setiap persamaan awal memakai `Fraction`, untuk solusi banyak dicoba beberapa nilai parameter (0, 1, −2, dan 3/7), tanpa memakai fungsi verifikasi milik `solver.py`.

| Kasus | Fungsi pengujian |
|---|---|
| K1 | `test_k1_kasus_wajib_2_variabel_hasil_pecahan` |
| K2 | `test_k2_kasus_wajib_3_variabel` |
| K3 | `test_k3_solusi_banyak_persamaan_kelipatan` |
| K4 | `test_k4_tidak_ada_solusi` |
| K5 | `test_k5_pivot_nol_tukar_baris` |
| K6 | `test_k6_pivot_nol_tanpa_baris_pengganti_variabel_bebas` |
| K7 | `test_k7_koefisien_pecahan` |

Contoh keluaran ringkas:

```
Total: 19 pengujian | Lulus: 19 | Gagal: 0
```

## 8. Pembagian Tugas Anggota

*(Silakan sesuaikan dengan kontribusi sebenarnya.)*

| Anggota | Konsep yang dikuasai | Kontribusi pada aplikasi |
|---|---|---|
| [Nama Anggota 1] | Matriks *augmented*, tiga jenis OBE, eliminasi Gauss-Jordan, jenis solusi (tunggal, banyak, tidak ada), penanganan pivot 0 | Perhitungan manual kasus uji, pembahasan konsep, demo fitur **Muat Contoh** |
| [Nama Anggota 2] | Alur program: pecahan eksak dengan `fractions`, pencatatan langkah OBE, klasifikasi solusi, verifikasi substitusi | Pengujian kode (`test_solver.py`), demo input manual dan penanganan masukan tidak valid |

## 9. Pernyataan Penggunaan AI

Sesuai ketentuan tugas, kami menyatakan penggunaan perangkat kecerdasan buatan (AI) sebagai berikut.

**Perangkat AI yang digunakan:** **Claude** (dikembangkan oleh Anthropic).

**Tujuan penggunaan:**
1. Membaca dan merangkum ketentuan tugas serta fitur wajib Kasus A, lalu merancang struktur berkas proyek.
2. Membantu menulis draf kode `solver.py` (eliminasi Gauss-Jordan, pivot nol, klasifikasi solusi, verifikasi), `app.py` (antarmuka Streamlit), dan `test_solver.py` (pengujian otomatis).
3. Membantu menyusun draf dokumen manual ini dan naskah video demonstrasi (`SCRIPT_VIDEO_DEMO.md`).

**Tanggung jawab kami:** AI hanya berperan sebagai alat bantu. Seluruh anggota kelompok tetap bertanggung jawab atas ketepatan konsep matematika, kebenaran hasil perhitungan, dan fungsionalitas aplikasi. Kami menjalankan sendiri aplikasi dan pengujiannya, memeriksa hasil kasus uji terhadap perhitungan manual, serta mempelajari kode agar masing-masing anggota dapat menjelaskan konsep matematika, alur perhitungan, dan kontribusinya pada aplikasi.

Disusun oleh: [Nama Anggota 1] dan [Nama Anggota 2]
