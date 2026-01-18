from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
from dotenv import load_dotenv
import os
import logging

from openai import OpenAI, RateLimitError, APIError

from backend.db import sql_query
from backend.ingest_csv import ingest_data
# =========================
# Setup
# =========================

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Project root → data/movie.db
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "movie.db"

# =========================
# Startup: Ensure Database Exists
# =========================

@app.on_event("startup")
def startup_event():
    if not DB_PATH.exists():
        logger.info("[STARTUP] Database not found. Running ingest_data()...")
        ingest_data()
    else:
        logger.info("[STARTUP] Database found.")

# =========================
# Enable CORS (safe for Streamlit frontend)
# =========================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# OpenAI Client
# =========================

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# =========================
# Request Model
# =========================

class Question(BaseModel):
    question: str

# =========================
# OpenAI Call Helper
# =========================

def call_model(prompt, model_name="gpt-4o"):
    return client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400
    )

# =========================
# Main API Endpoint
# =========================

@app.post("/ask")
def ask_question(payload: Question):
    user_question = payload.question
    logger.info(f"[API] User Question: {user_question}")

    # 1️⃣ Run SQL Router First
    sql_result = sql_query(user_question)
    logger.info(f"[API] SQL Found: {sql_result['found']}")

    if sql_result["found"]:
        context_data = sql_result["data"]
        source = "SQL"
    else:
        context_data = ""
        source = "LLM_ONLY"

    # 2️⃣ Build Prompt for LLM
    prompt = f"""
You are a Movie and TV Show Recommendation Assistant.

SOURCE TYPE: {source}

CONTEXT DATA:
{context_data if context_data else "No structured database results were found."}

USER QUESTION:
{user_question}

STRICT RULES:
- Assume all questions are about Movies or TV Shows unless stated otherwise.
- Prioritize English content; mention original language if different.
- Answer ONLY in this format:

Movie/Show Name | Genre | Avg Rating | Language | Short Description

- Return maximum 10 results sorted by rating.
- Do NOT add extra commentary.
"""

    # 3️⃣ Call Primary Model
    try:
        response = call_model(prompt, "gpt-4o")
        answer = response.choices[0].message.content

        return {
            "answer": answer,
            "source": source,
            "sql_context": context_data if source == "SQL" else None
        }

    # 4️⃣ Fallback Model if Rate Limited
    except RateLimitError:
        logger.warning("[API] Rate limit hit — switching to fallback model")

        try:
            response = call_model(prompt, "gpt-4o-mini")
            answer = response.choices[0].message.content

            return {
                "answer": answer,
                "source": source,
                "sql_context": context_data if source == "SQL" else None,
                "warning": "Primary model rate-limited. Used fallback model."
            }

        except Exception as e:
            logger.error(f"[API] Fallback model failed: {e}")
            return {"error": f"Fallback model failed: {e}"}

    # 5️⃣ OpenAI API Errors
    except APIError as e:
        logger.error(f"[API] OpenAI API Error: {e}")
        return {"error": f"OpenAI API error: {e}"}

    # 6️⃣ Unexpected Errors
    except Exception as e:
        logger.error(f"[API] Unexpected Error: {e}")
        return {"error": f"Unexpected backend error: {e}"}
