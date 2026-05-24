from pathlib import Path
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from agents.rag_chatbot.retrieval.retriever import retrieve
from shared.llm import get_llm

PROMPT = (Path(__file__).parent.parent / "prompts" / "answer.txt").read_text()


def ask(company_id: str, question: str, history: list[dict]) -> dict:
    llm = get_llm()

    chunks = retrieve(company_id, question)

    context = "\n\n".join(
        f"[Source: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
        for doc in chunks
    )

    messages = [SystemMessage(content=PROMPT.format(context=context))]

    for turn in history:
        if turn["role"] == "user":
            messages.append(HumanMessage(content=turn["content"]))
        elif turn["role"] == "assistant":
            messages.append(AIMessage(content=turn["content"]))

    messages.append(HumanMessage(content=question))

    response = llm.invoke(messages)

    sources = list({
        doc.metadata.get("source", "unknown")
        for doc in chunks
    })

    return {
        "answer": response.content,
        "sources": sources,
    }
