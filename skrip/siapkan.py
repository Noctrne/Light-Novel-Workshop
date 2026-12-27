import argparse
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

import pymupdf as fitz

from proyek import MANUSCRIPT, ROOT, fingerprint, graphics


def text_blocks(page):
    for block in page.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
        lines = ["".join(span["text"] for span in line["spans"]).strip() for line in block["lines"]]
        text = "\n".join(line for line in lines if line)
        if text:
            yield block["bbox"][:2], text


def initial_manuscripts(doc, art):
    original = []
    draft = []
    suspicious = []
    for page in doc:
        number = page.number + 1
        heading = f"<!-- halaman: {number} -->"
        original.append(heading)
        draft.append(heading)
        blocks = list(text_blocks(page))
        if blocks:
            draft.append("<!-- belum-disunting -->")
        word_count = sum(len(text.split()) for _, text in blocks)
        for item in art.values():
            if item.page != number:
                continue
            box = fitz.Rect(item.info["bbox"])
            if word_count <= 15 and box.get_area() >= page.rect.get_area() * 0.78 and number != 1:
                if number not in suspicious:
                    draft.append("<!-- tinjau-pindai -->")
                    suspicious.append(number)
            blocks.append(((box.x0, box.y0), f"<!-- ilustrasi: {item.name} -->"))
        ordered = [text for _, text in sorted(blocks, key=lambda x: (x[0][1], x[0][0]))]
        original.extend(ordered)
        draft.extend(ordered)
    return "\n\n".join(original) + "\n", "\n\n".join(draft) + "\n", suspicious


def save_materials(folder, source, source_name, metadata):
    with fitz.open(source) as doc:
        if not doc.is_pdf or doc.needs_pass or not len(doc):
            raise ValueError("Gunakan PDF yang bisa dibuka dan memiliki halaman.")
        art = graphics(doc)
        original, draft, suspicious = initial_manuscripts(doc, art)
        metadata.update(sumber=source_name, sha256_sumber=fingerprint(source))
        (folder / "buku.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (folder / "sumber.md").write_text(original, encoding="utf-8")
        (folder / MANUSCRIPT).write_text(draft, encoding="utf-8")
        print(f"{len(doc)} halaman sumber, {len(art)} ilustrasi.")
        if suspicious:
            print("Periksa apakah halaman ini ilustrasi atau pindai yang perlu OCR:", *suspicious)
        if not any(len(page.get_text().split()) > 15 for page in doc):
            print("Lapisan teks sangat sedikit. Periksa kebutuhan OCR pada PDF.")


def main():
    parser = argparse.ArgumentParser(description="Salin PDF sumber dan siapkan naskah kerja per judul.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--slug", required=True, help="Nama folder, misalnya judul-vol-1.")
    parser.add_argument("--judul", required=True)
    parser.add_argument("--pengarang", default="")
    parser.add_argument("--volume", default="")
    parser.add_argument("--ilustrator", default="")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        parser.error("Slug memakai huruf kecil, angka, dan tanda hubung.")
    if not args.judul.strip():
        parser.error("Judul tidak boleh kosong.")
    target = ROOT / "novel" / args.slug
    if target.exists():
        parser.error(f"Proyek sudah ada: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with TemporaryDirectory(prefix="siapkan-", dir=target.parent) as temp:
            stage = Path(temp) / args.slug
            stage.mkdir()
            copy = stage / "sumber.pdf"
            shutil.copy2(args.pdf, copy)
            metadata = {key: getattr(args, key).strip() for key in ("judul", "pengarang", "volume", "ilustrator")}
            save_materials(stage, copy, copy.name, metadata)
            (stage / "istilah.md").write_text(
                "# Istilah dan sapaan\n\n| Di sumber | Dipakai dalam naskah | Catatan |\n|---|---|---|\n",
                encoding="utf-8",
            )
            stage.rename(target)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Gagal menyiapkan proyek: {exc}\n")
    print(f"Proyek siap disunting: {target}")


if __name__ == "__main__":
    main()
