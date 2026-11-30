"""Compare local stagger and neighbouring spacings without fitting a camera."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from frame_directions import fit_vp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Evidence/Sprint4WindowContinuity20261118"

def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))

def sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()

def level_y(h, point, x):
    a, b, c = np.cross(h, [*point, 1])
    return -(a * x + c) / b

def assess(observation, report, point_key, vp_key, heads, seed):
    points = {row["id"]: np.array(row[point_key], dtype=float)
              for row in observation["observations"]}
    source = report["source"]
    assert sha(source) == report["source_sha256"]
    with Image.open(ROOT / source) as photo:
        width, height = photo.size
    horizontal = np.asarray(report[vp_key])

    def fraction(row, vp, data):
        low = data[f"A-visibleband{row:02}"]
        high = data[f"A-visibleband{row+1:02}"]
        x, y = data[f"B-visibleband{row:02}"]
        if vp[2] and min(low[0], high[0], x) <= vp[0]/vp[2] <= max(low[0], high[0], x):
            return None
        y0, y1 = level_y(vp, low, x), level_y(vp, high, x)
        return (y-y0)/(y1-y0) if y0-y1 > 1 else None

    rng = np.random.default_rng(seed)
    counts = {row: dict(between=0, outside=0, invalid=0) for row in (2,3,4,5,6)}
    for _ in range(1000):
        vp, _ = fit_vp(heads + rng.uniform(-2,2,heads.shape),
                       [width/2,height/2], width)
        data = {k:v+rng.uniform(-4,4,2) for k,v in points.items()}
        for row, count in counts.items():
            f = fraction(row, vp, data)
            count["invalid" if f is None else "between" if 0 < f < 1 else "outside"] += 1
    base = {row:fraction(row,horizontal,points) for row in counts}
    return dict(source=source, source_sha256=sha(source), image_pixels=[width,height],
                image_space_only=base, jitter_outcomes=counts)

def main():
    wall_path = "Evidence/Sprint4WallPlane20261117/diagnostic.json"
    report06 = "Evidence/Sprint4JambDirections20261118/report.json"
    report12 = "Evidence/Sprint4Source12Directions20261118/report.json"
    obs12 = "References/Facade/SourceReview20261112/source12-wall-observations.json"
    edge06 = "Evidence/Sprint4FrameDirections20261117/direction-check.json"
    cells_path = "Evidence/Sprint4RearSection20261116/access-correction-receipt.json"
    wall, r06, r12 = map(read, (wall_path,report06,report12))
    assert sha(wall["model"]) == wall["model_sha256"]
    heads06 = np.array([[e["a_px"],e["b_px"]] for e in read(edge06)["observations"]
                        if e["edge"] == "head"])
    heads12 = np.array([e["head"] for e in r12["orientation_edges_native_px"].values()])
    views = [
        assess(wall,r06,"source_px","central_horizontal_vp_homogeneous",heads06,6018),
        assess(read(obs12),r12,"source12_px","horizontal_vp_homogeneous",heads12,1218),
    ]
    cells = {c["id"]:c for c in read(cells_path)["opening_cells"]}
    b = [cells[f"B-visibleband{i:02}"] for i in range(1,8)]
    pitch = b[2]["z"]-b[1]["z"]
    sweep = []
    for fraction in (0,.35,.45,.50,.55,.65):
        delta = fraction*pitch
        levels = [c["z"]+(delta if i in (1,2) else 0) for i,c in enumerate(b)]
        gaps = [v-u for u,v in zip(levels,levels[1:])]
        webs = [gap-(u["h"]+v["h"])/2 for gap,u,v in zip(gaps,b,b[1:])]
        sweep.append(dict(fraction=fraction,delta_m=delta,centres_m=levels,
                          centre_spacings_m=gaps,masonry_webs_m=webs))
    assert abs(sweep[3]["masonry_webs_m"][2]-.045)<1e-8
    OUT.mkdir(exist_ok=True)
    result = dict(task="H4-003A", model=wall["model"],model_sha256=wall["model_sha256"],
                  inputs={p:sha(p) for p in (wall_path,report06,report12,obs12,edge06,cells_path)},
                  views=views, sweep=sweep, assumed_pitch_m=pitch,
                  limits="Ray fractions are image-space only. Jitter is sensitivity, not probability. "
                         "Model metres and frame height are inherited priors. No geometry edited.")
    (OUT/"report.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    image=Image.new("RGB",(1100,800),"#f7f9fc")
    draw=ImageDraw.Draw(image)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",23)
    small=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
    draw.text((35,24),"Entrance 5 | Window order and spacing",font=font,fill="#17324a")
    draw.text((35,64),"A levels are fixed. Upper photo rows extend beyond the local direction controls.",font=small,fill="#324e68")
    for col, (title, levels) in enumerate([
        ("V8 model", [0,1,2,3,4,5]),
        ("Only B2/B3 + half pitch",[0,1.5,2.5,3,4,5]),
        ("Photo 06 | image rays",[0]+[i+views[0]["image_space_only"][i+1] for i in range(1,6)]),
        ("Photo 12 | image rays",[0]+[i+views[1]["image_space_only"][i+1] for i in range(1,6)]),
    ]):
        x=38+col*265
        draw.text((x,112),title,font=small,fill="#17324a")
        for i in range(7):
            y=725-i*96
            draw.line((x+24,y,x+225,y),fill="#c6d3df",width=2)
            draw.text((x,y-11),f"A{i+1}",font=small,fill="#244966")
        for i in range(1,6):
            y=725-levels[i]*96
            draw.rectangle((x+132,y-15,x+188,y+15),fill="#f4a458",outline="#9a500f",width=2)
            draw.text((x+194,y-11),f"B{i+1}",font=small,fill="#693710")
    draw.text((35,765),"Photo panels normalize each local A gap. They express order, not surveyed height.",font=small,fill="#324e68")
    image.save(OUT/"window-order.png")
    print(json.dumps(dict(views=views, half_pitch_web=sweep[3]["masonry_webs_m"][2])))

if __name__ == "__main__":
    main()
