import argparse
from collections import Counter
from io import BytesIO
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

import pymupdf as fitz
import pyphen
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, Image, PageBreak, PageTemplate, Paragraph, Spacer
from reportlab.platypus.doctemplate import LayoutError

from periksa_pdf import verify, verify_pronouns, warn_about_dialogue
from proyek import Book, MANUSCRIPT, graphics, manuscript, page_range


WIDTH, HEIGHT = 420, 595
INNER, OUTER = 41, 35
TOP, BOTTOM = 47, 46
MEASURE = WIDTH - INNER - OUTER
FRAME_HEIGHT = HEIGHT - TOP - BOTTOM
INK = colors.HexColor("#231f20")
SUBTLE = colors.HexColor("#4b4848")

HYPHENATOR = pyphen.Pyphen(lang="id_ID", left=3, right=3)


def hyphenate(word):
    if re.fullmatch(r"[a-z]{8,}", word):
        return HYPHENATOR.iterate(word)
    return ()


def register_fonts():
    windows = os.environ.get("WINDIR")
    if not windows:
        raise ValueError("Versi ini menggunakan font Georgia dari folder Fonts Windows.")
    for suffix, filename in (("", "georgia.ttf"), ("-Italic", "georgiai.ttf"),
                             ("-Bold", "georgiab.ttf"), ("-BoldItalic", "georgiaz.ttf")):
        path = Path(windows) / "Fonts" / filename
        if not path.is_file():
            raise ValueError(f"Font tata letak tidak ditemukan: {path}")
        pdfmetrics.registerFont(TTFont(f"Book{suffix}", str(path)))
    pdfmetrics.registerFontFamily("Book", normal="Book", italic="Book-Italic",
                                  bold="Book-Bold", boldItalic="Book-BoldItalic")


PROSE = ParagraphStyle(
    "Prosa", fontName="Book", fontSize=10.65, leading=14.55, textColor=INK,
    alignment=TA_JUSTIFY, firstLineIndent=14.5, spaceAfter=1.35, allowWidows=0, allowOrphans=0,
    splitLongWords=False, justifyLastLine=False, spaceShrinkage=0.13,
    hyphenationLang=hyphenate, hyphenationMinWordLength=8,
)
DIALOGUE = ParagraphStyle("Dialog", parent=PROSE, spaceAfter=0.7)
CENTER = ParagraphStyle("Tengah", parent=PROSE, alignment=TA_CENTER, firstLineIndent=0, hyphenationLang=None)
RIGHT = ParagraphStyle("Kanan", parent=CENTER, alignment=TA_RIGHT)
CHAPTER = ParagraphStyle("Bab", parent=CENTER, fontName="Book-Bold", fontSize=17, leading=21,
                         spaceBefore=26, spaceAfter=13, keepWithNext=True)
SECTION = ParagraphStyle("Subbagian", parent=CENTER, fontName="Book-Bold",
                         spaceBefore=12, spaceAfter=9, keepWithNext=True)
BREAK = ParagraphStyle("Jeda", parent=CENTER, fontSize=9, spaceBefore=9, spaceAfter=8)


def markup(text):
    text = escape(text)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)


class Novel(BaseDocTemplate):
    def __init__(self, path, metadata):
        volume = f" — Volume {metadata['volume']}" if metadata.get("volume") else ""
        title = metadata["judul"] + volume
        super().__init__(str(path), pagesize=(WIDTH, HEIGHT), title=title,
                         author=metadata.get("pengarang", ""), subject="Light novel — Edisi revisi",
                         pageCompression=1)
        self.book_title = title
        self.chapter = ""
        self.chapter_index = 0
        for name, margin, next_side in (("R", INNER, "L"), ("L", OUTER, "R")):
            frame = Frame(margin, BOTTOM, MEASURE, FRAME_HEIGHT, topPadding=0, bottomPadding=0,
                          leftPadding=0, rightPadding=0)
            self.addPageTemplates(PageTemplate(name, [frame], onPageEnd=self.footer,
                                               autoNextPageTemplate=next_side))

    def afterFlowable(self, item):
        if label := getattr(item, "chapter_label", None):
            self.chapter_index += 1
            key = f"bab{self.chapter_index}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(label, key)
            self.chapter = label

    def footer(self, canvas, doc):
        if self.page == 1 and not self.chapter:
            return
        canvas.setFont("Book", 7.5)
        canvas.setFillColor(SUBTLE)
        label = self.chapter if self.page % 2 else self.book_title
        label = label or self.book_title
        while pdfmetrics.stringWidth(label, "Book", 7.5) > MEASURE - 40:
            label = label[:-2] + "…"
        if self.page % 2:
            canvas.drawRightString(WIDTH - OUTER, 25, f"{label}   •   {self.page}")
        else:
            canvas.drawString(OUTER, 25, f"{self.page}   •   {label}")


def image_flowable(image, data, height):
    box = fitz.Rect(image.info["bbox"])
    factor = min(MEASURE / box.width, height / box.height)
    flowable = Image(BytesIO(data), width=box.width * factor, height=box.height * factor, lazy=0)
    flowable.hAlign = "CENTER"
    return flowable


def layout(items, art, payloads):
    flowables = []
    intended_art_only = Counter(x.page for x in items if x.kind == "art")
    for item in items:
        if item.kind not in ("art", "pagebreak"):
            intended_art_only.pop(item.page, None)

    def new_page():
        if flowables and not isinstance(flowables[-1], PageBreak):
            flowables.append(PageBreak())

    previous_art_page = None
    for index, item in enumerate(items):
        stand_alone = item.kind == "art" and item.page in intended_art_only
        if previous_art_page is not None and (not stand_alone or previous_art_page != item.page):
            new_page()
        previous_art_page = item.page if stand_alone else None
        if item.kind == "pagebreak":
            new_page()
        elif stand_alone:
            if not index or items[index - 1].kind != "art" or items[index - 1].page != item.page:
                new_page()
            max_height = (FRAME_HEIGHT - 12) / intended_art_only[item.page]
            flowables.append(image_flowable(art[item.text], payloads[item.text], max_height))
        elif item.kind == "art":
            flowables.extend([Spacer(1, 9), image_flowable(art[item.text], payloads[item.text], 310), Spacer(1, 9)])
        elif item.kind == "chapter":
            new_page()
            heading = Paragraph(markup(item.text), CHAPTER)
            heading.chapter_label = item.text
            flowables.append(heading)
        elif item.kind == "break":
            flowables.append(Paragraph("•   •   •", BREAK))
        else:
            style = {"section": SECTION, "tengah": CENTER, "kanan": RIGHT}.get(item.kind)
            style = style or (DIALOGUE if item.text.startswith("“") else PROSE)
            flowables.append(Paragraph(markup(item.text), style))
    if flowables and isinstance(flowables[-1], PageBreak):
        flowables.pop()
    return flowables


def export(book, destination, excerpt):
    if destination.suffix.lower() != ".pdf":
        raise ValueError("Nama keluaran harus berakhiran .pdf.")
    if destination.exists():
        raise ValueError(f"Keluaran sudah ada: {destination}. Pilih nama lain dengan --keluaran.")
    register_fonts()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(book.source) as doc:
        art = graphics(doc)
        items = manuscript(book.folder / MANUSCRIPT, len(doc), art, excerpt)
        verify_pronouns(items, book.metadata)
        payloads = {}
        flattened = []
        for item in items:
            if item.kind == "art":
                image = art[item.text]
                original = image.original(doc)
                if original is None:
                    flattened.append(item.text)
                payloads[item.text] = original if original is not None else image.bytes(doc)
    expected = [fitz.Pixmap(data).digest for data in payloads.values()]
    chapters = [item.text for item in items if item.kind == "chapter"]
    with TemporaryDirectory(prefix="atur-pdf-", dir=destination.parent) as temp:
        stage = Path(temp) / "buku.pdf"
        Novel(stage, book.metadata).build(layout(items, art, payloads))
        count, images = verify(stage, expected, chapters)
        stage.rename(destination)
    if flattened:
        print("Periksa visual ilustrasi yang dirasterkan:", ", ".join(flattened))
    warn_about_dialogue(items)
    print(f"PDF siap: {count} halaman, {images} ilustrasi, {len(chapters)} penanda bab.")
    print(destination)


def main():
    parser = argparse.ArgumentParser(description="Susun naskah yang sudah disunting menjadi PDF novel.")
    parser.add_argument("proyek", type=Path)
    parser.add_argument("--keluaran", help="Nama atau jalur PDF baru.")
    parser.add_argument("--cuplikan", help="Rentang halaman sumber awal:akhir.")
    args = parser.parse_args()
    try:
        excerpt = page_range(args.cuplikan)
        book = Book.load(args.proyek)
        export(book, book.output(args.keluaran, excerpt), excerpt)
    except (KeyError, ValueError, OSError, RuntimeError, LayoutError) as exc:
        parser.exit(1, f"Ekspor gagal: {exc}\n")


if __name__ == "__main__":
    main()
