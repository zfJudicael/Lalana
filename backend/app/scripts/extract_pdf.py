"""Convert a PDF into a Markdown file.

Usage: python app/scripts/extract_pdf.py app/data/raw/Loi-n2017-002_Code-de-la-route-à-Madagascar.pdf
"""
import sys
from pathlib import Path

import pymupdf4llm


def main(pdf_path: str) -> None:
    pdf = Path(pdf_path)
    output = Path("app/data/test") / f"{pdf.stem}.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(pymupdf4llm.to_markdown(str(pdf)), encoding="utf-8")
    print(f"Written: {output}")


if __name__ == "__main__":
    main(sys.argv[1])