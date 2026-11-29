---
name: tailor-resume
description: Tailor Ganesh Chukka's base resume for every qualifying Front-End, Angular, React, Senior Software Engineer, MEAN, or MERN job in output/scored_jobs.json. Generate a job-specific PDF resume in a separate folder on the Desktop using Google Docs and the gws (Google Workspace) CLI. Use when asked to tailor resumes, run the tailor-resume step, or generate resumes for qualifying jobs.
---

# Tailor Resume

## Objective

Generate a customized, ATS-friendly resume for every qualifying job identified by the Job Assessment Agent.

The Skill reads the candidate's base resume and job assessment results, identifies relevant skills and experience, and generates a tailored PDF resume for each qualifying opportunity.

The candidate's professional profile:

- **Name:** Ganesh Chukka
- **Experience:** 9+ years
- **Primary Expertise:** Front-End Development, Angular, TypeScript, JavaScript
- **Additional Expertise:** React.js, Node.js, Express.js, MongoDB
- **Target Roles:**
  - Senior Front-End Developer
  - Senior Angular Developer
  - Senior React Developer
  - Senior Software Engineer
  - MEAN Stack Developer
  - MERN Stack Developer

## Hard Rules

**Never invent or exaggerate professional experience.**

Only use information supported by `resume/base_resume.md`.

Strictly follow these rules:

1. Never invent employers, job titles, employment dates, projects, technologies, responsibilities, achievements, or metrics.
2. Never claim professional experience with a technology that the candidate has only studied or practiced.
3. Never convert learning or familiarity into production experience.
4. Never add skills just because they appear in the job description.
5. Never fabricate project details or business responsibilities.
6. Never modify employment dates, company names, or official job titles.
7. Never invent performance improvements, team sizes, project scales, or business impact.
8. Never overwrite the original base resume.
9. Only reorder, prioritize, and professionally reword existing factual information.
10. If a job requires skills that are not supported by the base resume, identify them as missing rather than adding them.

The objective is to improve job relevance and ATS keyword alignment without compromising factual accuracy.

## Candidate Skill Prioritization

Use the candidate's actual experience and the evidence in the base resume to prioritize skills.

### Primary Front-End Skills

- Angular
- TypeScript
- JavaScript
- HTML5
- CSS3
- SCSS
- RxJS
- NgRx

### Additional Front-End Skills

- React.js
- Redux
- Redux Toolkit
- Bootstrap
- Tailwind CSS
- Responsive Web Design
- Reusable Component Architecture

### Backend Skills

- Node.js
- Express.js
- MongoDB
- REST APIs
- GraphQL
- Apollo

### Architecture and Engineering

- Component-Based Architecture
- Micro Frontends
- State Management
- Application Performance Optimization
- Authentication and Authorization
- Third-Party API Integrations

### Testing

- Jasmine
- Karma
- Playwright

### Cloud and Development Tools

- Azure
- Jenkins
- Nginx
- Git
- GitHub
- GitLab
- Bitbucket

### AI-Assisted Development

- GitHub Copilot
- Cursor
- Claude Code CLI
- Prompt Engineering
- Custom Skills
- Subagents
- Project Rules
- MCP Integrations

**Important:** This list is a skill reference, not permission to claim every skill as professional experience. Use the base resume as the source of truth. If the base resume does not establish the candidate's hands-on experience with a technology, do not represent it as production experience.

## Prerequisites

Before starting resume tailoring, verify the following:

### 1. Base Resume

The following file must exist:

`resume/base_resume.md`

Read the complete file before generating any tailored resume.

### 2. Scored Jobs

The following file must exist:

`output/scored_jobs.json`

Read the job assessment results and identify entries where:

`qualified == true`

Only qualifying jobs should proceed to resume tailoring.

Also skip any job already tailored on an earlier run: if `output/seen_jobs.json` exists, read it.
It is keyed by canonical job URL (`job_history.normalize_url`). Skip a job when its entry has
`status == "saved"`, and also when `output/tailored_jobs.json` already holds a `saved` record for the
same canonical link. Jobs with any other status (e.g. `tailor_failed`) should be retried. You do not
need to write `seen_jobs.json` yourself: the next `scrape_jobs.py` / `tailor_job.py` run syncs it
from `output/tailored_jobs.json`.

### 3. Google Workspace CLI Authentication

The `gws` CLI must be installed and authenticated.

Check authentication:

```bash
gws auth status
```

If `auth_method` is `none`:

- Stop the Google Docs and PDF generation workflow.
- Inform the user that Google authentication is required.
- Ask the user to run `gws auth setup` manually.
- Wait for the user to complete the interactive browser authentication.
- Do not attempt to automate the user's OAuth login.

Do not expose credentials or authentication tokens.

## Procedure

Read `output/scored_jobs.json` and filter entries where `qualified == true`.

Process each qualifying job independently.

If one job fails, record it as flagged and continue processing the remaining qualifying jobs.

### Step 1: Read the Base Resume and Job Description

Read:

- `resume/base_resume.md`
- `output/scored_jobs.json`

For each qualifying job, identify:

- Job title.
- Company name.
- Job URL.
- Job description.
- Match score.
- Matching skills.
- Missing skills.
- Required experience.
- Job responsibilities.
- Required technical qualifications.

Use the job assessment results as guidance, but verify all resume claims against the base resume.

### Step 2: Generate the Tailored Resume

Create a job-specific resume using the existing professional information.

Preserve the exact section headings and overall structure from `resume/base_resume.md`, unless a specific section is genuinely unnecessary for the target role.

Do not introduce unsupported sections or remove important professional information.

#### Professional Summary

- Reword the summary to align with the target job.
- Highlight relevant years of experience.
- Prioritize Angular, React, Front-End, or MEAN/MERN expertise according to the role.
- Include relevant architecture and engineering experience.
- Use job-description keywords naturally.
- Avoid generic statements and unsupported claims.

Examples:

For an Angular role, emphasize relevant Angular, TypeScript, RxJS, NgRx, reusable components, and performance experience.

For a React role, prioritize verified React.js, JavaScript, TypeScript, hooks, Redux, and component-based development experience.

For a MEAN/MERN role, highlight verified Node.js, Express.js, MongoDB, REST API, and front-end experience.

Do not change the candidate's actual experience level or imply deeper expertise than the base resume supports.

#### Technical Skills

Reorder skills based on relevance to the job description.

Prioritize:

1. Required skills supported by the base resume.
2. Relevant additional skills.
3. Architecture and engineering skills.
4. Testing and development tools.
5. Other relevant technologies.

Do not add unsupported skills.

Do not list learning-only technologies as professional expertise.

#### Professional Experience

- Preserve employer names.
- Preserve official job titles.
- Preserve employment dates.
- Reorder existing responsibilities based on job relevance.
- Highlight relevant Angular, React, or backend contributions.
- Reword bullets lightly for clarity and ATS alignment.
- Keep all achievements and metrics factually unchanged.
- Do not invent project responsibilities.
- Do not exaggerate ownership or leadership responsibilities.

#### Selected Projects

- Prioritize projects relevant to the target role.
- Reorder project descriptions where appropriate.
- Preserve actual project names and technologies.
- Highlight relevant technical contributions.
- Do not invent project details or outcomes.

#### Education and Certifications

- Carry over existing information unchanged.
- Do not add certifications that are incomplete or not earned.
- Clearly distinguish completed certifications from courses in progress.

#### Resume Quality Requirements

The final resume should:

- Be ATS-friendly.
- Use professional and consistent formatting.
- Use clear section headings.
- Avoid unnecessary graphics and tables.
- Use readable fonts and spacing.
- Avoid keyword stuffing.
- Avoid spelling and grammar mistakes.
- Be concise and relevant to the target job.
- Preserve factual accuracy.

### Step 3: Generate a Unique Folder Name

Generate a normalized job-title slug.

Example:

`Senior Angular Developer` → `senior-angular-developer`

Rules:

- Convert the job title to lowercase.
- Replace non-alphanumeric characters with hyphens.
- Collapse repeated hyphens.
- Remove leading and trailing hyphens.

Generate the company slug using the same normalization rules.

Create:

`folder_name = f"{company_slug}-{job_title_slug}"`

Example:

`example-company-senior-angular-developer`

If multiple jobs have the same company and title, use a stable job identifier or another unique suffix to prevent overwriting existing resumes.

### Step 4: Save the Tailored Markdown Resume

Save the generated resume to:

`output/tailored/{folder_name}.md`

Use the Write tool.

A `PreToolUse` Hook configured in:

`.claude/hooks/resume_hook.py`

should validate the resume write.

The Hook should check:

- Required resume sections are present.
- Placeholder text is not present.
- The resume is not empty.
- Required candidate information is available.
- The output follows the expected structure.

If the write is blocked:

- Record the job as `flagged_validation_failed`.
- Capture the Hook's validation reason.
- Do not proceed with PDF generation for that job.
- Continue with the next qualifying job.

**Important:** The Hook is an additional safeguard. The application must also implement resume validation independently so validation works during unattended execution.

### Step 5: Create the Desktop Output Folder

Create a separate folder for the job:

```bash
mkdir -p "$HOME/Desktop/{folder_name}"
```

Each qualifying job must have its own folder.

Do not overwrite another job's resume.

### Step 6: Create a Google Doc

Use the Google Workspace CLI to create an intermediate Google Doc.

```bash
gws docs documents create --json '{"title": "Ganesh Chukka Resume - {Company} - {Job Title}"}'
```

Capture the returned `documentId`.

If Google Docs creation fails:

- Record the error.
- Mark the job as flagged.
- Continue with the next job.

### Step 7: Format the Google Doc

Use the existing formatting script:

`scripts/format_resume_doc.py`

Do not use `gws docs +write` to insert raw Markdown text.

Raw Markdown may display headings and bullet characters literally instead of applying proper document formatting.

Use the formatting script:

```bash
python3 scripts/format_resume_doc.py output/tailored/{folder_name}.md "$DOCUMENT_ID"
```

The script should convert the Markdown structure into proper Google Docs formatting, including:

- Bold section headings.
- Professional job titles.
- Proper date formatting.
- Native bullet lists.
- Consistent spacing.
- Readable text formatting.

Do not leave Markdown syntax visible in the final document.

### Step 8: Export the Google Doc as PDF

Export the Google Doc into the job-specific Desktop folder.

The `gws drive files export` command uses the Drive files sub-resource.

Its `--output` option is sandboxed to the current working directory, so change into the target folder before exporting.

```bash
cd "$HOME/Desktop/{folder_name}"

gws drive files export \
  --params '{"fileId": "'"$DOCUMENT_ID"'", "mimeType": "application/pdf"}' \
  --output "Ganesh Chukka Resume.pdf"
```

After confirming that the PDF was successfully exported, delete the intermediate Google Doc:

```bash
gws drive files delete \
  --params '{"fileId": "'"$DOCUMENT_ID"'"}'
```

Return to the previous directory:

```bash
cd -
```

Do not delete the intermediate Google Doc if PDF export fails. Record the failure and retain enough information for recovery.

### Step 9: Record the Tailoring Result

Append a record for each processed job to:

`output/tailored_jobs.json`

Create the file with an empty JSON array if it does not exist.

For a successfully generated resume:

```json
{
  "title": "Senior Angular Developer",
  "company": "Example Company",
  "link": "https://example.com/job",
  "score": 8.7,
  "desktop_folder": "~/Desktop/example-company-senior-angular-developer",
  "desktop_file": "~/Desktop/example-company-senior-angular-developer/Ganesh Chukka Resume.pdf",
  "status": "saved"
}
```

For a resume blocked by validation:

```json
{
  "title": "Senior React Developer",
  "company": "Example Company",
  "link": "https://example.com/job",
  "score": 8.2,
  "status": "flagged_validation_failed",
  "reason": "Resume validation failed: unsupported placeholder content."
}
```

For other processing failures, use an appropriate status and include a clear `reason`.

Possible statuses:

- `saved`
- `flagged_validation_failed`
- `flagged_google_docs_failed`
- `flagged_pdf_export_failed`
- `flagged_processing_failed`

Rules:

- Do not include Desktop file paths for jobs whose PDF was not successfully saved.
- Preserve existing records.
- Avoid duplicate records.
- Record the actual job score and job URL.
- Ensure the JSON remains valid after every update.

### Step 10: Final Execution Summary

After processing every qualifying job, print a summary.

Example:

```text
Resume Tailoring Summary

Qualified Jobs: 5
Resumes Saved: 4
Flagged Jobs: 1

Successfully Generated:
- 4 PDF resumes

Flagged:
- 1 job

Output Location:
~/Desktop/
```

Use accurate counts based on the actual execution results.

The summary should also identify the reason for each flagged job.

## Failure Handling

If a job fails during processing:

1. Capture the error.
2. Record the job and its processing status.
3. Preserve any useful intermediate files.
4. Do not silently ignore the failure.
5. Continue processing the remaining qualifying jobs.

One failed job must not stop the entire resume-tailoring workflow.

## Important Execution Rules

- Process only jobs with `qualified == true`.
- Always read the latest base resume.
- Always use the job-specific description and scoring results.
- Never overwrite `resume/base_resume.md`.
- Never fabricate candidate information.
- Never save an unvalidated resume as a final PDF.
- Never overwrite an existing PDF without checking it.
- Keep each job's tailored resume separate.
- Maintain valid JSON in `output/tailored_jobs.json`.
- Do not automatically submit job applications.
- Keep the candidate in control of the final resume review and application process.

## Expected Output Structure

```text
job-assessment-agent/
│
├── resume/
│   └── base_resume.md
│
├── output/
│   ├── scored_jobs.json
│   ├── tailored_jobs.json
│   └── tailored/
│       ├── company-a-senior-angular-developer.md
│       └── company-b-senior-react-developer.md
│
├── scripts/
│   └── format_resume_doc.py
│
└── .claude/
    ├── skills/
    │   └── tailor-resume/
    │       └── SKILL.md
    │
    └── hooks/
        └── resume_hook.py
```

Generated PDF files are saved separately in the user's Desktop:

```text
Desktop/
│
├── company-a-senior-angular-developer/
│   └── Ganesh Chukka Resume.pdf
│
└── company-b-senior-react-developer/
    └── Ganesh Chukka Resume.pdf
```

## Final Principle

The purpose of resume tailoring is to present the candidate's existing experience in the most relevant way for each job.

**Improve relevance, not experience. Preserve truth, optimize presentation, and let the candidate review every final resume before applying.**
