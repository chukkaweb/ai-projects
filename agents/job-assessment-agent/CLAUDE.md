# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project State

Built. The full pipeline (scrape, score, tailor, validate, research, log) is implemented in
`scripts/`, gated by `.claude/hooks/resume_hook.py` and `.claude/skills/tailor-resume/SKILL.md`,
and deployable via `modal_app.py`. `PRD.md` is still the source of truth for scope and hard rules —
read it before changing pipeline behavior. This is a Claude Code Masterclass capstone demo project;
treat the PRD's hard rules as binding, not suggestions to redesign. `README.md` is a long
step-by-step tutorial for building the project, not reference documentation for the code.

## What This Builds

A job-application agent for a Senior Frontend / Angular / React / MEAN / MERN engineer (9+ years):
scrapes matching LinkedIn postings (Hyderabad first, then other Indian cities and India-remote), scores each against the base resume, tailors a resume for every job scoring 8+/10, logs qualifying jobs to a Google Sheet, saves
tailored resumes to per-job folders, and runs unattended once daily on Modal.

## Commands

There is no build step, linter, or test suite. Each script is a standalone stage run from the repo
root; each reads the previous stage's JSON from `output/` and writes its own.

```bash
pip install -r requirements.txt          # requests, python-dotenv, openpyxl
cp .env.example .env                     # fill in keys (see .env.example comments)
gws auth status                          # gws CLI must be authenticated for tailor/sheet steps

python3 scripts/scrape_jobs.py           # -> output/raw_jobs.json + output/jobs.xlsx (--dry-run = no API calls)
python3 scripts/score_jobs.py            # -> output/scored_jobs.json
python3 scripts/tailor_job.py            # automated path -> output/tailored_jobs.json (+ Drive)
python3 scripts/company_research.py      # adds company_notes to tailored_jobs.json in place
python3 scripts/write_sheet.py           # appends new rows to the Sheet
python3 scripts/export_excel.py          # rebuild jobs.xlsx locally (scrape already writes it)
                                         # (--input output/scored_jobs.json --qualified-only)
                                         # rows: Hyderabad, then fully remote, then other locations
python3 scripts/resume_privacy.py        # print the anonymised resume that scoring sends to the model

modal run modal_app.py                   # one-off remote run of the full pipeline
modal deploy modal_app.py                # deploy the daily cron (07:00 America/Chicago)
```

The interactive tailoring path is the `tailor-resume` skill (`/tailor-resume`), used instead of
`tailor_job.py` when running locally in Claude Code.

To exercise the validation hook without the skill, pipe a fake PreToolUse payload into it:
`echo '{"tool_input":{"file_path":"output/tailored/x.md","content":"..."}}' | python3 .claude/hooks/resume_hook.py; echo $?`
(exit 2 = blocked).

## Pipeline

Data flows through files in `output/` (gitignored):
`raw_jobs.json` → `scored_jobs.json` → `tailored/*.md` + `tailored_jobs.json` → Sheet.

**Cross-run dedupe** (`scripts/job_history.py`, ledger `output/seen_jobs.json`, JSON keyed by
`normalize_url(link)` — LinkedIn links collapse to `https://www.linkedin.com/jobs/view/<id>`,
others drop query/fragment/`www.`; entries also store a `fingerprint` = hash of company +
description, so reposts under a new job id are matched via `find_entry`). Statuses: `scraped`, `score_failed`, `qualified`,
`tailor_failed` (retryable, max 3 attempts / 7 days) and `rejected`, `saved`, `filtered` (terminal,
skipped; `filtered` = a re-queued retry job that today's stricter filter rejects).
`scrape_jobs.py` writes only new + retryable jobs to `raw_jobs.json` (re-queuing retryable jobs not
returned today from the stored copy, re-filtered and sorted with today's jobs) and lists skips in `skipped_seen_jobs.json`; `--ignore-history`
bypasses. `score_jobs.py` records per-job failures instead of crashing and reuses the stored score
for `qualified`/`tailor_failed` jobs. `tailor_job.py` skips `saved` jobs and **merges** into
`tailored_jobs.json`. The skill doesn't write the ledger; `sync_from_tailored()` picks up its
`saved` records on the next scrape/tailor run. `write_sheet.py` dedupes by normalized link. On
Modal, `output/` is the Volume `job-apply-agent-output` so the ledger persists.

1. **Scrape** (`scrape_jobs.py`) — Apify actor `curious_coder~linkedin-jobs-scraper`, sync run.
   Searches by **skills, not job titles**: 2 queries (`SEARCH_KEYWORDS`: Angular/React frontend at
   Senior/Lead/Staff level; Node/Express/MongoDB MEAN/MERN full stack) x 5 locations
   (`SEARCH_LOCATIONS`, priority order with per-location limits: Hyderabad 25, Bengaluru 12, Pune 8,
   Chennai 8, India-remote 10) = 10 runs (+ up to 10 fallback runs), max 126 results per pass. Plain "Remote" is not used as a location
   because LinkedIn returns worldwide onsite jobs for it. A local rule-based filter then reads the **JD, not just the
   title**: drops jobs outside India, junior titles, JDs whose main experience ask is capped below
   8 years (`3-5`, `4-7`; open-ended `6+`..`10+`, ranges reaching 8, and no-years JDs are kept;
   LinkedIn's "Entry level" label is ignored when the JD asks 6+), never-fit role types (DevOps,
   QA, data, mobile ...), platform/AI titles even with "Full Stack" in them (`HARD_EXCLUDE_TITLE_PATTERN`:
   SAP/CAP, Salesforce, Applied AI, AI/ML Engineer, GenAI, LLM, Guidewire ...), management titles
   (Manager, Director, AVP, Officer), and **Java / .NET / Python** (`OTHER_STACKS`; also C#, Go,
   PHP, Ruby, Kotlin, Scala, C++ — the candidate works in none of them): any title naming one
   (`other_stack_title_reason`, no exceptions: "NET Core + Angular", "[Java + Angular]",
   "React, ..., Node.js, Java"), and any JD that *requires* one (`jd_required_other_stack_reason`,
   line by line: optional mentions — "a plus", "nice to have", "familiarity", "collaborate with",
   lines under Good-to-Have/Preferred headings — and alternatives that include our stack —
   "Node.js, Java, or Python", "Python/Node.js" — are ignored). Kept jobs carry `experience_min/max`,
   `experience_fit` (`match`/`below_target`/`above_target`/`unknown`), `core_skills` and `remote`
   (fully remote from location/title/JD; an explicit hybrid statement about the job — "Work
   Model: Hybrid", "This is a hybrid role" — beats company-wide "fully remote employer" text). Dropped jobs go to `output/filtered_out_jobs.json`
   with a `filter_reason`; kept jobs get `location_priority` (0 Hyderabad, 1 fully remote, 2 Bengaluru, 3 Pune,
   4 Chennai, 5 other India). The filter
   only removes obvious mismatches; real fit is `score_jobs.py`'s job.
   **Freshness: 48h max, 24h first.** Pass 1 uses `datePosted=past24Hours`; a `pastWeek` fallback
   runs only for searches whose 24h pass returned < 50% of the limit, and its results are trimmed
   locally to 48h using `postedAtRelative` (day counts treated as rounded down) or `postedAt`.
   Undated fallback jobs are dropped; undated 24h-pass jobs are kept. `posted_date` is used only
   for this check and removed from the output. Jobs carry `freshness`
   (`24h`/`48h`) and `age_hours`; output (`output_sort_key`) is sorted **location first**
   (Hyderabad, fully remote, Bengaluru, Pune, Chennai, other India), then 24h first, then
   senior-level, then newest. Every run ends by writing `output/jobs.xlsx` (same rows, via
   `export_excel.export`); an Excel failure (e.g. no `openpyxl`) only prints a warning. Dedupe is
   by LinkedIn job id (falls back to normalized link) **and** by `content_fingerprint` (same
   company + description under another id, e.g. one opening listed per city); the first copy is
   kept with the other cities in `also_listed_in`. Flags: `--dry-run`, `--max-keywords`,
   `--limit`, `--location <label>`, `--no-filter`, `--no-fallback`, `--max-age-hours` (≤ 48). Exits non-zero (and keeps the
   old output) if every search fails.
2. **Score + Filter** (`score_jobs.py`) — one OpenRouter call per job, scoring 1-10 against
   an **anonymised** copy of `resume/base_resume.md` (`resume_privacy.py`: name, contact details,
   employer/client/project names and Education removed; skills, titles, durations and
   responsibilities kept). Tailoring still uses the full resume. and extracting `matched_must_haves`/`missing_must_haves` in the same call.
   Rubric is the `RUBRIC_PROMPT` constant (must-haves weighted heaviest, then seniority fit, then
   nice-to-haves as tiebreaker). The `score >= 8` cutoff is applied **in code**, not by a
   model-declared verdict. **Both qualified and rejected jobs are kept** with a `qualified` bool, so
   the reject count stays auditable ("10 scraped, 3 qualified" is the on-camera proof the filter works).
3. **Tailor** — reorder/reword only, never invent experience, employers, tools, dates, or metrics.
   Two implementations exist (see below).
4. **Validate** — `scripts/validate_resume.py` is the single rule (required Summary, Skills,
   Experience sections, short or `## Professional Summary`-style long headings; no placeholder
   markers, including bracketed fill-ins like `[Phone Number]`). It is shared by the hook and
   `tailor_job.py` so the two paths can't drift — change validation there only. Failures are
   recorded as `flagged_validation_failed` and never reach the Sheet. Note the placeholder check is a
   case-insensitive substring match (`todo`, `tbd`, `{{`, ...), so legitimate words containing those
   strings will also be flagged.
5. **Company Research** (`company_research.py`) — one OpenRouter call (`perplexity/sonar`) per
   `saved` job, 3-5 talking points stored as `company_notes`. Skips jobs that already have notes. A
   plain script, not a Claude Code subagent, because the Modal cron has no interactive session.
   Human context only — never written into the resume.
6. **Sheet** (`write_sheet.py`) — "Job Application Tracker"; creates the sheet on first run and
   caches its id back into `.env` as `google_sheet_id`. Appends only `status == "saved"` entries,
   deduped by job link. Columns: Job Title, Company, Job Link, Fit Score, Resume Path, Status
   (starts `"Not Applied"`), Timestamp, Company Notes.

### Two tailoring paths (interactive vs. automated)

| | Interactive | Automated |
|---|---|---|
| Driver | `.claude/skills/tailor-resume/SKILL.md` (live Claude) | `scripts/tailor_job.py` (OpenRouter) |
| Validation | `PreToolUse` hook on `Write` to `output/tailored/*` | direct `validate()` call |
| Destination | `~/Desktop/{company}-{slug}/Ganesh Chukka Resume.pdf` | Drive folder under `google_drive_folder_id` |
| Record field | `desktop_file` | `resume_link`, `drive_folder_link` |

`write_sheet.py` accepts either (`resume_link` or `desktop_file`). Keep the two paths behaviorally
equivalent when changing tailoring rules. Both build the PDF the same way: create a Google Doc,
format it with `scripts/format_resume_doc.py`, export to PDF, delete the intermediate Doc.

Scoring and tailoring use `nvidia/nemotron-3.5-lightning:free` via OpenRouter (the `MODEL`
constant in each script), so the unattended path needs no Anthropic API key.

### gws gotchas

- **Never use `gws docs +write`** with raw markdown — it inserts `#`/`##`/`-` as literal
  characters. Always go through `format_resume_doc.py`, which emits real headings, bold, italics,
  and native bullets via `batchUpdate`.
- `files` is a sub-resource of `drive`: `gws drive files export/delete`, not `gws files ...`.
- `--output` for `gws drive files export` is sandboxed to the current directory — `cd` into the
  target folder and use a relative filename; absolute paths are rejected.

## Modal deployment

`modal_app.py` runs the five scripts in order via `subprocess` inside one scheduled function.
- `/app/output` is the persistent Volume `job-apply-agent-output`, committed in `finally`.
- The image only ships `scripts/` and `resume/` (`add_local_dir`) and pip-installs dependencies
  directly, not from `requirements.txt` — new directories or dependencies must be added there too.
- Secrets come from Modal secrets `job-apply-agent-secrets` (the `.env` keys) and
  `gws-credentials` (`client_id`, `client_secret`, `refresh_token`, `type`), which are written to
  `~/.config/gws/credentials.json` at runtime because the container has no Keychain.
- The whole run is wrapped in try/except: on failure it sends the Telegram alert
  `JOB-APPLY-AGENT — WHAT BROKE` and re-raises. Preserve this — no silent failures.

## Hard Rules

- **8+/10 cutoff is non-negotiable** — nothing below it reaches tailoring, Sheet, or Desktop/Drive.
- **No fabrication** in tailored resumes — reorder/reword existing content only.
- **No auto-submitting applications** — the agent prepares; a human clicks apply.
- **No real candidate data** — this project never touches SSK's actual job-application pipeline;
  `resume/base_resume.md` is a synthetic stand-in resume.
- **Single niche** — Senior/Lead/Staff Frontend, Full Stack and MEAN/MERN roles (Angular, React,
  Node), Hyderabad first, then Bengaluru, Pune, Chennai and India-remote (`SEARCH_KEYWORDS` /
  `SEARCH_LOCATIONS` in `scrape_jobs.py`).
- **No silent failures** in the scheduled run (Telegram alert + re-raise, as above).

## Verification Per Step

- Scrape: returns N jobs with title, company, link, description.
- Score: every job has a numeric score; jobs below 8 are excluded from all downstream steps.
- Tailor: output resume has no placeholder text and passes validation.
- Sheet: row count matches qualifying-job count; every row has a working job link and resume
  reference.
- Desktop/Drive: folder count matches qualifying-job count; each folder has exactly one resume file.
- Modal: scheduled function deploys, `modal run` completes end to end, forced failure produces the
  named Telegram alert.
