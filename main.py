from groq import Groq
from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import json
import os
import time
from collections import defaultdict

app = FastAPI(title="Resume Scoring API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ── Config ──────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

VALID_API_KEYS = {
    "sk-resume-dinesh-001",
    "sk-resume-client-002",
}

RATE_LIMIT = 5  # max requests per minute per key
rate_tracker = defaultdict(list)


# ── Models ───────────────────────────────────────────────────
class ScoreRequest(BaseModel):
    resume: str
    job_description: str


class ScoreResponse(BaseModel):
    score: int
    grade: str
    strengths: list[str]
    missing: list[str]
    tips: list[str]
    summary: str


# ── Auth ─────────────────────────────────────────────────────
def verify_key(x_api_key: str = Header(...)):
    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key


# ── Rate Limit ────────────────────────────────────────────────
def check_rate_limit(api_key: str = Depends(verify_key)):
    now = time.time()
    window = 60

    rate_tracker[api_key] = [t for t in rate_tracker[api_key] if now - t < window]

    if len(rate_tracker[api_key]) >= RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Max {RATE_LIMIT} requests per minute.",
            headers={"Retry-After": "60"}
        )

    rate_tracker[api_key].append(now)
    return api_key


# ── Routes ────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok", "version": "v1"}


@app.post("/score-resume", response_model=ScoreResponse)
async def score_resume(
    body: ScoreRequest,
    api_key: str = Depends(check_rate_limit)
):
    if len(body.resume.strip()) < 50:
        raise HTTPException(status_code=400, detail="Resume text too short")
    if len(body.job_description.strip()) < 30:
        raise HTTPException(status_code=400, detail="Job description too short")

    prompt = f"""
You are an expert technical recruiter and resume coach.

Analyze this resume against the job description and respond ONLY with a JSON object.
No markdown, no explanation outside the JSON.

Resume:
{body.resume}

Job Description:
{body.job_description}

Return this exact JSON structure:
{{
  "score": <integer 0-100>,
  "grade": <"A" | "B" | "C" | "D">,
  "strengths": [<3 specific things the resume does well>],
  "missing": [<3 specific skills or keywords missing from resume>],
  "tips": [<3 concrete actionable improvements>],
  "summary": "<2 sentence overall assessment>"
}}
"""

    try:
        client = Groq(api_key=GROQ_API_KEY)

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
            temperature=0.3
        )

        raw = completion.choices[0].message.content.strip()

        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        result = json.loads(raw.strip())
        return ScoreResponse(**result)

    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail="AI returned unexpected format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))