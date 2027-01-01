"""Reads the test files with the free readers found on this computer and writes <folder>/<reader>/<file>.txt.

    python3 run_readers.py [FOLDER]        FOLDER is "results" when you name none
    python3 score.py results/pdftotext results/pypdf

Each reader is asked as its own documentation shows it first; names with an ending are settings that the documentation offers.

Tesseract gets the two pictures, all others the PDFs."""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def pdftotext(path):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def pdftotext_layout(path):
    return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", path, "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def pdfplumber(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def pdfplumber_rtl(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join(page.extract_text(char_dir_render="rtl") or "" for page in pdf.pages)


def pdfplumber_dedupe(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join(page.dedupe_chars().extract_text() or "" for page in pdf.pages)


def pypdfium2(path):
    import pypdfium2
    return "\n".join(page.get_textpage().get_text_bounded() for page in pypdfium2.PdfDocument(path))


def pymupdf(path):
    import pymupdf
    return "\n".join(page.get_text() for page in pymupdf.open(path))


def pymupdf_sorted(path):
    import pymupdf
    return "\n".join(page.get_text(sort=True) for page in pymupdf.open(path))


def pypdf(path):
    from pypdf import PdfReader
    return "\n".join(page.extract_text() for page in PdfReader(path).pages)


def pypdf_layout(path):
    from pypdf import PdfReader
    return "\n".join(page.extract_text(extraction_mode="layout") for page in PdfReader(path).pages)


def pdf_oxide(path):
    from pdf_oxide import PdfDocument
    document = PdfDocument(path)
    if not all(document.has_text_layer(i) for i in range(int(document.page_count))):       # a question the others were not asked; the program does not warn by itself
        return "DO NOT TRUST"
    return "\n".join(document.extract_text(i) for i in range(int(document.page_count)))


def pdf_oxide_plain(path):
    from pdf_oxide import PdfDocument
    return PdfDocument(path).to_plain_text_all()


def tesseract(path, language="heb+eng"):
    return subprocess.run(["tesseract", path, "-", "-l", language, "--psm", "6"], capture_output=True, check=True).stdout.decode("utf-8")


def tesseract_script(path):
    return tesseract(path, "script/Hebrew+eng")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results")
    for reader in (pdftotext, pdftotext_layout, pdfplumber, pdfplumber_rtl, pdfplumber_dedupe, pypdfium2, pymupdf, pymupdf_sorted, pypdf, pypdf_layout, pdf_oxide,
                   pdf_oxide_plain, tesseract, tesseract_script):
        name = reader.__name__
        needs = "pdftotext" if name.startswith("pdftotext") else "tesseract" if name.startswith("tesseract") else None
        if needs and not shutil.which(needs):
            print(name, "is not here")
            continue
        folder = os.path.join(out, name)
        try:
            for f in sorted(os.listdir(os.path.join(HERE, "files"))):
                if f.endswith(".png") != name.startswith("tesseract"):
                    continue
                text = reader(os.path.join(HERE, "files", f))
                os.makedirs(folder, exist_ok=True)
                with open(os.path.join(folder, f[:-4] + ".txt"), "w", encoding="utf-8", newline="\n") as h:
                    h.write(text)
        except ImportError:
            print(name, "is not here")
