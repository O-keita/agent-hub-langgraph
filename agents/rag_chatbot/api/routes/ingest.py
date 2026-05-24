import shutil
import tempfile
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form
from agents.rag_chatbot.ingestion.pipeline import ingest

router = APIRouter()


@router.post("/ingest")
async def ingest_documents(
    company_id: str = Form(...),
    files: list[UploadFile] = File(...),
):
    sources = []

    with tempfile.TemporaryDirectory() as tmp_dir:
        for file in files:
            tmp_path = Path(tmp_dir) / file.filename
            with open(tmp_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            sources.append(str(tmp_path))

        result = ingest(company_id=company_id, sources=sources)

    return result
