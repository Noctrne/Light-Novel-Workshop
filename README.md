# Light Novel Workshop

Workspace OpenCode untuk menerjemahkan dan menyunting light novel, lalu menatanya menjadi PDF siap baca dengan ilustrasi asli.

## Mulai di sini

1. Buka folder hasil clone di OpenCode.
2. Taruh PDF sumber di satu [folder per volume](novel/README.md), misalnya `novel/judul-vol-1/sumber.pdf`. Nama file asli juga boleh dipakai.
3. Tempel prompt berikut di OpenCode dan ganti jalurnya sesuai bukumu:

> Sunting seluruh volume dari `novel/judul-vol-1/sumber.pdf` menjadi novel berbahasa Indonesia yang luwes dan sesuai EYD. Gunakan alur kerja repo ini dan siapkan perangkat yang diperlukan bila belum tersedia. Pertahankan alur, detail, suara tokoh, ilustrasi, dan kredit sumber. Gunakan “aku” secara konsisten, cetak miring pikiran yang terucap dalam hati, dan bedakan dialog dari narasi. Tata hasilnya dengan paragraf menjorok, teks rata kiri-kanan, paragraf baru saat pembicara berganti, dan penanda bab. Simpan naskah dan PDF final di folder yang sama dengan PDF asli tanpa menimpanya. Lanjutkan sampai hasilnya diperiksa.

Di Windows dengan Python terpasang, OpenCode bisa menyiapkan lingkungan lokal saat pertama kali diperlukan. Untuk melanjutkan sesi atau mengoreksi hasil, lihat [prompt lainnya](PROMPTS.md). PDF sumber, naskah kerja, dan PDF hasil tetap berada di folder volume lokal dan diabaikan Git.

## Contoh sebelum dan sesudah

Satu halaman utuh dari tiap edisi *Chitose di Dalam Botol Ramune*, Volume 8. Keduanya menunjukkan adegan pembagian kaus kelas.

| Sebelum: PDF sumber berbahasa Inggris, hlm. 8 | Sesudah: PDF final berbahasa Indonesia, hlm. 9 |
|---|---|
| ![Halaman utuh PDF sumber: teks bahasa Inggris, rata kiri tanpa inden paragraf](docs/contoh/sumber-inggris-halaman-08.png) | ![Halaman utuh PDF final: teks bahasa Indonesia, huruf serif, inden paragraf, rata kiri-kanan, serta judul bab dan nomor di kaki halaman](docs/contoh/final-indonesia-halaman-09.png) |
| [Buka halaman sumber dalam ukuran penuh](docs/contoh/sumber-inggris-halaman-08.png) | [Buka halaman final dalam ukuran penuh](docs/contoh/final-indonesia-halaman-09.png) |

Edisi final menata ulang paragraf, dialog, margin, tipografi, dan nomor halaman. Karena teks mengalir ulang dalam tata letak baru, adegan yang sama muncul pada nomor halaman yang berbeda.
