import logging
from fastapi import APIRouter, HTTPException
from models.schemas import QuizRequest, QuizResponse
from utils.gemini_service import get_quiz
from utils.local_t5_service import run_local_t5_quiz, is_t5_available

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/quiz", response_model=QuizResponse)
async def generate_quiz(request: QuizRequest):
    """Endpoint to generate educational quiz questions."""
    try:
        if not request.topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty.")
            
        # Try local model if requested
        if request.use_local:
            try:
                questions = run_local_t5_quiz(request.topic)
                return QuizResponse(topic=request.topic, questions=questions)
            except Exception as local_err:
                logger.warning(f"Local T5 quiz generation failed: {str(local_err)}. Falling back to Gemini.")
        
        # Default or fallback to Gemini
        response = get_quiz(request.topic, request.count)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
