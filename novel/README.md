# Folder buku

Buat **satu subfolder per judul dan volume**, misalnya `novel/judul-vol-1/`. Taruh PDF yang ingin disunting di sana, idealnya dengan nama `sumber.pdf`. Nama asli juga boleh digunakan; sebutkan jalur persisnya saat meminta penyuntingan.

```text
novel/judul-vol-1/
├── sumber.pdf       # PDF asli
├── buku.json        # metadata dan rujukan ke PDF asli
├── sumber.md        # teks hasil ekstraksi untuk pembanding
├── naskah.md        # naskah suntingan yang dapat dilanjutkan
├── istilah.md       # nama, sapaan, dan glosarium untuk volume ini
└── Edisi Revisi.pdf # hasil akhir
```

Semua file buku di folder ini bersifat lokal dan diabaikan Git. Cadangkan folder volume secara terpisah jika ingin membawa PDF dan riwayat kerja ke komputer lain. Untuk mulai menyunting, gunakan [prompt siap pakai](../PROMPTS.md).

## Format naskah

`naskah.md` menggunakan Markdown UTF-8. Pisahkan paragraf dengan satu baris kosong. Gunakan `#` untuk bab utama, `##` untuk subjudul, `***` untuk jeda adegan, dan `*…*` untuk huruf miring.

- Pertahankan penanda `<!-- halaman: N -->` dan `<!-- ilustrasi: p0001-01 -->` dalam urutan sumber. Penanda halaman hanya rujukan kerja; `<!-- halaman-baru -->` yang memulai halaman cetak baru.
- `<!-- tengah -->` dan `<!-- kanan -->` mengatur paragraf berikutnya. Penanda komentar tidak muncul di hasil PDF.
- Hapus `<!-- belum-disunting -->` setelah halaman ditinjau. Periksa sumber atau lakukan OCR sebelum menghapus `<!-- tinjau-pindai -->`.
- Proyek baru menggunakan `"kata_ganti_orang_pertama": "aku"` dalam `buku.json`. Pemeriksaan meminta koreksi jika masih ditemukan `saya`. Ubah nilainya hanya jika ragam lain memang disepakati untuk volume tersebut.
