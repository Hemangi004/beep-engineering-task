from copy import deepcopy
from pathlib import Path

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "Senior Data Analyst",
        "company": "Beta Corp",
        "city": "PUNE",
        "experience": "3-5 years",
        "posted_on": "2026-11-25",
        "url": "https://x/2",
    },
    {
        "id": "3",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "bangalore",
        "experience": "Fresher",
        "posted_on": "2026-11-22",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Backend Engineer",
        "company": "Kite Finance",
        "city": "Navi Mumbai",
        "experience": "1-3 years",
        "posted_on": "2026-11-18",
        "url": "https://x/4",
    },
    {
        "id": "5",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1?utm_source=feed",
    },
]


def test_search_by_city_and_aliases():
    bengaluru_jobs = search(SAMPLE_JOBS, city="Bengaluru")
    assert [j["id"] for j in bengaluru_jobs] == ["3"]
    assert bengaluru_jobs[0]["city"] == "Bengaluru"

    mumbai_jobs = search(SAMPLE_JOBS, city="Mumbai")
    assert [j["id"] for j in mumbai_jobs] == ["4"]
    assert mumbai_jobs[0]["city"] == "Mumbai"


def test_search_by_role():
    analysts = search(SAMPLE_JOBS, role_contains="analyst")
    assert [j["id"] for j in analysts] == ["1"]

    devs = search(SAMPLE_JOBS, role_contains="developer")
    assert [j["id"] for j in devs] == ["3"]


def test_search_fresher_only_flag():
    fresher_default = search(SAMPLE_JOBS)
    assert {j["id"] for j in fresher_default} == {"1", "3", "4"}

    all_jobs = search(SAMPLE_JOBS, fresher_only=False)
    assert {j["id"] for j in all_jobs} == {"1", "2", "3", "4"}


def test_search_combined_city_and_role():
    pune_analysts_fresher = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=True)
    assert [j["id"] for j in pune_analysts_fresher] == ["1"]

    pune_analysts_all = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in pune_analysts_all] == ["2", "1"]


def test_search_empty_results():
    assert search(SAMPLE_JOBS, city="Chennai") == []
    assert search(SAMPLE_JOBS, role_contains="DevOps") == []
    assert search([]) == []


def test_search_case_insensitive_and_whitespace():
    res1 = search(SAMPLE_JOBS, city="  BANGALORE ", role_contains="  FRONTEND ")
    res2 = search(SAMPLE_JOBS, city="bengaluru", role_contains="frontend")
    assert res1 == res2
    assert len(res1) == 1


def test_search_handles_missing_fields_and_does_not_mutate_input():
    original = deepcopy(SAMPLE_JOBS)
    _ = search(SAMPLE_JOBS, city="bangalore")
    assert SAMPLE_JOBS == original

    incomplete = [
        {"id": "10", "title": "QA Intern", "experience": "Internship"},
        {"id": "11", "company": "NoTitle", "city": "Pune", "experience": "Fresher"},
        {"id": "12", "title": "Mystery Role", "city": "Pune"},
    ]
    assert [j["id"] for j in search(incomplete)] == ["10", "11"]
    assert [j["id"] for j in search(incomplete, fresher_only=False)] == ["10", "11", "12"]
    assert search(incomplete, role_contains="qa") == [{"id": "10", "title": "QA Intern", "experience": "Internship"}]


def test_search_full_dataset_sorted_newest_first():
    jobs = load(DATA_PATH)
    assert len(jobs) == 325

    fresher_results = search(jobs)
    assert len(fresher_results) == 164
    dates = [j["posted_on"] for j in fresher_results]
    assert dates == sorted(dates, reverse=True)

    all_results = search(jobs, fresher_only=False)
    assert len(all_results) == 231
