"""Run the full ingestion pipeline, from raw documents to search indexes.

Usage:
    python -m pipeline.run_all                 # every step
    python -m pipeline.run_all --from chunk    # resume from a given step
"""

import argparse
import runpy
import time

STEPS = [
    ("profile", "pipeline.profile_documents", "Profile PDFs in the corpus"),
    ("extract", "pipeline.extract_pdfs", "Extract native PDF text"),
    ("ocr", "pipeline.ocr_pdfs", "OCR scanned / image-only pages"),
    ("clean", "pipeline.build_clean_corpus", "Quality-filter into a clean corpus"),
    ("chunk", "pipeline.chunk_corpus", "Split into page-aware chunks"),
    ("embed", "pipeline.build_embeddings", "Embed chunks and build the FAISS index"),
    ("keyword", "pipeline.build_keyword_index", "Build the TF-IDF keyword index"),
]


def main() -> None:
    names = [name for name, _, _ in STEPS]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="start", choices=names, default=names[0], help="step to start from")
    args = parser.parse_args()

    for name, module, description in STEPS[names.index(args.start):]:
        print(f"\n{'#' * 70}\n>>> Step '{name}': {description}\n{'#' * 70}")
        start = time.time()
        runpy.run_module(module, run_name="__main__")
        print(f">>> Step '{name}' finished in {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
