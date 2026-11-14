"""Guard behavior only; synthetic successful baseline is not a Unity pass."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import plugin_benchmark_guard as guard


class GuardBehavior(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.base = self.root / "baseline"
        self.trial = self.root / "trial"
        for project in (self.base, self.trial):
            (project / "Packages").mkdir(parents=True)
            (project / "ProjectSettings").mkdir()
            (project / "Assets").mkdir()
            (project / "Packages/manifest.json").write_text('{"dependencies":{"urp":"17"}}')
            (project / "ProjectSettings/ProjectVersion.txt").write_text("6000.0.73f1")
        self.unity = self.root / "synthetic-unity"
        self.unity.write_text("test sentinel only; never executed")
        self.log = self.root / "baseline.log"
        self.log.write_text(guard.READY)
        self.receipt = self.root / "baseline.json"
        guard.record(self.base, self.unity, self.log, 0, self.receipt)
        self.starts = []

    def launch(self, command, **kwargs):
        self.starts.append(command)
        return SimpleNamespace(returncode=0)

    def run_guard(self):
        return guard.run(self.receipt, self.base, self.unity, self.trial,
                         self.root / "plugin.log", launcher=self.launch)

    def denied(self):
        self.assertEqual(self.run_guard()["status"], "infrastructure_error")
        self.assertEqual(self.starts, [])

    def test_success_starts_exact_isolated_command(self):
        self.assertTrue(self.run_guard()["plugin_start_allowed"])
        self.assertEqual(len(self.starts), 1)
        self.assertIn("Export060TriSyncSmoke.Run", self.starts[0])
        self.assertNotIn("-noUpm", self.starts[0])

    def test_preflight_uses_compile_only_method(self):
        result = guard.run(self.receipt, self.base, self.unity, self.trial,
                           self.root / "preflight.log", launcher=self.launch, preflight=True)
        self.assertTrue(result["plugin_start_allowed"])
        self.assertIn("Export060TriSyncSmoke.Preflight", self.starts[0])
        self.assertIn("-quit", self.starts[0])

    def test_missing_receipt_never_starts(self):
        self.receipt.unlink()
        self.denied()

    def test_malformed_receipt_never_starts(self):
        self.receipt.write_text("broken")
        self.denied()

    def test_failed_baseline_never_starts(self):
        guard.record(self.base, self.unity, self.log, 1, self.receipt)
        self.denied()

    def test_compile_error_even_exit_zero_never_starts(self):
        self.log.write_text(guard.READY + "\nerror CS0246 missing URP")
        guard.record(self.base, self.unity, self.log, 0, self.receipt)
        self.denied()

    def test_missing_ready_marker_never_starts(self):
        self.log.write_text("Editor shutdown")
        guard.record(self.base, self.unity, self.log, 0, self.receipt)
        self.denied()

    def test_plugin_contaminated_baseline_never_starts(self):
        (self.base / "Assets/TriSyncSmoke.cs").write_text("plugin present")
        guard.record(self.base, self.unity, self.log, 0, self.receipt)
        self.denied()

    def test_wrong_receipt_shape_never_starts(self):
        self.receipt.write_text("[]")
        self.denied()

    def test_changed_asset_never_starts(self):
        (self.base / "Assets/new.cs").write_text("changed input")
        self.denied()

    def test_changed_log_never_starts(self):
        self.log.write_text(guard.READY + " altered")
        self.denied()

    def test_expired_receipt_never_starts(self):
        data = json.loads(self.receipt.read_text())
        data["at"] = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
        self.receipt.write_text(json.dumps(data))
        self.denied()

    def test_changed_unity_never_starts(self):
        self.unity.write_text("new version")
        self.denied()

    def test_changed_upm_environment_never_starts(self):
        with patch.dict("os.environ", {"UPM_CACHE_ROOT": str(self.root / "other-cache")}):
            self.denied()

    def test_trial_dependency_mismatch_never_starts(self):
        (self.trial / "Packages/manifest.json").write_text('{"dependencies":{"urp":"18"}}')
        self.denied()

    def test_main_scene_trial_never_starts(self):
        scene = self.trial / "Assets/Game/Scenes/ReconstructionReview.unity"
        scene.parent.mkdir(parents=True)
        scene.touch()
        self.denied()


if __name__ == "__main__":
    unittest.main(verbosity=2)
