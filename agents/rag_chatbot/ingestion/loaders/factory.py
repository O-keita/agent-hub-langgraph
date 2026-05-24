from pathlib import Path
from agents.rag_chatbot.ingestion.loaders.pdf import load_pdf
from agents.rag_chatbot.ingestion.loaders.docx import load_docx
from agents.rag_chatbot.ingestion.loaders.txt import load_txt
from agents.rag_chatbot.ingestion.loaders.web import load_web
from agents.rag_chatbot.ingestion.loaders.markdown import load_markdown

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def load_document(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        return load_web(source)

    ext = Path(source).suffix.lower()

    if ext == ".pdf":
        return load_pdf(source)
    elif ext == ".docx":
        return load_docx(source)
    elif ext == ".txt":
        return load_txt(source)
    elif ext == ".md":
        return load_markdown(source)
    else:
        raise ValueError(
            f"Unsupported file type '{ext}'. "
            f"Supported types: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
