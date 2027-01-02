# Prompt untuk OpenCode

Buka workspace **Light Novel Workshop** di OpenCode, salin salah satu prompt ke percakapan, lalu ganti jalur dan judul sesuai buku. [README](README.md) memuat prompt singkat untuk langsung mulai.

## 1. Mulai dari PDF sampai hasil akhir

```text
Sunting light novel dari `novel/judul-vol-1/sumber.pdf`.
Judul: [judul buku]. Volume: [nomor]. Bahasa hasil: Indonesia.
Gunakan skill `sunting-novel` dan `panduan-gaya.md`. Standar bacaannya mengikuti edisi revisi Chitose, dengan tetap mengikuti suara novel ini.

Siapkan lingkungan lokal bila belum tersedia, lalu siapkan atau lanjutkan proyek `novel/judul-vol-1/`. Simpan PDF sumber, naskah suntingan, glosarium, dan PDF akhir di folder yang sama. Pertahankan PDF sumber dan edisi yang sudah ada. Jika naskah sudah berbahasa Indonesia, sunting langsung dengan mengecek kembali bagian yang meragukan. Jika sumbernya berbahasa lain, terjemahkan sekaligus sunting ke bahasa Indonesia.

Kerjakan seluruh volume per adegan atau bab. Benahi diksi, struktur kalimat, rujukan, EYD V, dan tanda petik. Gunakan `aku` secara konsisten. Bedakan narasi, pikiran langsung dalam huruf miring, dan dialog bertanda petik dengan penutur yang jelas. Dalam adegan olahraga, perjelas pelaku, arah gerak, dan urutan aksi. Pertahankan alur, sudut pandang, urutan adegan, detail, nama dan sapaan, ilustrasi, serta kredit. Catat keputusan istilah di `istilah.md`, simpan hasil secara bertahap di `naskah.md`, dan tandai bagian selesai setelah ditinjau. Jangan menebak bagian sumber yang tak terbaca.

Lanjutkan sampai PDF siap baca diekspor dan diperiksa, kecuali ada bagian yang tidak bisa diproses tanpa masukan saya. Gunakan tata letak novel: awal paragraf menjorok, teks rata kiri-kanan, paragraf baru saat pembicara berganti, dan penanda bab. Periksa kesesuaian ilustrasi dan baca cuplikan hasil dari beberapa bagian, termasuk dialog serta peralihan teks dan gambar. Laporkan lokasi PDF dan naskah, jumlah halaman dan ilustrasi, serta keterbatasan yang masih ada.
```

## 2. Lanjutkan pada sesi berikutnya

```text
Lanjutkan penyuntingan `novel/judul-vol-1/` dengan skill `sunting-novel`.
Baca `buku.json`, `istilah.md`, dan `naskah.md` untuk memeriksa kemajuan. Mulai dari bagian yang masih bertanda `belum-disunting` atau `tinjau-pindai`. Pertahankan keputusan istilah dan bagian yang sudah selesai, kecuali perlu koreksi yang didukung PDF sumber. Teruskan sampai naskah siap diekspor, lalu buat dan periksa PDF final di folder yang sama. Jangan timpa edisi yang sudah ada.
```

## 3. Minta revisi setelah membaca PDF

```text
Revisi `novel/judul-vol-1/naskah.md` berdasarkan PDF sumber dan catatan saya berikut: [contoh halaman atau penggalan kalimat, beserta masalahnya]. Benahi contoh dan periksa bagian lain yang mempunyai masalah serupa, tanpa mengubah alur atau bagian yang sudah baik. Ekspor hasil sebagai `Edisi Revisi 2.pdf` di folder volume yang sama dan jalankan pemeriksaan PDF. Ringkas perubahan yang dapat saya cek.
```

Untuk menguji gaya lebih dulu, tambahkan: **“Kerjakan dan ekspor cuplikan halaman sumber 1–12 dulu. Tunggu persetujuan saya sebelum melanjutkan seluruh volume.”**
