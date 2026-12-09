from fastapi.testclient import TestClient

from jobfeed.api import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_get_jobs_defaults_to_fresher_sorted_newest_first():
    resp = client.get("/jobs")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 164
    dates = [item["posted_on"] for item in data]
    assert dates == sorted(dates, reverse=True)


def test_get_jobs_with_city_and_query_filters():
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    for job in data:
        assert job["city"] == "Pune"
        assert "analyst" in job["title"].lower()


def test_get_jobs_fresher_only_false():
    fresher_resp = client.get("/jobs", params={"city": "Pune", "q": "analyst", "fresher_only": "true"})
    all_resp = client.get("/jobs", params={"city": "Pune", "q": "analyst", "fresher_only": "false"})
    assert fresher_resp.status_code == 200
    assert all_resp.status_code == 200
    assert len(all_resp.json()) >= len(fresher_resp.json())


def test_get_jobs_case_insensitive_alias_and_empty_results():
    resp1 = client.get("/jobs", params={"city": "bangalore", "q": "DEVELOPER"})
    resp2 = client.get("/jobs", params={"city": "Bengaluru", "q": "developer"})
    assert resp1.status_code == 200
    assert resp2.status_code == 200
    assert resp1.json() == resp2.json()
    assert len(resp1.json()) > 0

    empty_resp = client.get("/jobs", params={"city": "Atlantis", "q": "astronaut"})
    assert empty_resp.status_code == 200
    assert empty_resp.json() == []


def test_get_jobs_invalid_and_empty_parameters():
    bad_bool = client.get("/jobs", params={"fresher_only": "not-a-bool"})
    assert bad_bool.status_code == 422

    blank_city = client.get("/jobs", params={"city": "   "})
    assert blank_city.status_code == 400

    blank_q = client.get("/jobs", params={"q": "   "})
    assert blank_q.status_code == 400

    too_long = client.get("/jobs", params={"q": "a" * 101})
    assert too_long.status_code == 422

    empty_strings = client.get("/jobs", params={"city": "", "q": ""})
    assert empty_strings.status_code == 200
    assert len(empty_strings.json()) == 164


def test_openapi_swagger_docs_available():
    docs = client.get("/docs")
    assert docs.status_code == 200
    schema = client.get("/openapi.json")
    assert schema.status_code == 200
    assert "/jobs" in schema.json()["paths"]
