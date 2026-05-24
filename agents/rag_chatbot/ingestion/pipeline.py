from langchain_text_splitters import RecursiveCharacterTextSplitter
from agents.rag_chatbot.ingestion.loaders.factory import load_document
from agents.rag_chatbot.tools.vector_store import store_chunks
from agents.rag_chatbot.config import CHUNK_SIZE, CHUNK_OVERLAP


def ingest(company_id: str, sources: list[str]) -> dict:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    all_chunks = []
    errors = []

    for source in sources:
        try:
            documents = load_document(source)
            chunks = splitter.split_documents(documents)
            all_chunks.extend(chunks)
        except Exception as e:
            errors.append({"source": source, "error": str(e)})

    if all_chunks:
        store_chunks(company_id, all_chunks)

    return {
        "company_id": company_id,
        "chunks_stored": len(all_chunks),
        "sources_processed": len(sources) - len(errors),
        "errors": errors,
    }
