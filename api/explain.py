from fastapi import APIRouter, HTTPException
from models.schemas import ExplainRequest, ExplainResponse
from utils.gemini_service import get_concept_explanation

router = APIRouter()

@router.post("/explain", response_model=ExplainResponse)
async def explain_concept(request: ExplainRequest):
    """Endpoint to explain educational concepts at different learning levels."""
    try:
        if not request.concept.strip():
            raise HTTPException(status_code=400, detail="Concept cannot be empty.")
            
        valid_levels = ["simple", "medium", "advanced"]
        if request.level.lower() not in valid_levels:
            raise HTTPException(status_code=400, detail=f"Level must be one of: {', '.join(valid_levels)}")
            
        response = get_concept_explanation(request.concept, request.level.lower())
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
