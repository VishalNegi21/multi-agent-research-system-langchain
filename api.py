"""
FastAPI backend for the multi-agent research system.

Place this file in the ROOT of your repo (next to app.py) so that
`from src.pipelines.pipelines import research_pipeline` resolves.

Run:
    uvicorn api:app --reload --port 8000
"""
import asyncio
import json
import logging
import os
import time
from typing import Any

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.concurrency import run_in_threadpool  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from pydantic import BaseModel, Field, field_validator  # noqa: E402

from src.pipelines.pipelines import research_pipeline  # noqa: E402

logger = logging.getLogger("research-api")
logging.basicConfig(level=logging.INFO)

REQUEST_TIMEOUT_SECONDS = int(os.getenv("RESEARCH_TIMEOUT_SECONDS", "300"))
MAX_CONCURRENT_RUNS = int(os.getenv("MAX_CONCURRENT_RUNS", "2"))

app = FastAPI(title="Multi-Agent Research API", version="1.0.0")

origins = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Each run makes many LLM + search calls, so cap how many run at once.
_run_slots = asyncio.Semaphore(MAX_CONCURRENT_RUNS)


# --------------------------------------------------------------------------
# Schemas
# --------------------------------------------------------------------------
class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=500)

    @field_validator("topic")
    @classmethod
    def strip_topic(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError("Topic must be at least 3 characters.")
        return v


class ResearchResponse(BaseModel):
    topic: str
    search_result: str
    scraped_content: str
    report: str
    feedback: str
    duration_seconds: float


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def to_text(value: Any) -> str:
    """
    Normalise whatever the pipeline returns into a plain string.
    LangChain can hand back str, AIMessage, content-block lists (Gemini),
    dicts, etc.
    """
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    content = getattr(value, "content", None)
    if content is not None:
        return to_text(content)
    if isinstance(value, dict):
        if isinstance(value.get("text"), str):
            return value["text"]
        if "output" in value:
            return to_text(value["output"])
        return json.dumps(value, indent=2, default=str)
    if isinstance(value, (list, tuple)):
        parts = (to_text(item) for item in value)
        return "\n\n".join(p for p in parts if p)
    return str(value)


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "google_api_key_set": bool(os.getenv("GOOGLE_API_KEY")),
        "tavily_api_key_set": bool(os.getenv("TAVILY_API_KEY")),
    }


@app.post("/api/research", response_model=ResearchResponse)
async def run_research(payload: ResearchRequest):
    if not os.getenv("GOOGLE_API_KEY") or not os.getenv("TAVILY_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="Server is missing GOOGLE_API_KEY or TAVILY_API_KEY in the environment.",
        )

    started = time.perf_counter()
    logger.info("Research started: %s", payload.topic)

    async with _run_slots:
        try:
            # research_pipeline is synchronous and slow, so keep it off the event loop.
            result = await asyncio.wait_for(
                run_in_threadpool(research_pipeline, payload.topic),
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except asyncio.TimeoutError:
            raise HTTPException(
                status_code=504,
                detail=f"Research took longer than {REQUEST_TIMEOUT_SECONDS}s. Try a narrower topic.",
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("Pipeline failed")
            raise HTTPException(status_code=500, detail=f"Pipeline failed: {exc}")

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=500,
            detail="Pipeline returned an unexpected result (expected a dict).",
        )

    duration = round(time.perf_counter() - started, 1)
    logger.info("Research finished in %ss", duration)

    return ResearchResponse(
        topic=payload.topic,
        search_result=to_text(result.get("search_result")) or "No search result found",
        scraped_content=to_text(result.get("scraped_content")) or "No scraped content found",
        report=to_text(result.get("report")) or "No report generated",
        feedback=to_text(result.get("feedback")) or "No feedback generated",
        duration_seconds=duration,
    )
