# Notes
- **Broken:** `normalize_city` missed capitalized aliases (`"Bangalore"`), `min_years` returned the max number (`"0-2 yrs"` -> `2`), and `dedupe` failed on mixed-case/UTM duplicates.
- **Root cause:** `CITY_ALIASES` lookup skipped `.lower()`, `min_years` used `nums[-1]` instead of the minimum number, and `dedupe` keyed on raw case-sensitive strings.
- **Implemented:** Fixed all three bugs in `jobfeed/feed.py`, added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest first, and exposed `GET /jobs` via FastAPI in `jobfeed/api.py`.
- **Tests:** Left `tests/test_feed.py` untouched; added `tests/test_search.py` and `tests/test_api.py` (18 tests passing).
- **Not implemented:** Frontend track (completed Backend track only); pagination, authentication, and database storage were omitted to keep the service minimal.
- **Limitations:** Reads `data/jobs.json` per request (fast for 325 records, not suited for large datasets), `dedupe` keeps the first occurrence per `(company, title, normalized_city)`, and `role_contains` uses substring matching.
