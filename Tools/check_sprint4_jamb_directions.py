"""Check source06 window ordering using observed jambs and heads."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from frame_directions import fit_vp
from projective_controls import project


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Evidence/Sprint4JambDirections20261118"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    directions = load("Evidence/Sprint4FrameDirections20261117/direction-check.json")
    wall = load("Evidence/Sprint4WallPlane20261117/diagnostic.json")
    source = wall["source"]
    assert directions["source_sha256"] == wall["source_sha256"] == digest(source)
    assert wall["model_sha256"] == digest(wall["model"])
    image = Image.open(ROOT / source).convert("RGB")
    width, height = image.size
    # Manual exterior frame edges read at native pixel scale. Avoid the
    # shadow at the head and the protruding sill. B3 right is obscured by AC.
    picks = {
        "A1-L": [[231, 449], [232, 482]],
        "A1-R": [[281, 454], [282, 485]],
        "A2-L": [[229, 368], [230, 399]],
        "A2-R": [[277, 375], [278, 404]],
        "A3-L": [[228, 294], [229, 318]],
        "A3-R": [[273, 302], [274, 327]],
        "B2-L": [[331, 350], [332, 377]],
        "B2-R": [[369, 356], [370, 383]],
        "B3-L": [[325, 285], [326, 308]],
    }
    heads = {
        row["window_ordinal"]: [row["a_px"], row["b_px"]]
        for row in directions["observations"]
        if row["edge"] == "head"
    }
    centres = np.array([row["source_px"] for row in wall["observations"]])
    groups = sorted(heads)

    def point_at_infinity(edges):
        vp, _ = fit_vp(list(edges), [width / 2, height / 2], width)
        return vp

    def solve(excluded=None, jitter=None):
        def offset(values, radius):
            values = np.asarray(values, dtype=float)
            if jitter is None:
                return values
            return values + jitter.uniform(-radius, radius, size=values.shape)

        points = offset(centres, 4)
        vertical = point_at_infinity(
            offset(pair, 2) for key, pair in picks.items() if key[:2] != excluded
        )
        horizontal = point_at_infinity(
            offset(pair, 2) for key, pair in heads.items() if key != excluded
        )
        # The second rectified coordinate is a ratio of homogeneous
        # linear forms that vanishes on the horizontal direction.
        infinity = np.cross(horizontal, vertical)
        infinity /= infinity[2]
        coordinate = np.cross(horizontal, [0, 0, 1])
        matrix = np.array([[1, 0, 0], coordinate, infinity])
        denominators = np.c_[points, np.ones(len(points))] @ infinity
        if np.min(denominators) * np.max(denominators) <= 0:
            raise ValueError("Rectification horizon cuts the observed field")
        levels = project(matrix, points)[:, 1]
        a, b = levels[:7], levels[7:]
        return horizontal, vertical, ((b[:6] - a[:6]) / np.diff(a)).tolist()

    horizontal, vertical, estimated = solve()
    folds = []
    for group in groups:
        h, v, relative = solve(group)
        errors = []
        for key, (start, end) in picks.items():
            if key[:2] == group:
                line = np.cross([*start, 1], v)
                errors.append(abs(line @ [*end, 1]) / np.linalg.norm(line[:2]))
        folds.append({
            "excluded_window": group,
            "held_out_jamb_end_residuals_px": errors,
            "relative_B_shift_in_local_A_spacing": relative,
        })

    # Ordinal pairing is only tested where the original direction evidence
    # is local to the selected frames and B1 is excluded because of foliage occlusion.
    robust_rows = [2, 3]
    stable = all(
        0 < row["relative_B_shift_in_local_A_spacing"][i - 1] < 1
        for row in folds for i in robust_rows
    )
    rng = np.random.default_rng(418)
    trials = 1000
    samples = []
    rejected = 0
    for _ in range(trials):
        try:
            _, _, relative = solve(jitter=rng)
        except (ValueError, np.linalg.LinAlgError):
            rejected += 1
            continue
        samples.append([relative[index - 1] for index in robust_rows])
    values = np.asarray(samples)
    inside = int(np.sum(np.all((values > 0) & (values < 1), axis=1)))
    sensitivity = {
        "trials": trials,
        "ill_conditioned": rejected,
        "both_rows_between_adjacent_A_centres": inside,
        "minimum_by_row": values.min(axis=0).tolist(),
        "maximum_by_row": values.max(axis=0).tolist(),
        "assumptions": "Uniform independent perturbations: head/jamb endpoints ±2 px, centres ±4 px. Sample ranges, not confidence or guaranteed bounds.",
    }
    canvas = Image.new("RGB", (width + 340, height), "white")
    canvas.paste(image, (0, 0))
    draw = ImageDraw.Draw(canvas)
    for key, (start, end) in picks.items():
        draw.line((tuple(start), tuple(end)), fill="#28ec8a", width=2)
    for start, end in heads.values():
        draw.line((tuple(start), tuple(end)), fill="#fec63d", width=2)
    lines = [
        "Source06 | window direction check",
        "Green: visible vertical jambs",
        "Yellow: visible heads",
        "One window omitted in each refit",
        "",
        "B position between consecutive A centres",
        "Fraction of local A spacing; image model",
    ]
    for index in robust_rows:
        values = [x["relative_B_shift_in_local_A_spacing"][index - 1] for x in folds]
        lines.append(f"B{index}: {min(values):.2f} to {max(values):.2f} across refits")
    lines += ["", "No building scale or calibrated camera", "B1 occluded; upper levels extrapolated"]
    for index, line in enumerate(lines):
        draw.text((width + 10, 25 + index * 23), line, fill="black")

    OUT.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT / "source06-jamb-directions.png")
    report = {
        "task": "H4-003A",
        "source": source,
        "source_sha256": digest(source),
        "candidate_model_sha256": digest(wall["model"]),
        "jamb_picks_native_px": picks,
        "assumed_endpoint_radius_px": 2,
        "excluded_jamb": "B3-R, AC and blurred frame boundary",
        "head_direction_source": "Evidence/Sprint4FrameDirections20261117/direction-check.json",
        "central_horizontal_vp_homogeneous": horizontal.tolist(),
        "central_vertical_vp_homogeneous": vertical.tolist(),
        "central_relative_B_shift_in_local_A_spacing": estimated,
        "leave_one_window_out": folds,
        "sampled_endpoint_sensitivity": sensitivity,
        "local_clear_rows": robust_rows,
        "local_ordering_stable_under_window_omission": stable,
        "limits": [
            "Jamb endpoints visually estimated; window omission probes sensitivity, not the full endpoint error.",
            "Frame axes assumed parallel to wall axes. Some edges may be recessed or obscured.",
            "Window centres were not used to fit axes but refer to some of the same physical frames.",
            "Dimensionless affine candidate only; upper rows extrapolate beyond measured frames.",
        ],
        "camera_calibration": "not_established",
    }
    (OUT / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stable": stable, "sensitivity": sensitivity}, indent=2))


if __name__ == "__main__":
    main()

