import json
from jobfeed.feed import search, fresher_feed, is_fresher
from jobfeed.server import handle

def J(i, title, city, exp, day, company="Acme"):
    return {"id": i, "title": title, "company": company, "city": city, "experience": exp,
            "posted_on": f"2026-11-{day:02d}", "url": f"https://x/{i}"}

JOBS = [
    J("1", "Data Analyst", "PUNE", "0-2 yrs", 10),
    J("2", "DATA ANALYST", "pune", "0-2 yrs", 10),            # duplicate of 1
    J("3", "Backend Engineer", "bangalore", "1-3 years", 20),
    J("4", "Backend Engineer", "Bengaluru", "Fresher", 25, company="Zed"),
    J("5", "Data Analyst", "Mumbai", "5+ years", 28),         # not a fresher post
    J("6", "Sales Executive", "Gurgaon", "2+ years", 5),      # not a fresher post
    J("7", "Marketing Intern", "Remote", "Freshers welcome", 30),
]

def test_fresher_rules():
    assert is_fresher(JOBS[0]) and is_fresher(JOBS[2])
    assert not is_fresher(JOBS[4]) and not is_fresher(JOBS[5])

def test_feed_dedupes_and_normalizes():
    assert [j["id"] for j in fresher_feed(JOBS)] == ["1", "3", "4", "7"]

def test_search_newest_first_and_filters():
    assert [j["id"] for j in search(JOBS)] == ["7", "4", "3", "1"]
    assert [j["id"] for j in search(JOBS, city="BANGALORE")] == ["4", "3"]
    assert [j["id"] for j in search(JOBS, role_contains="analyst")] == ["1"]
    assert [j["id"] for j in search(JOBS, city="pune", role_contains="DATA")] == ["1"]
    assert search(JOBS, city="Chennai") == []

def test_search_all_posts_when_not_fresher_only():
    assert "5" in [j["id"] for j in search(JOBS, fresher_only=False)]

def test_search_blank_filters_ignored_and_input_not_mutated():
    before = [dict(j) for j in JOBS]
    assert len(search(JOBS, city="  ", role_contains="")) == 4
    assert JOBS == before

def test_api_ok():
    status, body = handle("/jobs?city=Pune&q=analyst", JOBS)
    assert status == 200 and body["count"] == 1 and body["jobs"][0]["id"] == "1"
    assert handle("/jobs", JOBS)[1]["count"] == 4
    assert handle("/jobs?fresher=false", JOBS)[1]["count"] == 6

def test_api_errors(monkeypatch):
    assert handle("/nope", JOBS)[0] == 404
    assert handle("/jobs?fresher=maybe", JOBS)[0] == 400
    assert handle("/jobs?foo=1", JOBS)[0] == 400
    monkeypatch.setattr("jobfeed.server.DATA_PATH", "/does/not/exist.json")
    assert handle("/jobs")[0] == 500

def test_api_reads_file(tmp_path, monkeypatch):
    p = tmp_path / "jobs.json"; p.write_text(json.dumps(JOBS))
    monkeypatch.setattr("jobfeed.server.DATA_PATH", str(p))
    assert handle("/jobs?city=bengaluru")[1]["count"] == 2