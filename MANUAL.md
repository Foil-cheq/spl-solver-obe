# Manual Aplikasi Gauss-Jordan

**Penyelesaian Sistem Persamaan Linear dengan Operasi Baris Elementer (OBE)**

| | |
|---|---|
| Mata kuliah | Matematika Dasar (RL118) |
| Tugas | Quiz 3, Kasus A: Matriks & SPL Solver (OBE) |
| Kelompok | 15 |
| Anggota 1 | Kaysan Qinthara |
| Anggota 2 | Muhammad Fadhli Fadillah |

## Daftar Isi

1. [Ringkasan](#1-ringkasan)
2. [Cara menjalankan](#2-cara-menjalankan)
3. [Cara menggunakan aplikasi](#3-cara-menggunakan-aplikasi)
4. [Daftar fitur](#4-daftar-fitur)
5. [Rumus dan cara kerja](#5-rumus-dan-cara-kerja)
6. [Kasus uji](#6-kasus-uji)
7. [Pengujian tambahan](#7-pengujian-tambahan)
8. [Pernyataan penggunaan AI](#8-pernyataan-penggunaan-ai)
9. [Kontribusi anggota](#9-kontribusi-anggota)

---

## 1. Ringkasan

**Gauss-Jordan** adalah aplikasi web interaktif (Python + Streamlit) untuk menyelesaikan sistem persamaan linear (SPL) **2 atau 3 variabel** dengan eliminasi Gauss-Jordan. Pengguna cukup memasukkan koefisien, lalu aplikasi:

- menampilkan **setiap langkah OBE** beserta alasan dan rincian hitungnya;
- menentukan jenis solusi: **tunggal**, **banyak** (dengan parameter), atau **tidak ada**;
- menyajikan hasil dalam **pecahan eksak** (tanpa pembulatan);
- **memverifikasi** solusi dengan substitusi ke persamaan asli.

## 2. Cara menjalankan

Aplikasi berjalan **offline** di laptop. Prasyarat: **Python 3.9 atau lebih baru**.

**Langkah 1.** Buka terminal di folder aplikasi, lalu pasang dependensi:

```bash
pip install -r requirements.txt
```

**Langkah 2.** Jalankan aplikasi:

```bash
streamlit run app.py
```

**Langkah 3.** Browser terbuka otomatis. Jika tidak, buka alamat `http://localhost:8501`.

**Menjalankan pengujian (opsional):**

```bash
python test_cases.py                        # 10 kasus uji vs hasil manual
pip install sympy && python test_acak.py    # 6000 SPL acak vs SymPy
```

**Isi folder:**

| Berkas | Fungsi |
|--------|--------|
| `app.py` | Antarmuka Streamlit (tampilan dan penjelasan) |
| `gauss_jordan.py` | Logika matematika (algoritma OBE, klasifikasi solusi, verifikasi) |
| `test_cases.py` | Uji 10 kasus terhadap hasil manual |
| `test_acak.py` | Uji 6000 sistem acak terhadap SymPy |
| `requirements.txt` | Daftar dependensi (`streamlit`) |
| `gambar/` | Tangkapan layar untuk manual ini |

## 3. Cara menggunakan aplikasi

### Langkah 1: Isi sistem persamaan

Pilih **jumlah variabel** (2 atau 3) dan **jumlah persamaan** (2 sampai 4) di sidebar, lalu isi kotak koefisien dan konstanta. Sistem persamaan dan matriks augmentednya tampil langsung di bawah kotak input, dan hasilnya langsung muncul di bagian **Hasil**.

![Tampilan input dan hasil](gambar/01-input-dan-hasil.png)

*Gambar 1. Kotak input, pratinjau sistem, dan ringkasan hasil.*

Aturan pengisian:

- Boleh **bilangan bulat**, **pecahan** (`1/2`), atau **desimal** (`0.5` atau `0,5`).
- Variabel yang tidak muncul pada suatu persamaan diisi `0`.
- Tekan **Enter** setelah mengetik agar hasil diperbarui.

### Langkah 2: Atau pilih contoh siap pakai

Buka **Contoh & kasus uji**, pilih tab kategori, lalu klik **Gunakan contoh ini**. Kotak input terisi otomatis dan tetap bisa Anda ubah.

![Daftar contoh dan kasus uji](gambar/02-contoh-kasus-uji.png)

*Gambar 2. Kartu contoh dikelompokkan menjadi: Contoh dari soal, Kasus uji wajib, dan Kasus khusus.*

### Langkah 3: Pelajari langkah OBE

Tab **Langkah OBE** menampilkan setiap operasi baris. Tiap langkah berisi kalimat ("Baris 2 dikurangi baris 1"), notasi, alasan, rincian hitung per entri, dan matriks hasilnya.

![Langkah OBE](gambar/03-langkah-obe.png)

*Gambar 3. Langkah-langkah OBE untuk kasus uji 2x + y = 1 dan x − 3y = 2.*

Arti warna pada matriks:

| Tanda | Arti |
|-------|------|
| Biru | Baris pivot |
| Oranye | Baris yang sedang diubah atau ditukar |
| Kotak | Entri pivot |

### Langkah 4: Baca hasil

Tab **Membaca hasil** menjelaskan matriks akhir (RREF) sebagai persamaan, alasan jenis solusinya (uji rank), dan arti geometrisnya.

![Membaca hasil](gambar/04-membaca-hasil.png)

*Gambar 4. Matriks akhir dibaca per baris, disertai uji rank.*

### Langkah 5: Periksa dengan verifikasi

Tab **Verifikasi** menyubstitusikan solusi ke **setiap persamaan asli**. Status tiap persamaan ditandai *Benar* atau *Salah*.

![Verifikasi](gambar/05-verifikasi.png)

*Gambar 5. Verifikasi substitusi dengan nilai eksak.*

Tab **Konsep dasar** berisi ringkasan materi (matriks augmented, tiga jenis OBE, Gauss-Jordan, dan jenis solusi) yang bisa dipakai sebagai bahan belajar.

## 4. Daftar fitur

### Fitur wajib

| No | Fitur wajib | Cara aplikasi memenuhinya |
|----|-------------|---------------------------|
| 1 | Input koefisien SPL 2 atau 3 variabel lewat kotak isian | Kotak input dengan pilihan 2 atau 3 variabel (2 sampai 4 persamaan); input tidak valid ditolak dengan pesan yang jelas |
| 2 | Tampilkan matriks augmented dan setiap langkah OBE beserta keterangan | Tab *Langkah OBE*: kalimat langkah, notasi, alasan, rincian hitung, dan matriks tiap langkah |
| 3 | Tentukan jenis solusi: tunggal, banyak (parameter), tidak ada | Lencana hasil, tab *Membaca hasil* (uji rank dan arti geometris) |
| 4 | Hasil dalam pecahan eksak | Seluruh perhitungan memakai `fractions.Fraction` |
| 5 | Verifikasi solusi dengan substitusi ke persamaan asli | Tab *Verifikasi*; solusi banyak diperiksa secara simbolik dan numerik |

### Fitur tambahan

- Penanganan **pivot nol**: baris ditukar dengan baris di bawahnya; bila tidak ada, aplikasi menjelaskan bahwa kolom itu tanpa pivot (variabel bebas).
- **10 contoh siap pakai** dalam bentuk kartu.
- Tombol **Unduh langkah** (berkas `.txt`).
- Pengaturan tampilan: rincian hitung per entri dan sorotan warna dapat dimatikan.
- Tab **Konsep dasar** sebagai bahan belajar.

## 5. Rumus dan cara kerja

### 5.1 Matriks augmented

Setiap persamaan menjadi satu baris. Koefisien variabel di kiri garis tegak, konstanta di kanan.

```
x + 2y = 5          [ 1   2 |  5 ]
3x −  y = 1   ⟺    [ 3  −1 |  1 ]
```

### 5.2 Tiga Operasi Baris Elementer (OBE)

Ketiganya **tidak mengubah solusi** sistem.

| Jenis | Notasi | Contoh |
|-------|--------|--------|
| Tukar dua baris | Rᵢ ↔ Rⱼ | R₁ ↔ R₂ |
| Kalikan atau bagi satu baris dengan bilangan tak nol | Rᵢ ← k·Rᵢ | R₁ ← ½·R₁ |
| Tambahkan kelipatan satu baris ke baris lain | Rᵢ ← Rᵢ + k·Rⱼ | R₂ ← R₂ − 3·R₁ ("baris 2 dikurangi 3 kali baris 1") |

### 5.3 Algoritma Gauss-Jordan

Untuk setiap kolom dari kiri ke kanan:

1. **Cari pivot** pada baris r. Jika entrinya 0, tukar dengan baris di bawahnya yang tidak nol. Jika semuanya 0, kolom itu tidak punya pivot (variabel bebas) dan algoritma lanjut ke kolom berikutnya.
2. **Normalisasi:** Rᵣ ← Rᵣ ÷ aᵣc, sehingga pivot bernilai 1.
3. **Eliminasi:** untuk setiap baris i ≠ r, Rᵢ ← Rᵢ − aᵢc · Rᵣ, sehingga semua entri lain di kolom itu menjadi 0 (di atas **dan** di bawah pivot).

Hasil akhirnya disebut **bentuk eselon baris tereduksi (RREF)**. Pada eliminasi Gauss biasa, entri di atas pivot tidak dinolkan; itulah beda utamanya dengan Gauss-Jordan.

### 5.4 Menentukan jenis solusi

| Kondisi pada matriks akhir (uji rank) | Jenis solusi | Contoh |
|---------------------------------------|--------------|--------|
| Ada baris [0 0 … 0 \| c] dengan c ≠ 0 (rank A < rank [A\|b]) | **Tidak ada solusi** | x + y = 1 dan x + y = 2 |
| rank A = rank [A\|b] = jumlah variabel | **Solusi tunggal** | x + 2y = 5 dan 3x − y = 1 |
| rank A = rank [A\|b] < jumlah variabel | **Solusi banyak**, dengan (variabel − rank) parameter | x + y = 2 dan 2x + 2y = 4 |

Pada solusi banyak, variabel tanpa pivot dimisalkan dengan parameter (t, s, …), lalu variabel pivot dinyatakan dalam parameter itu.

### 5.5 Pecahan eksak

Aplikasi memakai `fractions.Fraction` (bukan bilangan desimal). Nilai seperti 5/7 tidak berubah menjadi 0,714285…, sehingga verifikasi substitusi menghasilkan kesamaan yang **tepat**.

### 5.6 Penanganan input tidak valid

Aplikasi menolak kotak kosong, huruf atau simbol selain angka, penyebut 0 (misalnya `3/0`), dan bilangan lebih dari 12 digit. Pesan kesalahan menunjukkan persamaan dan kotak yang bermasalah.

## 6. Kasus uji

Hasil manual dihitung di kertas lebih dulu, lalu dibandingkan dengan hasil aplikasi. Semua kasus berstatus **Lulus** (`python test_cases.py`).

| No | Input | Hasil manual | Hasil aplikasi | Status |
|----|-------|--------------|----------------|--------|
| 1 | x + 2y = 5; 3x − y = 1 | x = 1, y = 2 | x = 1, y = 2 | Lulus |
| 2 | 2x + y = 1; x − 3y = 2 | x = 5/7, y = −3/7 | x = 5/7, y = −3/7 | Lulus |
| 3 | x + y + z = 6; 2x − y + z = 3; x + 2y − z = 2 | x = 1, y = 2, z = 3 | x = 1, y = 2, z = 3 | Lulus |
| 4 | x + y = 2; 2x + 2y = 4 | x = 2 − t, y = t | x = 2 − t, y = t | Lulus |
| 5 | x + y = 1; x + y = 2 | Tidak ada solusi | Tidak ada solusi | Lulus |
| 6 | y + z = 3; x + y = 2; x + z = 1 (pivot awal 0) | x = 0, y = 2, z = 1 | x = 0, y = 2, z = 1 | Lulus |
| 7 | x + y + z = 3; x − y + z = 1; 2x + 2z = 4 | x = 2 − t, y = 1, z = t | x = 2 − t, y = 1, z = t | Lulus |
| 8 | x + y + z = 3; 2x + 2y + 2z = 6; 3x + 3y + 3z = 9 | x = 3 − t − s, y = t, z = s | x = 3 − t − s, y = t, z = s | Lulus |
| 9 | x + y + z = 3; x − y = 1 (2 persamaan, 3 variabel) | x = 2 − t/2, y = 1 − t/2, z = t | x = 2 − ½t, y = 1 − ½t, z = t | Lulus |
| 10 | x + y + z = 1; 2x + 2y + 2z = 3; x = 0 | Tidak ada solusi | Tidak ada solusi | Lulus |

### Contoh perhitungan manual: kasus uji 2

Sistem 2x + y = 1 dan x − 3y = 2. Langkah-langkah berikut sama persis dengan yang ditampilkan aplikasi.

```
Matriks awal:
    [  2   1  |   1 ]
    [  1  -3  |   2 ]

Langkah 1:  R1 ← R1 ÷ 2
    [   1  1/2  |  1/2 ]
    [   1   -3  |    2 ]

Langkah 2:  R2 ← R2 − R1
    [    1   1/2  |   1/2 ]
    [    0  -7/2  |   3/2 ]

Langkah 3:  R2 ← R2 ÷ (-7/2)
    [    1   1/2  |   1/2 ]
    [    0     1  |  -3/7 ]

Langkah 4:  R1 ← R1 − (1/2)R2
    [    1     0  |   5/7 ]
    [    0     1  |  -3/7 ]
```

Jadi **x = 5/7** dan **y = −3/7**.

Verifikasi dengan substitusi ke persamaan asli:

```
2x +  y = 2(5/7) + (−3/7)  = 10/7 − 3/7  =  7/7 = 1   (sesuai)
 x − 3y = 5/7 − 3(−3/7)    =  5/7 + 9/7  = 14/7 = 2   (sesuai)
```

## 7. Pengujian tambahan

| Pengujian | Cara | Hasil |
|-----------|------|-------|
| 10 kasus uji | `python test_cases.py` membandingkan aplikasi dengan hasil manual di tabel kasus uji | Semua lulus |
| 6000 SPL acak | `python test_acak.py` membandingkan dengan SymPy: 2325 solusi tunggal, 1583 solusi banyak, 2092 tanpa solusi (termasuk pecahan dan pivot nol) | Semua sesuai |
| Pengulangan langkah OBE | Setiap langkah diulang dari matriks sebelumnya dan harus menghasilkan matriks yang sama | Semua sesuai |

Pada pengujian acak, yang dibandingkan adalah jenis solusi, rank koefisien dan rank augmented, nilai solusi eksak, serta matriks RREF.