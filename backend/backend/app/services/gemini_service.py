import os
import json
import time
import random
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors

# Always load backend/.env, no matter where uvicorn is launched from
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError(
        f"GEMINI_API_KEY not found. Looked in: {ENV_PATH} (exists: {ENV_PATH.exists()})"
    )

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash"   # keep whatever name works for you

RETRY_CODES = {429, 500, 503, 504}   # temporary errors worth retrying
MAX_TRIES = 4


def call_gemini(**kwargs):
    """Call Gemini, retrying temporary errors with increasing waits."""
    for attempt in range(1, MAX_TRIES + 1):
        try:
            return client.models.generate_content(**kwargs)
        except errors.APIError as e:
            if e.code not in RETRY_CODES or attempt == MAX_TRIES:
                raise
            wait = (2 ** attempt) + random.random()   # about 2s, 4s, 8s
            print(f"Gemini busy ({e.code}), retry {attempt} in {wait:.1f}s...")
            time.sleep(wait)


def extract_skills(title: str, description: str) -> list[str]:
    res = call_gemini(
        model=MODEL,
        contents=f"""
        Extract only the technical skills required for this job.

        Job title: {title}
        Job description: {description}
        """,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=list[str],
        ),
    )
    skills = json.loads(res.text)
    return [s.strip() for s in skills if s.strip()]


def generate_roadmap(title: str, missing: list[str]) -> str:
    res = call_gemini(
        model=MODEL,
        contents=f"""
        You are a beginner-friendly programming mentor.

        Job role: {title}
        Missing skills: {missing}

        Create a personalized roadmap including:
        1. Priority order
        2. What to learn in each skill
        3. One beginner project for each skill
        4. Free learning resources

        Keep the explanation simple and practical.
        """,
    )
    return res.text