"""Fail closed before a plugin benchmark. Does not repair Unity/UPM or judge compatibility.

record consumes an actual plugin-free baseline run and explicit terminal exit code.
run validates that receipt, then launches the isolated plugin project. Never use the
main district as the trial. A positive gate is not a successful plugin benchmark.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
from unity_environment import child_environment, contract

READY = "BASELINE_COMPILE_READY_NO_PLUGIN"
ERRORS = re.compile(r"error CS\d+|Failed to resolve packages|Package Manager.*(?:error|failed)|Scripts have compiler errors", re.I)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inputs(project):
    project = Path(project).resolve()
    files = [p for folder in ("Assets", "Packages", "ProjectSettings")
             for p in (project / folder).rglob("*") if p.is_file()]
    required = ("Packages/manifest.json", "ProjectSettings/ProjectVersion.txt")
    if not all((project / p).is_file() for p in required):
        raise ValueError("baseline project input missing")
    return {p.relative_to(project).as_posix(): digest(p) for p in sorted(files)}


def record(project, unity, log, exit_code, output):
    text = Path(log).read_text(encoding="utf-8-sig", errors="replace")
    source_inputs = inputs(project)
    plugin_free = not any("trisync" in name.lower() for name in source_inputs)
    data = dict(schema_version=1, project=str(Path(project).resolve()),
                unity=str(Path(unity).resolve()), unity_sha256=digest(unity),
                at=datetime.now(timezone.utc).isoformat(), inputs=source_inputs, plugin_free=plugin_free,
                environment_contract=contract(),
                log=str(Path(log).resolve()), log_sha256=digest(log), exit_code=exit_code,
                status="passed" if plugin_free and exit_code == 0 and READY in text and not ERRORS.search(text) else "infrastructure_error")
    Path(output).write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def check(receipt, project, unity, now=None):
    try:
        data = json.loads(Path(receipt).read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("baseline receipt must be an object")
        if data.get("schema_version") != 1 or data.get("status") != "passed" or data.get("exit_code") != 0 or data.get("plugin_free") is not True:
            raise ValueError("baseline not explicitly successful")
        age = ((now or datetime.now(timezone.utc)) - datetime.fromisoformat(data["at"])).total_seconds()
        if not 0 <= age <= 86400:
            raise ValueError("baseline expired or future dated")
        if data.get("environment_contract") != contract():
            raise ValueError("baseline UPM environment differs")
        if data["project"] != str(Path(project).resolve()) or data["inputs"] != inputs(project):
            raise ValueError("baseline inputs changed or project mismatch")
        if data["unity"] != str(Path(unity).resolve()) or data["unity_sha256"] != digest(unity):
            raise ValueError("Unity executable changed")
        log = Path(data["log"])
        text = log.read_text(encoding="utf-8-sig", errors="replace")
        if data["log_sha256"] != digest(log) or READY not in text or ERRORS.search(text):
            raise ValueError("baseline log changed or compile/package failure")
        return dict(status="baseline_ready", plugin_start_allowed=True, reason="fresh unchanged successful baseline")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return dict(status="infrastructure_error", plugin_start_allowed=False, reason=str(exc))


def run(receipt, project, unity, trial, log, launcher=subprocess.run, preflight=False):
    result = check(receipt, project, unity)
    if not result["plugin_start_allowed"]:
        return result
    trial = Path(trial).resolve()
    try:
        if trial == Path(project).resolve() or (trial / "Assets/Game/Scenes/ReconstructionReview.unity").exists():
            raise ValueError("requires separate isolated trial project")
        if (trial / "ProjectSettings/ProjectVersion.txt").read_bytes() != (Path(project) / "ProjectSettings/ProjectVersion.txt").read_bytes():
            raise ValueError("trial Unity version differs from baseline")
        baseline_deps = json.loads((Path(project) / "Packages/manifest.json").read_text(encoding="utf-8-sig"))["dependencies"]
        trial_deps = json.loads((trial / "Packages/manifest.json").read_text(encoding="utf-8-sig"))["dependencies"]
        if any(trial_deps.get(k) != v for k, v in baseline_deps.items()):
            raise ValueError("trial does not preserve baseline package dependencies")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return dict(status="infrastructure_error", plugin_start_allowed=False, reason=str(exc))
    method = "Export060TriSyncSmoke.Preflight" if preflight else "Export060TriSyncSmoke.Run"
    process = launcher([str(unity), "-batchmode"] + (["-quit"] if preflight else []) +
                       ["-projectPath", str(trial), "-executeMethod", method, "-logFile", str(Path(log).resolve())],
                       check=False, env=child_environment())
    return dict(status="plugin_process_finished", plugin_start_allowed=True, exit_code=process.returncode,
                compatibility="not_evaluated; inspect actual plugin result")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("record", "check", "run"))
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--unity", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--exit-code", type=int)
    parser.add_argument("--trial", type=Path)
    parser.add_argument("--preflight", action="store_true", help="compile/import only; no live session")
    args = parser.parse_args()
    if args.action == "record":
        if args.log is None or args.exit_code is None:
            parser.error("record requires actual --log and terminal --exit-code")
        result = record(args.project, args.unity, args.log, args.exit_code, args.receipt)
    elif args.action == "run":
        if args.trial is None or args.log is None:
            parser.error("run requires --trial and fresh --log")
        result = run(args.receipt, args.project, args.unity, args.trial, args.log, preflight=args.preflight)
    else:
        result = check(args.receipt, args.project, args.unity)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(result["status"] == "infrastructure_error")


if __name__ == "__main__":
    main()
