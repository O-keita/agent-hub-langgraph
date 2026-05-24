from agents.rag_chatbot.tools.vector_store import get_retriever


def retrieve(company_id: str, question: str) -> list:
    retriever = get_retriever(company_id)
    return retriever.invoke(question)
