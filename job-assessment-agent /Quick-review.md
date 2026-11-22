# Job Assessment Agent

An AI-powered agent that automatically discovers relevant job opportunities, evaluates them against my resume, customizes my resume for matching jobs, and tracks applications.

## Candidate Profile

- Experience: 9+ years
- Primary Skills: Angular, TypeScript, JavaScript, RxJS, NgRx
- Additional Skills: React, Redux, Node.js, Express.js, MongoDB
- Target Roles:
  - Senior Angular Developer
  - Senior Frontend Developer
  - Senior React Developer
  - Senior Software Engineer (Frontend)
  - MEAN / MERN Stack Developer
- Target Locations: India and Remote

## Project Workflow

### Step 1: Project Setup
- Clone the existing project.
- Install Python dependencies.
- Configure environment variables in `.env`.
- Prepare the base resume in `resume/base_resume.md`.

### Step 2: Job Scraping
- Use Apify LinkedIn Jobs Scraper.
- Search for relevant job titles and locations.
- Collect job title, company, description, location, job URL, and posted date.
- Remove duplicate job postings.
- Save results in `output/raw_jobs.json`.

### Step 3: Job Assessment
- Read scraped jobs and the base resume.
- Use an LLM to compare job requirements with my profile.
- Evaluate skills, experience, responsibilities, and job location.
- Calculate a matching score.
- Provide reasons for the score.
- Save results in `output/scored_jobs.json`.

### Step 4: Job Filtering
- Identify jobs with strong profile matches.
- Reject irrelevant or low-matching jobs.
- Continue processing only qualified jobs.

### Step 5: Company Research
- Research qualified companies.
- Collect company overview, products, technology stack, and relevant information.
- Save company research results.

### Step 6: Resume Tailoring
- Use the Tailor Resume Claude Code Skill.
- Customize the resume based on each qualified job description.
- Highlight relevant skills and experience.
- Never invent experience, skills, achievements, or project details.
- Preserve factual information from the base resume.

### Step 7: Resume Validation
- Validate the generated resume using Python validation logic and Claude Code Hooks where applicable.
- Check required sections, formatting, placeholders, and factual consistency.
- Reject or flag invalid resumes.

### Step 8: Resume Generation
- Generate a customized resume for each qualified job.
- Create Google Docs using Google Workspace CLI (`gws`).
- Export the documents as PDF.
- Save PDFs in company/job-specific folders on the Desktop.

### Step 9: Google Sheets Integration
- Connect to Google Sheets using Google Workspace CLI.
- Track job title, company, location, job URL, match score, resume link, and processing status.
- Avoid duplicate records.
- Maintain application tracking information.

### Step 10: Notifications
- Integrate Telegram notifications.
- Send alerts when scraping or processing fails.
- Include useful error details.

### Step 11: Local Execution
- Run the complete workflow locally.
- Verify job scraping, assessment, filtering, resume generation, and tracking.
- Fix errors before deployment.

### Step 12: Automation and Deployment
- Schedule the agent to run every morning.
- Deploy the application on Modal.
- Configure environment variables and API credentials securely.
- Enable logging, error handling, and retry mechanisms.
- Prevent overlapping executions.

## Technology Stack

| Component | Technology |
|---|---|
| Job Scraping | Apify |
| Programming Language | Python |
| AI / LLM | OpenRouter |
| AI Development | Claude Code |
| Resume Customization | Claude Code Skills |
| Validation | Python + Claude Code Hooks |
| Job Storage | JSON |
| Resume Storage | Google Drive |
| Document Generation | Google Docs |
| Google Integration | Google Workspace CLI (`gws`) |
| Browser Automation | Playwright |
| Notifications | Telegram |
| Deployment | Modal |
| Scheduling | Modal Scheduled Functions |

## Important Files

- `resume/base_resume.md` – Original resume.
- `scripts/scrape_jobs.py` – Scrapes job postings.
- `output/raw_jobs.json` – Raw scraped jobs.
- `output/scored_jobs.json` – Assessed and scored jobs.
- `output/tailored_jobs.json` – Tailored resume tracking.
- `.env` – API keys and configuration.
- `requirements.txt` – Python dependencies.
- `CLAUDE.md` – Claude Code project instructions.
- `.claude/skills/` – Custom Claude Code Skills.
- `.claude/hooks/` – Validation hooks.

## Final Goal

Build an automated Job Assessment Agent that:

1. Finds relevant job opportunities.
2. Evaluates jobs against my experience and skills.
3. Filters strong job matches.
4. Researches companies.
5. Generates tailored and validated resumes.
6. Saves resumes as PDFs.
7. Tracks opportunities in Google Sheets.
8. Sends Telegram notifications.
9. Runs automatically every morning.

**Important:** The agent assists with job discovery and preparation. Final resume review and job applications remain under my control.
