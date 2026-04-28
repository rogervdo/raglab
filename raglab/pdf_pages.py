"""Export a PDF to per-page .txt files (1.txt, 2.txt, …) for `load_pages()` in the ingest notebook."""

from __future__ import annotations

import argparse
from pathlib import Path


def pdf_to_page_txts(pdf_path: Path, out_dir: Path) -> int:
    import fitz

    pdf_path = pdf_path.resolve()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)
    try:
        n = len(doc)
        for i in range(n):
            page = doc.load_page(i)
            text = (page.get_text("text") or "").strip()
            (out_dir / f"{i + 1}.txt").write_text(text if text else "\n", encoding="utf-8")
        return n
    finally:
        doc.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="PDF → one .txt per page for raglab ingest (numeric filenames only)."
    )
    parser.add_argument("pdf", type=Path, help="Input PDF path")
    parser.add_argument(
        "out_dir",
        type=Path,
        help="Output directory (e.g. data/my_document)",
    )
    args = parser.parse_args()
    count = pdf_to_page_txts(args.pdf, args.out_dir)
    print(f"Wrote {count} page file(s) to {args.out_dir.resolve()}")


if __name__ == "__main__":
    main()
