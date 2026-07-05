import logging
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from config import STATIC_DIR, TEMPLATES_DIR, HOST, PORT, GEMINI_API_KEY
from api import chat, explain, quiz, summary, recommend

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="EduGenie AI",
    description="Educational AI assistant platform powered by Gemini & LaMini-Flan-T5",
    version="1.0.0"
)

# Enable CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Include API sub-routers
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(explain.router, prefix="/api", tags=["explain"])
app.include_router(quiz.router, prefix="/api", tags=["quiz"])
app.include_router(summary.router, prefix="/api", tags=["summary"])
app.include_router(recommend.router, prefix="/api", tags=["recommend"])

# Helper function to get default template context
def get_base_context(request: Request) -> dict:
    return {
        "request": request,
        "gemini_configured": bool(GEMINI_API_KEY)
    }

# --- HTML Page Routes ---

@app.get("/", response_class=HTMLResponse)
async def read_home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context=get_base_context(request))

@app.get("/chat", response_class=HTMLResponse)
async def read_chat(request: Request):
    return templates.TemplateResponse(request=request, name="chat.html", context=get_base_context(request))

@app.get("/quiz", response_class=HTMLResponse)
async def read_quiz(request: Request):
    return templates.TemplateResponse(request=request, name="quiz.html", context=get_base_context(request))

@app.get("/summary", response_class=HTMLResponse)
async def read_summary(request: Request):
    return templates.TemplateResponse(request=request, name="summary.html", context=get_base_context(request))

@app.get("/explain", response_class=HTMLResponse)
async def read_explain(request: Request):
    return templates.TemplateResponse(request=request, name="explain.html", context=get_base_context(request))

@app.get("/recommend", response_class=HTMLResponse)
async def read_recommend(request: Request):
    return templates.TemplateResponse(request=request, name="recommend.html", context=get_base_context(request))

@app.get("/about", response_class=HTMLResponse)
async def read_about(request: Request):
    return templates.TemplateResponse(request=request, name="about.html", context=get_base_context(request))

@app.get("/contact", response_class=HTMLResponse)
async def read_contact(request: Request):
    return templates.TemplateResponse(request=request, name="contact.html", context=get_base_context(request))

# Startup event to warm up local model lazily
@app.on_event("startup")
async def startup_event():
    logger.info("Starting up EduGenie AI Backend...")
    # Lazy load HF T5 in the background
    import threading
    from utils.local_t5_service import load_t5_pipeline
    threading.Thread(target=load_t5_pipeline, daemon=True).start()

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Running EduGenie locally on http://{HOST}:{PORT}")
    uvicorn.run("app:app", host=HOST, port=PORT, reload=True)
