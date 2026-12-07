Notes
What broke: min_years read the LAST number, so "0-2 yrs" became 2 and "1-3 years" became 3; those freshers were dropped.
normalize_city matched aliases case-sensitively ("Bangalore", "GURGAON" missed); dedupe compared raw case, so "DATA ANALYST"/"pune" copies (J301-J325) survived.
Changed: min_years uses the first number; city lookup lowercases and collapses spaces; dedupe key = lowercased company + title + normalized city (URL ignored, so utm params don't matter).
Added search(jobs, city, role_contains, fresher_only) (newest first, id tie-break) and jobfeed/server.py: stdlib GET /jobs?city=&q=&fresher= (400 bad/unknown params, 404, 405, 500).
Frontend: one web/index.html, no build step; same cleaning rules re-implemented in JS.
Threw away: Flask (extra dependency for one route); using the URL for dedupe (the key already covers it).
Left alone: the starter's "delhi" -> "New Delhi" and "navi mumbai" -> "Mumbai" aliases.
Tests: pytest -q (11 pass; the 3 original tests are unedited).