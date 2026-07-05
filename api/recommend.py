from fastapi import APIRouter, HTTPException
from models.schemas import RecommendRequest, RecommendResponse
from utils.gemini_service import get_recommendations

router = APIRouter()

@router.post("/recommend", response_model=RecommendResponse)
async def generate_recommendations(request: RecommendRequest):
    """Endpoint to generate study roadmaps and resources."""
    try:
        if not request.topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty.")
            
        valid_levels = ["beginner", "intermediate", "advanced"]
        if request.level.lower() not in valid_levels:
            raise HTTPException(status_code=400, detail=f"Level must be one of: {', '.join(valid_levels)}")
            
        response = get_recommendations(request.topic, request.level.lower())
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
