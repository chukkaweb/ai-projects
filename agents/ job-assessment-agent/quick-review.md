
# Job Assessment Agent

An AI-powered agent that discovers relevant job opportunities, evaluates them against my resume, researches companies, generates tailored resumes, and tracks job opportunities automatically.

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

---

# Project Development Roadmap

## Phase 1: Planning and Requirements

### Step 1: Define the Project Idea
- Identify the problem and objective.
- Define what the agent should automate.
- Identify target users and expected outcomes.

### Step 2: Create PRD
- Define project objectives and scope.
- Document functional and non-functional requirements.
- Define the complete agent workflow.
- Identify integrations, APIs, and technology stack.
- Define expected inputs and outputs.

### Step 3: Prepare Candidate Profile
- Create `resume/base_resume.md`.
- Add professional summary, skills, experience, projects, and education.
- Define target job roles and locations.
- Keep all candidate information accurate.

### Step 4: Design Architecture
- Define the overall system architecture.
- Identify individual components and responsibilities.
- Design data flow between modules.
- Define API integrations and error-handling strategies.

## Phase 2: Project Initialization

### Step 5: Initialize Project
- Clone or create the project repository.
- Set up the folder structure.
- Initialize Git and `.gitignore`.
- Create Python virtual environment.
- Install required dependencies.

### Step 6: Initialize Claude Code
- Run `/init` to analyze the project.
- Generate and configure `CLAUDE.md`.
- Add project instructions and coding standards.
- Define development guidelines and constraints.

### Step 7: Configure Claude Code Features
- Create reusable Skills for specific tasks.
- Configure Hooks for validation and automation.
- Use Subagents for independent tasks where useful.
- Configure MCP integrations when required.
- Define project-level rules.

## Phase 3: Core Agent Development

### Step 8: Configure LLM Provider
- Create an OpenRouter account.
- Generate an API key.
- Configure the LLM endpoint and model.
- Store credentials securely in `.env`.
- Test the LLM integration using Python.

### Step 9: Job Scraping
- Integrate Apify LinkedIn Jobs Scraper.
- Configure target job titles and locations.
- Scrape job title, company, description, location, URL, and posted date.
- Handle API errors and duplicate postings.
- Save results in `output/raw_jobs.json`.

### Step 10: Job Assessment and Scoring
- Read scraped jobs and the base resume.
- Compare job requirements against candidate experience and skills.
- Evaluate technical skills, experience, responsibilities, and location.
- Calculate a matching score using weighted criteria.
- Generate explanations for each score.
- Save results in `output/scored_jobs.json`.

### Step 11: Job Filtering
- Identify jobs with strong profile matches.
- Filter out irrelevant or low-scoring jobs.
- Process only qualified opportunities.
- Maintain job processing status.

### Step 12: Company Research
- Research qualified companies.
- Collect company overview, products, technology stack, and relevant information.
- Store company research results.

## Phase 4: Resume Automation

### Step 13: Resume Tailoring
- Create a Claude Code Skill for resume customization.
- Read the base resume and qualified job descriptions.
- Customize professional summary, skills, and relevant experience.
- Use job-specific keywords naturally.
- Never invent skills, experience, achievements, or metrics.

### Step 14: Resume Validation
- Configure Claude Code Hooks for local validation.
- Implement reusable Python validation logic.
- Check required sections, placeholders, formatting, and factual consistency.
- Reject or flag invalid resumes.

### Step 15: Resume Generation
- Integrate Google Workspace CLI (`gws`).
- Authenticate with Google Workspace.
- Create customized Google Docs resumes.
- Apply document formatting.
- Export resumes as PDF.
- Save PDFs in company/job-specific folders on Desktop.

## Phase 5: External Integrations

### Step 16: Google Sheets Integration
- Configure Google OAuth authentication.
- Integrate Google Sheets using `gws`.
- Track job title, company, location, job URL, match score, resume link, and status.
- Prevent duplicate records.
- Maintain job processing history.

### Step 17: Browser Automation
- Explore Playwright CLI and browser automation.
- Automate browser-based tasks where required.
- Validate job links and collect additional information.
- Avoid unnecessary automation when direct APIs are available.

### Step 18: Telegram Notifications
- Create a Telegram bot.
- Configure bot credentials securely.
- Send notifications for failures and important events.
- Include useful error details.

## Phase 6: Local Testing and Validation

### Step 19: Local Environment Setup
- Configure `.env`.
- Install Python dependencies.
- Verify API credentials.
- Verify Google Workspace authentication.
- Check all required scripts and configurations.

### Step 20: End-to-End Testing
- Test job scraping.
- Test job assessment and scoring.
- Test job filtering.
- Test company research.
- Test resume tailoring and validation.
- Test Google Docs and PDF generation.
- Test Google Sheets updates.
- Test Telegram notifications.
- Fix all execution errors.

### Step 21: Local Execution
- Run the complete workflow locally.
- Verify generated files and outputs.
- Confirm duplicate handling and error recovery.
- Ensure the workflow can execute without an interactive Claude Code session.

## Phase 7: Deployment and Automation

### Step 22: Prepare for Deployment
- Separate application logic from Claude Code development features.
- Configure production environment variables.
- Secure API keys and credentials.
- Configure logging, retries, and error handling.

### Step 23: Deploy on Modal
- Create Modal account and configuration.
- Deploy the Python application.
- Configure required secrets.
- Verify deployment.

### Step 24: Schedule Automation
- Schedule daily execution every morning.
- Prevent overlapping executions.
- Configure retries and failure notifications.
- Monitor execution logs and results.

---

# Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Development | Claude Code |
| LLM Provider | OpenRouter |
| Job Scraping | Apify |
| Resume Customization | Claude Code Skills |
| Validation | Python + Claude Code Hooks |
| Browser Automation | Playwright |
| Google Integration | Google Workspace CLI |
| Document Generation | Google Docs |
| Job Tracking | Google Sheets |
| Notifications | Telegram |
| Deployment | Modal |
| Scheduling | Modal Scheduled Functions |
| Storage | JSON / Google Drive |
| Version Control | Git / GitHub |

# Important Project Files

- `PRD.md` – Project requirements and scope.
- `CLAUDE.md` – Claude Code project instructions.
- `README.md` – Project documentation.
- `resume/base_resume.md` – Original candidate resume.
- `scripts/scrape_jobs.py` – Job scraping.
- `output/raw_jobs.json` – Scraped job postings.
- `output/scored_jobs.json` – Assessed and scored jobs.
- `output/tailored_jobs.json` – Tailored resume tracking.
- `.env` – API keys and environment configuration.
- `requirements.txt` – Python dependencies.
- `.claude/skills/` – Custom Claude Code Skills.
- `.claude/hooks/` – Validation Hooks.

# Final Expected Outcome

Build an automated Job Assessment Agent that:

1. Discovers relevant job opportunities.
2. Evaluates jobs against my resume.
3. Identifies strong job matches.
4. Researches relevant companies.
5. Generates tailored and validated resumes.
6. Exports resumes as PDFs.
7. Tracks opportunities in Google Sheets.
8. Sends Telegram notifications.
9. Runs automatically every morning using Modal.

**Important:** Claude Code is used to develop and maintain the agent. The deployed Python application uses its configured LLM API and integrations to execute the workflow independently. Final resume review and job applications remain under my control.
