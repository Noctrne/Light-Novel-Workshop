import argparse
from pathlib import Path

import pymupdf as fitz

from proyek import Book, MANUSCRIPT, graphics, manuscript, page_range


def verify(path, expected_images, chapters):
    with fitz.open(path) as result:
        if not result.is_pdf or not len(result):
            raise ValueError("Keluaran bukan PDF yang siap dibaca.")
        images = []
        for page in result:
            displayed = sorted(page.get_image_info(hashes=True), key=lambda x: (x["bbox"][1], x["bbox"][0]))
            images.extend(image["digest"] for image in displayed)
            body = [block for block in page.get_text("blocks") if block[1] < page.rect.height - 37]
            if not displayed and not any(block[4].strip() for block in body):
                raise ValueError(f"Halaman kosong pada hasil: {page.number + 1}.")
            if set(page.get_text()) & {"\x00", "\ufffd", "\u2047"}:
                raise ValueError(f"Glif pengganti ditemukan pada halaman hasil {page.number + 1}.")
            for block in page.get_text("blocks"):
                if fitz.Rect(block[:4]) not in page.rect + (-1, -1, 1, 1):
                    raise ValueError(f"Teks keluar dari batas halaman hasil {page.number + 1}.")
        if images != expected_images:
            raise ValueError(
                f"Ilustrasi pada keluaran berbeda isi atau urutannya "
                f"(hasil {len(images)}, semestinya {len(expected_images)})."
            )
        outline = [entry for entry in result.get_toc() if entry[0] == 1]
        if outline[:1] == [[1, "Sampul", 1]] and chapters[:1] != ["Sampul"]:
            outline = outline[1:]
        if [entry[1] for entry in outline] != chapters:
            raise ValueError("Penanda bab tidak cocok dengan naskah.")
        return len(result), len(images)


def warn_about_quotes(items):
    pages = sorted({
        item.page for item in items
        if item.kind in ("body", "tengah", "kanan")
        and item.text.count("“") != item.text.count("”")
    })
    if pages:
        print("Tinjau pasangan tanda petik pada halaman sumber:", ", ".join(map(str, pages)))


def main():
    parser = argparse.ArgumentParser(description="Periksa hasil PDF terhadap naskah dan ilustrasi sumber.")
    parser.add_argument("proyek", type=Path)
    parser.add_argument("--keluaran", help="Nama atau jalur PDF yang diperiksa.")
    parser.add_argument("--cuplikan", help="Rentang halaman sumber awal:akhir.")
    args = parser.parse_args()
    try:
        excerpt = page_range(args.cuplikan)
        book = Book.load(args.proyek)
        with fitz.open(book.source) as doc:
            art = graphics(doc)
            items = manuscript(book.folder / MANUSCRIPT, len(doc), art, excerpt)
            expected = [fitz.Pixmap(art[item.text].bytes(doc)).digest for item in items if item.kind == "art"]
        chapters = [item.text for item in items if item.kind == "chapter"]
        path = book.output(args.keluaran, excerpt)
        count, images = verify(path, expected, chapters)
    except (KeyError, ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Pemeriksaan gagal: {exc}\n")
    warn_about_quotes(items)
    print(f"PDF terverifikasi: {count} halaman, {images} ilustrasi, {len(chapters)} penanda bab.")
    print(path)


if __name__ == "__main__":
    main()
