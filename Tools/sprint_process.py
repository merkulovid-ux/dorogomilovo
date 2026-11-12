"""Read-only checks for the adopted Dogapp sprint lifecycle and Game backlog."""
from pathlib import Path
import argparse
import json
import re
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def read_json(root, name):
    return json.loads((root / name).read_text(encoding="utf-8-sig"))


def sequence_errors(root, next_sprint):
    if next_sprint < 1:
        return ["Sprint number must be positive"]
    events = read_json(root, "00_Admin/SPRINT_EVENTS.json")
    if next_sprint == 1:
        prior = [p for p in root.glob("SPRINT_*.md") if re.fullmatch(r"SPRINT_\d+\.md", p.name) and p.name != "SPRINT_1.md"]
        return [] if events.get("bootstrap_first_sprint") and not prior else ["First-sprint bootstrap is not applicable"]
    previous = next_sprint - 1
    errors = []
    for name in (f"SPRINT_{previous}.md", f"SPRINT_{previous}_REVIEW.md", f"SPRINT_{previous}_RETROSPECTIVE.md"):
        if not (root / name).is_file():
            errors.append(f"Missing {name}")
    forecast = root / "00_Admin/ESTIMATION_AND_FORECASTING.md"
    marker = f"FORECAST_UPDATED_AFTER_SPRINT_{previous}"
    marker_line = re.compile(r"^`?" + re.escape(marker) + r"`?\s*$", re.MULTILINE)
    if not forecast.is_file() or not marker_line.search(forecast.read_text(encoding="utf-8")):
        errors.append(f"Stale forecast: missing {marker}")
    context = root / "00_Admin/memory-bank/activeContext.md"
    lines = context.read_text(encoding="utf-8").splitlines() if context.is_file() else []
    next_lines = [line.strip() for line in lines if line.startswith("Next Scrum event:")]
    if not next_lines or next_lines[-1] != f"Next Scrum event: Sprint {next_sprint} Planning":
        errors.append("Latest Next Scrum event does not authorize this Planning")
    completed = [e for e in events.get("events", []) if e.get("sprint") == previous and e.get("status") == "completed"]
    ordered = []
    for kind in ("review", "retrospective", "forecast"):
        matches = [e for e in completed if e.get("kind") == kind]
        if not matches or not matches[-1].get("at") or matches[-1].get("execution") == "not_held":
            errors.append(f"No completed {kind} receipt for Sprint {previous}")
        else:
            try:
                timestamp = datetime.fromisoformat(matches[-1]["at"])
                if timestamp.tzinfo is None:
                    raise ValueError("timezone required")
                ordered.append(timestamp.astimezone(timezone.utc))
            except (TypeError, ValueError):
                errors.append(f"Invalid timestamp for {kind}")
    if len(ordered) == 3 and ordered != sorted(ordered):
        errors.append("Review/Retro/Forecast receipts are out of order")
    return errors


def current_errors(root):
    backlog = read_json(root, "BACKLOG.json")
    tasks = backlog["tasks"]
    active = [t["id"] for t in tasks if t["status"] in ("in_progress", "in-progress")]
    errors = []
    if len(active) > backlog.get("wip_limit", 1):
        errors.append(f"WIP exceeded: {active}")
    if active != ([backlog["active_task"]] if backlog.get("active_task") else []):
        errors.append("active_task differs from actual in-progress tasks")
    if len({t["id"] for t in tasks}) != len(tasks):
        errors.append("Duplicate backlog IDs")
    events = read_json(root, "00_Admin/SPRINT_EVENTS.json")
    sprint = events["sprints"][str(events["current_sprint"])]
    scope = sprint["committed"]
    ids = [row["backlog_id"] for row in scope]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate committed backlog IDs")
    if sum(row["sp"] for row in scope) > sprint["capacity_sp"]:
        errors.append("Commitment exceeds capacity")
    estimates = read_json(root, "00_Admin/BACKLOG_ESTIMATES.json")["estimates"]
    by_id = {t["id"]: t for t in tasks}
    plan = (root / f"SPRINT_{events['current_sprint']}.md").read_text(encoding="utf-8")
    for row in scope:
        task = by_id.get(row["backlog_id"])
        if not task:
            errors.append(f"Unknown task {row['backlog_id']}")
            continue
        if estimates.get(task["id"], {}).get("sp") != row["sp"]:
            errors.append(f"Estimate mismatch: {task['id']}")
        table_rows = [[cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
                      for line in plan.splitlines() if line.startswith("|")]
        matches = [cells for cells in table_rows if cells[0] == row["sprint_id"]]
        if len(matches) != 1 or len(matches[0]) != 5 or matches[0][1] != task["id"] or matches[0][-1] != task["status"]:
            errors.append(f"Sprint row/status mismatch: {task['id']}")
    for event in events.get("events", []):
        if event.get("status") == "completed" and event.get("artifact") and not (root / event["artifact"]).is_file():
            errors.append(f"Missing completed-event artifact: {event['artifact']}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "current"))
    parser.add_argument("--next", type=int, dest="next_sprint")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        if args.command == "check":
            if args.next_sprint is None:
                parser.error("check requires --next N")
            errors = sequence_errors(args.root, args.next_sprint)
        else:
            errors = current_errors(args.root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors = [f"Invalid/missing process input: {exc}"]
    print(json.dumps({"check": args.command, "next": args.next_sprint, "status": "failed" if errors else "passed", "errors": errors}, ensure_ascii=False, indent=2))
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
