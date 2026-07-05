from fastapi import APIRouter, HTTPException
from models.schemas import ChatRequest, ChatResponse
from utils.gemini_service import get_chat_response

router = APIRouter()

@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """Endpoint to answer educational questions with detailed responses."""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
        response = get_chat_response(request.question, request.history)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
