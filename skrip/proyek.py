from dataclasses import dataclass
from hashlib import file_digest
import json
from pathlib import Path
import re

import pymupdf as fitz


ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = "naskah.md"
DEFAULT_PDF = "Edisi Revisi.pdf"
CONTROL = re.compile(r"<!--\s*(.*?)\s*-->")


def fingerprint(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


@dataclass(frozen=True)
class Book:
    folder: Path
    source: Path
    metadata: dict

    @classmethod
    def load(cls, folder):
        folder = Path(folder).resolve()
        metadata = json.loads((folder / "buku.json").read_text(encoding="utf-8"))
        source = (folder / metadata["sumber"]).resolve()
        if fingerprint(source) != metadata["sha256_sumber"]:
            raise ValueError(f"PDF sumber sudah berbeda: {source}. Siapkan proyek baru untuk versi ini.")
        return cls(folder, source, metadata)

    def output(self, name, excerpt):
        if name:
            return (self.folder / name).resolve()
        if excerpt:
            return self.folder / f"Cuplikan {excerpt[0]}-{excerpt[1]}.pdf"
        return self.folder / DEFAULT_PDF


@dataclass(frozen=True)
class Graphic:
    name: str
    page: int
    info: dict

    def original(self, doc):
        info = self.info
        a, b, c, d, _, _ = info["transform"]
        if info["xref"] and abs(b) < 0.001 and abs(c) < 0.001 and a > 0 and d > 0 and not doc[self.page - 1].rotation:
            data = doc.extract_image(info["xref"])
            if data and not data["smask"]:
                return data["image"]
        return None

    def bytes(self, doc):
        data = self.original(doc)
        if data is not None:
            return data
        page = doc[self.page - 1]
        rect = fitz.Rect(self.info["bbox"]) * page.rotation_matrix
        return page.get_pixmap(clip=rect, dpi=180, alpha=False).tobytes("png")


def graphics(doc):
    result = {}
    for page in doc:
        shown = sorted(page.get_image_info(xrefs=True), key=lambda x: (x["bbox"][1], x["bbox"][0]))
        for index, image in enumerate(shown, 1):
            name = f"p{page.number + 1:04}-{index:02}"
            result[name] = Graphic(name, page.number + 1, image)
    return result


def page_range(value):
    if value is None:
        return None
    match = re.fullmatch(r"([1-9]\d*):([1-9]\d*)", value)
    if not match or int(match[1]) > int(match[2]):
        raise ValueError("Gunakan rentang cuplikan awal:akhir, misalnya 1:12.")
    return int(match[1]), int(match[2])


@dataclass(frozen=True)
class Item:
    kind: str
    page: int
    text: str = ""


def manuscript(path, total_pages, art, excerpt):
    items = []
    seen_pages = []
    seen_images = []
    lines = []
    page = 0
    alignment = None
    pending = []
    if excerpt and excerpt[1] > total_pages:
        raise ValueError(f"Halaman terakhir cuplikan melampaui {total_pages} halaman sumber.")

    def emit_paragraph():
        nonlocal alignment
        if not lines:
            return
        text = " ".join(lines)
        kind = alignment or "body"
        alignment = None
        if text.startswith("# "):
            kind, text = "chapter", text[2:].strip()
        elif text.startswith("## "):
            kind, text = "section", text[3:].strip()
        elif text == "***":
            kind, text = "break", ""
        items.append(Item(kind, page, text))
        lines.clear()

    for lineno, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        text = raw.strip()
        if not text:
            emit_paragraph()
            continue
        tag = CONTROL.fullmatch(text)
        if not tag:
            if not page:
                raise ValueError(f"{path.name}:{lineno}: teks harus mengikuti penanda halaman.")
            if lines and text.startswith(("# ", "## ")):
                emit_paragraph()
            lines.append(text)
            continue

        emit_paragraph()
        label = tag[1].strip()
        if match := re.fullmatch(r"halaman:\s*(\d+)", label):
            page = int(match[1])
            seen_pages.append(page)
        elif match := re.fullmatch(r"ilustrasi:\s*(p\d+-\d+)", label):
            name = match[1]
            if name not in art or art[name].page != page:
                raise ValueError(f"{path.name}:{lineno}: penanda ilustrasi tidak cocok dengan sumber: {name}.")
            seen_images.append(name)
            items.append(Item("art", page, name))
        elif label in ("tengah", "kanan"):
            alignment = label
        elif label == "halaman-baru":
            items.append(Item("pagebreak", page))
        elif label in ("belum-disunting", "tinjau-pindai"):
            pending.append((page, label))
        else:
            raise ValueError(f"{path.name}:{lineno}: penanda tidak dikenal: {label}.")
    emit_paragraph()

    if seen_pages != list(range(1, total_pages + 1)):
        raise ValueError(f"Penanda halaman di {path.name} harus lengkap dan berurutan (1–{total_pages}).")
    if seen_images != list(art):
        raise ValueError(f"Penanda ilustrasi di {path.name} hilang, ganda, atau berubah urutan.")
    if excerpt:
        items = [item for item in items if excerpt[0] <= item.page <= excerpt[1]]
        pending = [(n, tag) for n, tag in pending if excerpt[0] <= n <= excerpt[1]]
    if pending:
        first = ", ".join(f"{n} ({tag})" for n, tag in pending[:10])
        raise ValueError(f"Naskah belum siap, periksa halaman sumber: {first}. Jumlah penanda: {len(pending)}.")
    if not items:
        raise ValueError("Naskah tidak berisi teks atau ilustrasi pada halaman yang dipilih.")
    return items
