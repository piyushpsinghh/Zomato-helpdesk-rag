<div align="center">

# 🍽️ Zomato Helpdesk RAG

**Ask questions. Get answers grounded in your documents, with sources.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-DC244C?style=for-the-badge&logo=qdrant&logoColor=white)
![OpenRouter](https://img.shields.io/badge/OpenRouter-6467F2?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-optional-2496ED?style=for-the-badge&logo=docker&logoColor=white)

<img src="docs/screenshots/01.png" alt="Zomato Helpdesk RAG chat UI" width="850">

</div>

> **Unofficial portfolio project for learning purposes.** Not affiliated with, endorsed by, or connected to Zomato or any other organization. The assistant can make mistakes and cannot access live orders.

---

## 📑 Contents

[Overview](#-overview) · [Screenshots](#-screenshots) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [Usage](#-usage) · [API](#-api) · [Config](#-configuration) · [Structure](#-project-structure) · [Troubleshooting](#-troubleshooting) · [Roadmap](#-roadmap)

---

## 🎯 Overview

A retrieval-augmented helpdesk chatbot. It answers **only from your own documents**, streams the reply, and shows the sources it used. If nothing relevant is found, it says the information isn't available instead of inventing an answer.

| 🧠 Grounded | 📚 Cited | ⚡ Streaming | 🔁 Re-runnable |
|:---:|:---:|:---:|:---:|
| Answers come from retrieved context, not model memory | Every reply lists its source passages | Tokens appear as they are generated | Stable chunk IDs, no duplicates on re-index |

| 📄 Formats | 🔍 OCR | 🗄️ Vector store | 🖥️ Frontend |
|:---:|:---:|:---:|:---:|
| PDF · DOCX · CSV · JSON · HTML · MD · TXT · PY | Auto for scanned PDFs | Local Qdrant or Docker server | Vanilla JS, light and dark themes |

---

## 👥 Who It's For

The helpdesk is built for three types of end users, all served from the same chat interface:

| User | Example questions |
|---|---|
| 🍕 **Customers** | Where is my order? How do I request a refund for a missing item? What does Zomato Gold include? |
| 🧑‍💼 **Employees** | What is the internal policy for escalating a complaint? Where do I find the support guidelines? |
| 🏪 **Restaurant owners** | How do payouts work? How do I handle a disputed order? |

Each answer is drawn only from the documents in `knowledge/`, so the quality of the helpdesk depends on what you index for each audience.

---

## 📸 Screenshots

| Landing screen | Chat with cited sources |
|:---:|:---:|
| <img src="docs/screenshots/01.png" alt="Landing screen" width="420"> | <img src="docs/screenshots/02.png" alt="Answer with sources" width="420"> |

| Dark mode | Quick-action topics |
|:---:|:---:|
| <img src="docs/screenshots/03.png" alt="Dark mode" width="420"> | <img src="docs/screenshots/04.png" alt="Quick-action topics" width="420"> |

<div align="center">
<img src="docs/screenshots/05.png" alt="Additional view" width="600">
</div>

**What you see in the UI:** quick-action chips (track my order, request a refund, payment issues, Zomato Gold, membership help), a streaming answer, the source document under every reply, and a built-in notice that the assistant can make mistakes.

---

## 🏗️ Architecture

### Chat flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Chat UI
    participant API as FastAPI
    participant VS as Qdrant
    participant LLM as LLM (OpenRouter)

    User->>UI: Ask a question
    UI->>API: POST /api/chat
    API->>VS: Embed query, search top-4
    VS-->>API: Relevant chunks
    API->>LLM: Prompt + retrieved context
    LLM-->>API: Token stream
    API-->>UI: Streamed answer + sources
    UI-->>User: Answer with citations
```

### Ingestion pipeline

```mermaid
flowchart LR
    A[📁 knowledge/] --> B[Loader<br/>per file type]
    B --> C{Scanned PDF?}
    C -->|yes| D[OCR]
    C -->|no| E[Chunk<br/>per file type]
    D --> E
    E --> F[Embed]
    F --> G[(Qdrant<br/>stable IDs)]
```

### System overview

```mermaid
flowchart TB
    subgraph Client
        UI[Chat UI<br/>static/index.html]
    end
    subgraph Backend
        API[app/main.py<br/>FastAPI]
        RAG[app/rag.py<br/>Retrieval + Prompt]
        LOAD[app/loaders.py]
        ING[ingest.py]
    end
    subgraph Storage
        Q[(Qdrant)]
        KB[knowledge/]
    end
    subgraph External
        OR[OpenRouter<br/>Embeddings + LLM]
    end

    UI <--> API
    API --> RAG
    RAG <--> Q
    RAG <--> OR
    KB --> ING
    ING --> LOAD
    ING --> OR
    ING --> Q
```

---

## 🧰 Tech Stack

| Layer | Tools |
|---|---|
| Orchestration | LangChain |
| Vector DB | Qdrant |
| Models | OpenRouter (embeddings + LLM) |
| Backend | FastAPI · Uvicorn |
| Frontend | HTML · CSS · JavaScript |
| OCR | Tesseract · Poppler |

---

## 🚀 Quick Start

**Requirements:** Python 3.10+ · [OpenRouter API key](https://openrouter.ai)

```bash
git clone https://github.com/piyushpsinghh/Zomato-helpdesk-rag.git
cd Zomato-helpdesk-rag

python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                 # add your OPENROUTER_API_KEY

python ingest.py                     # index ./knowledge
uvicorn app.main:app --reload        # open http://127.0.0.1:8000
```

---

## 💡 Usage

```mermaid
flowchart LR
    A[Add files to<br/>knowledge/] --> B[python ingest.py] --> C[Ask in the<br/>chat UI]
```

**Supported files:** `.pdf` `.docx` `.csv` `.json` `.html` `.md` `.txt` `.py`

<details>
<summary><b>Run Qdrant as a server (avoids the one-process lock)</b></summary>

The default local store (`./qdrant_data`) allows one process at a time, so stop the app before running `ingest.py`. To avoid this:

```bash
docker run -p 6333:6333 qdrant/qdrant
```

```env
QDRANT_URL=http://localhost:6333
```
</details>

<details>
<summary><b>Enable OCR for scanned PDFs</b></summary>

| OS | Command |
|---|---|
| Ubuntu / Debian | `sudo apt install tesseract-ocr poppler-utils` |
| macOS | `brew install tesseract poppler` |
| Windows | Install Tesseract + Poppler, add both to `PATH` |

Without OCR tools, scanned PDFs are skipped with a warning.
</details>

---

## 🔌 API

**`POST /api/chat`**: streams a grounded answer (top-4 chunks retrieved).

```bash
curl -N -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I request a refund for a missing item?"}'
```

Interactive docs: **http://127.0.0.1:8000/docs**

---

## ⚙️ Configuration

| Variable | Required | Purpose |
|---|:---:|---|
| `OPENROUTER_API_KEY` | ✅ | Embeddings and LLM access |
| `QDRANT_URL` | ➖ | Use a Qdrant server instead of local storage |

> 🔒 Never commit `.env`.

---

## 📂 Project Structure

```
Zomato-helpdesk-rag/
├── app/
│   ├── main.py            FastAPI app, streaming /api/chat
│   ├── rag.py             Embeddings, vector store, prompt, LLM
│   └── loaders.py         One loader per file type
├── docs/screenshots/      UI screenshots used in this README
├── knowledge/             Source documents
├── notebooks/main.ipynb   Original exploration notebook
├── static/index.html      Chat UI
├── ingest.py              Chunk → embed → upsert
├── requirements.txt
└── .env.example
```

---

## 🛠️ Troubleshooting

| Symptom | Fix |
|---|---|
| Qdrant "already accessed by another instance" | Stop the server before `ingest.py`, or use Docker Qdrant |
| `401` from OpenRouter | Check `OPENROUTER_API_KEY` in `.env` |
| "Information not available" answers | Add the document to `knowledge/` and re-run `ingest.py` |
| Scanned PDF skipped | Install Tesseract and Poppler, add to `PATH` |
| `ModuleNotFoundError` | Activate the venv, run `pip install -r requirements.txt` |

---

## 🗺️ Roadmap

| Status | Feature |
|:---:|---|
| ✅ | Streaming chat with source citations |
| ✅ | Multi-format ingestion with OCR fallback |
| ✅ | Idempotent indexing |
| ✅ | Light and dark themes |
| 🔲 | Conversation memory with follow-up rewriting |
| 🔲 | Metadata filters in the UI |
| 🔲 | Docker Compose (app + Qdrant) |
| 🔲 | Retrieval evaluation set |
| 🔲 | Hybrid search with re-ranking |

---

<div align="center">

**Piyush Pratap Singh** · Data Analyst · Gurugram, India
[![GitHub](https://img.shields.io/badge/GitHub-piyushpsinghh-181717?logo=github)](https://github.com/piyushpsinghh)

</div>
