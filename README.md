# job-feed-starter

A Python job feed cleaner and FastAPI search service for `data/jobs.json` (325 fictional job postings). It normalizes city names, identifies fresher-eligible roles (`0-1` years minimum experience), deduplicates listings, and exposes a `GET /jobs` HTTP search API.

## Project Structure

- `jobfeed/feed.py` — Data loading, city normalization, experience parsing, deduplication, `fresher_feed()`, and `search()`
- `jobfeed/api.py` — FastAPI application exposing `GET /jobs` and `GET /health`
- `data/jobs.json` — Starter dataset (325 job records)
- `tests/test_feed.py` — Original starter tests (unchanged)
- `tests/test_search.py` — Unit tests for `search()`
- `tests/test_api.py` — Endpoint and validation tests for the FastAPI app
- `NOTES.md` — Concise summary of bugs, fixes, and trade-offs

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

Start the FastAPI server from the repository root:

```bash
uvicorn jobfeed.api:app --reload
```

Interactive Swagger documentation is available at:

- `http://127.0.0.1:8000/docs`

## Running Tests

```bash
pytest -q
```

(If `pytest` is blocked by Windows Application Control, run `python -m pytest -q`.)

## API Endpoint Examples

### `GET /jobs`

Query parameters:

- `city` (optional string): Filter by city name or alias (e.g. `Pune`, `bangalore`, `Bengaluru`, `Delhi`, `Navi Mumbai`).
- `q` (optional string): Case-insensitive substring filter on job `title`.
- `fresher_only` (optional boolean, default `true`): When `true`, returns only fresher-eligible jobs (minimum experience `<= 1` year).

Examples:

```bash
# Default fresher-only feed sorted newest first
curl "http://127.0.0.1:8000/jobs"

# Filter by city and role keyword
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"

# Include experienced roles as well
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst&fresher_only=false"

# Case-insensitive city alias
curl "http://127.0.0.1:8000/jobs?city=bangalore"
```

Sample response (`GET /jobs?city=Pune&q=analyst`):

```json
[
  {
    "id": "J156",
    "title": "Data Analyst",
    "company": "Acme Labs",
    "city": "Pune",
    "experience": "0-2 yrs",
    "posted_on": "2026-11-13",
    "url": "https://jobs.example.com/156"
  }
]
```
