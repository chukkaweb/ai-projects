"""Cross-run job history: skip jobs already processed on earlier days, retry failed ones.

The ledger is output/seen_jobs.json, a JSON object keyed by canonical job URL:

  {"https://www.linkedin.com/jobs/view/4486894590": {
      "link": "<original link>", "title": ..., "company": ...,
      "status": "scraped" | "score_failed" | "qualified" | "tailor_failed" | "rejected" | "saved"
                | "filtered",
      "score": 9, "attempts": 0, "reason": "...",
      "first_seen": "2026-11-25", "last_seen": "2026-11-25",
      "fingerprint": "<company + description hash, catches reposts under a new id>",
      "job": {...full job record, kept only while the job may still be retried...}}}

Terminal statuses ("rejected" = scored below the cutoff, "saved" = resume produced, "filtered" =
re-queued job dropped by a stricter relevance filter) are never
processed again. Every other status is retryable until MAX_ATTEMPTS failures or
RETRY_MAX_AGE_DAYS after first being seen. Each stage updates the ledger for its own step;
the scraper re-queues retryable jobs that LinkedIn didn't return again today.
"""
import hashlib
import json
import os
import re
import tempfile
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
HISTORY_PATH = ROOT / "output" / "seen_jobs.json"
TAILORED_PATH = ROOT / "output" / "tailored_jobs.json"

# "filtered" = a re-queued job that today's relevance filter rejects (rules got stricter).
TERMINAL_STATUSES = {"rejected", "saved", "filtered"}
MAX_ATTEMPTS = 3
RETRY_MAX_AGE_DAYS = 7
PRUNE_TERMINAL_AFTER_DAYS = 180

LINKEDIN_ID_PATTERN = re.compile(r"(?:/jobs/view/(?:[^/?#]*-)?|currentJobId=)(\d{6,})")
# LinkedIn pads some descriptions with "- undefined" lines; they differ between copies of a post.
FILLER_LINE_PATTERN = re.compile(r"(?im)^\s*[-*]?\s*undefined\s*$")
MIN_FINGERPRINT_TEXT = 300   # short / empty descriptions are too generic to fingerprint


def normalize_url(link):
    """Canonical form for comparing job links across runs.

    LinkedIn links collapse to https://www.linkedin.com/jobs/view/<id>, so the same posting
    under in./www. hosts, different slugs, or tracking params (refId, trackingId, position,
    pageNum, ...) gets one key. Other URLs lose their query string and fragment, the host is
    lowercased, and a trailing slash is dropped.
    """
    link = (link or "").strip()
    if not link:
        return None
    match = LINKEDIN_ID_PATTERN.search(link)
    if match and "linkedin." in link.lower():
        return f"https://www.linkedin.com/jobs/view/{match.group(1)}"
    parts = urlsplit(link if "://" in link else f"https://{link}")
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if host.endswith(".linkedin.com"):  # in.linkedin.com, uk.linkedin.com ... are the same site
        host = "linkedin.com"
    path = parts.path.rstrip("/")
    return urlunsplit(("https", host, path, "", "")) or None


def job_key(job):
    key = normalize_url(job.get("link"))
    if not key and job.get("job_id"):
        key = f"https://www.linkedin.com/jobs/view/{job['job_id']}"
    return key


def content_fingerprint(job):
    """Same company + same description = same posting, even under a different job id / URL.

    LinkedIn often lists one opening several times (one id per city, or reposted with a new id
    and a slightly different title). Returns None when the description is too short to be sure.
    """
    company = re.sub(r"[^a-z0-9]+", "", (job.get("company") or "").lower())
    text = FILLER_LINE_PATTERN.sub("", job.get("description") or "")
    text = re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()
    if not company or len(text) < MIN_FINGERPRINT_TEXT:
        return None
    return hashlib.sha1(f"{company}|{text}".encode("utf-8")).hexdigest()[:16]


def find_entry(history, job):
    """(key, entry) for a job: by canonical URL first, then by content fingerprint (a repost
    of a job seen earlier under another id). (None, None) when the job is new."""
    key = job_key(job)
    if key and key in history:
        return key, history[key]
    fp = content_fingerprint(job)
    if fp:
        for other_key, entry in history.items():
            if entry.get("fingerprint") == fp:
                return other_key, entry
    return None, None


def load_history(path=None):
    path = path or HISTORY_PATH
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must be a JSON object keyed by job URL")
    return data


def save_history(history, path=None, today=None):
    """Atomic write (temp file + rename) so a crash never leaves a half-written ledger."""
    path = path or HISTORY_PATH
    _prune(history, today or date.today())
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".seen_jobs.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def _prune(history, today):
    cutoff = (today - timedelta(days=PRUNE_TERMINAL_AFTER_DAYS)).isoformat()
    for key in [k for k, e in history.items()
                if e.get("status") in TERMINAL_STATUSES and e.get("last_seen", "") < cutoff]:
        del history[key]


def is_processed(entry):
    return bool(entry) and entry.get("status") in TERMINAL_STATUSES


def is_retryable(entry, today=None):
    if not entry or is_processed(entry):
        return False
    if entry.get("attempts", 0) >= MAX_ATTEMPTS:
        return False
    today = today or date.today()
    first_seen = entry.get("first_seen") or today.isoformat()
    return first_seen >= (today - timedelta(days=RETRY_MAX_AGE_DAYS)).isoformat()


def update(history, job, status, today=None, reason=None, score=None, failed=False, keep_job=None):
    """Record a stage outcome for a job. Returns the ledger entry (None if the job has no link)."""
    key = job_key(job)
    if not key:
        return None
    today_s = (today or date.today()).isoformat()
    entry = history.setdefault(key, {"first_seen": today_s, "attempts": 0})
    entry.update({
        "link": job.get("link") or entry.get("link"),
        "title": job.get("title") or entry.get("title"),
        "company": job.get("company") or entry.get("company"),
        "status": status,
        "last_seen": today_s,
    })
    fingerprint = content_fingerprint(job)
    if fingerprint:
        entry["fingerprint"] = fingerprint
    if score is not None:
        entry["score"] = score
    if failed:
        entry["attempts"] = entry.get("attempts", 0) + 1
    if reason:
        entry["reason"] = reason
    elif not failed:
        entry.pop("reason", None)
    # Keep the full record only while the job may be retried; terminal jobs need just the key.
    if keep_job is None:
        keep_job = status not in TERMINAL_STATUSES
    if keep_job:
        entry["job"] = {k: v for k, v in job.items() if k not in ("status", "reason")}
    else:
        entry.pop("job", None)
    return entry


def split_new_and_seen(jobs, history, today=None):
    """Returns (to_process, skipped). to_process = jobs never seen + seen-but-retryable jobs;
    skipped = jobs already processed (or out of retries), including reposts of a processed job
    under a new id (matched by content_fingerprint)."""
    to_process, skipped = [], []
    for job in jobs:
        _, entry = find_entry(history, job)
        if entry is None or is_retryable(entry, today):
            to_process.append(job)
        else:
            skipped.append(job)
    return to_process, skipped


def pending_retries(history, exclude_keys, today=None):
    """Retryable jobs from earlier runs that today's scrape didn't return, rebuilt from the
    stored record so they can go through scoring/tailoring again."""
    jobs = []
    for key, entry in history.items():
        if key in exclude_keys or not is_retryable(entry, today) or not entry.get("job"):
            continue
        jobs.append({**entry["job"], "retry": True, "retry_status": entry.get("status")})
    return jobs


def sync_from_tailored(history, path=None, today=None):
    """Pick up results written by the interactive /tailor-resume skill (it doesn't touch the
    ledger itself). Only promotes statuses; never resets a saved job."""
    path = path or TAILORED_PATH
    if not path.exists():
        return 0
    records = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for record in records:
        key = job_key(record)
        if not key:
            continue
        entry = history.get(key)
        status = record.get("status", "")
        if status == "saved" and (entry or {}).get("status") != "saved":
            update(history, record, "saved", today=today)
            changed += 1
        elif status.startswith("flagged") and entry and entry.get("status") == "qualified":
            entry["status"] = "tailor_failed"
            entry["reason"] = record.get("reason") or status
            changed += 1
    return changed


def merge_records(existing, new):
    """Merge tailored_jobs.json records by canonical link: new results replace old ones for the
    same job, everything else is preserved in its original order."""
    index = {}
    merged = []
    for record in list(existing) + list(new):
        key = job_key(record) or id(record)
        if key in index:
            merged[index[key]] = record
        else:
            index[key] = len(merged)
            merged.append(record)
    return merged
