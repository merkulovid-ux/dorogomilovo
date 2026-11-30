"""Replay the checked D1 study on the independent V24 platform study."""
from pathlib import Path
from types import ModuleType

def main():
    source = Path(__file__).with_name("build_sprint4_d1_study.py")
    candidate = ModuleType("combined_d1_candidate")
    candidate.__file__ = str(source)
    code = source.read_text(encoding="utf-8-sig")
    changes = {
        "D1StudyV25.blend": "CombinedStudyV26.blend",
        "V25-after": "V26-after",
        "V23-before": "V24-before",
        "resolution_x = 970": "resolution_x = 800",
        "resolution_y = 850": "resolution_y = 980",
    }
    for old, new in changes.items():
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    exec(compile(code, str(source), "exec"), candidate.__dict__)
    original_read = candidate.read

    def read(path):
        receipt = original_read(path)
        if path == "Evidence/Sprint4C4Sash20261118/receipt.json":
            platforms = original_read("Evidence/Sprint4PlatformEndStudy20261118/receipt.json")
            assert platforms["baseline_sha256"] == receipt["sha256"]
            receipt.update(model=platforms["model"], sha256=platforms["sha256"])
        return receipt

    candidate.read = read
    candidate.OUT = candidate.ROOT / "Evidence/Sprint4CombinedStudy"
    candidate.POSITION = (7.0, -34.0, 15.0)
    candidate.FOCUS = (4.0, 0.0, 15.0)
    candidate.main()

if __name__ == "__main__":
    main()
