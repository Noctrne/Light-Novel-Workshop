---
name: sunting-novel
description: Menyunting atau menerjemahkan PDF light novel ke bahasa Indonesia dan mengekspornya sebagai buku dengan ilustrasi. Gunakan untuk pembenahan diksi, struktur kalimat, EYD V, dialog, dan tata letak novel.
---

# Sunting novel

Baca `panduan-gaya.md` dan bagian **Format naskah** di `novel/README.md`.

**Siapkan lingkungan jika perlu.** Pada clone baru di Windows, gunakan Python 3.11 atau lebih baru untuk membuat `.venv` (`python -m venv .venv`) jika belum ada. Gunakan `.\.venv\Scripts\python.exe` untuk menjalankan skrip. Jika paket belum tersedia, pasang dari `requirements.txt` dengan Python tersebut (`-m pip install -r requirements.txt`). Jalankan langkah ini dari root workspace dan gunakan kembali `.venv` yang berfungsi. Tata letak menggunakan font Georgia bawaan Windows.

1. **Siapkan sumber.** Gunakan berkas lokal yang disebut pengguna. Simpan PDF sumber, naskah, dan hasil akhir bersama di `novel/<slug>/`. Bila `buku.json` dan naskah sudah ada, lanjutkan proyek tersebut. Untuk proyek baru, jalankan `python skrip/siapkan.py "<PDF>" --slug <judul-singkat> --judul "<Judul>"`; gunakan slug yang sama dengan nama folder jika PDF sudah ditaruh di `novel/<slug>/`. Baca `sumber.md` bersama PDF jika urutan bloknya meragukan; ekstraksi PDF bisa memotong paragraf atau menyisipkan nomor halaman. Untuk PDF pindai, selesaikan transkripsi/OCR dan periksa hasilnya sebelum menghapus penanda `tinjau-pindai`. Jangan menebak teks yang tidak terbaca.
2. **Sunting per adegan.** Gunakan PDF sumber untuk memeriksa hubungan subjek dan predikat, pelaku tindakan, negasi, kiasan, waktu, serta siapa yang berbicara. Rapikan kalimat dan pecah atau gabungkan paragraf seperlunya, dengan tetap mempertahankan urutan penanda halaman dan ilustrasi. Ketika kalimat terpotong oleh batas PDF sumber, selesaikan kalimat di salah satu sisi penanda; penanda halaman itu tidak menyebabkan ganti halaman cetak. Pertahankan glosarium `istilah.md` per judul. Jika memakai bantuan otomatis, kerjakan dalam bagian berurutan dan cek bagian yang pendek, terjemahan yang melompat, dialog, serta bagian penting terhadap sumber.
3. **Tandai kemajuan.** Hapus `<!-- belum-disunting -->` pada sebuah halaman setelah teksnya selesai. Gunakan cuplikan PDF jika diminta atau bila tata letak perlu dicoba; jangan membuat permintaan persetujuan tambahan untuk proses rutin. Terjemahkan judul bab dengan marka `#` dan gunakan `##` untuk subbagian.
4. **Ekspor dan periksa.** Jalankan `python skrip/ekspor_pdf.py "novel/<slug>"`. Jalankan `python skrip/periksa_pdf.py "novel/<slug>"` pada edisi final. Pemeriksaan menangkap masalah seperti halaman kosong, glif rusak, penanda bab, serta jumlah, urutan, dan data gambar. Baca beberapa halaman hasil, terutama dialog yang diminta pengguna, awal bab, serta peralihan teks–ilustrasi. Periksa kredit sumber dan perbandingan alur. Perbaiki masalah di naskah, lalu ekspor dengan nama baru jika diperlukan.
5. **Laporkan hasil.** Berikan lokasi PDF dan naskah, jumlah halaman/ilustrasi yang terverifikasi, serta keterbatasan yang benar-benar ada (misalnya bagian yang dibantu penyuntingan otomatis atau teks tertanam dalam gambar).
