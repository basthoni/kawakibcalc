# 🌙 KawakibCalc v2.1 — Platform Hisab Rukyat Multi-Algoritma

**KawakibCalc** adalah aplikasi web hisab rukyat berbasis Python dan Streamlit yang dikembangkan oleh **Kawakib Institute**. Aplikasi ini terinspirasi oleh perangkat lunak astronomi klasik **MoonCalc 6.0** karya **Dr. Monzur Ahmed (Oktober 2001)**, serta diperluas dengan dukungan epemeris presisi tinggi **NASA JPL (DE421, DE430, DE440s)**, **Ephemeris Modern**, dan teori klasik **Newcomb–Brown**.

---

## ✨ Fitur Utama (5 Modul Aplikasi)

1. **Tabel Ringkasan Markaz (Ala 4 Layar MoonCalc 6.0)**
   * **Layar 1 (Waktu Pilihan):** Julian Day (UT), $\Delta T$ ($\text{TD} - \text{UT}$), *Apparent Sunrise/Sunset*, *Moonrise/Moonset*, *Lag / Muktsul Hilal*, koordinat toposentris & ekuatorial Matahari dan Bulan, elongasi geosentris/toposentris, umur bulan, fraksi iluminasi, lebar sabit (*crescent width*), serta waktu *Ijtimak*, *Istiqbal* (Purnama), *Perigee*, dan *Apogee* terdekat.
   * **Layar 2 (Saat Ghurub):** Tinggi hilal *mar'i* pusat piringan, elongasi geosentris, *muktsul hilal*, dan evaluasi otomatis 5 kriteria visibilitas:
     * **Neo-MABIMS** (Tinggi $\ge 3^\circ$, Elongasi Geosentris $\ge 6{,}4^\circ$, dan *Ijtimak Qablal Ghurub*)
     * **Wujudul Hilal** ($h_{\text{mar'i}} > 0^\circ$ setelah *ijtimak*)
     * **Yallop (1997)** (Parameter $q$ dan zona visibilitas A–F)
     * **Odeh (2004)** (Parameter $V$ dan zona visibilitas A–D)
     * **Babylonian Klasik** (Umur bulan $> 24\text{ jam}$ dan *lag* $> 48\text{ menit}$)
   * **Layar 3 (Matahari $-5^\circ$ & Best Time):** Posisi Bulan saat depresi Matahari $-5^\circ$ di bawah ufuk serta *Best Time* pengamatan hilal menurut Yallop/Bruin ($\text{Ghurub} + \frac{4}{9}\,\text{Lag}$).
   * **Layar 4 (Ekspor `.TXT`):** Laporan teks ringkas bergaya tabel klasik MoonCalc siap salin atau unduh.

2. **Pemindaian Massal Indonesia (46 Markaz)**
   * Evaluasi serentak visibilitas hilal saat *ghurub* di **46 titik markaz** dari Sabang hingga Merauke.
   * Menampilkan ringkasan markaz dengan tinggi hilal terendah dan tertinggi, jumlah wilayah yang memenuhi *Imkan Rukyat Neo-MABIMS*, peta sebaran interaktif, dan unduhan Excel (`.xlsx`).

3. **Rekap Format Sinkronisasi Kemenag**
   * Menyusun tabel rekap 1 tahun Hijriah dengan kolom derajat (`°`), menit (`′`), dan detik (`″`) terpisah per sel agar siap disalin ke Google Sheet / Excel.
   * Menggunakan **15 titik pesisir ekstrem Indonesia pada elevasi standar `0 mdpl`** untuk menghilangkan distorsi kerendahan ufuk (*dip*) dataran tinggi.
   * Menerapkan penentuan **Tanggal 29 berantai otomatis** ($\text{Awal Bulan Sebelumnya} + 28\text{ hari}$) untuk menyusun kalender tahunan secara konsisten.

4. **Komparasi Multi-Algoritma**
   * Menyandingkan 6 mesin hisab sekaligus pada markaz dan tanggal yang sama, lengkap dengan selisih tinggi hilal dan elongasi dalam satuan detik busur (`″`).

5. **Daftar Gerhana Tahunan (Menu 8 MoonCalc)**
   * Deteksi otomatis seluruh **Gerhana Matahari** (Sentral: Total/Cincin dan Sebagian) serta **Gerhana Bulan** (Total, Sebagian, dan Penumbra) sepanjang tahun Masehi pilihan.

---

## 🧮 Dokumentasi Algoritma & Mesin Hisab

KawakibCalc v2.1 menyediakan 6 pilihan mesin perhitungan di dalam `engine.py`:

| No | Nama Algoritma di Aplikasi | Basis Epemeris / Teori | Model $\Delta T$ ($\text{TD} - \text{UT}$) |
| :-- | :--- | :--- | :--- |
| 1 | **MoonCalc 6.0 Classic (Meeus + ΔT 2001)** | Jean Meeus Ch. 25 (VSOP87) & Ch. 47 (ELP-2000/82, 60 suku) | Polinomial klasik era 2001 |
| 2 | **JPL DE430 (Standar IAU / No. 24)** | NASA JPL Ephemeris `de430.bsp` (Skyfield) | Tabel observasi IERS / JPL |
| 3 | **JPL DE421 (Modern IERS ΔT)** | NASA JPL Ephemeris `de421.bsp` (Skyfield) | Tabel observasi IERS / JPL |
| 4 | **JPL DE440s (Ephemeris Terkini NASA)** | NASA JPL Ephemeris `de440s.bsp` (Skyfield) | Tabel observasi IERS / JPL |
| 5 | **Ephemeris / Meeus Modern** | Jean Meeus Ch. 25 & Ch. 47 (60 suku lengkap) | Tabel modern IERS |
| 6 | **Klasik Newcomb (1895) + E.W. Brown (1919)** | Teori Matahari Newcomb & Teori Bulan Brown (Epoch 1900.0) | Rumus klasik Spencer Jones / Clemence |

### Rincian Implementasi MoonCalc 6.0 Classic

Agar selaras dengan spesifikasi teknis **MoonCalc 6.0** (*Dr. Monzur Ahmed, 2001*), mesin utama menerapkan formulasi berikut:

* **Posisi Matahari & Bulan:**
  * Koordinat Matahari dihitung menggunakan seri periodik VSOP87 terpotong (*Meeus, Astronomical Algorithms*, Bab 25) dengan koreksi nutasi bujur ($\Delta\psi$), kemiringan ekliptika sejati ($\varepsilon$), dan semidiameter geosentris ($\text{SD}_\odot$).
  * Koordinat Bulan dihitung menggunakan **60 suku periodik lengkap** Chapront ELP-2000/82 untuk bujur dan jarak (`_ELP_LR`, Tabel 47.A) serta **60 suku periodik lengkap** untuk lintang ekliptika (`_ELP_B`, Tabel 47.B).
* **Polinomial $\Delta T$ Era 2001:**
  $$\Delta T = 63{,}86 + 0{,}3345\,t + 0{,}0221\,t^2 \quad (\text{detik}), \qquad t = \frac{\text{JD}_{\text{UT}} - 2451545{,}0}{365{,}25}$$
* **Reduksi Toposentris & Ellipsoid Bumi:**
  * Konversi koordinat ekuatorial geosentris $(\alpha, \delta)$ ke toposentris menggunakan paralaks horizontal ekuatorial $\pi = \arcsin(6378{,}14 / \Delta_{\text{km}})$ dan model pepatan Bumi WGS84/IAU ($f = 1/298{,}257$, $\frac{b}{a} = 0{,}99664719$).
* **Refraksi Atmosfer & Kerendahan Ufuk (*Dip*):**
  * Refraksi atmosfer menggunakan rumus **Bennett** pada kondisi standar ($P = 1010\text{ mbar}$, $T = 10^\circ\text{C}$):
    $$R = \frac{1{,}02}{\tan\!\left(h_0 + \dfrac{10{,}3}{h_0 + 5{,}11}\right)} \quad (\text{menit busur})$$
  * Kerendahan ufuk (*dip*) untuk pengamat pada ketinggian $h_{\text{mdpl}}$ meter:
    $$\text{Dip} = 1{,}76' \sqrt{h_{\text{mdpl}}}$$
  * Tinggi hilal *mar'i* pusat piringan dirumuskan sebagai:
    $$h_{\text{mar'i}} = h_{\text{topo, pusat}} + R + \text{Dip}$$
* **Definisi *Apparent Sunset* (*Ghurub*):**
  * Matahari terbenam tampak dihitung tepat saat piringan atas Matahari menyentuh ufuk tampak:
    $$h_{\text{geom}, \odot} = -\left(34' + \text{SD}_\odot + \text{Dip}\right)$$
* **Elongasi Bola Sejati:**
  * **Elongasi Geosentris** dihitung dari jarak sudut bola sejati antara pusat Matahari dan pusat Bulan geosentris:
    $$\cos \psi_{\text{geo}} = \sin \delta_\odot \sin \delta_{\text{☾}} + \cos \delta_\odot \cos \delta_{\text{☾}} \cos(\alpha_\odot - \alpha_{\text{☾}})$$
  * **Elongasi Toposentris** dihitung dari koordinat toposentris sejati sebelum koreksi refraksi atmosfer.

---

## 📂 Struktur Repositori

```text
kawakibcalc/
├── app.py              # Antarmuka pengguna Streamlit (5 mode & generator Excel/TXT)
├── engine.py           # Mesin astronomi multi-algoritma (MoonCalc 6.0, JPL DE, Meeus, Brown)
├── requirements.txt    # Daftar pustaka Python yang dibutuhkan
└── README.md           # Dokumentasi proyek dan spesifikasi algoritma
```

---

## 🚀 Cara Menjalankan Secara Lokal

1. **Kloning repositori:**
   ```bash
   git clone [https://github.com/basthoni/kawakibcalc.git](https://github.com/basthoni/kawakibcalc.git)
   cd kawakibcalc
   ```

2. **Instal dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan aplikasi Streamlit:**
   ```bash
   streamlit run app.py
   ```

> **Catatan Epemeris JPL:** Pada saat pertama kali dijalankan, pustaka `skyfield` akan mengunduh otomatis berkas `de421.bsp` (~17 MB). Berkas `de430.bsp` dan `de440s.bsp` hanya akan diunduh apabila pengguna memilih algoritma JPL DE430 atau JPL DE440s.

---

## 📚 Referensi Ilmiah

* **Ahmed, Monzur** (2001). *MoonCalc 6.0 — Lunar Visibility & Islamic Calendar Calculation Software Documentation*.
* **Meeus, Jean** (1998). *Astronomical Algorithms* (2nd Edition). Willmann-Bell, Inc. (Bab 10, 14, 16, 22, 25, 40, dan 47).
* **Yallop, B. D.** (1997). *A Method for Predicting the First Sighting of the New Crescent Moon*. NAO Technical Note No. 69, HM Nautical Almanac Office.
* **Odeh, Mohammad Sh.** (2004). *New Criterion for Lunar Crescent Visibility*. Experimental Astronomy, 18, 39–64.
* **Kementerian Agama RI / MABIMS** (2021). *Kriteria Imkanur Rukyat Neo-MABIMS ($3^\circ$ Tinggi Hilal & $6{,}4^\circ$ Elongasi Geosentris)*.
