"""Behavior checks: incomplete or stale lifecycle receipts must block Planning."""
from pathlib import Path
import json
import tempfile
import unittest
from sprint_process import sequence_errors, current_errors


class SprintGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "00_Admin/memory-bank").mkdir(parents=True)
        for name in ("SPRINT_1.md", "SPRINT_1_REVIEW.md", "SPRINT_1_RETROSPECTIVE.md"):
            (self.root / name).write_text("Actual event receipt", encoding="utf-8")
        self.write("00_Admin/SPRINT_EVENTS.json", {"events": [
            {"sprint": 1, "kind": kind, "status": "completed", "at": f"2026-11-11T0{i}:00:00+00:00"}
            for i, kind in enumerate(("review", "retrospective", "forecast"), 1)]})
        (self.root / "00_Admin/ESTIMATION_AND_FORECASTING.md").write_text("FORECAST_UPDATED_AFTER_SPRINT_1", encoding="utf-8")
        (self.root / "00_Admin/memory-bank/activeContext.md").write_text("Next Scrum event: Sprint 2 Planning\n", encoding="utf-8")

    def write(self, path, value):
        (self.root / path).write_text(json.dumps(value), encoding="utf-8")

    def test_counted_sprint(self):
        rows = [dict(sprint_id=f"S26-{i:02}", backlog_id=f"T-{i}") for i in range(1, 11)]
        sprint = dict(capacity_tasks=10, committed=rows)
        data = dict(current_sprint=26, sprints={"26": sprint}, events=[])
        def check():
            self.write("00_Admin/SPRINT_EVENTS.json", data)
            return current_errors(self.root)
        (self.root / "BACKLOG.md").write_text("Активная задача: `none`.\n" + "".join(
            f"## T-{i} — test\nСтатус: todo.\n" for i in range(1, 11)), encoding="utf-8")
        (self.root / "SPRINT_26.md").write_text("".join(
            f"| {r['sprint_id']} | {r['backlog_id']} | QA | check | todo |\n" for r in rows), encoding="utf-8")
        self.assertEqual(check(), [])
        sprint["committed"] = rows[:-1]
        self.assertTrue(check())
        sprint["committed"] = rows + [rows[0]]
        self.assertTrue(check())
        sprint["committed"] = rows
        sprint["capacity_sp"] = 10
        self.assertTrue(check())
        del sprint["capacity_sp"]
        data["events"].append(dict(sprint=26, kind="review", status="completed", artifact="SPRINT_1.md"))
        self.assertTrue(any("Example Mapping" in e for e in check()))

    def test_complete_lifecycle_allows_planning(self):
        self.assertEqual(sequence_errors(self.root, 2), [])

    def test_missing_retro_blocks_planning(self):
        (self.root / "SPRINT_1_RETROSPECTIVE.md").unlink()
        self.assertTrue(sequence_errors(self.root, 2))

    def test_stale_forecast_blocks_planning(self):
        (self.root / "00_Admin/ESTIMATION_AND_FORECASTING.md").write_text("Sprint 1 mentioned", encoding="utf-8")
        self.assertTrue(sequence_errors(self.root, 2))

    def test_different_sprint_with_same_number_prefix_is_rejected(self):
        (self.root / "00_Admin/ESTIMATION_AND_FORECASTING.md").write_text("FORECAST_UPDATED_AFTER_SPRINT_10", encoding="utf-8")
        self.assertTrue(sequence_errors(self.root, 2))

    def test_invalid_and_naive_timestamps_are_rejected(self):
        for timestamp in ("a", "2026-11-11T01:00:00"):
            with self.subTest(timestamp=timestamp):
                data = json.loads((self.root / "00_Admin/SPRINT_EVENTS.json").read_text())
                data["events"][0]["at"] = timestamp
                self.write("00_Admin/SPRINT_EVENTS.json", data)
                self.assertTrue(sequence_errors(self.root, 2))

    def test_timezone_offsets_are_compared_as_actual_time(self):
        data = json.loads((self.root / "00_Admin/SPRINT_EVENTS.json").read_text())
        data["events"][0]["at"] = "2026-11-11T01:00:00-05:00"
        self.write("00_Admin/SPRINT_EVENTS.json", data)
        self.assertTrue(sequence_errors(self.root, 2))

    def test_not_held_flag_overrides_completed_label(self):
        data = json.loads((self.root / "00_Admin/SPRINT_EVENTS.json").read_text())
        data["events"][0]["execution"] = "not_held"
        self.write("00_Admin/SPRINT_EVENTS.json", data)
        self.assertTrue(sequence_errors(self.root, 2))

    def test_latest_next_event_wins_over_history(self):
        with (self.root / "00_Admin/memory-bank/activeContext.md").open("a", encoding="utf-8") as file:
            file.write("Next Scrum event: Sprint 1 Retrospective\n")
        self.assertTrue(sequence_errors(self.root, 2))

    def test_prepared_template_does_not_count_as_held_event(self):
        self.write("00_Admin/SPRINT_EVENTS.json", {"events": []})
        self.assertTrue(sequence_errors(self.root, 2))

    def test_reordered_events_block_planning(self):
        data = json.loads((self.root / "00_Admin/SPRINT_EVENTS.json").read_text())
        data["events"][0]["at"] = "2026-11-11T23:00:00+00:00"
        self.write("00_Admin/SPRINT_EVENTS.json", data)
        self.assertTrue(sequence_errors(self.root, 2))

    def test_first_sprint_bootstrap_is_explicit(self):
        self.write("00_Admin/SPRINT_EVENTS.json", {"bootstrap_first_sprint": True})
        self.assertEqual(sequence_errors(self.root, 1), [])
        (self.root / "SPRINT_2.md").write_text("old sprint", encoding="utf-8")
        self.assertTrue(sequence_errors(self.root, 1))

    def test_wip_and_status_mismatch_are_rejected(self):
        (self.root / "BACKLOG.md").write_text(
            "Активная задача: `A-01`.\n\n## A-01 — First\nСтатус: in_progress.\n"
            "\n## B-01 — Second\nСтатус: in_progress.\n", encoding="utf-8"
        )
        self.write("00_Admin/SPRINT_EVENTS.json", {"current_sprint": 1, "sprints": {"1": {
            "capacity_sp": 3, "committed": [{"sprint_id": "S1-01", "backlog_id": "A-01", "sp": 3}]}}, "events": []})
        self.write("00_Admin/BACKLOG_ESTIMATES.json", {"estimates": {"A-01": {"sp": 3}}})
        (self.root / "SPRINT_1.md").write_text("| `S1-01` | `A-01` | queued |", encoding="utf-8")
        errors = current_errors(self.root)
        self.assertTrue(any("WIP" in error for error in errors))
        self.assertTrue(any("row/status" in error for error in errors))

    def test_status_in_description_is_not_actual_status(self):
        (self.root / "BACKLOG.md").write_text(
            "Активная задача: `none`.\n\n## A-01 — First\nСтатус: done.\n", encoding="utf-8"
        )
        self.write("00_Admin/SPRINT_EVENTS.json", {"current_sprint": 1, "sprints": {"1": {
            "capacity_sp": 3, "committed": [{"sprint_id": "S1-01", "backlog_id": "A-01", "sp": 3}]}}, "events": []})
        self.write("00_Admin/BACKLOG_ESTIMATES.json", {"estimates": {"A-01": {"sp": 3}}})
        (self.root / "SPRINT_1.md").write_text("| `S1-01` | `A-01` | 3 | done after QA | queued |", encoding="utf-8")
        self.assertTrue(any("row/status" in error for error in current_errors(self.root)))


class BeforeReviewTests(unittest.TestCase):
    def setUp(self):
        import hashlib
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        d = self.root / "00_Admin"
        d.mkdir()
        (d/"SPRINT_EVENTS.json").write_text(json.dumps({"sprints":{"30":{"committed":[{"backlog_id":"A"}]}}}))
        (self.root/"proof").write_bytes(b"ok")
        self.qa = {"sprint":30,"at":"2025-01-01T10:00:00+00:00","checks":[
            {"id":"A","result":"pass","observed":"matched","evidence":{"proof":hashlib.sha256(b"ok").hexdigest()}}]}

    def check(self, at=None):
        from sprint_process import qa_errors
        (self.root/"00_Admin/SPRINT_30_QA.json").write_text(json.dumps(self.qa))
        return qa_errors(self.root,30,at)

    def test_before(self):
        self.assertEqual(self.check("2025-01-01T10:01:00+00:00"),[])

    def test_late(self):
        self.assertTrue(self.check("2025-01-01T09:00:00+00:00"))

    def test_missing(self):
        self.qa["checks"]=[]
        self.assertTrue(self.check())

    def test_stale(self):
        (self.root/"proof").write_bytes(b"new")
        self.assertTrue(self.check())

    def test_unchecked(self):
        self.qa["checks"][0]["result"]="needs_review"
        self.assertTrue(self.check())

    def test_rework(self):
        self.qa["checks"][0]["result"]="rework"
        self.assertTrue(self.check())
        self.qa["checks"][0]["followup"]="Repeat under fixed exposure"
        self.assertEqual(self.check(),[])


if __name__ == "__main__":
    unittest.main()
