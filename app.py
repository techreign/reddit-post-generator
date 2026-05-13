"""
Reddit Viral Post Generator for Founders
FastAPI app - single HTML page + /generate endpoint
"""

import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

# Allow running from project root without installing as package
sys.path.insert(0, str(Path(__file__).parent))

from generator import generate_drafts  # noqa: E402

app = FastAPI(title="Reddit Viral Post Generator", version="1.0.0")

TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


class GenerateRequest(BaseModel):
    product_description: str = Field(..., min_length=10, max_length=1000)
    target_subreddit: str = Field(..., min_length=2, max_length=50)
    audience_pain: str = Field(..., min_length=5, max_length=300)


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.post("/generate")
async def generate(payload: GenerateRequest):
    sub = payload.target_subreddit.lstrip("r/").strip()
    drafts = generate_drafts(
        product_description=payload.product_description,
        target_subreddit=sub,
        audience_pain=payload.audience_pain,
    )
    return JSONResponse(content={"drafts": drafts})


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8083, reload=False)
