"""Render a single PDF page to a 300 DPI PNG (useful for checking OCR input).

Usage:
    python -m tools.render_highres "3rd Sem/ARTS201/module 1.pdf" 5

The PDF path is resolved relative to CORPUS_DIR unless it is absolute.
"""

import argparse
from pathlib import Path

import pymupdf

from config import CORPUS_DIR, PROCESSED_DIR

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("pdf", help="PDF path (absolute, or relative to CORPUS_DIR)")
parser.add_argument("page", type=int, help="1-based page number")
parser.add_argument("--dpi", type=int, default=300)
args = parser.parse_args()

pdf_file = Path(args.pdf)
if not pdf_file.is_absolute():
    pdf_file = CORPUS_DIR / pdf_file
if not pdf_file.exists():
    raise SystemExit(f"PDF not found: {pdf_file}")

output_dir = PROCESSED_DIR / "highres_pages"
output_dir.mkdir(parents=True, exist_ok=True)
output_file = output_dir / f"{pdf_file.stem.replace(' ', '_')}_page_{args.page}_{args.dpi}dpi.png"

doc = pymupdf.open(pdf_file)
if not 1 <= args.page <= len(doc):
    raise SystemExit(f"Invalid page {args.page}; document has {len(doc)} pages.")

zoom = args.dpi / 72
pix = doc[args.page - 1].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
pix.save(output_file)

print("=" * 70)
print("HIGH-RES PDF PAGE")
print("=" * 70)
print(f"PDF:       {pdf_file}")
print(f"Page:      {args.page}")
print(f"Output:    {output_file}")
print(f"Size:      {pix.width} x {pix.height}")
print("=" * 70)
