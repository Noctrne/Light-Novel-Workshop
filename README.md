# Sunting Light Novel

Workspace OpenCode untuk menyunting novel dari PDF lokal, dengan naskah yang dapat diedit dan keluaran PDF bergaya buku. Buka folder ini di OpenCode dan sebutkan PDF atau proyek yang ingin dikerjakan.

Contoh permintaan: **“Sunting PDF ini dengan standar edisi revisi Chitose. Pertahankan cerita dan ilustrasi.”**

## Alur kerja

Jalankan perintah berikut dari root workspace dengan Python yang sudah disiapkan di `.venv`.

1. Siapkan proyek: `.\.venv\Scripts\python.exe skrip/siapkan.py "D:\Buku\Judul.pdf" --slug judul-vol-1 --judul "Judul" --volume "1"`.
2. Baca `sumber.md` dan edit `naskah.md` di `novel/judul-vol-1/`. Catat sapaan, nama, dan keputusan istilah di `istilah.md`. `buku.json` menyimpan judul, kredit, dan rujukan ke PDF sumber.
3. Ekspor: `.\.venv\Scripts\python.exe skrip/ekspor_pdf.py "novel/judul-vol-1"`.
4. Periksa: `.\.venv\Scripts\python.exe skrip/periksa_pdf.py "novel/judul-vol-1"`.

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

- Skrip memakai Python 3.11+, PyMuPDF, ReportLab, Pyphen, dan font Georgia bawaan Windows. Jika `.venv` belum ada atau workspace dipindahkan, buat lingkungan lokal dengan `python -m venv .venv`, lalu jalankan `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. `.venv` bisa dibuat ulang dari `requirements.txt`; tidak perlu disertakan dalam cadangan naskah.
- Skrip menyiapkan bahan dan tata letak; keputusan terjemahan dan penyuntingan dikerjakan oleh penyunting/OpenCode. Skrip berjalan lokal dan tidak mengirim PDF keluar. PDF pindai memerlukan OCR terpisah. Gambar berotasi, bertopeng, atau berbentuk vektor mungkin memerlukan pemeriksaan visual tambahan.
- `novel/chitose-vol-8/` menyimpan naskah edisi acuan dan merujuk pada dua PDF Chitose yang sudah ada di root. Untuk cadangan, simpan folder tiap judul bersama PDF sumber dan hasilnya.
