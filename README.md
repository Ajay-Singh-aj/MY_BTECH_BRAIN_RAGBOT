# B.Tech Brain: Hybrid RAG over a Personal Academic Corpus

A retrieval-augmented generation (RAG) system that turns a large, messy collection of engineering course material (textbooks, lecture slides, scanned notes, assignments) into a question-answering assistant. Its answers are grounded in your own documents, with page-level source citations.

It handles native and scanned PDFs (with selective OCR), applies quality filtering and page-aware chunking, and combines **dense (FAISS + MiniLM) and sparse (TF-IDF) retrieval**. Google Gemini generates the answer.

```mermaid
flowchart LR
    A[PDF corpus] --> B[Profile & extract text]
    B --> C[OCR scanned pages<br/>Tesseract @ 300 DPI]
    C --> D[Quality filter<br/>clean corpus]
    D --> E[Page-aware chunking]
    E --> F[MiniLM embeddings<br/>FAISS index]
    E --> G[TF-IDF index]
    Q([Question]) --> H{Hybrid retrieval<br/>65% semantic + 35% keyword}
    F --> H
    G --> H
    H --> I[Top-K context] --> J[Gemini] --> K([Grounded answer + sources])
```

## Highlights

- **Built for real-world PDFs.** Native text is extracted with `pypdf`. Pages without usable text are rendered at 300 DPI and OCR'd with Tesseract. Native text is never overwritten by noisier OCR output.
- **Quality filtering.** Pages that are empty, too short, or mostly symbols are rejected before indexing, and the rejected pages are logged for inspection.
- **Page-aware chunking.** Chunks are about 800 words, split along paragraphs, with 100-word overlap. Each chunk spans at most 5 pages, so slide decks don't merge into one huge chunk.
- **Hybrid retrieval.** Semantic search catches paraphrases and TF-IDF (unigrams and bigrams) catches exact technical terms. Scores are normalised and fused, and duplicate chunks are filtered out.
- **Traceable answers.** Every answer cites `[SOURCE n]`, and the CLI shows the file, page range and semantic / keyword / hybrid scores for each retrieved chunk.
- **Local-first.** Documents are processed and indexed locally. Only the few retrieved chunks are sent to the LLM.

## Scale

Built and tested on a personal corpus covering four years of B.Tech coursework:

| Metric | Value |
|---|---|
| PDFs processed | 520 (32,519 pages) |
| Pages accepted after quality filtering | 31,057 |
| Accepted text | 57M+ characters |
| Chunks / FAISS vectors | 14,296 |
| Embedding model | `all-MiniLM-L6-v2` (384-d, normalised) |

## Quick start

**Requirements:** Python 3.10+, [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (only needed for scanned PDFs) and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/Ajay-Singh-aj/MY_BTECH_BRAIN_RAGBOT.git
cd MY_BTECH_BRAIN_RAGBOT

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
```

**1. Configure.** Copy the example environment file and fill it in:

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

| Variable | Purpose | Default |
|---|---|---|
| `GEMINI_API_KEY` | Gemini API key (required for chat) | — |
| `BTECH_CORPUS_DIR` | Folder containing your documents | `./corpus` |
| `BTECH_PROCESSED_DIR` | Where indexes and intermediate files go | `./processed` |
| `TESSERACT_CMD` | Path to `tesseract` if it isn't on `PATH` | — |
| `GEMINI_MODEL` / `EMBEDDING_MODEL` | Model overrides | see [`config.py`](config.py) |

**2. Add documents.** Put PDFs in `corpus/` (or the folder set in `BTECH_CORPUS_DIR`). Any folder structure works, for example:

```
corpus/
├── Sem 3/CHE221/...
├── Sem 5/ESO201/...
└── ...
```

**3. Build the indexes:**

```bash
python -m pipeline.run_all                  # all steps
python -m pipeline.run_all --from chunk     # re-run from a given step
```

**4. Chat:**

```bash
python rag_chat.py
```

```text
You > What is the first law of thermodynamics?

Searching your B.Tech knowledge base...
Generating answer...

=================================================================
ANSWER
=================================================================
The first law states that energy cannot be created or destroyed ... [SOURCE 1]

### Sources
1. Sem 3/CHE221/thermo_notes.pdf
   Pages: 1-3
   Hybrid: 0.9100 | Vector: 0.6033 | Keyword: 0.4200
```

*(Output format is shown with illustrative scores.)*

## Pipeline

Each step reads the previous step's output from `processed/`, so steps can be re-run on their own with `python -m pipeline.<module>`.

| Step | Module | Output |
|---|---|---|
| 1. Profile documents | `pipeline.profile_documents` | `document_profile.csv` |
| 2. Extract native text | `pipeline.extract_pdfs` | `pdf_pages.jsonl` |
| 3. OCR scanned pages | `pipeline.ocr_pdfs` | `ocr/pdf_pages_ocr.jsonl` |
| 4. Quality-filter | `pipeline.build_clean_corpus` | `clean/clean_pages.jsonl` |
| 5. Chunk | `pipeline.chunk_corpus` | `chunks/chunks.jsonl` |
| 6. Embed + FAISS | `pipeline.build_embeddings` | `embeddings/index.faiss` |
| 7. TF-IDF index | `pipeline.build_keyword_index` | `keyword_index/*.pkl` |

Retrieval settings (candidate pool size, final top-K, semantic/keyword weights, context budget) are constants at the top of [`rag_chat.py`](rag_chat.py).

## Inspection and debugging tools

| Command | Purpose |
|---|---|
| `python -m tools.test_retrieval` | Interactive semantic-search check, without the LLM |
| `python -m tools.validate_chunks` | Schema check for every chunk |
| `python -m tools.inspect_clean_corpus` | Corpus statistics and per-document distribution |
| `python -m tools.inspect_ocr` | OCR coverage and error summary |
| `python -m tools.inspect_document "<path>"` | Extracted text of a single document |
| `python -m tools.render_highres "<path>" <page>` | Render one page at 300 DPI to check OCR input |
| `python -m tools.inspect_courses` / `analyse_dataset` / `create_inventory` | Explore the raw corpus before processing |

## Project structure

```
├── rag_chat.py           # interactive hybrid-RAG chat (entry point)
├── config.py             # paths, models and environment settings
├── pipeline/             # ingestion: profile → extract → OCR → clean → chunk → index
├── tools/                # inspection, validation and debugging scripts
├── requirements.txt
└── .env.example
```

`corpus/` and `processed/` are git-ignored. The source material may include copyrighted textbooks, and every generated artifact can be rebuilt from the pipeline.

## Limitations

- Semantic and keyword scores are fused with fixed weights; there is no learned or cross-encoder reranker yet.
- Retrieval quality hasn't been measured against a benchmark (Recall@K, MRR) yet.
- OCR quality depends on scan quality; equations, tables and diagrams are not handled specially.
- The interface is a CLI with no conversation memory across turns.

## Roadmap

- [x] PDF extraction, selective OCR, quality filtering, page-aware chunking
- [x] Dense retrieval (MiniLM + FAISS) with Gemini answer generation
- [x] Hybrid dense + TF-IDF retrieval with candidate expansion and duplicate suppression
- [ ] Cross-encoder reranking and query expansion
- [ ] Evaluation set of 50–100 questions; Recall@K, Precision@K and MRR; tuning the fusion weights
- [ ] Conversation history and follow-up questions
- [ ] Web UI (Streamlit / Gradio) with page-level document navigation
- [ ] Course and semester filters; table-, equation- and diagram-aware extraction

## Privacy

All extraction, OCR, chunking and indexing happens on your machine. When you ask a question, only the top retrieved chunks and the question are sent to the Gemini API. Review your LLM provider's data policy before indexing sensitive material. Keep your API key in `.env`, which is git-ignored, and never in source code.

## Author

**Ajay Singh** · [GitHub @Ajay-Singh-aj](https://github.com/Ajay-Singh-aj)

## License

Released under the [MIT License](LICENSE).
