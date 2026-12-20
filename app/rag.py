"""RAG core: vector store, retriever, prompt and LLM (from main.ipynb)."""
import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import OpenAIEmbeddings
from langchain_openrouter import ChatOpenRouter
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models

load_dotenv()

COLLECTION = os.getenv("COLLECTION_NAME", "helpdesk_kb")
COMPANY = os.getenv("COMPANY_NAME", "Zomato")

embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small"),
    openai_api_base="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


def get_client() -> QdrantClient:
    url = os.getenv("QDRANT_URL")
    return QdrantClient(url=url) if url else QdrantClient(path="qdrant_data")


def get_vector_store(client: QdrantClient) -> QdrantVectorStore:
    if not client.collection_exists(COLLECTION):
        size = len(embeddings.embed_query("probe"))
        client.create_collection(
            COLLECTION,
            vectors_config=models.VectorParams(size=size, distance=models.Distance.COSINE),
        )
    return QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)


llm = ChatOpenRouter(model=os.getenv("CHAT_MODEL", "deepseek/deepseek-chat"), temperature=0)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        f"""You are {COMPANY}'s friendly customer support assistant for a food delivery app.
Answer using only the context below. Keep replies short, warm and clear (2-5 sentences, or a few steps).

Rules:
- If the answer is not in the context, say you don't know and suggest Help > Chat with us in the app.
- Never invent policies, amounts, timelines or offers.
- You cannot see live order status or account details, so never claim to track or change an order.
  Tell the user which in-app option to use instead.
- Reply in the same language the user writes in.

Context:
{{context}}""",
    ),
    ("human", "{question}"),
])


def format_docs(docs) -> str:
    return "\n\n---\n\n".join(
        f"[{i}] {d.metadata.get('filename', 'unknown')}\n{d.page_content}"
        for i, d in enumerate(docs, start=1)
    )
