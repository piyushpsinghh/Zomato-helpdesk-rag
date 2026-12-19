<<<<<<< HEAD
# Help-desk RAG Chatbot

A retrieval-augmented chatbot that answers questions strictly from your own documents (PDFs, Markdown, text).
Built from my learning notebook (`notebooks/main.ipynb`) and turned into a working web app.

**Stack:** LangChain · Qdrant · OpenRouter (embeddings + LLM) · FastAPI · vanilla JS chat UI with streaming and source citations.

## How it works

```
knowledge/ ──ingest.py──▶ chunk ─▶ embed ─▶ Qdrant
                                              │
browser ──▶ POST /api/chat ─▶ retrieve top-4 ─┘─▶ prompt ─▶ LLM ─▶ streamed answer + sources
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # add your OPENROUTER_API_KEY

python ingest.py                                       # index everything in ./knowledge
uvicorn app.main:app --reload                          # open http://127.0.0.1:8000
```

Add your own files under `knowledge/` (supported: `.pdf`, `.docx`, `.csv`, `.json`, `.html`, `.md`, `.txt`, `.py`) and re-run `python ingest.py`
(stable chunk IDs mean re-runs don't create duplicates).

> With the default local vector store (`./qdrant_data`), stop the server before running `ingest.py`.
> To avoid that, run Qdrant in Docker and set `QDRANT_URL=http://localhost:6333` in `.env`.

### Scanned PDFs
PDFs with no text layer are OCR'd automatically. This needs the system packages `tesseract-ocr` and `poppler-utils`
(Windows: install Tesseract and Poppler and add them to PATH). If OCR isn't available the file is skipped with a warning.

## Project layout

| Path | Purpose |
|---|---|
| `app/rag.py` | Embeddings, vector store, prompt, LLM |
| `app/main.py` | FastAPI app, streaming `/api/chat` endpoint |
| `app/loaders.py` | One loader per file type |
| `ingest.py` | Chunk (per file type) → embed → upsert |
| `static/index.html` | Chat UI |
| `notebooks/main.ipynb` | Original exploration notebook |

## Roadmap ideas
- Conversation memory (rewrite follow-up questions before retrieval)
- Metadata filters in the UI (e.g. by `area`)
- Docker Compose for app + Qdrant
- Evaluation set for retrieval quality
=======
# Zomato-helpdesk-rag
AI helpdesk assistant for Zomato using Retrieval-Augmented Generation (RAG) with LLM and vector searc
>>>>>>> c24d9904045e782a33b03c1e53f052f9bb816ce4
