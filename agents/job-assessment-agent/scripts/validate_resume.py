"""Shared resume validation logic (PRD 3.4). Used by both the interactive
Claude Code hook (.claude/hooks/resume_hook.py) and the automated
tailor_job.py script, so the two paths can't drift apart.
"""
import re

# Each required section may use either the short or the long heading form
# (the base resume uses the long form, e.g. "## Professional Summary").
REQUIRED_SECTIONS = {
    "Summary": ["## Summary", "## Professional Summary"],
    "Skills": ["## Skills", "## Technical Skills"],
    "Experience": ["## Experience", "## Professional Experience"],
}
PLACEHOLDER_MARKERS = ["[placeholder]", "todo", "tbd", "lorem ipsum", "{{", "}}"]
# Bracketed fill-in text like "[Phone Number]" or "[Joining Month, Year]".
# Markdown links ("[text](url)") and checkboxes ("[ ]", "[x]") are not flagged.
BRACKET_PLACEHOLDER = re.compile(r"\[(?![ xX]\])[^\]\n]{2,}\](?!\()")


def validate(content):
    """Returns (ok: bool, reason: str | None)."""
    headings = {line.strip() for line in content.splitlines()}
    missing_sections = [
        name for name, variants in REQUIRED_SECTIONS.items()
        if not any(v in headings for v in variants)
    ]
    if missing_sections:
        return False, f"missing required section(s): {', '.join(missing_sections)}"

    lower_content = content.lower()
    found_placeholders = [m for m in PLACEHOLDER_MARKERS if m in lower_content]
    found_placeholders += BRACKET_PLACEHOLDER.findall(content)
    if found_placeholders:
        return False, f"placeholder text found: {', '.join(found_placeholders)}"

    return True, None
