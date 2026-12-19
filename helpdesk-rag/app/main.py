"""FastAPI server: serves the chat UI and a streaming /api/chat endpoint."""
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import rag

STATIC = Path(__file__).resolve().parent.parent / "static"
state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = rag.get_client()
    store = rag.get_vector_store(client)
    state["retriever"] = store.as_retriever(search_kwargs={"k": 4})
    yield
    client.close()


app = FastAPI(title="Help-desk RAG chatbot", lifespan=lifespan)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


def event(kind: str, data) -> str:
    return json.dumps({"type": kind, "data": data}) + "\n"


@app.post("/api/chat")
def chat(req: ChatRequest):
    def generate():
        try:
            docs = state["retriever"].invoke(req.question)
            sources = [
                {
                    "filename": d.metadata.get("filename") or Path(d.metadata.get("source", "unknown")).name,
                    "page": d.metadata.get("page"),
                    "snippet": d.page_content[:200],
                }
                for d in docs
            ]
            yield event("sources", sources)
            messages = rag.prompt.invoke(
                {"context": rag.format_docs(docs), "question": req.question}
            )
            for chunk in rag.llm.stream(messages):
                if chunk.content:
                    yield event("token", chunk.content)
            yield event("done", None)
        except Exception as exc:  # surface errors to the UI instead of hanging
            yield event("error", str(exc))

    return StreamingResponse(generate(), media_type="application/x-ndjson")


@app.get("/api/config")
def config():
    return {
        "brand": rag.COMPANY,
        "tagline": os.getenv("BRAND_TAGLINE", "Food delivery support"),
    }


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
