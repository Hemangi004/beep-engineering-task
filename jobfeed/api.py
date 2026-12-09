"""FastAPI REST API exposing the job feed search endpoint."""
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(
    title="Job Feed API",
    description="Search fresher-friendly and experienced job postings.",
    version="1.0.0",
)


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(
        default=None,
        max_length=100,
        description="Filter by city name or alias (e.g. Pune, Bengaluru).",
    ),
    q: str | None = Query(
        default=None,
        max_length=100,
        description="Case-insensitive substring match against the job title.",
    ),
    fresher_only: bool = Query(
        default=True,
        description="When true, return only fresher-eligible jobs (0-1 years).",
    ),
):
    """Search job postings and return matching records sorted newest first."""
    if city is not None:
        if city == "":
            city = None
        elif not city.strip():
            raise HTTPException(status_code=400, detail="Query parameter 'city' must not be whitespace.")

    if q is not None:
        if q == "":
            q = None
        elif not q.strip():
            raise HTTPException(status_code=400, detail="Query parameter 'q' must not be whitespace.")

    try:
        jobs = load(DATA_PATH)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=500, detail="Job dataset could not be loaded.") from exc

    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
