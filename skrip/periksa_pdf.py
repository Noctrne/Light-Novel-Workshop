import argparse
from pathlib import Path
import re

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


def text_items(items):
    return [item for item in items if item.kind in ("body", "tengah", "kanan")]


def verify_pronouns(items, metadata):
    preferred = metadata.get("kata_ganti_orang_pertama")
    other = {"aku": "saya", "saya": "aku"}.get(preferred)
    if other is None:
        return
    pattern = re.compile(rf"\b{other}\b", re.IGNORECASE)
    pages = sorted({item.page for item in text_items(items) if pattern.search(item.text)})
    if pages:
        page_list = ", ".join(map(str, pages))
        raise ValueError(
            f"Kata ganti proyek adalah “{preferred}”, tetapi masih ada “{other}” "
            f"pada halaman sumber: {page_list}. Tinjau naskah sebelum mengekspor."
        )


def warn_about_dialogue(items):
    quotes = set()
    dashes = set()
    for item in text_items(items):
        if item.text.count("“") != item.text.count("”") or '"' in item.text:
            quotes.add(item.page)
        if re.match(r"^“?[—─]", item.text) and item.kind != "kanan":
            dashes.add(item.page)
    if quotes:
        print("Tinjau tanda petik pada halaman sumber:", ", ".join(map(str, sorted(quotes))))
    if dashes:
        print("Tinjau tanda pisah pembuka: dialog, pikiran, atau narasi? Halaman sumber:",
              ", ".join(map(str, sorted(dashes))))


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
            verify_pronouns(items, book.metadata)
            expected = [fitz.Pixmap(art[item.text].bytes(doc)).digest for item in items if item.kind == "art"]
        chapters = [item.text for item in items if item.kind == "chapter"]
        path = book.output(args.keluaran, excerpt)
        count, images = verify(path, expected, chapters)
    except (KeyError, ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Pemeriksaan gagal: {exc}\n")
    warn_about_dialogue(items)
    print(f"PDF terverifikasi: {count} halaman, {images} ilustrasi, {len(chapters)} penanda bab.")
    print(path)


if __name__ == "__main__":
    main()
