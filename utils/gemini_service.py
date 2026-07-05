import json
import logging
import time
import google.generativeai as genai
from config import GEMINI_API_KEY
from models.schemas import ChatResponse, ExplainResponse, QuizResponse, SummaryResponse, RecommendResponse, QuizQuestion, ResourceItem, RoadmapStep

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Gemini SDK
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY environment variable is not set. Gemini services will be unavailable.")

def call_gemini_with_retry(prompt: str, system_instruction: str = None, retries: int = 3, backoff: float = 2.0) -> str:
    """Calls Gemini API with retries and exponential backoff."""
    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key is not configured. Please set the GEMINI_API_KEY in your environment or .env file.")
    
    # Use gemini-1.5-pro or fall back to gemini-1.5-flash if needed
    model_name = "gemini-1.5-flash" # Use flash for speed, responsiveness, and cost-effectiveness
    
    for attempt in range(retries):
        try:
            generation_config = {
                "temperature": 0.7,
                "top_p": 0.95,
                "top_k": 64,
                "max_output_tokens": 8192,
                "response_mime_type": "application/json"
            }
            
            model = genai.GenerativeModel(
                model_name=model_name,
                generation_config=generation_config,
                system_instruction=system_instruction
            )
            
            logger.info(f"Calling Gemini API (Attempt {attempt + 1}/{retries})...")
            response = model.generate_content(prompt)
            
            if response and response.text:
                return response.text
            else:
                raise Exception("Empty response from Gemini API.")
                
        except Exception as e:
            logger.error(f"Error calling Gemini API: {str(e)}")
            if attempt == retries - 1:
                raise e
            time.sleep(backoff ** attempt)
            
    raise Exception("Failed to get response from Gemini API after retries.")

def get_chat_response(question: str, history: list = None) -> ChatResponse:
    """Generates structured educational question-answer response."""
    history_context = ""
    if history:
        history_context = "Previous chat history for context:\n"
        for msg in history[-5:]: # Keep last 5 messages
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_context += f"- {role.capitalize()}: {content}\n"
            
    system_instruction = (
        "You are EduGenie, a premium AI educational assistant. "
        "Answer the user's educational question thoroughly and clearly. "
        "You must return your response in JSON format matching this schema exactly:\n"
        "{\n"
        '  "answer": "A direct, clear, and concise answer to the question.",\n'
        '  "explanation": "A detailed, step-by-step educational explanation of the core concept.",\n'
        '  "example": "A concrete, relatable real-world example illustrating the answer.",\n'
        '  "key_points": ["Key takeaway point 1", "Key takeaway point 2", "Key takeaway point 3"]\n'
        "}"
    )
    
    prompt = f"{history_context}\nQuestion: {question}"
    
    try:
        response_text = call_gemini_with_retry(prompt, system_instruction=system_instruction)
        data = json.loads(response_text)
        return ChatResponse(**data)
    except Exception as e:
        logger.error(f"Failed to parse or fetch chat response: {str(e)}")
        # Provide fallback structure on failure
        return ChatResponse(
            answer=f"I encountered an error trying to process that: {str(e)}",
            explanation="This could be due to a missing or invalid Gemini API key or a temporary network failure. Please configure your .env file.",
            example="Example: GEMINI_API_KEY=AIzaSy...",
            key_points=["Ensure GEMINI_API_KEY is configured", "Verify internet connectivity", "Restart the server"]
        )

def get_concept_explanation(concept: str, level: str) -> ExplainResponse:
    """Explains a difficult concept with varying levels of complexity."""
    system_instruction = (
        f"You are a master educator explaining concepts at a '{level}' level of understanding. "
        "Simple level should be understandable by a child (using simple language, fun analogies). "
        "Medium level is suited for high school / undergraduate students. "
        "Advanced level is deep, comprehensive, and technically rigorous. "
        "You must return your response in JSON format matching this schema exactly:\n"
        "{\n"
        '  "concept": "The concept name",\n'
        '  "explanation": "The explanation customized for the chosen level.",\n'
        '  "examples": ["Real-life example 1", "Real-life example 2"],\n'
        '  "analogies": ["Analogy 1", "Analogy 2"]\n'
        "}"
    )
    
    prompt = f"Explain the concept of: {concept}"
    
    try:
        response_text = call_gemini_with_retry(prompt, system_instruction=system_instruction)
        data = json.loads(response_text)
        return ExplainResponse(**data)
    except Exception as e:
        logger.error(f"Failed to generate concept explanation: {str(e)}")
        return ExplainResponse(
            concept=concept,
            explanation=f"Error generating explanation: {str(e)}. Please check your backend setup.",
            examples=["Failed to load examples."],
            analogies=["Failed to load analogies."]
        )

def get_quiz(topic: str, count: int = 10) -> QuizResponse:
    """Generates an educational quiz with multiple choice questions."""
    system_instruction = (
        f"You are a professional educational assessment designer. "
        f"Generate a quiz with exactly {count} multiple choice questions (MCQs) on the topic. "
        "Each question must have exactly 4 choices, specify the correct answer (matching one option exactly), "
        "and provide a short, helpful explanation of why it is correct. "
        "You must return your response in JSON format matching this schema exactly:\n"
        "{\n"
        '  "topic": "The quiz topic",\n'
        '  "questions": [\n'
        "    {\n"
        '      "question": "Question text",\n'
        '      "options": ["Option A", "Option B", "Option C", "Option D"],\n'
        '      "correct_answer": "Option B",\n'
        '      "explanation": "Explanation of why Option B is correct."\n'
        "    }\n"
        "  ]\n"
        "}"
    )
    
    prompt = f"Create a quiz on: {topic}"
    
    try:
        response_text = call_gemini_with_retry(prompt, system_instruction=system_instruction)
        data = json.loads(response_text)
        return QuizResponse(**data)
    except Exception as e:
        logger.error(f"Failed to generate quiz: {str(e)}")
        # Return fallback quiz
        fallback_questions = [
            QuizQuestion(
                question=f"Which model generated this error fallback for the topic '{topic}'?",
                options=["GPT-4", "Gemini 1.5", "Local fallback server", "None of the above"],
                correct_answer="Local fallback server",
                explanation="The Gemini API key is missing or failed, so the local server returned this explanation."
            )
        ]
        return QuizResponse(topic=topic, questions=fallback_questions)

def get_summary(text: str, length: str, format_type: str) -> SummaryResponse:
    """Summarizes educational texts, notes, or articles."""
    length_instruction = "short (1-2 sentences)" if length == "short" else "medium (1-2 cohesive paragraphs)"
    format_instruction = "paragraphs" if format_type == "paragraph" else "bullet points"
    
    system_instruction = (
        f"You are a study assistant that summarizes text. Summarize the text to be {length_instruction} and format it as {format_instruction}. "
        "Identify key takeaways, bullet points, and core keywords. "
        "You must return your response in JSON format matching this schema exactly:\n"
        "{\n"
        '  "summary": "The main summary text.",\n'
        '  "bullet_points": ["Bullet point 1", "Bullet point 2", "Bullet point 3"],\n'
        '  "keywords": ["keyword1", "keyword2", "keyword3"]\n'
        "}"
    )
    
    prompt = f"Summarize the following text:\n\n{text}"
    
    try:
        response_text = call_gemini_with_retry(prompt, system_instruction=system_instruction)
        data = json.loads(response_text)
        return SummaryResponse(**data)
    except Exception as e:
        logger.error(f"Failed to generate summary: {str(e)}")
        return SummaryResponse(
            summary=f"Failed to generate summary: {str(e)}",
            bullet_points=["Could not extract bullet points."],
            keywords=["error"]
        )

def get_recommendations(topic: str, level: str) -> RecommendResponse:
    """Generates books, courses, practice, and step-by-step roadmap timeline."""
    system_instruction = (
        f"You are a curriculum designer. Create a personalized learning recommendations roadmap and resource guide "
        f"for a '{level}' student studying '{topic}'. "
        "Provide 3 resource items (a Book, a Course, and a Practice platform) and a 4-step learning roadmap. "
        "You must return your response in JSON format matching this schema exactly:\n"
        "{\n"
        '  "topic": "The study topic",\n'
        '  "level": "The student level",\n'
        '  "resources": [\n'
        "    {\n"
        '      "title": "Resource name",\n'
        '      "type": "Book / Course / Practice",\n'
        '      "url": "Search query or recommendation link",\n'
        '      "time_estimate": "Estimated time (e.g. 5 weeks, 2 hours/day)"\n'
        "    }\n"
        "  ],\n"
        '  "roadmap": [\n'
        "    {\n"
        '      "step_number": 1,\n'
        '      "title": "Subtopic title",\n'
        '      "description": "Short explanation of what to learn here",\n'
        '      "estimated_hours": 10\n'
        "    }\n"
        "  ]\n"
        "}"
    )
    
    prompt = f"Design a learning recommendations curriculum for: {topic}"
    
    try:
        response_text = call_gemini_with_retry(prompt, system_instruction=system_instruction)
        data = json.loads(response_text)
        return RecommendResponse(**data)
    except Exception as e:
        logger.error(f"Failed to generate recommendations: {str(e)}")
        return RecommendResponse(
            topic=topic,
            level=level,
            resources=[
                ResourceItem(
                    title=f"Learning {topic} Guide",
                    type="Book",
                    url="https://books.google.com",
                    time_estimate="Varies"
                )
            ],
            roadmap=[
                RoadmapStep(
                    step_number=1,
                    title="Introduction",
                    description="Configure Gemini API keys to load dynamic roadmaps.",
                    estimated_hours=1
                )
            ]
        )
