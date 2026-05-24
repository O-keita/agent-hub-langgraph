from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from agents.rag_chatbot.api.routes.chat import router as chat_router
from agents.rag_chatbot.api.routes.ingest import router as ingest_router

STATIC_DIR = Path(__file__).parent.parent / "static"

app = FastAPI(
    title="RAG Chatbot API",
    description="Deploy a knowledge-base chatbot for any company. Ingest documents via /ingest, ask questions via /chat.",
    version="1.0.0",
)

app.include_router(chat_router)
app.include_router(ingest_router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok"}
