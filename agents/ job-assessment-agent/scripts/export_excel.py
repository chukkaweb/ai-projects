"""Export scraped jobs to a local Excel workbook. No API calls, no gws needed.

Reads output/raw_jobs.json by default (or --input, e.g. output/scored_jobs.json) and writes
output/jobs.xlsx with: priority, title, company, link, location, freshness.

scrape_jobs.py also writes this file automatically at the end of every run (same rows as
raw_jobs.json); run this script to rebuild it or to export scored jobs.

Row order: Hyderabad jobs first, then fully remote jobs (hybrid doesn't count), then
Bengaluru, Pune, Chennai and the rest of India; within each, jobs posted in the last 24h first,
then newest.

  python3 scripts/export_excel.py
  python3 scripts/export_excel.py --input output/scored_jobs.json --qualified-only
"""
import argparse
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrape_jobs import (  # noqa: E402
    OTHER_INDIA_PRIORITY, REMOTE_PRIORITY, is_fully_remote, location_priority,
)

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["priority", "title", "company", "link", "location", "freshness"]
WIDTHS = {"priority": 11, "title": 45, "company": 30, "link": 50, "location": 25,
           "freshness": 10}
GROUPS = ["Hyderabad", "Remote", "Other"]
GROUP_FILLS = {"Hyderabad": "E2EFDA", "Remote": "DDEBF7", "Other": None}


def priority_group(job):
    """Hyderabad | Remote | Other. Hyderabad wins when a Hyderabad job is also remote."""
    if location_priority(job.get("location")) == 0:
        return "Hyderabad"
    remote = job.get("remote")
    if remote is None:  # older records written before the scraper tagged remote jobs
        remote = is_fully_remote(job)
    return "Remote" if remote else "Other"


def city_rank(job):
    """Hyderabad 0, Remote 1, Bengaluru 2, Pune 3, Chennai 4, other India 5."""
    group = priority_group(job)
    if group == "Hyderabad":
        return 0
    if group == "Remote":
        return REMOTE_PRIORITY
    loc = location_priority(job.get("location"))
    return loc if loc is not None else OTHER_INDIA_PRIORITY


def sort_jobs(jobs):
    """Hyderabad, then Remote, then other cities in priority order; inside each 24h first,
    then newest."""
    def key(job):
        age = job.get("age_hours")
        return (
            city_rank(job),
            0 if job.get("freshness") == "24h" else 1,
            age if isinstance(age, (int, float)) else float("inf"),
        )
    return sorted(jobs, key=key)


def group_counts(jobs):
    return {g: sum(1 for j in jobs if priority_group(j) == g) for g in GROUPS}


def export(jobs, out_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Jobs"
    ws.append(COLUMNS)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="305496")

    link_col = COLUMNS.index("link") + 1
    for job in sort_jobs(jobs):
        group = priority_group(job)
        ws.append([group if c == "priority" else (job.get(c) or "") for c in COLUMNS])
        if GROUP_FILLS[group]:
            ws.cell(row=ws.max_row, column=1).fill = PatternFill("solid", fgColor=GROUP_FILLS[group])
        link = job.get("link")
        if link:
            cell = ws.cell(row=ws.max_row, column=link_col)
            cell.hyperlink = link
            cell.style = "Hyperlink"

    for i, col in enumerate(COLUMNS, start=1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = WIDTHS[col]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", default="output/raw_jobs.json")
    parser.add_argument("--output", default="output/jobs.xlsx")
    parser.add_argument("--qualified-only", action="store_true",
                        help="keep only qualified == true (for scored_jobs.json)")
    args = parser.parse_args()

    in_path = ROOT / args.input
    if not in_path.exists():
        raise SystemExit(f"{in_path} not found -- run scripts/scrape_jobs.py first")
    jobs = json.loads(in_path.read_text(encoding="utf-8"))
    if args.qualified_only:
        jobs = [j for j in jobs if j.get("qualified")]

    out_path = ROOT / args.output
    export(jobs, out_path)
    counts = group_counts(jobs)
    print(f"{len(jobs)} jobs -> {out_path} ("
          + ", ".join(f"{g} {n}" for g, n in counts.items()) + ")")
