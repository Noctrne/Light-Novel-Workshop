import argparse
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

import pymupdf as fitz

from proyek import MANUSCRIPT, ROOT, fingerprint, graphics

PROJECT_FILES = ("buku.json", "sumber.md", MANUSCRIPT, "istilah.md")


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


def publish_materials(stage, target):
    published = []
    try:
        for name in PROJECT_FILES:
            destination = target / name
            with (stage / name).open("rb") as source, destination.open("xb") as output:
                published.append(destination)
                shutil.copyfileobj(source, output)
    except OSError:
        for path in published:
            path.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description="Siapkan naskah kerja di folder yang sama dengan PDF sumber.")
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
    try:
        source = args.pdf.resolve(strict=True)
        if not source.is_file():
            raise ValueError(f"Masukan bukan berkas: {source}")
        in_place = target.is_dir() and source.parent == target.resolve()
        if target.exists() and not in_place:
            raise ValueError(f"Folder tujuan sudah ada: {target}. Gunakan PDF di dalamnya atau slug baru.")
        existing = [name for name in PROJECT_FILES if (target / name).exists()]
        if existing:
            raise ValueError(f"Proyek sudah disiapkan: {target} ({', '.join(existing)}). Lanjutkan naskah yang ada.")
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="siapkan-", dir=target.parent) as temp:
            stage = Path(temp) / args.slug
            stage.mkdir()
            if not in_place:
                copy = stage / "sumber.pdf"
                shutil.copy2(source, copy)
                source = copy
            metadata = {key: getattr(args, key).strip() for key in ("judul", "pengarang", "volume", "ilustrator")}
            metadata["kata_ganti_orang_pertama"] = "aku"
            save_materials(stage, source, source.name, metadata)
            (stage / "istilah.md").write_text(
                "# Istilah dan sapaan\n\n| Di sumber | Dipakai dalam naskah | Catatan |\n|---|---|---|\n",
                encoding="utf-8",
            )
            if in_place:
                publish_materials(stage, target)
            else:
                stage.rename(target)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Gagal menyiapkan proyek: {exc}\n")
    print(f"Proyek siap disunting: {target}")


if __name__ == "__main__":
    main()
