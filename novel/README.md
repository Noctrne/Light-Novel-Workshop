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
