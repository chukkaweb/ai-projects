"""Score scraped jobs 1-10 against the base resume and apply the hard 8+ cutoff.

Reads output/raw_jobs.json, writes output/scored_jobs.json (qualified + rejected,
so reject counts stay auditable).

Privacy: the resume sent to the model is the anonymised copy from resume_privacy.py, not the raw
base resume (no name, contact details, employer/client/project names or education).

Cross-run history (output/seen_jobs.json, see job_history.py): jobs already finished on an
earlier run are skipped; jobs already scored "qualified" whose tailoring failed reuse their
stored score instead of a new API call. A job whose API call fails is kept with score=None,
qualified=False and score_error, and is retried on the next run (up to job_history.MAX_ATTEMPTS).
"""
import os
import sys
import json
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import job_history  # noqa: E402
from resume_privacy import load_matching_resume  # noqa: E402

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "nvidia/nemotron-3.5-lightning:free"
QUALIFY_CUTOFF = 8

RUBRIC_PROMPT = """You are screening a job posting against a candidate's resume for fit.
The resume is anonymised (no name, contact details, employer, client or project names); judge fit
only on skills, years of experience, responsibilities and project work.

Score 1-10 using this rubric:
- Must-have skills/tools match (heaviest weight): does the resume cover the JD's explicitly
  listed required skills/tools?
- Years-of-experience fit: the candidate has 8-9+ years. Roles asking 6+, 7+, 8+, 9+ or 10+
  years (or a range reaching 8, e.g. "5-8", "8-12") are a full fit; do not score these down.
  Score down if the JD explicitly caps experience below 8 years ("3-5 years", "4-7 years"),
  wants notably more than ~10 years, or its level signals a different seniority than the resume
  (junior/entry, or pure people-management with no hands-on engineering). Prefer senior-level
  (Senior/Lead/Staff) roles.
- Match on actual skills, not job title: a generic title ("Senior Software Engineer", "Lead
  Engineer", "Staff Engineer") whose JD is Angular/React/TypeScript/Node work is a strong fit.
- Seniority/role-type match: e.g. senior IC Frontend (Angular/React) vs MEAN/MERN full-stack vs a
  differently-scoped role (backend-only, mobile-native, QA, lead/manager-only, etc).
  The candidate does NOT work in Java, .NET/C# or Python. If the JD requires any of them (even as
  a secondary or "mandatory secondary" skill), list it under missing_must_haves and score 6 or
  lower. Mentions that are only optional ("a plus", "nice to have") or one choice among
  alternatives that include Node.js ("Node.js, Java or Python") do not count against the fit.
- Nice-to-haves: bonus signal only, never offsets a missing must-have.

Score bands:
9-10 = meets/exceeds nearly all must-haves and experience fits.
7-8 = meets most must-haves, close experience fit.
5-6 = roughly half the must-haves, or a real experience/seniority mismatch.
1-4 = missing most must-haves or a fundamentally different role.

Respond with ONLY valid JSON, no markdown fences, in this exact shape:
{"score": <int 1-10>, "reasoning": "<1-3 sentences>", "matched_must_haves": ["..."], "missing_must_haves": ["..."]}

RESUME:
__RESUME__

JOB TITLE: __TITLE__
COMPANY: __COMPANY__
JOB DESCRIPTION:
__DESCRIPTION__
"""


def score_job(job, resume_text, api_key):
    prompt = (
        RUBRIC_PROMPT
        .replace("__RESUME__", resume_text)
        .replace("__TITLE__", str(job.get("title")))
        .replace("__COMPANY__", str(job.get("company")))
        .replace("__DESCRIPTION__", str(job.get("description")))
    )
    resp = requests.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
        },
        timeout=120,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    result = json.loads(content)

    return {
        **job,
        "score": result["score"],
        "reasoning": result["reasoning"],
        "matched_must_haves": result.get("matched_must_haves", []),
        "missing_must_haves": result.get("missing_must_haves", []),
        "qualified": result["score"] >= QUALIFY_CUTOFF,
    }


def score_jobs(jobs, resume_text, api_key, history=None, score_fn=score_job):
    """Score each job; one failure never stops the batch. Returns (scored, skipped).

    With a history ledger: terminal jobs are skipped, previously-qualified jobs reuse their
    stored score, and every outcome is recorded (qualified / rejected / score_failed).
    """
    scored, skipped = [], []
    for job in jobs:
        entry = history.get(job_history.job_key(job) or "") if history is not None else None
        if job_history.is_processed(entry):
            skipped.append(job)
            continue
        if (entry and entry.get("status") in ("qualified", "tailor_failed")
                and isinstance(entry.get("score"), (int, float)) and entry["score"] >= QUALIFY_CUTOFF):
            scored.append({**job, "score": entry["score"], "qualified": True, "score_reused": True,
                           **{k: entry["job"][k] for k in ("reasoning", "matched_must_haves",
                              "missing_must_haves") if k in entry.get("job", {})}})
            continue
        try:
            result = score_fn(job, resume_text, api_key)
            if not isinstance(result.get("score"), (int, float)):
                raise ValueError(f"non-numeric score: {result.get('score')!r}")
        except Exception as e:  # network, HTTP, bad JSON, missing keys
            reason = f"{type(e).__name__}: {e}"[:300]
            print(f"  score failed: {job.get('title')} @ {job.get('company')}: {reason}")
            scored.append({**job, "score": None, "qualified": False, "score_error": reason})
            if history is not None:
                job_history.update(history, job, "score_failed", reason=reason, failed=True)
            continue
        scored.append(result)
        if history is not None:
            status = "qualified" if result["qualified"] else "rejected"
            job_history.update(history, result, status, score=result["score"])
    return scored, skipped


if __name__ == "__main__":
    api_key = os.getenv("open_router_apikey") or os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise SystemExit("Missing open_router_apikey (or OPENROUTER_API_KEY) in .env")
    raw_path = ROOT / "output" / "raw_jobs.json"
    if not raw_path.exists():
        raise SystemExit(f"{raw_path} not found -- run scripts/scrape_jobs.py first")
    # Privacy: the scoring model sees only skills, experience, responsibilities and project work.
    # Name, contact details, employer/client/project names and education are removed first.
    resume_text = load_matching_resume(ROOT / "resume" / "base_resume.md")
    jobs = json.loads(raw_path.read_text(encoding="utf-8"))

    history = job_history.load_history()
    try:
        scored, skipped = score_jobs(jobs, resume_text, api_key, history)
    finally:
        job_history.save_history(history)  # keep progress even if something unexpected raises

    out_path = ROOT / "output" / "scored_jobs.json"
    out_path.write_text(json.dumps(scored, indent=2))

    qualified_count = sum(1 for j in scored if j["qualified"])
    failed_count = sum(1 for j in scored if j.get("score") is None)
    print(f"{len(scored)} scraped, {qualified_count} qualified, {failed_count} failed (will retry), "
          f"{len(skipped)} skipped as already processed -> {out_path}")
    if scored and failed_count == len(scored):
        raise SystemExit("ERROR: every job failed scoring -- check the OpenRouter key/model")
