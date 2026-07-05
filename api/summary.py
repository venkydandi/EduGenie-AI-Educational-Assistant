import logging
from fastapi import APIRouter, HTTPException
from models.schemas import SummaryRequest, SummaryResponse
from utils.gemini_service import get_summary
from utils.local_t5_service import run_local_t5_summary

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/summary", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """Endpoint to summarize text notes."""
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty.")
            
        # Try local model if requested
        if request.use_local:
            try:
                summary_text = run_local_t5_summary(request.text, request.length)
                # Split sentences for bullets
                bullets = [s.strip() + "." for s in summary_text.split(".") if len(s.strip()) > 8]
                if not bullets:
                    bullets = [summary_text]
                
                # Simple keyword extractor (words > 5 characters, excluding basic duplicates)
                words = [w.strip(".,;:!?\"'()").lower() for w in request.text.split()]
                common_stopwords = {"should", "would", "could", "about", "their", "there", "these", "those"}
                keywords = []
                for w in words:
                    if len(w) > 5 and w not in common_stopwords and w not in keywords:
                        keywords.append(w)
                    if len(keywords) >= 6:
                        break
                        
                return SummaryResponse(
                    summary=summary_text,
                    bullet_points=bullets,
                    keywords=keywords or ["education", "summary"]
                )
            except Exception as local_err:
                logger.warning(f"Local T5 summarization failed: {str(local_err)}. Falling back to Gemini.")
                
        # Default or fallback to Gemini
        response = get_summary(request.text, request.length, request.format)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
