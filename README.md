# Commonplace - Personal Knowledge Management for Scientific Papers

A locally-run personal knowledge management tool for gathering, annotating, and citing scientific papers during a Master's thesis.

## What It Does

Instead of manually copying quotes and hunting for page numbers, you write your own paraphrase of a passage — as you naturally would when reading — and the system finds the exact original text, formats a precise APA citation, and stores your personal annotation alongside it.

Over time this builds a searchable, topic-organised knowledge base that exports to clean Markdown on demand.

## Core Workflow

1. Upload a scientific PDF
2. Write a paraphrased passage referencing content in the paper
3. System semantically finds the matching source passage with page number
4. Confirm the match (or pick from alternatives if confidence is low)
5. Add a personal thought (optional)
6. System suggests a topic heading from existing topics or proposes a new one
7. Entry stored: exact quote + page ref + APA citation + thought + topic
8. Export all entries under a topic as a structured `.md` file

## Output Format

```md
# [Topic Title]

## [Author, Year — Paper Title]

> "Exact passage from paper, p.X"

_Thought: [your personal annotation]_

---

## References

- Vaswani, A., et al. (2017). Attention is all you need. NeurIPS.
```

## Tech Stack

| Layer             | Tool                                       |
| ----------------- | ------------------------------------------ |
| PDF Extraction    | Docling                                    |
| Embeddings        | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector Store      | ChromaDB (local)                           |
| Metadata + Quotes | SQLite via SQLAlchemy                      |
| LLM               | Claude API (`claude-sonnet-4-6`)           |
| Backend           | FastAPI                                    |
| Frontend          | Streamlit                                  |
| Output            | Markdown (`.md`)                           |

## Project Structure

```
commonplace/
├── backend/
│   ├── ingestion/
│   │   ├── extractor.py       # Docling extraction
│   │   ├── chunker.py         # Section-aware chunking
│   │   ├── embedder.py        # Embedding + ChromaDB storage
│   │   └── run_ingest.py      # CLI entry point
│   ├── retrieval/
│   ├── synthesis/
│   ├── storage/
│   │   ├── database.py        # SQLAlchemy engine + session factory
│   │   └── models.py          # ORM models
│   ├── api/
│   │   └── routes.py
│   └── main.py
├── frontend/
│   └── app.py                 # Streamlit UI
├── data/
│   ├── pdfs/                  # PDF originals at data/pdfs/{paper_id}.pdf
│   ├── extracted/             # Docling JSON output
│   └── db/                    # SQLite + ChromaDB
├── outputs/                   # Exported .md files
├── .env                       # ANTHROPIC_API_KEY
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone and create environment

```bash
# 1. Install uv (once, globally)
pip install uv

# 2. Create virtual environment
uv venv .venv

# 3. Activate
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows

# 4. Install dependencies
uv pip install -r requirements.txt
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> First run takes 5–10 minutes — sentence-transformers downloads the embedding model (~90 MB) to `~/.cache/huggingface/`.

### 3. Configure API key

```bash
cp .env.example .env
# Add your Anthropic API key to .env:
# ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Initialise the database

```bash
python backend/storage/database.py
# Creates data/db/papers.db with all tables
```

### 5. Verify setup

```bash
python -c "import docling; import chromadb; import sentence_transformers; import anthropic; print('All OK')"
```

## Running the Ingest Pipeline

```bash
python backend/ingestion/run_ingest.py --pdf data/pdfs/your_paper.pdf
```

Expected output:

```
✓ Extracted 42 sections, 8432 tokens
✓ Created 31 chunks with page metadata
✓ Embedded and stored 31 chunks in ChromaDB
✓ Paper metadata written to SQLite: "Attention Is All You Need" (Vaswani et al., 2017)

Running acceptance test query: "attention mechanism focus on relevant parts"
→ Top match: Section "3.2 Attention", p.3, score: 0.87
```

## Running the UI

```bash
streamlit run frontend/app.py
```

## Requirements

- Python 3.10+
- Internet access for Claude API calls (all data stored locally)
- Digital-native PDFs only — no OCR support in MVP
