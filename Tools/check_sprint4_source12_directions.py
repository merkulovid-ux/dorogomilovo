"""Independently check local window ordering in gallery photo 12."""
from pathlib import Path
import hashlib
import json

import numpy as np
from PIL import Image, ImageDraw

from frame_directions import fit_vp
from projective_controls import project

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Evidence/Sprint4Source12Directions20261118"
OBS = ROOT / "References/Facade/SourceReview20261112/source12-wall-observations.json"
ROWS = (2, 3)
# Visible segments read against a native pixel grid on photo 12.
# Do not use the occluded B1 or B3's right jamb behind the AC.
EDGES = {
    "A1": {"head": [(255, 263), (290, 264)], "jambs": [[(254, 266), (249, 291)], [(290, 267), (287, 291)]]},
    "A2": {"head": [(265, 216), (295, 217)], "jambs": [[(264, 220), (260, 237)], [(295, 220), (293, 237)]]},
    "A3": {"head": [(272, 179), (299, 180)], "jambs": [[(271, 183), (268, 195)], [(299, 183), (297, 195)]]},
    "A4": {"head": [(277, 150), (301, 150)], "jambs": [[(276, 153), (275, 161)], [(301, 153), (300, 161)]]},
    "B2": {"head": [(336, 198), (364, 199)], "jambs": [[(336, 202), (337, 216)]]},
    "B3": {"head": [(335, 166), (360, 167)], "jambs": [[(334, 170), (335, 181)]]},
    "B4": {"head": [(334, 139), (357, 140)], "jambs": [[(334, 142), (334, 150)], [(357, 143), (358, 151)]]},
}


def main():
    raw = json.loads(OBS.read_text(encoding="utf-8"))
    image_path = ROOT / raw["source"]
    image = Image.open(image_path).convert("RGB")
    width, height = image.size
    assert (width, height) == tuple(raw["image_pixels"])
    names = [f"{column}-visibleband{row:02}" for column in "AB" for row in range(1, 8)]
    by_name = {row["id"]: row["source12_px"] for row in raw["observations"]}
    centres = np.array([by_name[name] for name in names], dtype=float)

    def estimate(excluded=None, rng=None):
        def perturb(points, radius):
            coordinates = np.asarray(points, dtype=float)
            if rng is not None:
                coordinates = coordinates + rng.uniform(-radius, radius, coordinates.shape)
            return coordinates

        heads, jambs = [], []
        for name, edges in EDGES.items():
            if name != excluded:
                heads.append(perturb(edges["head"], 2))
                jambs.extend(perturb(edge, 2) for edge in edges["jambs"])
        horizontal, _ = fit_vp(heads, (width / 2, height / 2), width)
        vertical, _ = fit_vp(jambs, (width / 2, height / 2), width)
        horizon = np.cross(horizontal, vertical)
        points = perturb(centres, 3)
        divisors = np.c_[points, np.ones(len(points))] @ horizon
        if min(divisors) * max(divisors) <= 0:
            raise ValueError("Horizon crosses the observed centres")
        horizon /= np.max(np.abs(divisors))
        # The height coordinate is constant along lines to the horizontal VP.
        numerator = np.cross(horizontal, [width / 2, height / 2, 1])
        levels = project(np.array([[1, 0, 0], numerator, horizon]), points)[:, 1]
        a, b = levels[:7], levels[7:]
        fractions = [(b[row - 1] - a[row - 1]) / (a[row] - a[row - 1]) for row in ROWS]
        if not np.all(np.isfinite(fractions)):
            raise ValueError("Nonfinite local fraction")
        return fractions, horizontal, vertical

    fractions, horizontal, vertical = estimate()
    folds = {}
    for name in EDGES:
        relative, h, v = estimate(excluded=name)
        checks = []
        for edge, vp in [(EDGES[name]["head"], h), *((jamb, v) for jamb in EDGES[name]["jambs"])]:
            start, end = edge
            line = np.cross([*start, 1], vp)
            checks.append(float(abs(line @ [*end, 1]) / np.linalg.norm(line[:2])))
        folds[name] = {"local_fractions": relative, "held_out_edge_end_errors_px": checks}

    rng = np.random.default_rng(1218)
    samples = []
    invalid = 0
    for _ in range(1000):
        try:
            samples.append(estimate(rng=rng)[0])
        except (ValueError, np.linalg.LinAlgError):
            invalid += 1
    samples = np.asarray(samples)
    assert len(samples)
    inside = np.sum((samples > 0) & (samples < 1), axis=0).tolist()
    both = int(np.all((samples > 0) & (samples < 1), axis=1).sum())
    # Ordering can also be checked using horizontal rays alone. Require
    # both columns to stay on the same side of their point of convergence.
    def ray_order(points, vp):
        outcomes = []
        for row in ROWS:
            a0, a1, b = points[[row - 1, row, 7 + row - 1]]
            intersections = []
            for a in (a0, a1):
                direction_a = vp[0] - a[0] * vp[2]
                direction_b = vp[0] - b[0] * vp[2]
                if direction_a * direction_b <= 0:
                    return None
                line = np.cross([*a, 1], vp)
                intersections.append(-(line[0] * b[0] + line[2]) / line[1])
            outcomes.append(bool(min(intersections) < b[1] < max(intersections)))
        return outcomes

    ray_rng = np.random.default_rng(1218)
    ray_trials = []
    for _ in range(1000):
        heads = [
            np.asarray(edges["head"]) + ray_rng.uniform(-2, 2, (2, 2))
            for edges in EDGES.values()
        ]
        h, _ = fit_vp(heads, (width / 2, height / 2), width)
        points = centres + ray_rng.uniform(-3, 3, centres.shape)
        ray_trials.append(ray_order(points, h))
    ray_summary = {
        "base_result": ray_order(centres, horizontal),
        "trials": len(ray_trials),
        "both_between_adjacent_rays": sum(result == [True, True] for result in ray_trials),
        "convergence_within_tested_columns": ray_trials.count(None),
        "scope": "Horizontal-ray ordering at B image x. No height fraction or vertical VP involved.",
    }
    source_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
    report = {
        "task": "H4-003A",
        "source": raw["source"],
        "source_sha256": source_hash,
        "centre_source": OBS.relative_to(ROOT).as_posix(),
        "orientation_edges_native_px": EDGES,
        "tested_rows": ROWS,
        "local_fractions": fractions,
        "horizontal_vp_homogeneous": horizontal.tolist(),
        "vertical_vp_homogeneous": vertical.tolist(),
        "leave_one_window_out": folds,
        "horizontal_ray_check": ray_summary,
        "sensitivity": {
            "trials": 1000,
            "invalid": invalid,
            "ordered_per_row": inside,
            "both_ordered": both,
            "minimum": samples.min(axis=0).tolist(),
            "maximum": samples.max(axis=0).tolist(),
            "sampling": "Seed 1218. Independent uniform endpoint offsets ±2 px and centre offsets ±3 px per coordinate. Sample ranges only.",
        },
        "limits": [
            "Same-section correspondence is based on visible exterior landmarks.",
            "Frame edges are assumed parallel to wall axes. Short or shadowed edges introduce systematic uncertainty.",
            "The two images were analysed independently using the same geometric assumption.",
            "Local ordering only. No metric height, floor assignment, or calibrated camera.",
        ],
    }
    canvas = Image.new("RGB", (width, height + 112), "white")
    canvas.paste(image, (0, 0))
    draw = ImageDraw.Draw(canvas)
    for edges in EDGES.values():
        draw.line(edges["head"], fill="#ffbf20", width=2)
        for jamb in edges["jambs"]:
            draw.line(jamb, fill="#24eeaf", width=2)
    for row in ROWS:
        for col, indices in [("A", [row, row + 1]), ("B", [row])]:
            for number in indices:
                x, y = by_name[f"{col}-visibleband{number:02}"]
                draw.ellipse((x - 2, y - 2, x + 2, y + 2), outline="#ff45c4")
                draw.text((x + 4, y), f"{col}{number}", fill="white", stroke_width=1, stroke_fill="#303030")
    captions = [
        "Photo 12 | yellow: heads, green: jambs, magenta: comparison centres",
        f"B2 and B3: central fractions {fractions[0]:.2f}, {fractions[1]:.2f} of adjacent A spacing",
        f"Affine estimate: {both}/1000 ordered, {invalid}/1000 invalid",
        f"Horizontal rays: {ray_summary['both_between_adjacent_rays']}/1000 ordered",
        "Local image geometry. Physical height and camera remain uncalibrated.",
    ]
    for idx, line in enumerate(captions):
        draw.text((8, height + 7 + idx * 20), line, fill="black")
    OUT.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT / "source12-directions.png")
    (OUT / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fractions": fractions, "sensitivity": report["sensitivity"], "rays": ray_summary}))


if __name__ == "__main__":
    main()

