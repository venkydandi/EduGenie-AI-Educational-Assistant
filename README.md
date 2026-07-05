# EduGenie AI - Intelligent Educational Assistant

EduGenie is a production-ready AI-powered educational web application designed to accelerate student learning. By integrating **Google Gemini** (for deep, structured cognitive reasoning) and a local **LaMini-Flan-T5 model** (for offline Natural Language Processing), EduGenie acts as an interactive study assistant, quiz generator, and personalized roadmap curator.

---

## Folder Structure

```
EduGenie/
├── app.py                  # Main entrypoint (FastAPI server initialization & HTML routing)
├── config.py               # Application configurations (loads env, handles directory setups)
├── requirements.txt        # Package dependencies
├── Dockerfile              # Docker container setup
├── .dockerignore           # Files ignored by Docker
├── .gitignore              # Files ignored by Git
├── .env.example            # Environment variables setup template
├── README.md               # User guide & documentation
├── api/                    # API sub-routers
│   ├── __init__.py
│   ├── chat.py             # Route: POST /api/ask
│   ├── explain.py          # Route: POST /api/explain
│   ├── quiz.py             # Route: POST /api/quiz
│   ├── summary.py          # Route: POST /api/summary
│   └── recommend.py        # Route: POST /api/recommend
├── models/                 # Pydantic schemas (validations)
│   ├── __init__.py
│   └── schemas.py
├── utils/                  # Helper classes & AI model orchestrations
│   ├── __init__.py
│   ├── gemini_service.py   # Cloud Gemini 1.5 integrations with backoff retry
│   └── local_t5_service.py # Local Hugging Face T5 loader & CPU/GPU pipelines
├── static/                 # Static content
│   ├── css/
│   │   └── style.css       # Premium glassmorphic styling, animations, and dark mode toggles
│   └── js/
│       ├── main.js         # Theme management, FAQs, and global utilities
│       ├── chat.js         # Chat updates, loading anims, copies, markdown downloads
│       ├── quiz.js         # Timers, MCQs options rendering, scores, and progress
│       ├── summary.js      # Input word counters, summary rendering, and keywords
│       ├── explain.js      # Explainer selections and accordion listings
│       └── recommend.js    # Syllabus recommendation display and learning roadmaps
├── templates/              # HTML layout elements (Jinja2)
│   ├── base.html           # Shared outer container shell (Navbar, Footer, Warning banners)
│   ├── index.html          # Hero page, statistics, FAQ listing, testimonials
│   ├── chat.html           # Dashboard view for AI chats
│   ├── explain.html        # Dashboard view for Concept Explanations
│   ├── quiz.html           # Dashboard view for MCQ Quiz play
│   ├── summary.html        # Dashboard view for Summarizations
│   └── recommend.html      # Dashboard view for Roadmap tracks
└── tests/                  # Tests
    └── test_api.py         # Unit tests checking routes and payload validations
```

---

## Installation & Setup Guide

### Prerequisites
- Python 3.10 or 3.11 installed
- Git installed
- Google Gemini API Key (Get a free key at [Google AI Studio](https://aistudio.google.com/))

### Step 1: Clone and Enter the Directory
```bash
git clone <repository_url>
cd EduGenie
```

### Step 2: Set Up Virtual Environment
On Windows:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```
*Note: If installing PyTorch for CPU takes too long, you can optionally pre-install a CPU-only version first using: `pip install torch --index-url https://download.pytorch.org/whl/cpu`.*

### Step 4: Configure Environment Variables
Copy the `.env.example` file to `.env`:
```bash
copy .env.example .env     # Windows
cp .env.example .env       # macOS/Linux
```
Open `.env` and fill in your Gemini API key:
```env
GEMINI_API_KEY=AIzaSy...
```

### Step 5: Start the Development Server
```bash
python app.py
```
Or start using Uvicorn directly:
```bash
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```
Open your browser and navigate to: **`http://localhost:8000`**

---

## Docker Support & Deployment

### Running Natively with Docker
1. Build the Docker Image:
   ```bash
   docker build -t edugenie-ai .
   ```
2. Run the Container (passing your Gemini Key as an env var):
   ```bash
   docker run -p 8000:8000 -e GEMINI_API_KEY="your_api_key_here" edugenie-ai
   ```

### Deploying to Production

#### Render or Railway
1. Push your code repository to a GitHub repository.
2. Link the repository to your Render/Railway dashboard.
3. Select **Python** as environment and set Build Command to `pip install -r requirements.txt`.
4. Set Start Command to `uvicorn app:app --host 0.0.0.0 --port $PORT`.
5. Add `GEMINI_API_KEY` under Environment Variables.

---

## API Documentation

EduGenie exposes JSON endpoints for integration:

### 1. `POST /api/ask`
Answers educational questions with structured output.
- **Request Body**:
  ```json
  {
    "question": "What is gravity?",
    "history": []
  }
  ```
- **Response**:
  ```json
  {
    "answer": "Direct answer...",
    "explanation": "Detailed explanation...",
    "example": "Real-world example...",
    "key_points": ["Point 1", "Point 2"]
  }
  ```

### 2. `POST /api/explain`
Explains concepts at Simple, Medium, or Advanced levels.
- **Request Body**:
  ```json
  {
    "concept": "Inflation",
    "level": "simple"
  }
  ```

### 3. `POST /api/quiz`
Generates educational MCQs.
- **Request Body**:
  ```json
  {
    "topic": "Photosynthesis",
    "count": 10,
    "use_local": false
  }
  ```

### 4. `POST /api/summary`
Summarizes notes.
- **Request Body**:
  ```json
  {
    "text": "Full text here...",
    "length": "medium",
    "format": "bullet_points",
    "use_local": false
  }
  ```

### 5. `POST /api/recommend`
Generates resource lists and learning timelines.
- **Request Body**:
  ```json
  {
    "topic": "Machine Learning",
    "level": "beginner"
  }
  ```

---

## Future Enhancements
- **Multi-user Authentication**: Individual logins and progress database sync (using PostgreSQL/SQLAlchemy).
- **Interactive Flashcards**: Auto-generate flashcards from pasted summaries.
- **PDF File Upload**: Summarize and quiz directly from PDF study guides using OCR.

---

## Contributing Guide
We welcome community contributions:
1. Fork this repository.
2. Create your feature branch (`git checkout -b feature/NewFeature`).
3. Commit your changes (`git commit -m 'Add new feature'`).
4. Push to branch (`git push origin feature/NewFeature`).
5. Open a Pull Request.

---

## License
Distributed under the **MIT License**. See `LICENSE` for details.
