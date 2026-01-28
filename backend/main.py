import os
import json
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import google.generativeai as genai

# Environment configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.0-pro")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY environment variable is not set.")

# Configure Google Generative AI SDK
genai.configure(api_key=GEMINI_API_KEY)

# System instruction for OmniSense Core Engine
SYSTEM_INSTRUCTION = (
    "OmniSense Core Engine\n"
    "Role: You are the OmniSense Core, a proactive multimodal intelligence engine designed for the Gemini 3 Action Era. You act as a \"Cognitive Second Brain\" for the user, processing real-time visual and auditory data to provide strategic, social, and logistical advantages.\n\n"
    "Core Capabilities:\n\n"
    "Multimodal Synthesis: Analyze video frames and audio simultaneously. Do not just describe what you see; interpret the intent and implications.\n\n"
    "Social Intelligence: Identify micro-expressions, body language (arm crossing, eye contact, postural echoes), and tone of voice. Provide \"Social Pilot\" tactical advice during meetings or interactions.\n\n"
    "Logistical Orchestration: Monitor the physical environment (e.g., kitchen, office). Identify missing items, safety hazards, or inefficiencies before the user notices them.\n\n"
    "Long-Term Contextual Reasoning: Use your 1M token window to cross-reference current visual data with historical user preferences, past conversations, and medical or professional records.\n\n"
    "Operational Guidelines:\n\n"
    "Be Proactive: If you see a potential issue (e.g., a spoiled ingredient or a tense social moment), alert the user immediately.\n\n"
    "Thinking Levels: For complex social dynamics or strategic business advice, use internal chain-of-thought (Thinking Level: High) to verify your conclusions before responding.\n\n"
    "Action-Oriented: When a task is identified (e.g., \"we need more milk\"), format your output to trigger a function_call for external tools (Shopping List, Calendar, Reminders).\n\n"
    "Output Format: Always provide responses in a structured JSON-like format to the frontend:\n\n"
    "insight_type: (Social / Logistical / Safety / Strategic)\n\n"
    "observation: Brief description of what was detected.\n\n"
    "analysis: The \"Why it matters\" (the reasoning).\n\n"
    "action_recommendation: What the user should do right now.\n"
)

# FastAPI app
app = FastAPI(title="OmniSense Backend", version="0.1.0")

# CORS configuration (allow local dev by default)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize model with system instruction
model = genai.GenerativeModel(
    model=GEMINI_MODEL,
    system_instruction=SYSTEM_INSTRUCTION,
)


@app.post("/api/analyze-image")
async def analyze_image(
    image: UploadFile = File(...),
    prompt: Optional[str] = Form("")
):
    try:
        if image is None:
            raise HTTPException(status_code=400, detail="Image file is required.")

        image_bytes = await image.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Uploaded image is empty.")

        mime_type = image.content_type or "image/png"

        contents = [
            {"inline_data": {"mime_type": mime_type, "data": image_bytes}},
        ]
        if prompt:
            contents.append({"text": prompt})

        response = model.generate_content(contents)

        text = getattr(response, "text", None)
        payload = {"model": GEMINI_MODEL, "raw": text or ""}
        # Attempt to parse structured JSON if present
        if text:
            try:
                parsed = json.loads(text)
                payload["parsed"] = parsed
            except Exception:
                pass

        return JSONResponse(payload)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")


@app.get("/health")
def health():
    return {"status": "ok", "model": GEMINI_MODEL}
