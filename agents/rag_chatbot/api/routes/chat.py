from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agents.rag_chatbot.retrieval.chain import ask

router = APIRouter()


class ChatRequest(BaseModel):
    company_id: str
    question: str
    session_id: str
    history: list[dict] = []


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    session_id: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    result = ask(
        company_id=request.company_id,
        question=request.question,
        history=request.history,
    )

    return ChatResponse(
        answer=result["answer"],
        sources=result["sources"],
        session_id=request.session_id,
    )
