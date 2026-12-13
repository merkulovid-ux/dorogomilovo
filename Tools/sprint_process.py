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
    if previous >= 30 and len(ordered) == 3:
        errors.extend(qa_errors(root, previous, ordered[0].isoformat()))
    if len(ordered) == 3 and ordered != sorted(ordered):
        errors.append("Review/Retro/Forecast receipts are out of order")
    return errors


def current_errors(root):
    backlog = (root / "BACKLOG.md").read_text(encoding="utf-8-sig")
    task_blocks = re.split(r"^## ([A-Z0-9]+(?:-[A-Z0-9]+)+) — .*?$", backlog, flags=re.MULTILINE)
    tasks = []
    errors = []
    for task_id, block in zip(task_blocks[1::2], task_blocks[2::2]):
        status = re.search(r"^Статус: ([\w-]+)\.", block, re.MULTILINE)
        if status is None:
            errors.append(f"Missing backlog status: {task_id}")
            continue
        tasks.append({"id": task_id, "status": status.group(1)})
    active = [t["id"] for t in tasks if t["status"] in ("in_progress", "in-progress")]
    if len(active) > 1:
        errors.append(f"WIP exceeded: {active}")
    declared_active = re.findall(r"Активная задача: `([A-Z0-9-]+|none)`\.", task_blocks[0])
    expected_active = [declared_active[0]] if declared_active and declared_active[0] != "none" else []
    if len(declared_active) != 1 or active != expected_active:
        errors.append("Active task in BACKLOG.md differs from actual in-progress tasks")
    if len({t["id"] for t in tasks}) != len(tasks):
        errors.append("Duplicate backlog IDs")
    events = read_json(root, "00_Admin/SPRINT_EVENTS.json")
    sprint = events["sprints"][str(events["current_sprint"])]
    scope = sprint["committed"]
    ids = [row["backlog_id"] for row in scope]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate committed backlog IDs")
    counted = int(events["current_sprint"]) >= 26
    if counted:
        if len(scope) != 10 or sprint.get("capacity_tasks") != 10 or sprint.get("stretch"):
            errors.append("Expected exactly ten tasks without stretch")
        if len({r["sprint_id"] for r in scope}) != len(scope):
            errors.append("Duplicate sprint row IDs")
        if "capacity_sp" in sprint or any("sp" in row for row in scope):
            errors.append("Story points are historical only")
    elif sum(row["sp"] for row in scope) > sprint["capacity_sp"]:
        errors.append("Commitment exceeds capacity")
    estimates = {} if counted else read_json(root, "00_Admin/BACKLOG_ESTIMATES.json")["estimates"]
    by_id = {t["id"]: t for t in tasks}
    plan = (root / f"SPRINT_{events['current_sprint']}.md").read_text(encoding="utf-8")
    for row in scope:
        task = by_id.get(row["backlog_id"])
        if not task:
            errors.append(f"Unknown task {row['backlog_id']}")
            continue
        if not counted and estimates.get(task["id"], {}).get("sp") != row["sp"]:
            errors.append(f"Estimate mismatch: {task['id']}")
        table_rows = [[cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
                      for line in plan.splitlines() if line.startswith("|")]
        matches = [cells for cells in table_rows if cells[0] == row["sprint_id"]]
        if len(matches) != 1 or len(matches[0]) != 5 or matches[0][1] != task["id"] or matches[0][-1] != task["status"]:
            errors.append(f"Sprint row/status mismatch: {task['id']}")
    if counted:
        plan_ids = re.findall(r"^\|\s*`?(S[0-9]+-[0-9]+)`?\s*\|", plan, re.MULTILINE)
        if sorted(plan_ids) != sorted(r["sprint_id"] for r in scope):
            errors.append("Sprint plan and committed rows differ")
    for event in events.get("events", []):
        if (event.get("sprint", 0) >= 26 and event.get("status") == "completed"
                and event.get("kind") in ("refinement", "review", "retrospective")):
            artifact = event.get("artifact")
            if not artifact or not any(f"]({artifact})" in block and all(c in block for c in "🟡🔵🟢🔴")
                                       for block in task_blocks[2::2]):
                errors.append(f"Missing event link in Example Mapping: {artifact}")
        if event.get("status") == "completed" and event.get("artifact") and not (root / event["artifact"]).is_file():
            errors.append(f"Missing completed-event artifact: {event['artifact']}")
    return errors


def qa_errors(root, n, review_at=None):
    """Check all commitments and evidence before a review, and reject late receipts."""
    import hashlib
    ledger = read_json(root, "00_Admin/SPRINT_EVENTS.json")
    scope = ledger["sprints"][str(n)]["committed"]
    keys = [r["backlog_id"] for r in scope]
    qa = read_json(root, f"00_Admin/SPRINT_{n}_QA.json")
    checks = qa["checks"]
    if qa["sprint"] != n or sorted(keys) != sorted(r["id"] for r in checks):
        return ["Incomplete or duplicate QA scope"]
    errors = []
    stamp = datetime.fromisoformat(qa["at"])
    if stamp.tzinfo is None or stamp > datetime.now(timezone.utc):
        return ["Invalid QA timestamp"]
    if review_at and stamp >= datetime.fromisoformat(review_at):
        errors.append("QA must precede Sprint Review")
    if n>=30:
        from player_tour_gate import validate
        errors.extend(validate(root,n,qa,review_at is None))
    for row in checks:
        k = row["id"]
        result = row.get("result")
        if result not in ("pass", "rework", "not_delivered") or not str(row.get("observed") or "").strip():
            errors.append(f"{k}: missing QA verdict")
        if result != "pass" and not str(row.get("followup") or "").strip():
            errors.append(f"{k}: missing disposition")
        if not row.get("evidence"):
            errors.append(f"{k}: missing evidence")
        for name, digest in row.get("evidence", {}).items():
            path = (root/name).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file() or not path.stat().st_size:
                errors.append(f"{k}: missing artifact {name}")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                errors.append(f"{k}: stale artifact {name}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "current", "pre-review"))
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
            if args.command == "pre-review":
                ledger = read_json(args.root, "00_Admin/SPRINT_EVENTS.json")
                n = ledger["current_sprint"]
                if ledger["sprints"][str(n)]["status"] != "active":
                    errors.append("Pre-review requires active sprint")
                if re.search(r"(?m)^\|.*\|\s*in[_-]progress\s*\|\s*$", (args.root / f"SPRINT_{n}.md").read_text(encoding="utf-8")):
                    errors.append("Finish active work before review")
                errors.extend(qa_errors(args.root, n))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors = [f"Invalid/missing process input: {exc}"]
    print(json.dumps({"check": args.command, "next": args.next_sprint, "status": "failed" if errors else "passed", "errors": errors}, ensure_ascii=False, indent=2))
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
