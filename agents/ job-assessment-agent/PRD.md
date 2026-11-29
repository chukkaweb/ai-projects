
# PRD — AI-Powered Job Application Agent

## 1. Project Overview

### What Is This?

An AI-powered Job Application Agent that automates the job discovery, job matching, resume tailoring, company research, and job tracking process.

The agent discovers relevant job postings, evaluates them against a candidate's base resume, generates tailored resumes for qualified opportunities, and tracks everything in Google Sheets.

The application supports two execution modes:

1. **Interactive Mode:** Run locally from the developer's machine using Claude Code-assisted development and local scripts.
2. **Automated Mode:** Run unattended using OpenRouter API and Modal scheduled functions.

A human remains responsible for reviewing the generated resume and submitting the actual job application.

### Candidate Profile

- Candidate: {name}
- Target Roles:
  - Senior Front-End Developer
  - Senior Angular Developer
  - Senior React Developer
  - Senior Software Engineer
  - MEAN/MERN Stack Developer

- Experience: 9+ years

**Primary Technical Skills:**
- Angular (Angular 12–21)
- React.js
- TypeScript
- JavaScript (ES6+)
- HTML5, CSS3, SCSS
- RxJS
- NgRx
- Redux and Redux Toolkit
- Bootstrap 5
- Tailwind CSS

**Backend Skills:**
- Node.js
- Express.js
- MongoDB
- REST API Integration
- GraphQL and Apollo (working knowledge)

**Architecture & Engineering:**
- Component-Based Architecture
- Micro Frontends
- State Management
- Reusable UI Components
- Responsive Web Development
- Performance Optimization
- Authentication and Authorization
- API Integration

**Testing & DevOps:**
- Jasmine and Karma
- Playwright
- Git, GitHub, GitLab, Bitbucket
- Jenkins
- Azure
- Nginx

**AI-Assisted Development:**
- Claude Code
- GitHub Copilot
- Cursor
- Prompt Engineering
- Custom Skills and Subagents
- Project Rules and MCP Integration

- Base Resume: `resume/base_resume.md`

Note: Use synthetic candidate information for this capstone. Do not use real personal or confidential candidate information without authorization.

## 2. Project Goals

The primary objective is to build an automated job discovery and resume preparation workflow.

A successful execution should:

1. Discover recent  Senior front end / MEARN stock developer job postings.
2. Filter jobs based on location, employment type, and work arrangement.
3. Extract job requirements and responsibilities.
4. Compare job requirements against the candidate's base resume.
5. Generate a transparent job-fit score from 1 to 10.
6. Continue processing only jobs scoring 8 or higher.
7. Tailor the candidate's resume for each qualifying job.
8. Validate the generated resume for accuracy and completeness.
9. Research the hiring company and generate interview talking points.
10. Save each tailored resume in its own job-specific folder.
11. Record qualifying opportunities in Google Sheets.
12. Run automatically every morning using Modal.
13. Notify the user about failures through Telegram.

## 3. Functional Requirements

### 3.1 Job Discovery and Scraping

**File:** `scripts/scrape_jobs.py`

**Source:** Apify job-search actor.

**Target Job Criteria:**
- Job titles: Senior Angular Developer, Senior Front-End Developer,
  Senior React Developer, Senior Software Engineer,
  MEAN Stack Developer, MERN Stack Developer.
- Experience level: 8+ years or equivalent senior-level positions.
- Employment type: Full-time.
- Work arrangement: Remote, Hybrid, or On-site.
- Location: India or configurable international locations.
- Posting date: Prefer recently published jobs.
- Technologies: Angular, React, TypeScript, JavaScript,
  Node.js, Express.js, MongoDB, RxJS, NgRx, Redux.

**Expected job data structure:**

```json
{
  "job_id": "unique-job-id",
  "title": "Senior front end / MEARN stock developer",
  "company": "Example Company",
  "location": "Hyderabad, India",
  "work_type": "Hybrid",
  "employment_type": "Full-time",
  "link": "https://example.com/job",
  "description": "Job description...",
  "source": "Apify"
}
```

Requirements:

- Fetch job postings from the configured source.
- Normalize the extracted job data.
- Handle missing or incomplete fields.
- Validate job links.
- Track the original source and posting date.
- Handle API failures and rate limits.
- Avoid repeatedly processing the same job.
- Support configurable search keywords and locations.

Important: Use an authorized data source and follow the source platform's terms and access restrictions.

**Implementation (current):**

- Skill-based searches, not job titles: 2 queries x 5 locations (Hyderabad first, India-remote , then Bengaluru,
  Pune, Chennai), last 24 hours first and 48 hours at most.
- A local rule-based filter (no API calls) reads the title **and** the job description and drops
  only clear mismatches: outside India, junior titles, experience capped below 8 years, platform /
  AI / data / DevOps roles, management-only titles, and any job built on a stack the candidate
  does not use — Java, .NET/C#, Python (also Go, PHP, Ruby, Kotlin, Scala, C++) — whether it is
  named in the title or required in the JD, even as a secondary skill. Optional mentions ("a
  plus", "nice to have") and alternatives to Node.js ("Node.js, Java, or Python") are allowed.
  Dropped jobs are written to `output/filtered_out_jobs.json` with a reason.
- Kept jobs are tagged with `experience_fit`, `core_skills`, `freshness`, `remote` (fully remote
  only, hybrid is not remote) and `location_priority`. Output is ordered by location first:
  Hyderabad, then fully remote, then Bengaluru, Pune, Chennai and other India; 24h jobs first
  within each.
- The posting date is used for the freshness check only and is not stored in the output.
- Every scrape also writes a local Excel file, `output/jobs.xlsx` (`scripts/export_excel.py`), in
  the same order: Hyderabad jobs first, then fully remote jobs, then other locations.

### 3.2 Job Deduplication

**Responsibility:** Prevent duplicate job processing across daily runs.

Requirements:

- Normalize job URLs.
- Generate a stable job identifier.
- Check whether the job has already been processed.
- Avoid generating multiple tailored resumes for the same opportunity.
- Allow previously failed jobs to be retried.
- Track processing status.

Possible statuses:

- DISCOVERED
- DUPLICATE
- SCORED
- QUALIFIED
- REJECTED
- TAILORED
- VALIDATION_FAILED
- COMPLETED
- FAILED

**Implementation (current):** `scripts/job_history.py`, JSON ledger `output/seen_jobs.json` (no
database). Jobs are matched by normalized URL (LinkedIn links reduce to the job id, tracking
parameters are removed) and by a content fingerprint (same company + description), which catches
the same opening listed in several cities or reposted under a new id. Statuses used: `scraped`,
`score_failed`, `qualified`, `tailor_failed` (retried, up to 3 attempts / 7 days) and `rejected`,
`saved`, `filtered` (final, skipped on later runs). The Google Sheet is deduped by the same normalized link.

### 3.3 Job Scoring and Matching

**File:** `scripts/score_jobs.py`

Compare each job description against the candidate's base resume.

The scoring process must extract:

- Matched skills.
- Missing skills.
- Relevant experience.
- Experience gaps.
- Required qualifications.
- Preferred qualifications.
- Job responsibilities.
- Overall suitability.

**Scoring criteria:**

| Category | Weight |
|---|---:|
| Technical skills match | 40% |
| Relevant experience | 25% |
| Job responsibilities | 20% |
| Qualifications and certifications | 10% |
| Location and work arrangement | 5% |
| Total | 100% |

Convert the weighted score into a score from 1 to 10.

**Hard cutoff:**

- Score 8 or above: Continue processing.
- Score below 8: Reject the job.

The scoring output must include a clear explanation.

Example:

```json
{
  "job_id": "job-123",
  "fit_score": 8.5,
  "decision": "QUALIFIED",
  "matched_skills": [
    "AWS",
    "Terraform",
    "Kubernetes"
  ],
  "missing_skills": [
    "ArgoCD"
  ],
  "relevant_experience": [
    "Infrastructure automation",
    "CI/CD implementation"
  ],
  "reasoning": "Strong alignment with the candidate's AWS and Terraform experience."
}
```

Requirements:

- Return structured JSON.
- Use the same scoring criteria for every job.
- Include evidence from the resume and job description.
- Never assume that a missing skill is present.
- Log the total scraped, duplicate, rejected, and qualified job counts.

Example execution summary:

`20 scraped | 4 duplicates | 11 rejected | 5 qualified`

**Privacy:** the resume sent to the scoring model is an anonymised copy
(`scripts/resume_privacy.py`): name, contact details, employer, client and project names and the
Education section are removed; skills, job titles, years, responsibilities and project work are
kept. Tailoring uses the full resume because its output is the real resume.

### 3.4 Resume Tailoring

**Claude Code Skill:**

`.claude/skills/tailor-resume/SKILL.md`

**Automated implementation:**

`scripts/tailor_job.py`

**Input:**
- Base resume.
- Job description.
- Matched skills.
- Missing skills.
- Job-fit score.

**Expected output:**
A tailored resume optimized for the specific job opportunity.

Requirements:

- Reorder relevant skills and experience.
- Highlight relevant responsibilities.
- Use appropriate keywords from the job description.
- Improve professional summary where supported by the resume.
- Improve clarity and readability.
- Preserve the original candidate's factual experience.
- Maintain ATS-friendly formatting.

**Strict accuracy rules:**

- Never invent employers or projects.
- Never invent tools, technologies, or certifications.
- Never invent years of experience.
- Never fabricate achievements or performance metrics.
- Never convert missing skills into claimed skills.
- Never change factual information to improve the match score.

The generated resume must remain truthful and consistent with the base resume.

### 3.5 Resume Validation

**File:** `scripts/validate_resume.py`

Validate every generated resume before saving or logging it.

Validation checks:

**Structure:**
- Professional Summary.
- Technical Skills.
- Professional Experience.
- Education.
- Certifications, when applicable.

**Content:**
- No placeholder text.
- No missing company names.
- No fabricated skills.
- No unsupported experience claims.
- No empty sections.
- No duplicated content.

**Quality:**
- ATS-friendly structure.
- Consistent formatting.
- Readable content.
- Relevant job keywords.
- No malformed Markdown.

Validation result:

```json
{
  "valid": true,
  "errors": [],
  "warnings": [],
  "checks_passed": 12,
  "checks_failed": 0
}
```

If validation fails:

- Do not upload the resume.
- Do not create a completed Google Sheets entry.
- Record the validation failure.
- Log the reason for investigation.

Important: Resume validation must be implemented as reusable Python logic. Claude Code hooks may additionally enforce validation in interactive workflows, but the automated Modal workflow must not depend on an active Claude Code session.

### 3.6 Company Research

**File:** `scripts/company_research.py`

Use OpenRouter API to research each qualifying company.

Generate 3–5 useful talking points covering:

- Company overview.
- Main products and services.
- Industry and business domain.
- Relevant technology or engineering focus.
- Potential interview discussion topics.

Example:

```json
{
  "company": "Example Company",
  "overview": "Technology services company...",
  "products": [
    "Cloud platforms",
    "Enterprise applications"
  ],
  "talking_points": [
    "Cloud infrastructure strategy",
    "DevOps automation",
    "Kubernetes adoption"
  ]
}
```

Company research is intended for interview preparation.

Do not insert unverified company information into the candidate's resume.

### 3.7 Output Management

Each qualified job must have its own output folder.

Example:

```text
output/
  company-name-devops-engineer/
    tailored_resume.md
    company_research.json
    job_details.json
    scoring_result.json
    validation_result.json
```

**Interactive Mode:**
- Save outputs locally.
- Use a configurable output directory.
- Create job-specific folders.

**Automated Mode:**
- Upload generated documents to Google Drive.
- Save the resulting Drive file link.
- Maintain the same logical folder structure.

Use a common storage interface so local and cloud storage can be changed without modifying the business logic.

### 3.8 Google Sheets Integration

**File:** `scripts/write_sheet.py`

Record every qualifying and successfully validated opportunity.

Suggested columns:

| Column | Description |
|---|---|
| Job ID | Unique job identifier |
| Job Title | Position name |
| Company | Hiring company |
| Location | Job location |
| Job Link | Original job posting |
| Fit Score | AI-generated score |
| Matched Skills | Relevant candidate skills |
| Missing Skills | Identified gaps |
| Resume Link | Tailored resume reference |
| Company Research | Research file reference |
| Status | Current processing/application status |
| Created At | Record creation timestamp |
| Updated At | Last update timestamp |

Requirements:

- One unique record per job.
- Prevent duplicate rows.
- Write only validated resumes as completed opportunities.
- Store valid job and resume links.
- Update existing records when appropriate.
- Handle Google API failures.
- Support retry without creating duplicate rows.

### 3.9 Human Review and Application Tracking

The agent prepares opportunities but does not submit applications.

The candidate must review the generated resume and job posting before applying.

Suggested application statuses:

- TO_REVIEW
- READY_TO_APPLY
- APPLIED
- INTERVIEW
- REJECTED
- WITHDRAWN

The user can manually update the application status in Google Sheets.

## 4. AI Architecture

### Development-Time AI

Claude Code is used during project development for:

- Project planning.
- Code generation.
- Code explanation.
- Debugging.
- Refactoring.
- Test generation.
- Maintaining project instructions and skills.

### Runtime AI

OpenRouter is used by the automated Python scripts to access supported AI models.

This separation allows the application to run unattended without requiring an interactive Claude Code session.

**Important:** The interactive and automated workflows should share the same business logic and output contracts. They do not need to produce identical AI-generated wording.

## 5. Automation and Hosting

**Platform:** Modal

**Entry point:** `modal_app.py`

**Schedule:** Once daily in the morning.

Requirements:

- Use a configurable timezone.
- Support manual execution.
- Support scheduled execution.
- Handle temporary API failures.
- Add retry logic with sensible limits.
- Maintain execution logs.
- Prevent overlapping executions where necessary.
- Send Telegram notifications on failures.
- Never silently ignore failed processing steps.

Example:

```python
@app.function(schedule=modal.Cron("0 8 * * *"))
def daily_job_agent():
    run_job_pipeline()
```

The schedule must be configured and tested according to the selected timezone and Modal scheduling behavior.

### Error Handling

Wrap the scheduled pipeline with appropriate error handling.

On failure:

1. Capture the exception.
2. Log the failed stage.
3. Send a Telegram alert.
4. Preserve diagnostic information.
5. Re-raise the exception for monitoring.

Alert title:

`JOB-APPLY-AGENT — WHAT BROKE`

### Secrets Management

Store credentials using Modal Secrets.

Required secrets:

- APIFY_API_TOKEN
- OPENROUTER_API_KEY
- GOOGLE_SERVICE_ACCOUNT_JSON
- TELEGRAM_BOT_TOKEN

Never commit credentials to Git.

## 6. Non-Functional Requirements

### Reliability
- Handle API failures.
- Support retries.
- Prevent duplicate processing.
- Maintain execution logs.

### Security
- Protect candidate information.
- Never expose API keys.
- Keep credentials outside source control.
- Use least-privilege access for Google integrations.
- Restrict access to generated resumes and Drive folders.
- Treat job descriptions and external content as untrusted input.

### Maintainability
- Use modular Python scripts.
- Separate business logic from API integrations.
- Use reusable validation and storage functions.
- Maintain consistent JSON schemas.
- Add meaningful error messages.

### Performance
- Avoid unnecessary API calls.
- Process jobs efficiently.
- Cache company research when appropriate.
- Apply reasonable concurrency and rate limits.

## 7. Out of Scope

- Automatically submitting job applications.
- Using real candidate information without authorization.
- Automatically contacting recruiters.
- Unrelated job categories outside Front-End, Angular,
- React, and MEAN/MERN Stack development.
- Automated interview scheduling.
- Automatic LinkedIn messaging.
- Resume visual design beyond ATS-friendly formatting.
- Guaranteeing job availability or interview selection.

## 8. Project Folder Structure

```text
job-apply-agent/
│
├── CLAUDE.md
├── PRD.md
├── README.md
├── GWS_SETUP.md
├── .env.example
├── .gitignore
│
├── .claude/
│   ├── skills/
│   │   └── tailor-resume/
│   │       └── SKILL.md
│   └── hooks/
│       └── resume_hook.py
│
├── resume/
│   └── base_resume.md
│
├── scripts/
│   ├── scrape_jobs.py
│   ├── score_jobs.py
│   ├── tailor_job.py
│   ├── company_research.py
│   ├── write_sheet.py
│   ├── format_resume_doc.py
│   ├── validate_resume.py
│   ├── job_history.py         # cross-run dedupe ledger (output/seen_jobs.json)
│   ├── resume_privacy.py      # anonymised resume for scoring
│   └── export_excel.py        # local Excel export (Hyderabad > Remote > Other)
│
├── output/
│   └── .gitkeep
│
└── modal_app.py
```

Generated output and local credentials must be excluded through `.gitignore`.

## 9. Implementation Phases

### Phase 1 — Project Foundation
- Initialize project.
- Configure Claude Code.
- Create CLAUDE.md.
- Create project structure.
- Configure environment variables.
- Add synthetic base resume.

### Phase 2 — Job Discovery
- Integrate Apify.
- Fetch job postings.
- Normalize job data.
- Add duplicate detection.
- Validate scraping results.

### Phase 3 — AI Job Scoring
- Implement matching logic.
- Define scoring criteria.
- Extract matched and missing skills.
- Apply the 8/10 threshold.
- Validate structured AI responses.

### Phase 4 — Resume Tailoring
- Create the tailor-resume Claude Code Skill.
- Implement automated resume tailoring.
- Add factual accuracy rules.
- Generate tailored Markdown resumes.

### Phase 5 — Resume Validation
- Implement validation logic.
- Add structural and content checks.
- Add interactive Claude Code hook where useful.
- Test valid and invalid resumes.

### Phase 6 — Company Research
- Integrate OpenRouter.
- Research qualifying companies.
- Generate interview talking points.
- Save research results.

### Phase 7 — Google Integrations
- Configure Google Sheets API.
- Configure Google Drive API.
- Save tailored resumes.
- Create and update job tracking records.

### Phase 8 — End-to-End Integration
- Connect all pipeline stages.
- Add structured logging.
- Add error handling.
- Test the complete workflow.

### Phase 9 — Modal Deployment
- Configure Modal.
- Add secrets.
- Deploy scheduled function.
- Test manual execution.
- Test scheduled execution.
- Verify Telegram failure alerts.

## 10. Acceptance Criteria and Verification

### Job Discovery
- Fetch jobs successfully.
- Every job has required fields.
- Invalid jobs are excluded.
- Duplicate jobs are identified.

### Job Scoring
- Every valid job receives a score.
- Matched and missing requirements are available.
- Jobs below 8 are rejected.
- Qualified jobs continue downstream.

### Resume Tailoring
- Each qualified job gets its own tailored resume.
- No fabricated experience or skills.
- Resume follows the base resume's factual information.
- Output is readable and ATS-friendly.

### Resume Validation
- Required sections exist.
- Placeholder text is absent.
- Validation errors are reported.
- Invalid resumes are not marked completed.

### Google Sheets and Drive
- One unique record per qualified job.
- Every completed record has a valid job link.
- Every completed record has a valid resume reference.
- Duplicate rows are prevented.

### Automation
- Manual pipeline execution works.
- Scheduled execution works.
- Logs identify the failed stage.
- Telegram notifications are delivered on failure.
- Retries do not create duplicate records.

### Security
- No API keys in source control.
- No real candidate data in the demo.
- Google and Modal permissions follow least privilege.

## 11. Success Metrics

The project is considered successful when:

1. The agent can discover relevant job postings.
2. Jobs are scored consistently against the base resume.
3. Only jobs meeting the configured threshold are processed.
4. Tailored resumes pass validation.
5. Company research is generated successfully.
6. Google Sheets and Drive are updated correctly.
7. Duplicate jobs are not processed repeatedly.
8. The complete pipeline runs unattended through Modal.
9. Failures are logged and reported through Telegram.
10. A human can review the generated materials before applying.

## 12. Development Guidelines

- Follow this PRD as the primary functional specification.
- Read CLAUDE.md before making implementation changes.
- Implement one phase at a time.
- Do not skip verification steps.
- Prefer small, modular, testable functions.
- Use environment variables for local configuration.
- Never expose secrets.
- Validate AI-generated structured responses.
- Never fabricate candidate information.
- Ask for clarification when requirements are ambiguous.
- Update README.md as features are completed.
- Record implementation decisions and known limitations.

**Final principle:**

Build a reliable, explainable, and human-supervised Job Application Agent.

The agent should help candidates discover better opportunities and prepare stronger applications without misrepresenting their experience.
