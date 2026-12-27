# Light Novel Workshop

Workspace OpenCode untuk menyunting novel dari PDF lokal, dengan naskah yang dapat diedit dan keluaran PDF bergaya buku.

## Mulai di sini

1. Buat satu folder per judul dan volume di [`novel/`](novel/README.md), misalnya `novel/judul-vol-1/`. Taruh PDF yang ingin disunting di situ. Nama `sumber.pdf` disarankan, tetapi nama file asli juga bisa dipakai.
2. Buka workspace ini di OpenCode dan pakai [prompt “Mulai dari PDF sampai hasil akhir”](PROMPTS.md#1-mulai-dari-pdf-sampai-hasil-akhir). Ganti judul dan jalur PDF sesuai bukunya. [PROMPTS.md](PROMPTS.md) juga memuat prompt untuk melanjutkan sesi atau merevisi edisi yang sudah jadi.
3. Ambil hasilnya di folder yang sama dengan PDF sumber. Misalnya, `novel/judul-vol-1/sumber.pdf` dan `novel/judul-vol-1/Edisi Revisi.pdf`.

Repositori menyimpan panduan, prompt, dan skrip. Folder tiap judul beserta PDF dan naskahnya diabaikan Git; isi tersebut tidak ikut tersedia ketika repo dikloning.

## Contoh sebelum dan sesudah

Cuplikan pendek dari adegan Nazuna di *Chitose di Dalam Botol Ramune*, Volume 8.

| Sebelum: terjemahan awal, hlm. 8 | Sesudah: edisi revisi, hlm. 9 |
|---|---|
| ![Cuplikan awal: narasi dan dialog Nazuna tercampur dalam tanda petik](docs/contoh/sebelum.png) | ![Cuplikan revisi: pikiran dicetak miring, narasi dipisah, dan hanya ucapan Nazuna diapit tanda petik](docs/contoh/sesudah.png) |

Dalam cuplikan revisi, pikiran tokoh, gerak Nazuna, dan dialognya terbaca terpisah. Diksi yang harfiah juga dibenahi sesuai tindakan tokoh: *memata-matai* menjadi *mengedipkan sebelah mata*.

## Perintah terminal (PowerShell)

### 1. Siapkan lingkungan

Jalankan dari root workspace. Setelah `.venv` siap, langkah pemasangan tidak perlu diulang untuk tiap buku.

```powershell
Set-Location 'D:\Nothing\Light Novel'
if (-not (Test-Path '.\.venv\Scripts\python.exe')) { python -m venv .venv }
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
```

### 2. Siapkan proyek buku

Jika PDF sudah ditaruh di folder volume:

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py skrip/siapkan.py 'novel/judul-vol-1/sumber.pdf' --slug judul-vol-1 --judul 'Judul' --volume '1'
```

Jika PDF masih di luar workspace, ganti argumen PDF dengan jalurnya, misalnya `D:\Buku\Judul.pdf`, dan gunakan folder volume yang belum ada. Skrip akan menyalin PDF itu menjadi `sumber.pdf` di folder volume. PDF yang sudah berada di folder volume digunakan langsung. Jika proyek sudah disiapkan, lanjutkan dari `naskah.md`; tidak perlu mengulang perintah ini.

### 3. Jalankan penyuntingan di OpenCode

Gunakan [PROMPTS.md](PROMPTS.md) di aplikasi OpenCode. Jika **OpenCode CLI** sudah tersedia di `PATH` dan modelnya terkonfigurasi, penyuntingan juga dapat dimulai dari terminal:

```powershell
opencode run 'Baca PROMPTS.md dan jalankan bagian Mulai dari PDF sampai hasil akhir untuk novel/judul-vol-1/sumber.pdf. Gunakan judul Judul, volume 1. Lanjutkan proyek yang ada tanpa menimpa edisi sebelumnya, lalu ekspor dan periksa hasilnya.'
```

### 4. Ekspor dan periksa secara terpisah bila perlu

Perintah ini digunakan setelah penyuntingan selesai, misalnya saat membuat ulang PDF setelah koreksi manual. Langkah ini tidak perlu diulang jika OpenCode sudah mengekspor dan memeriksa PDF.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py skrip/ekspor_pdf.py 'novel/judul-vol-1'
& $py skrip/periksa_pdf.py 'novel/judul-vol-1'
```

Keluaran baku ialah `Edisi Revisi.pdf` di folder judul. Untuk hasil baru setelah koreksi, tambahkan `--keluaran "Edisi Revisi 2.pdf"`; nama relatif ditafsirkan dari folder judul. Untuk cuplikan, gunakan `--cuplikan 1:12` (rentang **halaman sumber**); hasil bakunya `Cuplikan 1-12.pdf`. Pemeriksaan terpisah dapat memakai rentang dan nama yang sama.

## Format naskah

Naskah berupa Markdown UTF-8. Penanda komentar tidak muncul dalam PDF:

```markdown
<!-- halaman: 1 -->
<!-- ilustrasi: p0001-01 -->
<!-- halaman-baru -->

<!-- halaman: 2 -->
# Prolog

Aku melihat cahaya di ujung jalan.

“Tunggu,” katanya.

*Apa ia masih mengingatku?*

***

## 2
```

- Pertahankan penanda `halaman` dan `ilustrasi` dalam urutan semula. Penanda `halaman` hanya rujukan kerja. `halaman-baru` memulai halaman cetak baru bila diperlukan.
- Pisahkan paragraf dengan satu baris kosong. `#` untuk bab utama, `##` untuk subjudul, `***` untuk jeda adegan, dan `*...*` untuk huruf miring.
- `<!-- tengah -->` atau `<!-- kanan -->` mengatur perataan paragraf **berikutnya**. Hapus penanda `belum-disunting` setelah meninjau halaman. Penanda `tinjau-pindai` harus diselesaikan dengan memeriksa sumber atau mengerjakan OCR jika memang halaman hasil pindai.

## Perangkat dan arsip

- Skrip memakai Python 3.11+, PyMuPDF, ReportLab, Pyphen, dan font Georgia bawaan Windows. `.venv` diabaikan Git dan bisa dibuat ulang dari `requirements.txt`; tidak perlu disertakan dalam cadangan naskah.
- Skrip menyiapkan bahan dan tata letak; keputusan terjemahan dan penyuntingan dikerjakan oleh penyunting/OpenCode. Skrip berjalan lokal dan tidak mengirim PDF keluar. PDF pindai memerlukan OCR terpisah. Gambar berotasi, bertopeng, atau berbentuk vektor mungkin memerlukan pemeriksaan visual tambahan.
- Untuk cadangan, simpan folder volume secara utuh, termasuk PDF, metadata, dan naskah kerja. Lihat [`novel/README.md`](novel/README.md) untuk susunan lengkap satu volume.
- Gunakan `git status --short --ignored` untuk mengecek file lokal yang dikecualikan. `.gitignore` tidak menghapus bahan yang sudah masuk riwayat commit.
