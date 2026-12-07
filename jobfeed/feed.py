"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def _squash(text):
    """Trim and collapse inner whitespace."""
    return " ".join(str(text or "").split())

def normalize_city(city):
    c = _squash(city)
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0.

    Ranges list the lowest number first ("0-2 yrs", "1-3 years"), so the
    minimum is the FIRST number in the text, not the last.
    """
    e = _squash(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def _key(job):
    """Identity of a post: company + title + city, ignoring case, spacing and city aliases."""
    return (_squash(job["company"]).lower(), _squash(job["title"]).lower(),
            normalize_city(job["city"]).lower())

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city). First one wins."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

def fresher_feed(jobs):
    return [j for j in _clean(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed; newest first.

    city           -- matches after alias/case cleaning ("pune", "Bangalore" all work)
    role_contains  -- case-insensitive substring of the job title
    fresher_only   -- False returns every cleaned post, not just fresher ones
    """
    rows = fresher_feed(jobs) if fresher_only else _clean(jobs)
    city = _squash(city)
    if city:
        wanted = normalize_city(city)
        rows = [j for j in rows if j["city"] == wanted]
    q = _squash(role_contains).lower()
    if q:
        rows = [j for j in rows if q in _squash(j["title"]).lower()]
    return sorted(rows, key=lambda j: (j["posted_on"], j["id"]), reverse=True)
