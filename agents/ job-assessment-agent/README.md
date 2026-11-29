# AI Job Assessment Agent Using Claude Code

An AI-powered Job Assessment Agent that discovers relevant job opportunities, evaluates them against your professional profile, tailors your resume for qualified positions, researches companies, and tracks opportunities in Google Sheets.

The goal is to build an automated job-search workflow using **Claude Code, Apify, OpenRouter, Google Workspace CLI, Playwright, and Modal**.

---

# Table of Contents

1. [Project Overview](#1-project-overview)
2. [What We Are Building](#2-what-we-are-building)
3. [Technology Stack](#3-technology-stack)
4. [Overall Workflow](#4-overall-workflow)
5. [Prerequisites](#5-prerequisites)
6. [Step 1: Create the PRD.md File](#6-step-1-create-the-prdmd-file)
7. [Step 2: Initialize Claude Code and Create CLAUDE.md](#7-step-2-initialize-claude-code-and-create-claudemd)
8. [Step 3: Set Up Job Scraping Using Apify](#8-step-3-set-up-job-scraping-using-apify)
9. [Step 4: Configure OpenRouter API](#9-step-4-configure-openrouter-api)
10. [Step 5: Tailor Resumes Using Claude Code Skills](#10-step-5-tailor-resumes-using-claude-code-skills)
11. [Step 6: Track Applications in Google Sheets](#11-step-6-track-applications-in-google-sheets)
12. [Step 7: Browser Automation Using Playwright CLI](#12-step-7-browser-automation-using-playwright-cli)
13. [Step 8: Run the Agent Locally](#13-step-8-run-the-agent-locally)
14. [Step 9: Deploy the Agent Using Modal](#14-step-9-deploy-the-agent-using-modal)
15. [Execution Modes](#15-execution-modes)
16. [Additional Tools and References](#16-additional-tools-and-references)
17. [Best Practices and Important Considerations](#17-best-practices-and-important-considerations)
18. [Expected Final Outcome](#18-expected-final-outcome)
19. [Interview Questions](#19-interview-questions)

---

# 1. Project Overview

## What is an AI Job Assessment Agent?

An AI Job Assessment Agent is an automated system that discovers job postings, evaluates them against a candidate's resume, identifies suitable opportunities, and prepares customized resumes for strong matches.

It also researches companies, records job details in Google Sheets, and can run automatically on a scheduled basis.

### Project Objective

Build an AI agent that:

- Finds relevant job postings.
- Evaluates job descriptions against a candidate's resume.
- Scores each job based on skill and experience matching.
- Filters out irrelevant opportunities.
- Tailors the resume for every qualifying job.
- Validates the generated resume before saving it.
- Researches the hiring company.
- Tracks all jobs and application information in Google Sheets.
- Runs automatically every morning using Modal.
- Sends Telegram notifications if the automation encounters failures.

### Example

Suppose the agent discovers 10 job postings.

| Processing Stage | Number of Jobs |
|---|---:|
| Jobs discovered | 10 |
| Jobs evaluated | 10 |
| Qualified jobs | 3 |
| Rejected jobs | 7 |
| Tailored resumes generated | 3 |

The scoring mechanism should actually filter jobs rather than qualifying every discovered opportunity.

---

# 2. What We Are Building

The application consists of several independent but connected stages.

## Main Features

### 2.1 Job Discovery

Scrape job postings for the configured target position using Apify.

Example target positions:

- Senior Angular Developer
- Senior Front-End Developer
- Senior React Developer
- Senior Software Engineer
- MEAN Stack Developer
- MERN Stack Developer

### 2.2 Job Assessment and Scoring

Evaluate each discovered job against the candidate's base resume.

The assessment should consider:

- Required technical skills.
- Relevant professional experience.
- Front-end and backend technology requirements.
- Job responsibilities.
- Seniority level.
- Location and work arrangement.
- Required qualifications.

Only jobs meeting the configured qualification threshold should proceed to resume tailoring.

### 2.3 Resume Tailoring

Generate a customized resume for each qualifying job.

The customized resume should:

- Highlight relevant experience.
- Prioritize skills mentioned in the job description.
- Reorganize existing professional experience where appropriate.
- Use relevant keywords naturally.
- Preserve the candidate's actual experience and achievements.

A Claude Code Skill can be used to define the resume-tailoring instructions.

### 2.4 Resume Validation

Validate each generated resume before saving it.

The validation should check:

- No fabricated skills or experience.
- No invented project responsibilities.
- No unsupported achievements or metrics.
- Required resume sections are present.
- Formatting and structure are correct.
- The resume remains consistent with the base resume.

A Hook can be used to enforce validation during the interactive Claude Code workflow.

**Important:** If the agent runs independently in a hosted environment, validation must also be implemented in the application itself. A Claude Code Hook alone cannot guarantee validation in an unattended Python automation pipeline.

### 2.5 Company Research

Automatically research the company associated with each qualifying job.

The research should provide:

- Company overview.
- Main products and services.
- Industry information.
- Relevant technology or engineering context.
- Useful talking points for interviews.

### 2.6 Google Sheets Integration

Maintain a Google Sheet containing discovered and qualified job opportunities.

Track:

- Company name.
- Job title.
- Job description or job URL.
- Location.
- Job match score.
- Matching skills.
- Missing skills.
- Job status.
- Tailored resume location.
- Company research.
- Processing date.

### 2.7 Automated Execution

Deploy the application to Modal so that it can:

- Run automatically every morning.
- Execute the job discovery and assessment workflow.
- Generate tailored resumes.
- Update Google Sheets.
- Send Telegram notifications when something goes wrong.

---

# 3. Technology Stack

| Technology | Purpose |
|---|---|
| Claude Code | AI-assisted development and workflow orchestration during development |
| Claude Code Skills | Define reusable instructions for resume tailoring |
| Claude Code Hooks | Enforce validation or other actions during Claude Code workflows |
| Apify | Scrape LinkedIn job postings |
| OpenRouter | Access supported LLM APIs for runtime AI processing |
| Google Workspace CLI (gws) | Interact with Google Workspace services |
| Google Sheets | Store and track job opportunities |
| Playwright CLI | Browser automation |
| Modal | Host and schedule automated execution |
| Telegram | Send failure notifications |
| Python | Backend automation and processing scripts |

## Important Architecture Distinction

There are two different AI execution environments:

**Development-time AI**

Claude Code helps developers:

- Understand project requirements.
- Create application files.
- Implement features.
- Build reusable Skills.
- Review and modify code.

**Runtime AI**

The deployed application uses an LLM API, such as OpenRouter, to:

- Assess job descriptions.
- Score job matches.
- Tailor resumes.
- Research companies.

Claude Code does not need to remain open for the scheduled Modal application to run.

---

# 4. Overall Workflow

```text
                    AI JOB ASSESSMENT AGENT
                              |
                              v
                    Candidate Base Resume
                         resume.md
                              |
                              v
                    Job Discovery - Apify
                    (24h first, 48h max)
                              |
                              v
               Local Relevance Filter (JD-based)
                              |
                              v
           Cross-Run Dedupe (output/seen_jobs.json)
              already processed -> skipped
                              |
                              v
                    New / Retry Jobs Only
                              |
                              +-----> Local Excel Export (automatic)
                              |       (output/jobs.xlsx: Hyderabad > Remote > other cities)
                              v
                     Job Assessment
                      OpenRouter LLM
                              |
                              v
                     Job Match Scoring
                              |
                    +---------+---------+
                    |                   |
                    v                   v
               Strong Match        Poor Match
                    |                   |
                    v                   v
             Resume Tailoring        Rejected
             Claude Code Skill
                    |
                    v
              Resume Validation
                    |
                    v
              Save Tailored Resume
                    |
                    v
              Company Research
                    |
                    v
             Google Sheets Update
                    |
                    v
             Application Tracking
                    |
                    v
               Modal Deployment
                    |
                    v
             Scheduled Execution
                    |
                    v
             Telegram Notification
```

## Workflow Explanation

1. Load the candidate's base resume.
2. Retrieve job postings using Apify (posted in the last 24 hours first, 48 hours at most).
3. Normalize the job data and drop obvious mismatches with a local, JD-based filter.
4. Skip jobs already processed on an earlier day (normalized-URL ledger in `output/seen_jobs.json`);
   retry jobs whose processing failed.
5. Write the jobs to a local Excel file (`output/jobs.xlsx`) automatically at the end of every scrape:
   Hyderabad first, then fully remote, then other cities. No Google account needed.
6. Compare each new job description against the candidate's resume.
7. Generate a match score and explanation.
8. Reject jobs below the qualification threshold (8/10, applied in code).
9. Tailor resumes for qualified jobs.
10. Validate the generated resumes.
11. Save valid resumes.
12. Research the companies.
13. Record job information and resume references in Google Sheets (deduped by normalized job link).
14. Execute the workflow automatically using Modal.
15. Notify the user through Telegram if execution fails.

---

# 5. Prerequisites

Before starting, prepare the following:

- Claude Code CLI installed and configured.
- Apify account.
- OpenRouter account.
- Google Cloud project.
- Google OAuth credentials.
- Google Workspace CLI.
- Google Sheet.
- Playwright CLI.
- Modal account.
- Telegram bot and chat configuration, if using notifications.

### Install Dependencies

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Install project dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If requirements.txt is not available, install the required packages manually:

```bash
python -m pip install requests python-dotenv openpyxl
```

`openpyxl` is only needed for the local Excel export (`scripts/export_excel.py`).

#### Configure environment variables

```bash
cp .env.example .env    # then fill in the keys; never commit .env
```

The scripts read `apify` (or `APIFY_API_TOKEN`) for Apify and `open_router_apikey` (or
`OPENROUTER_API_KEY`) for OpenRouter.

#### Install and authenticate the Google Workspace CLI (only for Docs/Drive/Sheets steps)

```bash
gws --version        # "command not found" -> install gws first (see section 16)
gws auth setup       # interactive browser login; run this yourself
gws auth status      # auth_method must not be "none"
```

Without `gws`, scraping, scoring and the local Excel export still work; the resume PDF and
Google Sheet steps will fail.

## Required Credentials

| Credential | Purpose |
|---|---|
| Apify API Token | Access Apify scraper |
| OpenRouter API Key | Access LLM models |
| Google OAuth Credentials | Authenticate with Google Workspace |
| Google Sheet ID | Identify the tracking spreadsheet |
| Modal Token | Deploy and run scheduled application |
| Telegram Bot Token | Send Telegram alerts |
| Telegram Chat ID | Identify notification destination |

**Security:** Store credentials in environment variables or the hosting platform's secret-management system. Never commit API keys, OAuth credentials, or tokens to GitHub.

---

# 6. Step 1: Create the PRD.md File

## What is PRD.md?

PRD stands for Product Requirements Document.

It defines what we are building, why we are building it, how the application should behave, and what requirements must be satisfied.

Before asking Claude Code to implement the project, create a clear PRD.

### Why is PRD important?

Without a PRD:

- Requirements may be misunderstood.
- The implementation may become inconsistent.
- Important features may be missed.
- Claude Code may generate unnecessary functionality.
- The application architecture may not match the actual objective.

### What should the PRD contain?

Recommended sections:

1. Project Overview.
2. Problem Statement.
3. Project Objectives.
4. Candidate Profile.
5. Technology Stack.
6. Functional Requirements.
7. Job Discovery and Scraping.
8. Job Scoring and Assessment.
9. Resume Tailoring.
10. Resume Validation.
11. Company Research.
12. Google Sheets Integration.
13. Automation and Scheduling.
14. Notifications.
15. Security Requirements.
16. Error Handling.
17. Testing Strategy.
18. Acceptance Criteria.
19. Out-of-Scope Features.

### Candidate Profile

The candidate's professional profile should be documented accurately.

For this project, the target profile includes:

**Professional Experience:** 9+ years.

**Primary Skills:**

- Angular.
- TypeScript.
- JavaScript.
- HTML5.
- CSS3.
- SCSS.
- RxJS.
- NgRx.

**Additional Front-End Skills:**

- React.js.
- Redux.
- Redux Toolkit.
- Bootstrap.
- Tailwind CSS.

**Backend Skills:**

- Node.js.
- Express.js.
- MongoDB.
- REST APIs.
- GraphQL and Apollo.

**Additional Engineering Skills:**

- Micro Frontends.
- Application Performance Optimization.
- Component-Based Architecture.
- Authentication and Authorization.
- Jasmine and Karma.
- Playwright.
- Azure.
- Jenkins.
- Nginx.

The base resume should distinguish production experience from technologies currently being learned or practiced.

### Important

The PRD should define:

- Target job titles.
- Required experience range.
- Preferred locations.
- Remote, hybrid, and on-site preferences.
- Required and optional skills.
- Minimum match score.
- Resume validation rules.
- Application tracking requirements.

Do not start implementation until the requirements and scoring approach are sufficiently clear.

---

# 7. Step 2: Initialize Claude Code and Create CLAUDE.md

## What is CLAUDE.md?

`CLAUDE.md` is a project-level instruction file that provides Claude Code with persistent project context.

It helps Claude Code understand:

- Project purpose.
- Architecture.
- Coding standards.
- Technology choices.
- Project-specific rules.
- Development and testing commands.

### Initialization

Open the project directory in the terminal and start Claude Code.

```bash
cd job-assessment-agent

claude
```

Then run:

```text
/init
```

Claude Code can analyze the existing project and create an initial `CLAUDE.md` file.

### Customize CLAUDE.md

After initialization, review and modify the file according to the PRD.

Recommended sections:

```markdown
# Project Instructions

## Project Overview

AI-powered Job Assessment Agent.

## Project Objectives

- Discover relevant job postings.
- Assess job descriptions against the candidate profile.
- Score job opportunities.
- Tailor resumes for qualifying jobs.
- Validate generated resumes.
- Research companies.
- Update Google Sheets.
- Support automated execution through Modal.

## Technology Stack

- Python
- Claude Code
- Apify
- OpenRouter
- Google Workspace CLI
- Google Sheets
- Playwright
- Modal

## Development Guidelines

- Follow modular architecture.
- Keep business logic separate from integrations.
- Use environment variables for secrets.
- Validate all AI-generated outputs.
- Handle API failures and retries.
- Avoid duplicate job processing.
- Write tests for important business logic.

## Important Rules

- Never fabricate candidate experience.
- Never automatically submit job applications.
- Preserve the base resume.
- Validate tailored resumes before saving.
- Ask before making significant architecture changes.
```

**Best practice:** Keep `CLAUDE.md` focused on project-wide instructions. Put detailed, reusable workflows in separate Skills.

---

# 8. Step 3: Set Up Job Scraping Using Apify

## What is Apify?

Apify is a platform for web scraping and browser automation.

It provides ready-made Actors that can collect information from websites and return structured results.

For this project, we use Apify to discover LinkedIn job postings.

### Selected Apify Actor

**LinkedIn Jobs Scraper**

Reference:

https://apify.com/curious_coder/linkedin-jobs-scraper

(Actor id used in code: `curious_coder~linkedin-jobs-scraper`, called as a synchronous run.)

### Objective

Use the selected Apify LinkedIn Jobs Scraper Actor to retrieve job postings.

The intention is to use the existing Apify Actor rather than building a LinkedIn scraper from scratch.

### Setup Steps

1. Open the Apify Actor URL.
2. Review the Actor documentation.
3. Create or sign in to an Apify account.
4. Configure the search parameters.
5. Test the Actor manually.
6. Confirm that the expected job information is returned.
7. Obtain the Apify API token.
8. Integrate the Actor into the application.

### Example Search Criteria

For this project, job searches can include:

```text
Senior Angular Developer
Senior Front-End Developer
Senior React Developer
Senior Software Engineer
MEAN Stack Developer
MERN Stack Developer
```

The search criteria should also consider:

- Experience level.
- Location.
- Employment type.
- Remote or hybrid preference.
- Date posted.
- Required technologies.

#### What the implementation actually does

The final `scripts/scrape_jobs.py` searches by **skills, not job titles**. LinkedIn's AI search
matches the whole posting, so a skills query also finds generic titles such as
"Senior Software Engineer" whose JD is Angular/React work.

| Setting | Value |
|---|---|
| Queries (`SEARCH_KEYWORDS`) | Angular/React frontend at Senior/Lead/Staff level; Node/Express/MongoDB MEAN/MERN full stack |
| Locations (`SEARCH_LOCATIONS`, priority order, per-run limit) | Hyderabad 25, Bengaluru 12, Pune 8, Chennai 8, India-remote 10 |
| Runs per pass | 2 queries x 5 locations = 10 actor runs, max 126 results |

Plain "Remote" is not used as a location because LinkedIn returns worldwide onsite jobs for it;
remote is searched inside India instead.

### Local Relevance Filter (reads the JD, not just the title)

After scraping, a rule-based filter (no API calls) removes only obvious mismatches. Real fit is
decided later by the LLM score.

- Drops jobs outside India and junior titles.
- **Experience:** target 8+ years. Open-ended asks (`6+`, `7+`, `8+`, `10+`), ranges that reach 8
  (`5-8`, `8-12`) and JDs with no years are kept. JDs capped below 8 (`3-5`, `4-7`) are dropped.
  LinkedIn's "Entry level" label is ignored when the JD itself asks 6+ years.
- **Role type:** never-fit role types (DevOps, SRE, QA, data, mobile ...) are dropped. So are
  platform and AI roles even when the title also says Full Stack (SAP/CAP, Salesforce, Applied AI,
  AI/ML Engineer, GenAI, LLM), and management titles (Manager, Director, AVP, Officer).
- **Stack (Java / .NET / Python):** the candidate does not work in Java, .NET/C#, Python (or Go,
  PHP, Ruby, Kotlin, Scala, C++), so these jobs are ignored even when that stack is only a
  secondary skill:
  - any **title** naming one: "Java Full Stack", ".Net Lead Engineer", "NET Core + Angular
    Developer", "Senior Software Engineer [Java + Angular]", "Principal Software Engineer (C#.NET
    with Azure)", "Senior Full Stack Developer (.Net + React/Angular)", "React, Python, AI";
  - any **JD that requires** one: "Strong experience in .NET / C#", "Build applications using
    Angular, Java, and PCF", "Mandatory Secondary Skills: .NET / Java", "TypeScript, React,
    Node.js, and Python".
  - Still kept: optional mentions ("Python is a plus", "nice to have", "familiarity with Java",
    anything under a "Good-to-Have" / "Preferred" heading, "collaborate with .NET developers") and
    alternatives that include the candidate's stack ("Node.js, Java, .NET, or Python",
    "Python/Node.js"). The reason is recorded, e.g. `JD requires .NET ("Strong experience in .NET")`.
- **Remote:** kept jobs get `remote = true` only when the location, title or JD says **this job**
  is fully remote ("Remote, India", "- Remote", "India (remote)", "remote-first"). A statement
  that the job is hybrid ("Work Model: Hybrid", "This is a hybrid role", "Hybrid, Bangalore")
  wins over company-wide remote talk ("we are a fully remote employer").
- Kept jobs carry `experience_min`, `experience_max`, `experience_fit`, `core_skills` and
  `location_priority` (0 Hyderabad, 1 fully remote, 2 Bengaluru, 3 Pune, 4 Chennai, 5 other India).
- Everything dropped goes to `output/filtered_out_jobs.json` with a `filter_reason`, so the filter
  stays auditable.

### Freshness: 24 Hours First, 48 Hours Maximum

- Pass 1 asks the actor for `datePosted=past24Hours` for every query and location.
- A fallback pass (`pastWeek`, the smallest actor window covering 48h) runs only for searches whose
  24h pass returned less than half their limit. Its results are trimmed locally to 48h using
  `postedAtRelative` ("5 hours ago") or `postedAt`. The posting date is used only for this check
and is not written to the output files.
- Every job gets `freshness` (`24h` / `48h`) and `age_hours`.
- **Output order** (`raw_jobs.json` and `jobs.xlsx`): **location first** — Hyderabad, then fully
  remote, then Bengaluru, Pune, Chennai and other India — and inside each location 24h jobs
  first, then senior-level roles, then newest. Retry jobs carried over from earlier runs go
  through today's filter again and are sorted in with the rest (re-queued jobs the stricter
  filter now rejects get the final status `filtered`).

### Duplicate Tracking Across Daily Runs

The same posting usually shows up for several days in a row. Without tracking, the daily run would
pay to score and tailor it again every morning. Duplicate detection is done **locally**, not by
Apify or LinkedIn, using a plain JSON ledger (no database): `output/seen_jobs.json`.

**1. URLs are normalized before comparison** (`scripts/job_history.py` -> `normalize_url`):

```text
https://in.linkedin.com/jobs/view/senior-angular-dev-at-acme-4486894590?position=2&refId=..&trackingId=..
https://www.linkedin.com/jobs/view/4486894590/
https://www.linkedin.com/jobs/search/?currentJobId=4486894590
            all become  ->  https://www.linkedin.com/jobs/view/4486894590
```

LinkedIn links reduce to the numeric job id. Other URLs lose their query string (tracking
parameters), fragment, `www.` and trailing slash, and the host is lowercased.

**1b. Reposts are caught by content, not just URL** (`content_fingerprint`). LinkedIn often lists
one opening several times under different job ids: once per city (the same EY role in Hyderabad,
Bengaluru, Pune and Chennai) or reposted with a slightly different title. Jobs with the same
company and the same description (ignoring LinkedIn's `- undefined` filler lines and whitespace)
are treated as one posting:

- within a run, only the first copy is kept (Hyderabad is searched first, so it wins) and the
  other cities are listed in `also_listed_in`;
- across runs, the ledger stores each job's fingerprint, so a repost of a job already rejected or
  saved is skipped even though its URL is new.

Descriptions shorter than 300 characters are not fingerprinted (too generic to be sure).

**2. Each job's progress is recorded in the ledger**, keyed by normalized URL:

| Status | Set by | Meaning | Next run |
|---|---|---|---|
| `scraped` | scrape | new, not scored yet | retried |
| `score_failed` | score | scoring API call failed | retried |
| `qualified` | score | scored 8+ | retried for tailoring (score reused, no new API call) |
| `tailor_failed` | tailor | validation or Docs/Drive failure | retried for tailoring (score reused) |
| `rejected` | score | scored below 8 | **skipped** |
| `saved` | tailor | resume produced | **skipped** |

**3. Only new and retryable jobs go downstream.** `scrape_jobs.py` writes only those to
`output/raw_jobs.json`, and lists the skipped ones in `output/skipped_seen_jobs.json`. Retryable
jobs that LinkedIn did not return again today are re-queued from the copy stored in the ledger.
Retries stop after 3 failed attempts or 7 days after the job was first seen.

**4. The Google Sheet is deduped by the same normalized link**, so a posting seen with different
tracking parameters never gets a second row. `tailored_jobs.json` is merged instead of
overwritten: older records are kept, and a job's new result replaces its old one.

Useful commands:

```bash
python3 scripts/scrape_jobs.py --ignore-history   # process every relevant job again (ledger still updated)
cat output/skipped_seen_jobs.json                 # what was skipped today and why
rm output/seen_jobs.json                          # forget all history (next run treats every job as new)
```

**Prompt used to build this:**

```text
Update the Job Assessment Agent to avoid duplicate jobs across daily executions.
Handle duplicate detection locally rather than relying on Apify or LinkedIn.
- Check newly scraped job URLs against previously saved job records.
- Normalize URLs and remove tracking parameters before comparison.
- Skip jobs that have already been processed.
- Send only new jobs for AI scoring and resume tailoring.
- Allow retrying jobs that were scraped but failed during processing.
- Prevent duplicate Google Sheets entries.
- Use existing JSON files for persistent tracking; avoid introducing a database.
Test duplicate detection using sample data without making real Apify API calls.
```

### Claude Code Prompt

Start by asking Claude Code to configure the Apify integration.

```text
I want to use the following Apify LinkedIn Jobs Scraper Actor:

https://apify.com/curious_coder/linkedin-jobs-scraper

Please review the Actor documentation and help me integrate it into our AI Job Assessment Agent.

I only want to use this existing Apify Actor for job scraping.

First, inspect the project requirements and explain the integration approach.

Set it up and let me know once the integration is completed.

Do not implement unrelated functionality.
```

### Job Scoring: Ask Questions Before Implementation

Before implementing the scoring engine, ask Claude Code to discuss the scoring criteria.

```text
Before implementing the job assessment and scoring functionality, I want you to ask me questions and plan the scoring mechanism.

We need to decide how jobs will be evaluated against my base resume.

Consider:

- Technical skill matching.
- Required years of experience.
- Job responsibilities.
- Seniority level.
- Front-end versus backend requirements.
- Preferred job location.
- Remote and hybrid preferences.
- Required versus optional skills.

Propose a scoring model and explain how each criterion contributes to the final score.

Do not start implementation until we agree on the scoring criteria.
```

### Resume Privacy During Job Matching

The scoring model never sees personal details. `scripts/score_jobs.py` sends an **anonymised**
copy of the resume, built by `scripts/resume_privacy.py`:

| Removed | Kept |
|---|---|
| Name and contact block (location, phone, email, LinkedIn/GitHub) | Skills and tools |
| Employer names -> "Employer 1", "Employer 2" | Job titles and years of experience |
| Client lines and client names -> "Client 1" | Responsibilities and achievements |
| Project names -> "Project 1", ... | Project work and technologies |
| Education section | Dates and durations |
| Any stray email, phone number or URL | |

The original `resume/base_resume.md` is never changed. Tailoring still uses the full resume,
because the tailored resume is the one you send to employers. To see exactly what the scoring
model receives:

```bash
python3 scripts/resume_privacy.py
```

### Example Scoring Model

The following is an illustrative starting point, not a finalized scoring configuration.

| Criteria | Example Weight |
|---|---:|
| Technical skill match | 35% |
| Relevant experience | 25% |
| Job responsibilities | 20% |
| Seniority alignment | 10% |
| Location and work preference | 10% |
| **Total** | **100%** |

Example qualification rule:

```text
Score >= 8/10  -> Qualified
Score < 8/10   -> Rejected
```

The final threshold and weights should be agreed upon before implementation.

### Expected Result

For each job, the agent should produce:

- Job title.
- Company name.
- Job URL.
- Location.
- Job description.
- Match score.
- Matching skills.
- Missing skills.
- Assessment explanation.
- Qualification status.

### Modern Note

Apify Actors may change their input parameters, output schema, pricing, or availability. Always verify the current Actor documentation and test its output before depending on it.

LinkedIn scraping must comply with the applicable platform terms, privacy requirements, and relevant laws.

---

# 9. Step 4: Configure OpenRouter API

## What is OpenRouter?

OpenRouter provides an API interface to access supported large language models from different providers.

For this project, it can be used as the runtime AI provider for job assessment, resume tailoring, and company research.

### Why OpenRouter?

- Access different supported LLM models through an API.
- Use a centralized API integration.
- Experiment with available models.
- Compare model quality and cost.
- Avoid coupling the application to a single model provider.

Some models may offer free usage subject to availability, rate limits, and provider conditions.

### Setup Steps

1. Visit the OpenRouter website.
2. Create an account.
3. Open the API key management or preferences section.
4. Create an API key.
5. Store the API key securely.
6. Configure it in the application environment.
7. Select an appropriate model.
8. Test the API connection.

Reference:

https://openrouter.ai/

### Environment Configuration

Example `.env` file:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=your_selected_model
```

Use the exact model identifier supported by OpenRouter.

### Claude Code Prompt

```text
Now we need to configure OpenRouter as the runtime LLM provider for our AI Job Assessment Agent.

Please review the project architecture and identify where OpenRouter should be integrated.

We need to use it for:

1. Job description assessment.
2. Job match scoring.
3. Resume tailoring.
4. Company research.

Before implementation:

- Explain the integration architecture.
- Identify the required environment variables.
- Explain how model configuration will work.
- Explain error handling and API retries.

Use secure environment-variable configuration.

Do not expose or hardcode API keys.
```

### Important Architecture Note

Claude Code and OpenRouter have different responsibilities.

| Claude Code | OpenRouter |
|---|---|
| Development assistant | Runtime LLM API provider |
| Helps write application code | Processes application AI requests |
| Creates and modifies project files | Returns model-generated responses |
| Supports Skills and Hooks | Supports model API integration |
| Used during development | Used during automated execution |

---

# 10. Step 5: Tailor Resumes Using Claude Code Skills

## What is a Claude Code Skill?

A Skill is a reusable set of instructions that helps Claude Code perform a specific task consistently.

For this project, we need a resume-tailoring Skill.

### Objective

Generate a customized resume for every job that meets the qualification threshold.

The Skill should use:

- Candidate base resume.
- Job description.
- Job match assessment.
- Relevant candidate experience.
- Resume formatting rules.

### Resume Tailoring Rules

The Skill should:

1. Read the candidate's base resume.
2. Read the target job description.
3. Identify relevant technical skills.
4. Prioritize relevant professional experience.
5. Improve wording and keyword alignment.
6. Preserve factual accuracy.
7. Avoid inventing achievements.
8. Save the tailored resume separately.
9. Preserve the original base resume.

### Example Skill Location

```text
.claude/
└── skills/
    └── tailor-resume/
        └── SKILL.md
```

### Example Skill Responsibilities

```markdown
# Resume Tailoring Skill

## Objective

Tailor the candidate's base resume to match a specific job description.

## Inputs

- Base resume
- Job description
- Job assessment results

## Instructions

1. Analyze the job requirements.
2. Identify matching candidate skills.
3. Prioritize relevant experience.
4. Align resume language with job requirements.
5. Preserve factual accuracy.
6. Do not invent skills, projects, achievements, or metrics.
7. Do not add technologies that the candidate has not used.
8. Maintain a professional resume structure.
9. Save the generated resume in the designated output directory.

## Validation

Ensure the tailored resume is consistent with the base resume.
```

### Google Workspace CLI (gws) Setup

The original workflow also includes using the Google Workspace CLI repository.

Reference:

https://github.com/googleworkspace/cli

The Google Workspace CLI can help interact with Google Workspace services.

### Setup Steps

1. Open the Google Workspace CLI repository.
2. Review the installation instructions.
3. Install the CLI using the documented method.
4. Configure Google authentication.
5. Verify that the CLI is working.
6. Use it where appropriate in the resume and Google Sheets workflow.

### Claude Code Prompt

```text
For the next stage, we need to implement resume tailoring.

Please review the project requirements and create a reusable Claude Code Skill for tailoring resumes.

The Skill should:

- Read my base resume.
- Read the target job description.
- Identify relevant skills and experience.
- Generate a job-specific resume.
- Preserve factual accuracy.
- Never invent experience, skills, achievements, or metrics.
- Save each tailored resume separately.

Also review the Google Workspace CLI repository:

https://github.com/googleworkspace/cli

Check whether gws is installed and help me configure it if required.

If installation or authentication fails, explain the error and guide me through resolving it.

Do not overwrite my original base resume.
```

### Resume Validation Using Hooks

A Claude Code Hook can execute a command when a configured Claude Code event occurs.

For this project, a validation Hook can be used to check the generated resume before it is saved or accepted in the interactive workflow.

Example validation responsibilities:

- Check required sections.
- Check file format.
- Detect missing content.
- Compare generated content against the source resume.
- Identify unsupported claims.

**Modern Note:** A Hook is not a substitute for application-level validation. Implement the same essential validation rules in Python so they also run during automated Modal execution.

---

# 11. Step 6: Track Applications in Google Sheets

## Objective

Create a Google Sheet to track job opportunities and resume-tailoring progress.

Google Sheets acts as a central tracking interface for the job assessment workflow.

### Claude Code Prompt

```text
Now we need to create a Google Sheet to track our job opportunities and application progress.

Before creating it, please understand the project requirements and ask me questions if any important details are missing.

First, propose the Google Sheet structure.

Consider tracking:

- Company name.
- Job title.
- Job description URL.
- Job location.
- Match score.
- Matching skills.
- Missing skills.
- Qualification status.
- Tailored resume location.
- Company research.
- Application status.
- Date discovered.
- Last updated date.

Explain the proposed columns and how the application will update them.

Wait for my confirmation before creating or modifying the Google Sheet.
```

### Recommended Google Sheet Columns

| Column | Description |
|---|---|
| Job ID | Unique identifier for the job |
| Date Discovered | Date the job was discovered |
| Company | Company name |
| Job Title | Position title |
| Location | Job location |
| Job URL | Original job posting URL |
| Experience Required | Required experience |
| Match Score | Assessment score |
| Matching Skills | Skills found in both resume and JD |
| Missing Skills | Required skills not found in resume |
| Assessment | AI-generated explanation |
| Qualification Status | Qualified or Rejected |
| Tailored Resume | File location or link |
| Company Research | Research summary |
| Application Status | Current application progress |
| Last Updated | Most recent processing date |

### Application Status Examples

```text
DISCOVERED
SCORED
QUALIFIED
REJECTED
TAILORED
VALIDATION_FAILED
READY_TO_APPLY
APPLIED
INTERVIEW
REJECTED_BY_COMPANY
OFFER
```

These are example workflow statuses. The final set should be agreed upon during implementation.

### Google Workspace Authentication

For Google Sheets integration, configure Google Cloud authentication.

Typical steps:

1. Open Google Cloud Console.
2. Create or select a Google Cloud project.
3. Enable the required Google APIs.
4. Configure OAuth consent and credentials.
5. Create the appropriate OAuth client.
6. Configure authentication through the selected Google Workspace CLI workflow.
7. Authorize access to the required Google account.
8. Verify access to the target Google Sheet.

The exact authentication flow depends on the Google Workspace CLI version and the selected OAuth configuration.

### Google Sheets Integration

The application should:

- Create or identify the tracking spreadsheet.
- Insert job information.
- Update existing job rows.
- Avoid duplicate records.
- Store links to tailored resumes.
- Update processing and application statuses.

### Important

Before implementing the integration, decide:

- Whether one sheet or multiple tabs will be used.
- Whether rejected jobs should also be recorded.
- Whether the application should create the spreadsheet automatically.
- Whether the application should update existing rows.
- Whether resume files should be stored locally or in Google Drive.

---

### Local Excel Export (no Google account needed)

`scripts/scrape_jobs.py` writes `output/jobs.xlsx` automatically at the end of every run, with the
same jobs as `raw_jobs.json` (the run prints `Excel: output/jobs.xlsx (N jobs: Hyderabad .., Remote
.., Other ..)`). If the file is missing, check that you ran the scraper with the project's
virtualenv (`source .venv/bin/activate`): a Python without `openpyxl` prints a warning and skips
the workbook. To rebuild it or export scored jobs, run the exporter directly:

```bash
python3 scripts/export_excel.py                                             # output/raw_jobs.json -> output/jobs.xlsx
python3 scripts/export_excel.py --input output/scored_jobs.json --qualified-only   # only jobs scoring 8+
python3 scripts/export_excel.py --output output/jobs-2026-11-25.xlsx        # custom file name
```

Columns: **priority, title, company, link, location, freshness**. Rows are sorted:

1. **Hyderabad** jobs (green)
2. **Remote** jobs: fully remote only, hybrid doesn't count (blue)
3. **Other** locations, in the order Bengaluru, Pune, Chennai, rest of India

Inside each location, jobs posted in the last 24 hours come first, then the newest. Links are
clickable, the header row is frozen, and every column has a filter. No API calls are made. Because
`raw_jobs.json` holds only new and retry jobs (see Duplicate Tracking above), each day's workbook
lists only that day's new jobs.

**Prompt used to build this:**

```text
Check whether gws is installed and configured, and whether it will work for exporting to a sheet.
If not, implement a local Excel export with these fields:
title, company, link, location, freshness
```

---

# 12. Step 7: Browser Automation Using Playwright CLI

## What is Playwright?

Playwright is a browser automation framework used to automate browser interactions.

It supports browser workflows such as:

- Opening web pages.
- Navigating between pages.
- Clicking buttons.
- Filling forms.
- Taking screenshots.
- Inspecting page content.
- Automating browser-based tasks.

For this project, Playwright CLI is an additional tool that can support browser automation workflows.

### Playwright CLI Reference

https://github.com/microsoft/playwright-cli

### Setup Prompt

```text
Install and configure the Playwright CLI using the following repository:

https://github.com/microsoft/playwright-cli

First, review the installation documentation and inspect the existing project setup.

Then:

1. Check whether the required dependencies are installed.
2. Install the Playwright CLI using the documented process.
3. Configure the browser environment.
4. Verify that the CLI works.
5. Explain how we can use it in our job assessment workflow.

If installation fails, explain the issue and suggest the appropriate fix.

Do not change unrelated project files.
```

### Google Authentication Troubleshooting

If Google Workspace CLI authentication fails:

1. Check the Google Cloud project configuration.
2. Verify that the required APIs are enabled.
3. Verify the OAuth client configuration.
4. Check the authentication scopes.
5. Review the CLI authentication instructions.
6. Inspect the error message.

If the issue is difficult to understand, ask Claude Code to inspect the error and, where appropriate, use a screenshot to understand the browser authentication flow.

### Example Troubleshooting Prompt

```text
Google Workspace CLI authentication is failing.

Please inspect the error and help me identify the root cause.

Check:

- Google Cloud project configuration.
- OAuth client credentials.
- Enabled Google APIs.
- Authentication scopes.
- Browser-based authentication flow.
- CLI configuration.

If a browser-based error is displayed, help me capture and inspect a screenshot.

Do not expose any secret credentials in logs or screenshots.
```

### Browser Automation vs Google Workspace CLI

These tools serve different purposes.

| Playwright CLI | Google Workspace CLI |
|---|---|
| Automates browser interactions | Interacts with Google Workspace services |
| Opens pages and clicks elements | Works with supported Google Workspace APIs |
| Can inspect browser content | Can manage supported Workspace resources |
| Useful for browser workflows | Useful for structured Google Workspace operations |

**Best practice:** Prefer official APIs and Google Workspace CLI for Google Sheets operations. Use Playwright when an actual browser interaction is necessary.

### Modern Note

Playwright CLI and the standard Playwright library are related but not interchangeable in every workflow. Follow the current repository's installation and usage documentation.

Browser automation should not be used to bypass authentication, CAPTCHA, access restrictions, or platform protections.

---

# 13. Step 8: Run the Agent Locally

After completing the core integrations, test the application locally.

### Expected Local Workflow

```text
Local Execution
      |
      v
Load Base Resume
      |
      v
Run Apify Job Scraper
      |
      v
Process Job Postings
      |
      v
Score Jobs Using LLM
      |
      v
Filter Qualified Jobs
      |
      v
Tailor Resumes
      |
      v
Validate Resumes
      |
      v
Research Companies
      |
      v
Update Google Sheets
      |
      v
Show Execution Summary
```

### Local Commands

Run each stage from the repo root. Each reads the previous stage's JSON in `output/`:

```bash
source .venv/bin/activate

python3 scripts/scrape_jobs.py --dry-run     # print the planned Apify requests; no API calls, no credits
python3 scripts/scrape_jobs.py --max-keywords 1 --limit 5 --location Hyderabad   # cheap real test
python3 scripts/scrape_jobs.py               # full scrape -> output/raw_jobs.json + output/jobs.xlsx (new + retry jobs only)
python3 scripts/export_excel.py              # optional: rebuild output/jobs.xlsx (or --input output/scored_jobs.json --qualified-only)
python3 scripts/score_jobs.py                # -> output/scored_jobs.json (8+ = qualified)
python3 scripts/tailor_job.py                # automated tailoring -> Drive (needs gws)
#   or, inside Claude Code: /tailor-resume   # interactive tailoring -> ~/Desktop/<company>-<title>/
python3 scripts/company_research.py          # adds company_notes
python3 scripts/write_sheet.py               # appends new rows to the Google Sheet (needs gws)
```

Files produced in `output/` (gitignored):

| File | Contents |
|---|---|
| `raw_jobs.json` | relevant, fresh jobs that still need processing |
| `filtered_out_jobs.json` | jobs dropped by the relevance/freshness filter, with reason |
| `skipped_seen_jobs.json` | jobs skipped because an earlier run already processed them |
| `seen_jobs.json` | cross-run duplicate ledger (do not commit; delete to reset history) |
| `jobs.xlsx` | local Excel export, written by every scrape (Hyderabad > Remote > other cities) |
| `scored_jobs.json` | scored jobs, qualified and rejected |
| `tailored_jobs.json` | tailoring results (saved / flagged), merged across runs |
| `tailored/*.md` | tailored resume markdown |

### Local Testing Checklist

- [ ] Base resume loads successfully.
- [ ] Apify integration works.
- [ ] Job postings are retrieved.
- [ ] Duplicate jobs are detected (within a run, and across runs via `output/seen_jobs.json`).
- [ ] A second run on the same day reports the jobs as "Already processed on earlier runs (skipped)".
- [ ] Jobs whose scoring failed are retried on the next run.
- [ ] `python3 scripts/scrape_jobs.py` creates `output/jobs.xlsx` (Hyderabad rows first, then Remote).
- [ ] No job in `raw_jobs.json` names or requires Java / .NET / Python (check `filtered_out_jobs.json` for the reasons).
- [ ] Job descriptions are processed correctly.
- [ ] Match scores are generated.
- [ ] Qualified jobs are filtered correctly.
- [ ] Rejected jobs do not proceed to tailoring.
- [ ] Tailored resumes are generated.
- [ ] Resume validation works.
- [ ] Company research is generated.
- [ ] Google Sheets is updated.
- [ ] Errors are logged.
- [ ] API failures are handled.
- [ ] Existing job records are not duplicated.

### Example Execution Summary

```text
AI Job Assessment Agent - Execution Summary

Total Jobs Discovered: 10
Successfully Processed: 10

Qualified Jobs: 3
Rejected Jobs: 7

Tailored Resumes Generated: 3
Resume Validation Passed: 3

Company Research Completed: 3
Google Sheets Updated: Yes

Execution Status: Completed
```

The values above are illustrative examples, not actual execution results.

---

# 14. Step 9: Deploy the Agent Using Modal

## What is Modal?

Modal is a cloud platform for running Python applications and background workloads.

For this project, Modal can host the job assessment application and execute it on a scheduled basis.

### Objective

Move the working local application to a hosted environment.

The agent should run automatically every morning without requiring the developer to open Claude Code or manually start the application.

### Expected Hosted Workflow

```text
                    MODAL CLOUD
                         |
                         v
                  Scheduled Trigger
                         |
                         v
                  Job Assessment Agent
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
           Apify     OpenRouter   Google Sheets
             |           |           |
             +-----------+-----------+
                         |
                         v
                  Resume Generation
                         |
                         v
                  Resume Validation
                         |
                         v
                  Company Research
                         |
                         v
                   Save Results
                         |
                         v
                  Execution Summary
                         |
                         v
                 Telegram Notification
```

### Deployment Steps

1. Create a Modal account.
2. Install and configure the Modal CLI.
3. Authenticate using Modal credentials.
4. Review the existing application architecture.
5. Prepare the application for cloud execution.
6. Configure the required environment variables and secrets.
7. Configure storage for generated resumes.
8. Create the scheduled execution function.
9. Deploy the application.
10. Trigger a manual test execution.
11. Verify Google Sheets updates.
12. Verify resume files are saved correctly.
13. Verify Telegram notifications.

### Claude Code Prompt

```text
The AI Job Assessment Agent is working locally.

Now I want to deploy it using Modal.

Please review the existing project and create a deployment plan.

The application should:

1. Run automatically every morning.
2. Execute the Apify job scraping workflow.
3. Assess and score discovered jobs.
4. Tailor resumes for qualified jobs.
5. Validate every generated resume.
6. Research companies.
7. Update Google Sheets.
8. Send a Telegram notification if execution fails.

Before deployment:

- Explain the Modal architecture.
- Identify the required configuration.
- Explain how secrets will be managed.
- Explain where generated resume files will be stored.
- Explain how scheduled execution will work.
- Explain how failures and retries will be handled.

Deploy in small, verifiable steps.

Do not expose API keys or other credentials.
```

### Environment Variables and Secrets

The hosted application needs access to the required credentials.

Examples:

```env
APIFY_API_TOKEN=your_apify_api_token

OPENROUTER_API_KEY=your_openrouter_api_key

GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret

GOOGLE_SHEET_ID=your_google_sheet_id

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

The exact environment variables depend on the final implementation.

For production deployment, use Modal Secrets or the equivalent supported secure configuration instead of storing secrets in the source code.

### Storage Considerations

Local file storage and cloud storage are different.

When running locally, resumes can be stored in a local output directory.

When running on Modal, use persistent storage or an appropriate cloud storage integration so that generated files remain available after execution.

Possible options include:

- Modal Volumes.
- Google Drive.
- Another supported persistent object-storage service.

In this project, resumes go to Google Drive, and `output/` is mounted on the Modal Volume
`job-apply-agent-output` (`modal_app.py`). The volume is what keeps `seen_jobs.json` and
`tailored_jobs.json` between daily runs. Without it, every run would start with no history and
re-score yesterday's jobs. The volume is committed in a `finally` block, so progress is kept even
when a run fails, and the Telegram alert still fires.

### Telegram Notifications

Telegram can be used to send notifications when:

- The scheduled job starts.
- The job processing completes.
- The workflow fails.
- Resume validation fails.
- Important integration errors occur.

The notification implementation should distinguish between successful completion and failure.

### Scheduling

Configure the application to run every morning.

**Important:** Select the intended timezone explicitly. For an India-based schedule, use `Asia/Kolkata` where supported and verify the actual scheduled execution time.

---

# 15. Execution Modes

The application should support two execution modes.

## 15.1 Manual Execution

Run the application manually from the local development environment.

Example:

```text
Developer
   |
   v
Claude Code / Terminal
   |
   v
Run Job Assessment Agent
   |
   v
Process Jobs
   |
   v
Update Google Sheets
```

Benefits:

- Useful during development.
- Easy to debug.
- Allows manual review.
- Useful for testing different job-search criteria.
- Does not require a cloud deployment.

## 15.2 Automatic Execution

Deploy the application to Modal.

Example:

```text
Modal Scheduler
      |
      v
Morning Trigger
      |
      v
Job Assessment Agent
      |
      v
Complete Workflow
      |
      v
Google Sheets Update
      |
      v
Telegram Notification
```

Benefits:

- No manual execution required.
- Runs on a scheduled basis.
- Suitable for daily job discovery.
- Can operate independently of an interactive Claude Code session.

### Important Distinction

The local workflow may use Claude Code to assist with development and interactive execution.

The hosted workflow must use application code and configured API integrations that run independently.

Do not make the scheduled application depend on an active Claude Code terminal session.

---

# 16. Additional Tools and References

## Apify - LinkedIn Jobs Scraper

https://apify.com/crawlworks/linkedin-jobs-scraper

Purpose:

Scrape LinkedIn job postings using an existing Apify Actor.

## OpenRouter

https://openrouter.ai/

Purpose:

Access supported LLM APIs for job scoring, resume tailoring, and company research.

## Google Workspace CLI

https://github.com/googleworkspace/cli

Purpose:

Interact with supported Google Workspace services.

## Playwright CLI

https://github.com/microsoft/playwright-cli

Purpose:

Automate browser interactions and support browser-based workflows.

## Simplify Jobs - Simplify Copilot

https://simplify.jobs/

Purpose:

A supplementary job-search and application-assistance tool.

It can help with job application workflows, but it is separate from the core AI Job Assessment Agent.

## Modal

https://modal.com/

Purpose:

Host and schedule the Python application in the cloud.

---

# 17. Best Practices and Important Considerations

## 17.1 Keep the Base Resume as the Source of Truth

Never overwrite the original base resume.

Maintain separate tailored resume files for individual jobs.

Example structure:

```text
job-assessment-agent/
│
├── CLAUDE.md
├── PRD.md
├── README.md
├── .env.example
├── .env
│
├── resume/
│   └── base_resume.md
│
├── .claude/
│   ├── skills/
│   │   └── tailor-resume/
│   │       └── SKILL.md
│   │
│   └── hooks/
│       └── resume_hook.py
│
├── scripts/
│   ├── scrape_jobs.py         # Apify scrape + local relevance/freshness filter
│   ├── job_history.py         # cross-run dedupe ledger (URL + content fingerprint)
│   ├── export_excel.py        # local Excel export (Hyderabad > Remote > Other)
│   ├── resume_privacy.py      # anonymised resume used for scoring
│   ├── score_jobs.py
│   ├── tailor_job.py
│   ├── format_resume_doc.py
│   ├── validate_resume.py
│   ├── company_research.py
│   └── write_sheet.py
│
├── output/                    # gitignored: raw/scored/tailored JSON, seen_jobs.json, jobs.xlsx
│   └── tailored/
│
└── modal_app.py
```

This is the project's actual structure.

## 17.2 Avoid Duplicate Job Processing

A job may appear in multiple scraper runs.

Use a stable job identifier or normalized job URL to identify duplicates. Also compare content:
LinkedIn often lists one opening under several job ids (one per city, or reposted).

Do not generate multiple tailored resumes for the same job unless the job details or tailoring requirements have materially changed.

This project does it with `scripts/job_history.py` and `output/seen_jobs.json`. See
"Duplicate Tracking Across Daily Runs" in Step 3.

## 17.3 Use Structured AI Responses

For job scoring, prefer structured JSON responses rather than free-form text.

Illustrative response:

```json
{
  "job_title": "Senior Angular Developer",
  "company": "Example Company",
  "match_score": 8.7,
  "matching_skills": [
    "Angular",
    "TypeScript",
    "RxJS"
  ],
  "missing_skills": [
    "Advanced GraphQL"
  ],
  "qualification_status": "QUALIFIED",
  "reason": "Strong alignment with the candidate's Angular experience."
}
```

Validate the JSON schema before using the response.

## 17.4 Validate AI-Generated Resumes

AI-generated content can contain incorrect assumptions.

Validation should ensure that:

- Skills are supported by the base resume.
- Employment details are accurate.
- Project details are accurate.
- Achievements are not fabricated.
- Dates and experience are consistent.
- Resume formatting is acceptable.

## 17.5 Separate Application Logic from Integrations

Keep the following responsibilities separate:

- Job scraping.
- Job scoring.
- Resume tailoring.
- Resume validation.
- Company research.
- Google Sheets updates.
- Notifications.
- Scheduling.

This makes the application easier to test, maintain, and extend.

## 17.6 Secure Credentials

- Do not commit `.env`.
- Add `.env` to `.gitignore`.
- Keep `.env.example` free of real credentials.
- Use Modal Secrets for hosted execution.
- Avoid printing API keys in logs.
- Use only the required Google OAuth scopes.
- Protect candidate personal information.

## 17.7 Human Review Before Applying

The agent should prepare and organize job applications, not submit them automatically.

The candidate should review:

- Job relevance.
- Match score.
- Tailored resume.
- Company research.
- Final application details.

Human approval remains important because an AI match score is an estimate, not a guarantee of job suitability.

## 17.8 Handle Failures Properly

Potential failures include:

- Apify API unavailable.
- Scraper returns unexpected data.
- OpenRouter API rate limits.
- LLM returns invalid JSON.
- Resume validation fails.
- Google OAuth expires.
- Google Sheets API fails.
- Modal scheduled execution fails.
- Telegram notification fails.

Implement appropriate logging, retries, and failure handling.

## 17.9 Make the Workflow Idempotent

An idempotent workflow can safely process the same input more than once without creating duplicate records or unnecessary outputs.

For example:

- Do not duplicate Google Sheets rows.
- Do not create duplicate tailored resumes.
- Track processing status.
- Retry failed operations safely.
- Preserve the original job record.

## 17.10 Monitor Costs and API Usage

The workflow may make multiple LLM requests for each discovered job.

Monitor:

- Number of jobs processed.
- Number of LLM calls.
- Token consumption.
- Model pricing.
- Apify usage.
- Modal execution time.

Avoid expensive resume tailoring for jobs that fail the initial qualification threshold.

---

# 18. Expected Final Outcome

At the end of implementation, the AI Job Assessment Agent should be able to:

- [ ] Read the candidate's base resume.
- [ ] Discover jobs using the Apify LinkedIn Jobs Scraper.
- [ ] Process job descriptions.
- [ ] Score jobs against the candidate profile.
- [ ] Explain matching and missing skills.
- [ ] Filter jobs using an agreed qualification threshold.
- [ ] Tailor resumes for qualifying jobs.
- [ ] Validate resumes before saving.
- [ ] Research relevant companies.
- [ ] Update Google Sheets.
- [ ] Export jobs to a local Excel file.
- [ ] Avoid duplicate job processing across daily runs, and retry failed jobs.
- [ ] Run locally.
- [ ] Deploy to Modal.
- [ ] Execute automatically every morning.
- [ ] Send Telegram failure notifications.
- [ ] Preserve human review before job applications are submitted.

### Final Workflow

```text
PRD.md
   |
   v
resume/base_resume.md
   |
   v
CLAUDE.md
   |
   v
Apify Integration
   |
   v
Job Assessment and Scoring
   |
   v
OpenRouter Integration
   |
   v
Resume Tailoring Skill
   |
   v
Resume Validation
   |
   v
Company Research
   |
   v
Google Workspace / Sheets
   |
   v
Playwright CLI (where required)
   |
   v
Local Execution
   |
   v
Modal Deployment
   |
   v
Daily Automated Execution
   |
   v
Telegram Notifications
```
---

# Conclusion

The AI Job Assessment Agent combines web scraping, LLM-based job assessment, resume tailoring, company research, Google Workspace integration, and cloud scheduling into one automated workflow.

The implementation should proceed incrementally:

1. Define requirements in `PRD.md`.
2. Prepare the candidate's `resume/base_resume.md`.
3. Initialize Claude Code and configure `CLAUDE.md`.
4. Integrate Apify for job discovery.
5. Agree on job scoring criteria.
6. Configure OpenRouter for runtime AI processing.
7. Build the resume-tailoring Skill.
8. Implement resume validation.
9. Integrate Google Sheets.
10. Configure Playwright CLI where browser automation is required.
11. Test the complete workflow locally.
12. Deploy and schedule execution using Modal.
13. Configure Telegram notifications.

**Final principle:** Build and validate each stage independently before connecting the complete workflow. The objective is not just to generate resumes with AI, but to build a reliable, maintainable, and verifiable job assessment system.