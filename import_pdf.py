import csv
import re
from pathlib import Path

import typer
from pdf2image import convert_from_path
from pytesseract import image_to_string

app = typer.Typer(help="Extract serial/name pairs from a PDF voter roll into CSV.")

DIGIT_TRANSLATION = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
LINE_PATTERN = re.compile(r"^\s*([\d\-]+)\s+(.+)$")


def extract_pdf(
    pdf_path: Path,
    output_csv: Path,
    dpi: int = 300,
    lang: str = "ara",
    first_page: int | None = None,
    max_pages: int | None = None,
):
    """Convert PDF pages to text and extract serial/name rows."""
    kwargs = {"dpi": dpi}
    if first_page:
        kwargs["first_page"] = first_page
        if max_pages:
            kwargs["last_page"] = first_page + max_pages - 1
    elif max_pages:
        kwargs["last_page"] = max_pages

    pages = convert_from_path(pdf_path, thread_count=2, **kwargs)
    rows = []
    for page in pages:
        text = image_to_string(page, lang=lang)
        for line in text.splitlines():
            translated = line.strip().translate(DIGIT_TRANSLATION)
            if not translated:
                continue
            match = LINE_PATTERN.match(translated)
            if not match:
                continue
            serial, full_name = match.group(1), match.group(2).strip()
            serial_clean = re.sub(r"[^\d]", "", serial)
            if not serial_clean or not full_name:
                continue
            rows.append((serial_clean, full_name))

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerows(rows)
    return len(rows)


@app.command()
def main(
    pdf: Path = typer.Argument(..., help="Input PDF"),
    output: Path = typer.Option(..., "-o", "--output", help="Output CSV path"),
    dpi: int = typer.Option(300, help="Render DPI for pdf2image"),
    first_page: int = typer.Option(None, "--first-page", help="Page number to start from"),
    max_pages: int = typer.Option(None, "--max-pages", help="Maximum pages to process"),
):
    """Render PDF pages, OCR with Tesseract (Arabic), and write CSV."""
    try:
        count = extract_pdf(pdf, output, dpi=dpi, first_page=first_page, max_pages=max_pages)
        typer.echo(f"Wrote {count} rows to {output}")
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()
