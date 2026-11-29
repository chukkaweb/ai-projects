"""Scrape Senior Frontend / Full Stack (Angular, React, MEAN/MERN) jobs from LinkedIn via Apify.

Candidate: 8-9+ years, Angular / React / TypeScript / RxJS / NgRx / Redux, Node.js / Express /
MongoDB, frontend architecture, micro frontends. Senior, Lead and Staff level.

Search strategy (skills, not job titles):
  * A few skill-based queries (SEARCH_KEYWORDS) instead of many title variants. The actor runs
    LinkedIn's AI search, which matches against the whole posting, so a query like
    "Angular TypeScript RxJS frontend" also finds "Senior Software Engineer" or "Lead Engineer"
    postings whose titles never mention Angular or React.
  * Locations in priority order (SEARCH_LOCATIONS): Hyderabad first with the largest per-run
    limit, then Bengaluru, Pune, Chennai, then India-wide remote. LinkedIn's free-text
    "Remote" location returns worldwide onsite jobs, so remote is searched inside India instead.
  * A local, rule-based relevance filter (no API calls) reads the job DESCRIPTION, not just the
    title. It drops postings outside India, junior roles, and:
      - experience: JDs whose main experience ask is capped below 8 years ("3-5 years",
        "4-7 years"). Open-ended asks ("5+", "6+", "8+", "10+") and JDs with no years are kept;
        each kept job gets experience_min/max and experience_fit (match | below_target |
        above_target | unknown). LinkedIn's "Entry level" label is ignored when the JD asks 6+.
      - role: platform and AI/data titles even with "Full Stack" in them (SAP/CAP, Salesforce,
        Applied AI, AI/ML, GenAI, Guidewire, DevOps ...); management titles (Manager, Director,
        AVP ...); other never-fit role types (QA, mobile ...) unless the title names a core stack.
      - stack: the candidate does not work in Java, .NET/C#, Python (or Go, PHP, Ruby, Kotlin,
        Scala, C++). Any title naming one is dropped ("Java Full Stack", "NET Core + Angular",
        "[Java + Angular]", "React, Python, AI"). A JD that REQUIRES one is dropped too, even as a
        secondary skill ("Strong experience in .NET / C#", "using Angular, Java, and PCF",
        "Mandatory Secondary Skills: .NET / Java"). Kept: optional mentions ("a plus", "nice to
        have", "familiarity with", "Good-to-Have" / "Preferred" sections, "collaborate with Java
        developers") and alternatives to our stack ("Node.js, Java, .NET, or Python",
        "Python/Node.js"). See jd_required_other_stack_reason().
    Everything dropped is written to output/filtered_out_jobs.json with a reason (auditable).
  * Freshness: only jobs posted in the last 48 hours are kept, 24-hour jobs first.
      Pass 1 asks the actor for datePosted="past24Hours" for every (query, location).
      Pass 2 (fallback) runs only for pairs whose 24h pass returned fewer than half their limit.
      The actor has no 48h option, so it uses "pastWeek" (the smallest window covering 48h) and
      keeps only jobs proven to be <= 48h old from postedAtRelative ("5 hours ago"; day counts
      are rounded down by LinkedIn, so "2 days ago" is treated as up to 72h) or postedAt
      (date only). Fallback jobs with a missing/unparseable date are dropped. Pass-1 jobs with a
      missing date are kept (LinkedIn already applied the 24h filter). Every job gets
      freshness = "24h" | "48h" and age_hours (None when only a date is known).
  * Remote: a job is "remote" only when the location, title or JD says THIS job is fully remote
    ("Remote, India", "- Remote", "India (remote)", "remote-first"). Hybrid statements about the
    job ("Work Model: Hybrid", "This is a hybrid role") win over company-wide remote talk.
  * Output order (raw_jobs.json and jobs.xlsx): Hyderabad, then fully remote, then Bengaluru,
    Pune, Chennai, other India; inside each, 24h first, then senior-level roles, then newest.
    Retry jobs carried over from earlier runs are re-filtered and sorted in too.
  * Every run also writes output/jobs.xlsx (same rows as raw_jobs.json, via export_excel.py).
  * Fine-grained skill and experience fit is NOT judged here. That is score_jobs.py's job
    (8+/10 cutoff); the filter only removes clear mismatches.

Actor: curious_coder/linkedin-jobs-scraper
Docs: https://apify.com/curious_coder/linkedin-jobs-scraper

Usage (from repo root):
    python3 scripts/scrape_jobs.py                       # full run (see plan line for counts)
    python3 scripts/scrape_jobs.py --dry-run             # print requests, no API call, no credits
    python3 scripts/scrape_jobs.py --max-keywords 1 --limit 5 --location Hyderabad   # cheap test
    python3 scripts/scrape_jobs.py --no-filter           # skip the relevance filter (freshness still applies)
    python3 scripts/scrape_jobs.py --no-fallback         # 24h only, never run the 48h fallback pass
    python3 scripts/scrape_jobs.py --ignore-history      # don't skip jobs processed on earlier runs

Duplicates within a run: same LinkedIn id / link, or the same company + description under a
different id (one opening listed per city, or reposted); the first copy (Hyderabad first) is
kept with the other cities in "also_listed_in".

Cross-run dedupe (job_history.py): after filtering, jobs whose canonical URL is already in
output/seen_jobs.json (or whose company + description match a ledger entry) with a final status
(scored below cutoff, or resume saved) are skipped and
listed in output/skipped_seen_jobs.json. Jobs that failed scoring/tailoring on an earlier run are
retried, including ones LinkedIn didn't return again today. raw_jobs.json holds only jobs to process.

Cost note: each (query, location) pair is one actor run, billed per result returned.
"""

import argparse
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))
import job_history  # noqa: E402


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

ACTOR_ID = "curious_coder~linkedin-jobs-scraper"
RUN_URL = f"https://api.apify.com/v2/acts/{ACTOR_ID}/run-sync-get-dataset-items"

# Apify's run-sync endpoints give up after 300s and return HTTP 408. The client
# timeout is set a little higher so we receive Apify's response instead of
# cutting the connection first.
REQUEST_TIMEOUT_SECONDS = 330
VALID_DATE_POSTED = ("anyTime", "past24Hours", "pastWeek", "pastMonth")  # actor enum

# Freshness policy: 24h first, 48h maximum.
PRIMARY_DATE_POSTED = "past24Hours"
FALLBACK_DATE_POSTED = "pastWeek"   # smallest actor window that covers 48h; trimmed locally
PRIORITY_AGE_HOURS = 24
MAX_JOB_AGE_HOURS = 48
# Run the fallback for a (query, location) only if its 24h pass returned fewer than
# this fraction of the location's limit.
FALLBACK_TRIGGER_RATIO = 0.5

# Skill-based queries. Two cover the whole profile without overlapping title variants:
#   1. Frontend (Angular or React) at Senior / Lead / Staff level
#   2. JavaScript full stack (MEAN / MERN)
# Seniority words are included so the AI search leans toward senior postings; the
# actual years/skills match is decided later by score_jobs.py.
SEARCH_KEYWORDS = [
    "Senior Lead Staff Frontend Engineer Angular React TypeScript RxJS Redux",
    "Senior Full Stack Engineer Node.js Express MongoDB Angular React MEAN MERN",
]

# Locations in priority order. "limit" is the max results per query for that location.
# "query_suffix" is appended to every keyword for that location (used for remote).
# Limits are the main volume cap: most searches used to return exactly their limit (i.e. more
# 24h jobs existed than were fetched), so they were raised. Cost scales with results returned.
SEARCH_LOCATIONS = [
    {"label": "Hyderabad", "location": "Hyderabad, Telangana, India", "limit": 25},
    {"label": "Bengaluru", "location": "Bengaluru, Karnataka, India", "limit": 12},
    {"label": "Pune", "location": "Pune, Maharashtra, India", "limit": 8},
    {"label": "Chennai", "location": "Chennai, Tamil Nadu, India", "limit": 8},
    {"label": "Remote (India)", "location": "India", "limit": 10, "query_suffix": "remote"},
]

# --- Local relevance filter (no API calls) -----------------------------------------------

# Lower number = higher priority; used to sort the output.
# Hyderabad first, then fully remote jobs (see is_fully_remote), then other cities.
LOCATION_PRIORITY = [
    (0, ("hyderabad", "secunderabad")),
    (2, ("bengaluru", "bangalore")),
    (3, ("pune",)),
    (4, ("chennai",)),
]
REMOTE_PRIORITY = 1
OTHER_INDIA_PRIORITY = 5

# "Fully remote" only: hybrid / "work from office" jobs are not remote.
REMOTE_TEXT_PATTERN = re.compile(
    r"\bfully[\s-]remote\b|\b100%\s*remote\b|\bremote[\s-]first\b|\bpermanent(?:ly)?\s+remote\b|"
    r"\bwork\s+from\s+(?:home|anywhere)\b|\bwfh\b|\bremote\s+(?:role|position|job|opportunity|"
    r"working|work|india|only)\b|\(\s*remote\s*\)|[-|,:]\s*remote\b|\bremote\s*$",
    re.I | re.M,
)
NOT_REMOTE_PATTERN = re.compile(r"\b(hybrid|work\s+from\s+office|wfo|on[\s-]?site|in[\s-]office)\b", re.I)
# Company-culture phrases that are strong enough to win over a passing "hybrid" mention.
STRONG_REMOTE_PATTERN = re.compile(r"\bfully[\s-]remote\b|\bremote[\s-]first\b|\b100%\s*remote\b", re.I)
# Statements about THIS job's arrangement ("Location: Gurgaon (Hybrid)", "Work Model: Hybrid",
# "This is a hybrid role", "Hybrid, Bangalore or Pune"). These beat company-wide remote talk.
JOB_NOT_REMOTE_PATTERN = re.compile(
    r"(?:^|\n)\s*[-*]?\s*(?:location|work(?:place)?\s*(?:type|model|mode|arrangement|setup)|job\s+designation|"
    r"employment\s+type|work\s+location)[^\n]{0,40}?\b(?:hybrid|on[\s-]?site|in[\s-]office|work\s+from\s+office)\b"
    r"|\b(?:this|the)\s+(?:is\s+an?\s+|role\s+is\s+|position\s+is\s+)?(?:hybrid|on[\s-]?site)\s+(?:role|position|job)\b"
    r"|\bhybrid\s+(?:role|position|work\s+arrangement|working\s+model|work\s+model)\b"
    r"|\b(?:ranging|varying)\s+from\s+(?:a\s+)?fully\s+remote",
    re.I,
)

# The candidate's stacks. A title containing any of these is never dropped for "other stack".
# "FSD" = full stack developer ("Senior Java FSD").
CORE_TITLE_PATTERN = re.compile(
    r"\b(angular(js)?|react(\.?js)?|next\.?js|node(\.?js)?|mean|mern|front[\s-]?end|frontend|"
    r"ui|web|javascript|typescript|full[\s-]?stack|fullstack|fsd)\b",
    re.I,
)
# Platform / AI-ML / data roles: never a fit, even when the title also says Full Stack or
# Frontend (e.g. "Senior SAP CAP Full Stack Developer (Angular)", "Applied AI Engineer").
HARD_EXCLUDE_TITLE_PATTERN = re.compile(
    r"\b(sap|abap|cap|salesforce|servicenow|mainframe|pega|dynamics\s*365|"
    r"applied\s+ai|ai(?:/ml)?\s+engineer|ml\s+engineer|machine\s+learning|gen\s?ai|llm|"
    r"ai\s+scien\w*|engr-ai|guidewire|"
    r"data\s+(?:engineer|scientist|analyst)|devops|sre|site\s+reliability)\b",
    re.I,
)
# Other primary language stacks named in a title.
# The candidate does not work in these, so any of them in a title means the job is dropped.
OTHER_STACKS = (
    r"\bjava\b(?!\s*script)|\bj2ee\b|\bspring(?:\s?boot)?\b|\bhibernate\b|\bpython\b|\bdjango\b|"
    r"\bflask\b|\bfastapi\b|(?<![\w.])\.net\b|\basp\.?\s?net\b|\bvb\.net\b|(?<![\w.])net\s+core\b|"
    r"\bdotnet\b|\bc#|\bc\s?sharp\b|\bc\+\+|\bgolang\b|\bgo\s+developer\b|\bphp\b|\blaravel\b|"
    r"\bruby\b|\brails\b|\bscala\b|\bkotlin\b"
)
PRIMARY_OTHER_STACK_TITLE_PATTERN = re.compile(f"({OTHER_STACKS})", re.I)
# Management-only roles: the candidate is a hands-on senior / lead engineer.
MANAGER_TITLE_PATTERN = re.compile(
    r"\b(manager|director|avp|vp|vice\s+president|head\s+of|officer)\b", re.I
)
# The candidate's stack named in a title ("React", "Angular", "Node.js", "Frontend", "UI").
PRIMARY_SKILL_TITLE_PATTERN = re.compile(
    r"\b(angular(js)?|react(\.?js)?|node(\.?js)?|next\.?js|mean|mern|front[\s-]?end|frontend|ui)\b",
    re.I,
)
# Stack mentions counted in a JD body to decide which stack the role is centred on.
CANDIDATE_STACK_MENTIONS = re.compile(
    r"\b(angular(?:js)?|react(?:\.?js)?(?!\s+native)|next\.?js|typescript|javascript|rxjs|ngrx|"
    r"redux|node(?:\.?js)?|express\.?js|nest\.?js|front[\s-]?end|frontend|mongo(?:db)?)\b",
    re.I,
)
OTHER_STACK_MENTIONS = re.compile(
    r"(\bjava\b(?!\s*script)|\bspring(?:\s?boot)?\b|\bpython\b|\bdjango\b|\bflask\b|\bfastapi\b|"
    r"(?<!\w)\.net\b|\bdotnet\b|\bc#|\bgolang\b|\bsap\b|\babap\b|\bphp\b|\bruby\b|\bscala\b|"
    r"\bkotlin\b)",
    re.I,
)
# A JD is "other-stack centred" when it has at least this many other-stack mentions and more of
# them than mentions of the candidate's stack.
MIN_OTHER_STACK_MENTIONS = 3

# --- "JD requires another stack" (Java / .NET / Python ...) ------------------------------
# The candidate does not know Java, .NET, Python (or C#, Go, PHP, Ruby, Kotlin, Scala, C++), so a
# JD that REQUIRES any of them is dropped, even as a secondary skill. A mention is ignored when:
#   * it is marked optional ("is a plus", "nice to have", "familiarity with", "exposure to",
#     "advantage", "collaborate with .NET developers") or sits under a "Good to have" /
#     "Preferred" / "Nice to have" heading;
#   * it is one choice in a list that includes the candidate's stack
#     ("Node.js, Java, .NET, or Python", "Python/Node.js", "such as Java, JavaScript ...").
JD_OTHER_STACK_PATTERN = re.compile(
    OTHER_STACKS.replace(r"\bspring(?:\s?boot)?\b", r"\bspring\s?(?:boot|framework|mvc|cloud)\b"),
    re.I,
)
OUR_STACK_PATTERN = re.compile(
    r"\b(?:node(?:\.?\s?js)?|javascript|typescript|express(?:\.?js)?|nest\.?js|react(?:\.?js)?|"
    r"angular(?:js)?|next\.?js|mern|mean)\b",
    re.I,
)
OPTIONAL_MENTION_PATTERN = re.compile(
    r"nice[\s-]to[\s-]have|good[\s-]to[\s-]have|\bbonus\b|\ba\s+plus\b|\bplus\s*[.!]?\s*$|"
    r"\badvantage|\bdesirable\b|\bdesired\b|\bfamiliar(?:ity)?\b|\bexposure\b|\bawareness\b|"
    r"\bnot\s+(?:required|mandatory)\b|\boptional\b|\bpreferabl[ey]\b|\b(?:is|are)\s+preferred\b|"
    r"\bcollaborat\w*|\balongside\b|\bwould\s+be\s+(?:great|nice|good)\b|\bideally\b|\bwilling(?:ness)?\s+to\s+learn\b",
    re.I,
)
OPTIONAL_HEADING_PATTERN = re.compile(
    r"nice|good[\s-]to[\s-]have|preferred|bonus|plus|desirable|optional|added\s+advantage", re.I
)
# Alternatives in one clause: "Node.js or Java", "such as Java, JavaScript", "and/or".
ALTERNATIVE_PATTERN = re.compile(
    r"\bor\b|and\s*/\s*or|\bsuch\s+as\b|\be\.g\.|\bany\b|\bequivalent\b|\bsimilar\b|\bcomparable\b|"
    r"\beither\b|\bone\s+or\s+more\b|\bat\s+least\s+one\b",
    re.I,
)
# Clauses are split on these so "ReactJS and Java or Golang" -> "Java or Golang" (required).
CLAUSE_SPLIT_PATTERN = re.compile(r"\band\b(?!\s*/)|;|:|\.\s|\bplus\b|\bwith\b|\balong\b", re.I)

# Role types that are never a fit, whatever the JD mentions (title only).
OTHER_ROLE_TITLE_PATTERN = re.compile(
    r"\b(swift|android|ios|flutter|react native|salesforce|sap|servicenow|mainframe|devops|sre|"
    r"site reliability|platform engineer|cloud engineer|data engineer|data scientist|"
    r"machine learning|ml engineer|qa|sdet|test engineer|automation tester|embedded|firmware|"
    r"network engineer|security engineer)\b",
    re.I,
)
# Other language stacks / backend (title only). These are dropped only when the JD also lacks
# the candidate's skills, so full stack roles that list Java/Python/.NET as secondary survive.
OTHER_STACK_TITLE_PATTERN = re.compile(
    r"\b(java(?!\s*script)|spring|python|django|\.net|dotnet|c#|c\+\+|golang|go developer|php|"
    r"laravel|ruby|rails|scala|kotlin|backend|back[\s-]end)\b",
    re.I,
)
# Other stacks mentioned in a JD body; used for generic titles ("Senior Software Engineer").
OTHER_STACK_DESC_PATTERN = re.compile(
    r"(\bjava\b(?!\s*script)|\bspring\s?boot\b|\bpython\b|\bdjango\b|(?<!\w)\.net\b|\bdotnet\b|"
    r"\bc#|\bgolang\b|\bscala\b|\bkotlin\b)",
    re.I,
)
# The candidate's distinctive skills, searched in title + description. Patterns avoid common
# English words ("react to", "express ideas", "mean") so plain prose doesn't count.
STRONG_SKILL_PATTERNS = {
    "angular": re.compile(r"\bangular(?:\s?js)?\b", re.I),
    "react": re.compile(r"\breact(?:\.?js)?\b(?!\s+(?:native|to|quickly|swiftly))", re.I),
    "node": re.compile(r"\bnode(?:\.?js)?\b", re.I),
    "express": re.compile(r"\b(?:(?i:express\.?js)|Express)\b"),
    "next.js": re.compile(r"\bnext\.?js\b", re.I),
    "nest.js": re.compile(r"\bnest\.?js\b", re.I),
    "typescript": re.compile(r"\btypescript\b", re.I),
    "rxjs": re.compile(r"\brxjs\b", re.I),
    "ngrx": re.compile(r"\bngrx\b", re.I),
    "redux": re.compile(r"\bredux\b", re.I),
    "mean/mern": re.compile(r"\b(?:MEAN|MERN)\b|\b(?i:me[ar]n[\s-]stack)\b"),
    "micro frontends": re.compile(r"\bmicro[\s-]?front[\s-]?ends?\b", re.I),
}
JAVASCRIPT_PATTERN = re.compile(r"\bjavascript\b", re.I)
# A title naming another stack is kept if the JD shows at least this many distinct core skills.
MIN_CORE_SKILLS_FOR_OTHER_STACK_TITLE = 2

# --- Experience (parsed from the JD) ------------------------------------------------------
TARGET_EXPERIENCE_YEARS = 8     # candidate level; JDs capped below this are rejected
MIN_MATCH_EXPERIENCE_YEARS = 6  # 6+, 7+, 8+, 9+, 10+ count as a match
MAX_MATCH_EXPERIENCE_YEARS = 10 # asks above this are kept but tagged above_target
MAX_PLAUSIBLE_YEARS = 20        # ignore "130 years of history" style numbers
MIN_OPEN_ENDED_YEARS = 5        # "2+"/"3+"/"4+" as the JD's highest ask = junior/mid role -> reject
# A years mention only counts when it is about experience (not "2 years contract").
EXPERIENCE_CONTEXT_PATTERN = re.compile(
    r"\b(experience|exp|expertise|background|hands[\s-]?on|industry|professional|relevant)\b", re.I
)
# "8+ years", "6 + years", "5-8 yrs", "4–7 years", "8 to 10 Years", "3–5+ years".
EXPERIENCE_PATTERN = re.compile(
    r"(?<![\d.])(\d{1,2})\s*(\+)?\s*(?:(?:-|–|—|to)\s*(\d{1,2})\s*(\+)?\s*)?(?:years?|yrs?)\b",
    re.I,
)
SENIOR_TITLE_PATTERN = re.compile(r"\b(senior|sr\.?|lead|staff|principal|architect)\b", re.I)
JUNIOR_TITLE_PATTERN = re.compile(r"\b(intern|internship|junior|jr\.?|fresher|trainee|graduate)\b", re.I)
EXCLUDED_SENIORITY = {"entry level", "internship"}

def get_api_key():
    # apify_api_key is the documented name (.env.example); APIFY_API_KEY / apify are accepted aliases.
    api_key = next(
        (os.getenv(n).strip() for n in ("apify_api_key", "APIFY_API_KEY", "apify") if (os.getenv(n) or "").strip()),
        "",
    )
    if not api_key:
        raise ValueError(
            "Missing Apify API key. Set apify_api_key in the .env file at the repo root "
            f"({ROOT / '.env'})."
        )
    return api_key


def build_payload(keyword, location, date_posted, limit):
    return {
        "keywords": keyword,
        "location": location,
        "datePosted": date_posted,
        "limitPerSource": limit,
        "under10Applicants": False,
        "autoConvertToAiSearch": True,
        "scrapeCompany": False,
    }


def normalize_job(job, keyword, location):
    return {
        "title": job.get("title"),
        "company": job.get("companyName") or job.get("company"),
        "link": job.get("link") or job.get("jobUrl") or job.get("url"),
        "description": job.get("descriptionText") or job.get("description"),
        "location": job.get("location") or job.get("jobLocation"),
        # Used only by the freshness check (date-only fallback), then removed from the output.
        "posted_date": job.get("postedDate") or job.get("postedAt") or job.get("publishedAt"),
        "posted_relative": job.get("postedAtRelative"),
        "job_id": job.get("id"),
        "seniority_level": job.get("seniorityLevel"),
        "employment_type": job.get("employmentType"),
    }


RELATIVE_AGE_PATTERN = re.compile(
    r"(\d+|an?|one)\s*(second|sec|minute|min|hour|hr|day|week|month|year)s?\s*ago", re.I
)
UNIT_HOURS = {
    "second": 1 / 3600, "sec": 1 / 3600, "minute": 1 / 60, "min": 1 / 60,
    "hour": 1, "hr": 1, "day": 24, "week": 168, "month": 720, "year": 8760,
}


def parse_relative_age_hours(text):
    """'5 hours ago' -> 5.0, 'Reposted 1 day ago' -> 24.0, 'Just now' -> 0.0, else None."""
    if not isinstance(text, str) or not text.strip():
        return None
    lowered = text.strip().lower()
    if lowered in ("just now", "moments ago", "now", "today"):
        return 0.0
    match = RELATIVE_AGE_PATTERN.search(lowered)
    if not match:
        return None
    count, unit = match.groups()
    count = 1 if count in ("a", "an", "one") else int(count)
    return float(count * UNIT_HOURS[unit])


def parse_posted_date(value):
    """Accepts 'YYYY-MM-DD', ISO datetimes, or epoch ms/s. Returns a date or None."""
    if value is None or isinstance(value, bool):
        return None
    try:
        if isinstance(value, (int, float)):
            seconds = value / 1000 if value > 1e11 else value
            return datetime.fromtimestamp(seconds).date()
        text = str(value).strip()
        if not text:
            return None
        return datetime.fromisoformat(text.replace("Z", "+00:00")[:32]).date() if "T" in text \
            else date.fromisoformat(text[:10])
    except (ValueError, OverflowError, OSError):
        return None


def job_age(job, today=None):
    """Return (age_hours, max_possible_age_hours).

    age_hours is exact-ish (from postedAtRelative) or None. When only a calendar date is
    known, max_possible_age_hours is the upper bound (posted at 00:00 that day). Both are
    None when no usable date exists.
    """
    hours = parse_relative_age_hours(job.get("posted_relative"))
    if hours is not None:
        if re.search(r"\b(day|week|month|year)s?\b", str(job.get("posted_relative")), re.I):
            # LinkedIn rounds down: "2 days ago" can mean up to 71h59m. Treat the
            # value as a lower bound and use the end of that day bucket as the age.
            hours = hours + 24 - 1 / 60
        return hours, hours
    posted = parse_posted_date(job.get("posted_date"))
    if posted is None:
        return None, None
    days_ago = max(((today or date.today()) - posted).days, 0)
    return None, float((days_ago + 1) * 24)


def freshness_reject_reason(job, from_24h_search, max_age_hours=MAX_JOB_AGE_HOURS, today=None):
    """Tag job['freshness'] / job['age_hours'] in place; return a reject reason or None."""
    age_hours, upper_bound = job_age(job, today)
    job["age_hours"] = round(age_hours, 2) if age_hours is not None else None

    if age_hours is not None:
        if age_hours > max_age_hours:
            return f"older than {max_age_hours}h ({job.get('posted_relative')})"
        job["freshness"] = "24h" if age_hours <= PRIORITY_AGE_HOURS else "48h"
        return None

    if from_24h_search:
        # LinkedIn applied the 24h filter; a date-only value can't prove otherwise
        # (time zones), unless it is clearly older than the max window.
        if upper_bound is not None and upper_bound - 24 > max_age_hours:
            return f"older than {max_age_hours}h (posted {job.get('posted_date')})"
        job["freshness"] = "24h"
        return None

    if upper_bound is None:
        return f"missing/invalid posted date ({job.get('posted_date')!r})"
    if upper_bound > max_age_hours:
        return f"may be older than {max_age_hours}h (posted {job.get('posted_date')})"
    job["freshness"] = "24h" if upper_bound <= PRIORITY_AGE_HOURS else "48h"
    return None


def location_priority(location_text):
    """0 = Hyderabad, 2 Bengaluru, 3 Pune, 4 Chennai, 5 = elsewhere in India / remote,
    None = outside India. (1 is reserved for fully remote jobs, see priority_bucket.)"""
    text = (location_text or "").lower()
    for priority, names in LOCATION_PRIORITY:
        if any(name in text for name in names):
            return priority
    if "india" in text or text.strip() in ("remote", "anywhere"):
        return OTHER_INDIA_PRIORITY
    return None


def parse_experience(text):
    """Return the JD's main experience ask as (min_years, max_years | None), or None.

    A JD often lists several asks ("8+ years overall, 5+ years React, 2+ years AWS"); the
    one with the highest minimum is the overall requirement. Only mentions near words like
    "experience" count, and implausible numbers ("130 years of history") are ignored.
    """
    if not isinstance(text, str) or not text:
        return None
    best = None
    for m in EXPERIENCE_PATTERN.finditer(text):
        window = text[max(0, m.start() - 40): m.end() + 80]
        if not EXPERIENCE_CONTEXT_PATTERN.search(window):
            continue
        low = int(m.group(1))
        high = int(m.group(3)) if m.group(3) else None
        if high is not None and high < low:
            continue  # not a range ("10 - 2 years")
        if not 1 <= low <= MAX_PLAUSIBLE_YEARS or (high or 0) > MAX_PLAUSIBLE_YEARS:
            continue
        if high is None:
            ask = (low, None)                        # "8+ years", "5 years"
        elif m.group(4):
            ask = (low, None) if high >= TARGET_EXPERIENCE_YEARS else (low, high)  # "3-5+" ~ 3-5
        else:
            ask = (low, high)                        # "5-8 years", "4 to 7 years"
        if best is None or ask[0] > best[0]:
            best = ask
    return best


def experience_fit(exp):
    """match | below_target | above_target | too_junior | unknown for a parse_experience result."""
    if exp is None:
        return "unknown"
    low, high = exp
    if high is not None and high < TARGET_EXPERIENCE_YEARS:
        return "too_junior"                          # capped below 8: "3-5", "4-7", "5-7 years"
    if high is None and low < MIN_OPEN_ENDED_YEARS:
        return "too_junior"                          # highest ask is "2+"/"3+"/"4+"
    if low > MAX_MATCH_EXPERIENCE_YEARS:
        return "above_target"                        # "12+", "14+"
    if low >= MIN_MATCH_EXPERIENCE_YEARS or (high is not None and high >= TARGET_EXPERIENCE_YEARS):
        return "match"                               # 6+..10+, "5-8", "4-8", "8-12"
    return "below_target"                            # "5+" / "5 years": kept, scorer decides


def core_skills_found(text):
    """Distinct candidate core skills mentioned in text (sorted list)."""
    text = text or ""
    return sorted(name for name, pattern in STRONG_SKILL_PATTERNS.items() if pattern.search(text))


def relevance_reject_reason(job):
    """Return why a job is clearly out of scope, or None to keep it.

    Reads the description as well as the title. Deliberately conservative: only drops what
    is obviously a mismatch. Anything borderline is kept and left to score_jobs.py.
    Sets job["experience_min"/"experience_max"/"experience_fit"/"core_skills"] as a side effect.
    """
    title = job.get("title") or ""
    description = job.get("description") or ""
    # "React Native" is mobile; don't let its "React" count as a core-stack match.
    title_no_rn = re.sub(r"react\s+native", "", title, flags=re.I)
    exp = parse_experience(description)
    fit = experience_fit(exp)
    skills = core_skills_found(f"{title_no_rn} {re.sub(r'react\s+native', '', description, flags=re.I)}")
    job["experience_min"], job["experience_max"] = exp if exp else (None, None)
    job["experience_fit"] = fit
    job["core_skills"] = skills

    if location_priority(job.get("location")) is None:
        return f"outside India ({job.get('location')})"
    if JUNIOR_TITLE_PATTERN.search(title):
        return "junior/intern title"
    # LinkedIn's seniority label is often wrong; trust a JD that explicitly asks 6+ years.
    if (job.get("seniority_level") or "").lower() in EXCLUDED_SENIORITY and not (
        exp and exp[0] >= MIN_MATCH_EXPERIENCE_YEARS
    ):
        return f"seniority: {job.get('seniority_level')}"
    if fit == "too_junior":
        low, high = exp
        asked = f"{low}-{high}" if high is not None else f"{low}+"
        return f"experience below {TARGET_EXPERIENCE_YEARS} years (JD asks {asked})"

    hard = HARD_EXCLUDE_TITLE_PATTERN.search(title)
    if hard:
        return f"unrelated role type in title ({hard.group(0)})"
    manager = MANAGER_TITLE_PATTERN.search(title)
    if manager:
        return f"management role in title ({manager.group(0)})"
    role = OTHER_ROLE_TITLE_PATTERN.search(title)
    if role and not CORE_TITLE_PATTERN.search(title_no_rn):
        return f"different role type in title ({role.group(0)})"
    reason = other_stack_title_reason(title_no_rn)
    if reason:
        return reason
    reason = jd_required_other_stack_reason(description)
    if reason:
        return reason
    other = OTHER_STACK_TITLE_PATTERN.search(title)
    if other and len(skills) < MIN_CORE_SKILLS_FOR_OTHER_STACK_TITLE:
        return (f"different stack in title ({other.group(0)}) and JD lacks Angular/React/Node "
                f"skills (found: {', '.join(skills) or 'none'})")
    if not PRIMARY_SKILL_TITLE_PATTERN.search(title_no_rn):
        ours = len(CANDIDATE_STACK_MENTIONS.findall(description))
        theirs = OTHER_STACK_MENTIONS.findall(description)
        if len(theirs) >= MIN_OTHER_STACK_MENTIONS and len(theirs) > ours:
            top = sorted({t.strip().lower() for t in theirs})[:3]
            return (f"JD centred on {', '.join(top)} ({len(theirs)} mentions vs {ours} "
                    f"Angular/React/Node/JS)")

    # Distinctive skills only, so prose like "react to incidents" doesn't count; JavaScript too.
    if not skills and not JAVASCRIPT_PATTERN.search(f"{title} {description}"):
        return "no Angular/React/Node/TypeScript/JavaScript in posting"
    # Generic title ("Senior Software Engineer") whose JD is another stack with only a passing
    # "JavaScript" mention: pure Java/Python/.NET work.
    if not skills and not CORE_TITLE_PATTERN.search(title_no_rn):
        other_desc = OTHER_STACK_DESC_PATTERN.search(description)
        if other_desc:
            return f"JD is {other_desc.group(0).strip()} work with no Angular/React/Node"
    return None


def other_stack_title_reason(title):
    """Reject any title that names a stack the candidate doesn't work in: "Java Full Stack",
    ".NET + React", "NET Core + Angular Developer", "Senior Software Engineer [Java + Angular]",
    "Principal Software Engineer (C#.NET with Azure)", "React, Python, AI",
    "Lead Software Engineer - React.js, ..., Node.js, Java"."""
    other = PRIMARY_OTHER_STACK_TITLE_PATTERN.search(title)
    if not other:
        return None
    return f"title names {other.group(0).strip()} (candidate doesn't work in Java/.NET/Python)"


def _is_heading(line):
    """Short line that introduces a section ("Good-to-Have Skills", "Requirements:")."""
    text = line.strip()
    if not text or text[0] in "-*•·" or len(text) > 60:
        return False
    if JD_OTHER_STACK_PATTERN.fullmatch(text) or OUR_STACK_PATTERN.fullmatch(text):
        return False                          # a bare skill line ("Python"), not a heading
    return text.endswith(":") or (len(text.split()) <= 6 and not re.search(r"[.,;]", text))


def jd_required_other_stack_reason(description):
    """Reason string when the JD requires Java / .NET / Python / ... (see JD_OTHER_STACK_PATTERN),
    or None when those only appear as optional or as an alternative to the candidate's stack."""
    text = (description or "").replace("&amp;", "&").replace("&nbsp;", " ")
    optional_section = False
    for raw_line in re.split(r"\n|•|·", text):
        line = raw_line.strip()
        if not line:
            continue
        if _is_heading(line):
            optional_section = bool(OPTIONAL_HEADING_PATTERN.search(line))
        if optional_section or not JD_OTHER_STACK_PATTERN.search(line):
            continue
        if OPTIONAL_MENTION_PATTERN.search(line):
            continue
        for clause in CLAUSE_SPLIT_PATTERN.split(line):
            other = JD_OTHER_STACK_PATTERN.search(clause)
            if not other:
                continue
            ours = OUR_STACK_PATTERN.search(clause)
            if ours and (ALTERNATIVE_PATTERN.search(clause) or re.search(
                    rf"(?:{OUR_STACK_PATTERN.pattern})\s*/|/\s*(?:{OUR_STACK_PATTERN.pattern})", clause, re.I)):
                continue                      # "Node.js, Java, or Python", "Python/Node.js"
            snippet = re.sub(r"\s+", " ", line)[:90]
            return f"JD requires {other.group(0).strip()} (\"{snippet}\")"
    return None


def _plain(text):
    """Normalise unicode hyphens / non-breaking spaces / HTML entities for pattern matching."""
    text = (text or "").replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"[\u2010-\u2015\u2212]", "-", text).replace("\u00a0", " ")


def is_fully_remote(job):
    """True when the location, title or JD says THIS job is fully remote. Hybrid is not remote.

    Order: "remote" in the location or a "- Remote" / "(Remote)" title wins. In the JD, an
    explicit statement about the job's arrangement ("Location: Gurgaon (Hybrid)", "Work Model:
    Hybrid", "This is a hybrid role", "Hybrid, Bangalore or Pune", "ranging from fully remote to
    office") means not remote, even if the company calls itself "a fully remote employer".
    Otherwise a remote phrase counts unless the JD also mentions hybrid / on-site, in which case
    only strong phrases ("fully remote", "remote-first", "100% remote") count."""
    location = _plain(job.get("location")).lower()
    title = _plain(job.get("title"))
    if "remote" in location:
        return True
    if REMOTE_TEXT_PATTERN.search(title):
        return True
    description = _plain(job.get("description"))
    if not REMOTE_TEXT_PATTERN.search(description):
        return False
    head = description[:200]
    if JOB_NOT_REMOTE_PATTERN.search(description) or re.search(
            r"^\W*(?:hybrid|on[\s-]?site)\b", head.strip(), re.I):
        return False
    if not NOT_REMOTE_PATTERN.search(description):
        return True
    return bool(STRONG_REMOTE_PATTERN.search(description))


def priority_bucket(job):
    """Sort bucket: 0 Hyderabad, 1 fully remote, 2+ other cities (see LOCATION_PRIORITY)."""
    loc = location_priority(job.get("location"))
    if loc == 0:
        return 0
    if job.get("remote"):
        return REMOTE_PRIORITY
    return loc if loc is not None else OTHER_INDIA_PRIORITY


def output_sort_key(job):
    """Hyderabad, then fully remote, then Bengaluru / Pune / Chennai / other India; inside each
    location 24h jobs first, then senior-level, then newest."""
    prio = job.get("location_priority")
    age = job.get("age_hours")
    return (
        prio if prio is not None else OTHER_INDIA_PRIORITY,
        0 if job.get("freshness") == "24h" else 1,
        seniority_rank(job),
        age if isinstance(age, (int, float)) else PRIORITY_AGE_HOURS,
    )


def seniority_rank(job):
    """0 = senior-level (senior title or JD asks 6+ years), 1 = otherwise. Used for sorting."""
    if job.get("experience_fit") in ("match", "above_target"):
        return 0
    return 0 if SENIOR_TITLE_PATTERN.search(job.get("title") or "") else 1


def apply_relevance_filter(jobs):
    """Split jobs into (kept, rejected); kept is sorted by location priority, then seniority."""
    kept, rejected = [], []
    for job in jobs:
        job = dict(job)
        reason = relevance_reject_reason(job)
        if reason:
            rejected.append({**job, "filter_reason": reason})
        else:
            job["remote"] = is_fully_remote(job)
            job["location_priority"] = priority_bucket(job)
            kept.append(job)
    kept.sort(key=lambda j: (j["location_priority"], seniority_rank(j)))  # stable within ties
    return kept, rejected


def run_actor(payload, api_key):
    """One synchronous actor run. Returns a list of raw job dicts.

    Raises RuntimeError with a message that never contains the API token.
    """
    try:
        response = requests.post(
            RUN_URL,
            # Token in the header, not the query string, so it can't leak into
            # exception messages or logs that print the request URL.
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.Timeout:
        raise RuntimeError(f"client timeout after {REQUEST_TIMEOUT_SECONDS}s")
    except requests.RequestException as error:
        raise RuntimeError(f"network error: {type(error).__name__}")

    if response.status_code in (401, 403):
        raise RuntimeError(
            f"HTTP {response.status_code}: Apify rejected the token "
            "(check apify_api_key in .env)"
        )
    if response.status_code == 408:
        raise RuntimeError("HTTP 408: actor run exceeded Apify's 300s sync limit (try a lower --limit)")
    if not response.ok:
        raise RuntimeError(f"HTTP {response.status_code}: {response.text[:300]}")

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError("response was not valid JSON")

    if not isinstance(data, list):
        # Apify error envelopes look like {"error": {"type": ..., "message": ...}}
        message = data.get("error", data) if isinstance(data, dict) else data
        raise RuntimeError(f"unexpected response shape: {str(message)[:300]}")

    return [item for item in data if isinstance(item, dict)]


def scrape_jobs(
    keywords=None,
    location="India",
    date_posted="pastWeek",
    limit=25,
    api_key=None,
    query_suffix="",
    label=None,
):
    """Scrape job postings for one location. Returns (jobs, failures)."""

    if api_key is None:
        api_key = get_api_key()
    if keywords is None:
        keywords = SEARCH_KEYWORDS

    all_jobs = []
    failures = []

    label = label or location

    for keyword in keywords:
        query = f"{keyword} {query_suffix}".strip()
        print(f"Searching: {query} | Location: {label} | limit {limit}", flush=True)
        payload = build_payload(query, location, date_posted, limit)

        try:
            raw_jobs = run_actor(payload, api_key)
        except RuntimeError as error:
            print(f"  FAILED: {error}", flush=True)
            failures.append({"keyword": query, "location": label, "error": str(error)})
            continue

        print(f"  {len(raw_jobs)} jobs", flush=True)
        all_jobs.extend(normalize_job(job, query, label) for job in raw_jobs)

    return all_jobs, failures


LINKEDIN_JOB_ID_PATTERN = re.compile(r"(?:/view/(?:[^/?]*-)?|currentJobId=)(\d{6,})")


def dedupe_key(job):
    """LinkedIn job id when available (same posting appears under in./www. hosts and
    different slugs), otherwise the normalized link."""
    if job.get("job_id"):
        return f"id:{job['job_id']}"
    link = job.get("link") or ""
    match = LINKEDIN_JOB_ID_PATTERN.search(link)
    if match:
        return f"id:{match.group(1)}"
    normalized_link = job_history.normalize_url(link)
    return f"link:{normalized_link}" if normalized_link else None


def apply_history(kept, history, today=None):
    """Split today's kept jobs against the cross-run ledger.

    Returns (to_process, skipped, retries): to_process = new jobs + jobs seen before whose
    processing failed (retryable), plus retryable jobs from earlier runs that today's scrape
    didn't return; skipped = jobs already fully processed. New jobs are registered in the
    ledger as "scraped". Mutates history; caller saves it.
    """
    to_process, skipped = job_history.split_new_and_seen(kept, history, today)
    today_keys = {job_history.job_key(j) for j in kept}
    for job in to_process:
        matched_key, entry = job_history.find_entry(history, job)
        if matched_key:
            today_keys.add(matched_key)   # a repost of a retryable job: don't re-queue the old copy
        if entry is None:
            job_history.update(history, job, "scraped", today=today)
        else:
            job["retry"] = True
            job["retry_status"] = entry.get("status")
            entry["last_seen"] = (today or date.today()).isoformat()
    retries = job_history.pending_retries(history, today_keys, today)
    return to_process + retries, skipped, retries


def remove_duplicates(jobs):
    """Remove duplicate jobs, keeping the first occurrence (24h-pass results come first, and
    locations are searched Hyderabad first).

    Duplicates are the same job id / link, or the same company + description under a different
    id (one opening listed once per city, or reposted). The kept copy lists the other copies'
    locations in "also_listed_in"."""

    unique_jobs = []
    seen_keys = {}

    for job in jobs:
        keys = [k for k in (dedupe_key(job), job_history.content_fingerprint(job)) if k]
        first = next((seen_keys[k] for k in keys if k in seen_keys), None)
        if first is not None:
            loc = job.get("location")
            if loc and loc != first.get("location") and loc not in first.get("also_listed_in", []):
                first.setdefault("also_listed_in", []).append(loc)
            continue
        for k in keys:
            seen_keys[k] = job
        unique_jobs.append(job)

    return unique_jobs


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Scrape LinkedIn jobs via Apify into output/raw_jobs.json")
    parser.add_argument(
        "--limit", type=int, default=None,
        help="override max results per query/location run (default: per-location limits in SEARCH_LOCATIONS)",
    )
    parser.add_argument(
        "--max-age-hours", type=int, default=MAX_JOB_AGE_HOURS,
        help=f"drop jobs older than this (default {MAX_JOB_AGE_HOURS}, max {MAX_JOB_AGE_HOURS})",
    )
    parser.add_argument("--no-fallback", action="store_true", help="24h search only; skip the 48h fallback pass")
    parser.add_argument("--max-keywords", type=int, default=None, help="only use the first N queries")
    parser.add_argument(
        "--location", action="append", default=None,
        help="only these locations (repeatable). Matches a SEARCH_LOCATIONS label (e.g. Hyderabad) "
             "or is used as free text. Default: " + ", ".join(l["label"] for l in SEARCH_LOCATIONS),
    )
    parser.add_argument("--no-filter", action="store_true", help="skip the local relevance filter")
    parser.add_argument(
        "--ignore-history", action="store_true",
        help="don't skip jobs already processed on earlier runs (output/seen_jobs.json is still updated)",
    )
    parser.add_argument("--dry-run", action="store_true", help="print the planned requests and exit; no API calls")
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be >= 1")
    if args.max_keywords is not None and args.max_keywords < 1:
        parser.error("--max-keywords must be >= 1")
    if not 1 <= args.max_age_hours <= MAX_JOB_AGE_HOURS:
        parser.error(f"--max-age-hours must be between 1 and {MAX_JOB_AGE_HOURS}")
    return args


def resolve_locations(names, limit_override):
    if names:
        by_label = {l["label"].lower(): l for l in SEARCH_LOCATIONS}
        locations = [
            by_label.get(n.lower(), {"label": n, "location": n, "limit": 10}) for n in names
        ]
    else:
        locations = SEARCH_LOCATIONS
    if limit_override:
        locations = [{**l, "limit": limit_override} for l in locations]
    return locations


def needs_fallback(count, limit):
    return count < limit * FALLBACK_TRIGGER_RATIO


def main(argv=None):
    args = parse_args(argv)
    keywords = SEARCH_KEYWORDS[: args.max_keywords] if args.max_keywords else SEARCH_KEYWORDS
    locations = resolve_locations(args.location, args.limit)
    primary_runs = len(keywords) * len(locations)
    max_results = len(keywords) * sum(l["limit"] for l in locations)
    fallback_note = (
        "no fallback" if args.no_fallback
        else f"+ up to {primary_runs} fallback runs ({FALLBACK_DATE_POSTED}, trimmed to "
             f"{args.max_age_hours}h) where the 24h pass returns < {FALLBACK_TRIGGER_RATIO:.0%} of the limit"
    )

    print(
        f"Plan: {len(keywords)} queries x {len(locations)} locations = {primary_runs} actor runs "
        f"({PRIMARY_DATE_POSTED}), max {max_results} results; {fallback_note}"
    )

    if args.dry_run:
        for loc in locations:
            for keyword in keywords:
                query = f"{keyword} {loc.get('query_suffix', '')}".strip()
                print(f"[{loc['label']}] " + json.dumps(build_payload(query, loc["location"], PRIMARY_DATE_POSTED, loc["limit"])))
        if not args.no_fallback:
            print(f"Fallback payloads are identical except datePosted={FALLBACK_DATE_POSTED!r}.")
        print("Dry run: no API calls made.")
        return 0

    try:
        api_key = get_api_key()
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    primary_jobs, fallback_jobs = [], []
    all_failures = []
    total_runs = 0

    def run(loc, keyword_list, date_posted):
        """Returns (jobs, failed)."""
        nonlocal total_runs
        total_runs += len(keyword_list)
        jobs, failures = scrape_jobs(
            keywords=keyword_list,
            location=loc["location"],
            date_posted=date_posted,
            limit=loc["limit"],
            api_key=api_key,
            query_suffix=loc.get("query_suffix", ""),
            label=loc["label"],
        )
        all_failures.extend(failures)
        return jobs, bool(failures)

    print(f"\n== Pass 1: posted in the last 24 hours ({PRIMARY_DATE_POSTED}) ==")
    fallback_plan = []
    for loc in locations:
        for keyword in keywords:
            jobs, failed = run(loc, [keyword], PRIMARY_DATE_POSTED)
            primary_jobs.extend(jobs)
            # Don't spend a fallback run on a search that just errored.
            if not failed and not args.no_fallback and needs_fallback(len(jobs), loc["limit"]):
                fallback_plan.append((loc, keyword))

    if fallback_plan:
        print(f"\n== Pass 2 (fallback): up to {args.max_age_hours}h, {len(fallback_plan)} under-filled searches ==")
        for loc, keyword in fallback_plan:
            fallback_jobs.extend(run(loc, [keyword], FALLBACK_DATE_POSTED)[0])

    if all_failures and len(all_failures) == total_runs:
        # Don't overwrite a previous good raw_jobs.json with an empty list.
        print(f"\nERROR: all {total_runs} searches failed; output not written.", file=sys.stderr)
        return 1

    # Freshness first, so a 24h-pass copy wins the dedupe over a fallback copy.
    fresh, stale = [], []
    for job, from_24h in [(j, True) for j in primary_jobs] + [(j, False) for j in fallback_jobs]:
        reason = freshness_reject_reason(job, from_24h, args.max_age_hours)
        if reason:
            stale.append({**job, "filter_reason": reason})
        else:
            job.pop("posted_date", None)   # only needed for the freshness check
            fresh.append(job)

    all_jobs = primary_jobs + fallback_jobs
    unique_jobs = remove_duplicates(fresh)

    if args.no_filter:
        kept, rejected = unique_jobs, []
    else:
        kept, rejected = apply_relevance_filter(unique_jobs)
    stale = remove_duplicates(stale)
    rejected = stale + rejected

    # Hyderabad first, then fully remote, then other cities; 24h jobs first inside each.
    kept.sort(key=output_sort_key)

    output_dir = ROOT / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Cross-run dedupe: only jobs not already processed on an earlier day go downstream.
    history = job_history.load_history()
    job_history.sync_from_tailored(history)
    if args.ignore_history:
        skipped, retries = [], []
        for job in kept:
            if job_history.job_key(job) not in history:
                job_history.update(history, job, "scraped")
        to_process = kept
    else:
        to_process, skipped, retries = apply_history(kept, history)
    if retries and not args.no_filter:
        # Jobs re-queued from earlier runs go through today's filter rules too.
        retry_ids = {id(j) for j in retries}
        retries, now_rejected = apply_relevance_filter(retries)
        for job in now_rejected:
            job_history.update(history, job, "filtered", reason=job["filter_reason"])
        rejected += now_rejected
        to_process = [j for j in to_process if id(j) not in retry_ids] + retries
    to_process = remove_duplicates(to_process)
    to_process.sort(key=output_sort_key)
    job_history.save_history(history)
    skipped_path = output_dir / "skipped_seen_jobs.json"
    skipped_path.write_text(json.dumps(
        [{"title": j.get("title"), "company": j.get("company"), "link": j.get("link"),
          "previous_status": history.get(job_history.job_key(j) or "", {}).get("status")}
         for j in skipped], indent=2, ensure_ascii=False), encoding="utf-8")

    output_path = output_dir / "raw_jobs.json"
    output_path.write_text(json.dumps(to_process, indent=2, ensure_ascii=False), encoding="utf-8")
    rejected_path = output_dir / "filtered_out_jobs.json"
    rejected_path.write_text(json.dumps(rejected, indent=2, ensure_ascii=False), encoding="utf-8")

    missing_core = sum(
        1 for j in kept if not (j["title"] and j["company"] and j["link"] and j["description"])
    )
    fresh_24 = sum(1 for j in kept if j.get("freshness") == "24h")

    print("\nJob scraping completed")
    print(f"Total jobs scraped: {len(all_jobs)} ({len(primary_jobs)} from 24h pass, {len(fallback_jobs)} from fallback)")
    print(f"Dropped as older than {args.max_age_hours}h / undated fallback: {len(stale)}")
    print(f"Unique fresh jobs: {len(unique_jobs)} "
          f"({len(fresh) - len(unique_jobs)} duplicates removed: same id/link, or same company + JD "
          f"listed in several cities / reposted)")
    print(f"Filtered out (not relevant): {len(rejected) - len(stale)} -> {rejected_path.name}")
    print(f"Relevant: {len(kept)} ({fresh_24} posted <24h, {len(kept) - fresh_24} posted 24-48h)")
    print(f"Already processed on earlier runs (skipped): {len(skipped)} -> {skipped_path.name}")
    print(f"Retrying earlier failures: {sum(1 for j in to_process if j.get('retry'))} "
          f"({len(retries)} not in today's results)")
    print(f"Sent to scoring: {len(to_process)}")
    if not args.no_filter:
        fits = {f: sum(1 for j in kept if j.get("experience_fit") == f)
                for f in ("match", "below_target", "above_target", "unknown")}
        print("Experience fit (kept): " + ", ".join(f"{k} {v}" for k, v in fits.items()))
    print(f"Failed searches: {len(all_failures)}/{total_runs}")
    if missing_core:
        print(f"WARNING: {missing_core} jobs missing title/company/link/description (check actor field names)")
    print(f"Output: {output_path}")
    write_excel(to_process, output_dir / "jobs.xlsx")
    return 0


def write_excel(jobs, path):
    """Local Excel copy of the jobs sent to scoring (no API calls). A failure is reported, not
    raised: the JSON output above is already written."""
    try:
        from export_excel import export, group_counts
        export(jobs, path)
        counts = group_counts(jobs)
        print(f"Excel: {path} ({len(jobs)} jobs: "
              + ", ".join(f"{g} {n}" for g, n in counts.items()) + ")")
    except Exception as error:  # e.g. openpyxl missing in this Python
        print(f"WARNING: Excel file not written ({type(error).__name__}: {error}). "
              "Install dependencies with: pip install -r requirements.txt", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
