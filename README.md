# OmniSense (Gemini 3 Hackathon)

Ambient AI agent: a Cognitive Second Brain. Backend: FastAPI. Frontend: Streamlit.

## Prerequisites
- Python 3.10+
- Google API key for Gemini set as environment variable `GEMINI_API_KEY`
- Optional: set `GEMINI_MODEL` (default: `gemini-3.0-pro`)

## Setup

### 1) Backend
```
python -m venv .venv
.venv\\Scripts\\activate
pip install -r backend/requirements.txt
set GEMINI_API_KEY=YOUR_KEY_HERE
# optional
set GEMINI_MODEL=gemini-3.0-pro
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Health check: http://127.0.0.1:8000/health

### 2) Frontend
Open a new terminal (with same venv or another):
```
.venv\\Scripts\\activate
pip install -r frontend/requirements.txt
set OMNISENSE_BACKEND_URL=http://127.0.0.1:8000
streamlit run frontend/app.py
```

## Test Flow
1. Start backend (FastAPI) on port 8000.
2. Start frontend (Streamlit) on port 8501.
3. In the UI, upload an image and add a prompt.
4. View the structured JSON payload returned.

## Notes
- The default model name can be overridden via `GEMINI_MODEL`.
- Ensure your API key has access to the chosen Gemini model.
- This is a minimal scaffold. Next steps: streaming video/audio, event bus, function calling, and JSON memory store.
