"""Build a privacy-safe copy of the base resume for job matching (score_jobs.py).

Scoring only needs skills, years of experience, responsibilities and project work. Before the
resume is sent to the scoring model, this removes:
  * the candidate's name (top-level "# Name" heading) and the contact block under it
    (location, phone, email, LinkedIn/GitHub lines, bracketed placeholders)
  * employer names (### headings under "Professional Experience") -> "Employer 1", "Employer 2"
  * client lines ("**Client: Experian**") and client names wherever they appear
  * project names (### headings under "Selected Projects") -> "Project 1", ...
  * the Education section (institution / year are not used for matching)
  * any remaining emails, phone numbers and URLs (safety net)
  * bracketed placeholders such as "[Joining Month, Year]" or "[Status]"

Job titles, skills, durations, responsibilities and technologies are kept. The original
resume/base_resume.md is never modified; tailoring still uses the full resume.

Preview the redacted text:  python3 scripts/resume_privacy.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_RESUME_PATH = ROOT / "resume" / "base_resume.md"

EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL_PATTERN = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github)\.com/\S*", re.I)
# +91 98765 43210, (040) 1234-5678, 9876543210 ... at least 10 digits in total.
PHONE_PATTERN = re.compile(r"(?<!\w)\+?\d[\d\s().-]{8,}\d(?!\w)")
PLACEHOLDER_PATTERN = re.compile(r"\[[^\]\n]{1,80}\]")
CLIENT_LINE_PATTERN = re.compile(r"^\s*\**\s*clients?\s*:\s*(.+?)\s*\**\s*$", re.I)

EXPERIENCE_SECTION = re.compile(r"experience", re.I)
PROJECTS_SECTION = re.compile(r"projects?", re.I)
EDUCATION_SECTION = re.compile(r"education", re.I)


def _sections(lines):
    """Yield (h2_title, line) pairs; h2_title is '' before the first '## ' heading."""
    current = ""
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
        yield current, line


def find_sensitive_names(text):
    """Return {name: replacement} for the candidate, employers, clients and projects."""
    names = {}
    employer_n = project_n = client_n = 0
    for section, line in _sections(text.splitlines()):
        stripped = line.strip()
        if line.startswith("# ") and not section:
            name = line[2:].strip()
            if name:
                names[name] = "Candidate"
        elif line.startswith("### ") and EXPERIENCE_SECTION.search(section):
            employer_n += 1
            names[line[4:].strip()] = f"Employer {employer_n}"
        elif line.startswith("### ") and PROJECTS_SECTION.search(section):
            project_n += 1
            project = line[4:].strip()
            names[project] = f"Project {project_n}"
            # "Content Management System (CMS)": the short form is used elsewhere too.
            short = re.search(r"\(([^)]{2,20})\)\s*$", project)
            if short:
                names[short.group(1)] = f"Project {project_n}"
                names[project[:short.start()].strip()] = f"Project {project_n}"
        else:
            match = CLIENT_LINE_PATTERN.match(stripped)
            if match:
                for client in re.split(r"\s*[,/&]\s*|\s+and\s+", match.group(1).strip("* ")):
                    if client and not PLACEHOLDER_PATTERN.fullmatch(client):
                        client_n += 1
                        names[client] = f"Client {client_n}"
    return {name: repl for name, repl in names.items() if len(name) >= 2}


def redact_resume(text):
    """Return the resume text with personal, employer, client and project identifiers removed."""
    names = find_sensitive_names(text)
    out = []
    in_header = True          # between the name heading and the first '## ' section
    for section, line in _sections(text.splitlines()):
        if line.startswith("## "):
            in_header = False
        if line.startswith("# ") and not section:
            continue                              # candidate name
        if in_header and not line.startswith("## "):
            # Contact block: keep only the headline of target titles ("**Senior ... | ...**").
            stripped = line.strip()
            if stripped.startswith("**") and not (EMAIL_PATTERN.search(stripped)
                                                  or PHONE_PATTERN.search(stripped)):
                out.append(line)
            elif not stripped or stripped == "---":
                out.append(line)
            continue
        if EDUCATION_SECTION.search(section):
            continue                              # whole Education section
        if CLIENT_LINE_PATTERN.match(line.strip()):
            continue                              # "**Client: Experian**"
        out.append(line)

    result = "\n".join(out)
    # Longest names first, so "Verse Innovation Pvt. Ltd." is replaced before "Verse".
    for name in sorted(names, key=len, reverse=True):
        result = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", names[name], result, flags=re.I)
    result = EMAIL_PATTERN.sub("(email removed)", result)
    result = URL_PATTERN.sub("(link removed)", result)
    result = PHONE_PATTERN.sub("(phone removed)", result)
    result = PLACEHOLDER_PATTERN.sub("", result)
    # Lines left empty by removed placeholders: " – Present", "**Technologies:**".
    result = re.sub(r"(?m)^\s*[–-]\s*(Present)?\s*$\n?", "", result)
    result = re.sub(r"(?m)^\s*\*\*[^*\n]+:\*\*\s*$\n?", "", result)
    result = re.sub(r"(?m)^\s*-\s*[^:\n]+:\s*$\n?", "", result)   # "- AWS ...: " with no status
    result = re.sub(r"(?m)^\s*-\s*$\n?", "", result)
    result = re.sub(r"[ \t]+\n", "\n", result)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip() + "\n"


def load_matching_resume(path=None):
    """The redacted base resume, as used for job matching."""
    return redact_resume((path or BASE_RESUME_PATH).read_text(encoding="utf-8"))


if __name__ == "__main__":
    print(load_matching_resume())
