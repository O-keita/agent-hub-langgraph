import chromadb
from langchain_chroma import Chroma
from shared.embeddings import get_embeddings
from agents.rag_chatbot.config import CHROMA_PATH, TOP_K



def get_collection(company_id:str):
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(name=company_id)


def store_chunks(company_id: str, chunks: list) -> None:
    Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        collection_name=company_id,
        persist_directory=CHROMA_PATH,
    )


def get_retriever(company_id: str):
    vector_store = Chroma(
        collection_name=company_id,
        embedding_function=get_embeddings(),
        persist_directory=CHROMA_PATH,
    )
    return vector_store.as_retriever(search_kwargs={"k": TOP_K})
