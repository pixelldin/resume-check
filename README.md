# Resume Scoring API

AI-powered resume scorer built with FastAPI + Claude AI.

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your Anthropic API key
# Windows PowerShell:
$env:ANTHROPIC_API_KEY = "your-key-here"

# Mac/Linux:
export ANTHROPIC_API_KEY="your-key-here"

# 3. Run
uvicorn main:app --reload

# 4. Open → http://127.0.0.1:8000
```

## Get an Anthropic API key
1. Go to https://console.anthropic.com
2. Sign up (free credits included)
3. Create an API key
4. Set it as the environment variable above

## Test in Postman

POST http://localhost:8000/score-resume
Header: x-api-key: sk-resume-dinesh-001
Body (JSON):
{
  "resume": "John Doe, 3 years Python, AWS, Docker...",
  "job_description": "Looking for a DevOps engineer with Python and AWS..."
}

## Response structure
{
  "score": 78,
  "grade": "B",
  "strengths": ["...", "...", "..."],
  "missing": ["...", "...", "..."],
  "tips": ["...", "...", "..."],
  "summary": "..."
}

## API Keys (pre-configured)
- sk-resume-dinesh-001
- sk-resume-client-002

## Rate limit
5 requests per minute per API key.
