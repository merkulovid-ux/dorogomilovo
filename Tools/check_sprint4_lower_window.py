"""Source06 only: extrapolate the visible B lower head into the V9 wall study."""
import json
import numpy as np
from pathlib import Path
from projective_controls import fit, project

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8-sig"))

source = read("Evidence/Sprint4WallPlane20261117/diagnostic.json")
points = {r["id"]: r for r in source["observations"]}
v9 = read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")
moved = {r["id"]: r for r in v9["moves"]}
names = [f"{col}-visibleband{i:02}" for col in ("A","B") for i in (1,2,3)]
world = np.array([[moved[n]["x"],moved[n]["z"]] if n in moved else
                  points[n]["model_xz_prior"] for n in names])
pixels = np.array([points[n]["source_px"] for n in names])
head = [[344,498],[386,503]]
transom_px = [262,539]
trials = []
for omitted in [None,*range(len(names))]:
    selection = [i for i in range(len(names)) if i!=omitted]
    h = fit(world[selection],pixels[selection])
    inv = np.linalg.inv(h)
    trials.append(dict(omitted=names[omitted] if omitted is not None else None,
                       lower_head_xz=project(inv,head).tolist(),
                       A_transom_xz=project(inv,[transom_px])[0].tolist(),
                       reprojection_px=np.linalg.norm(project(h,world)-pixels,axis=1).tolist()))
out = dict(task="H4-003A", photo=source["source"], photo_sha256=source["source_sha256"],
           basis=v9["model"],basis_sha256=v9["sha256"], controls=names, lower_head_px=head,
           A_transom_px=transom_px, wall_base_model_z=3.72, trials=trials,
           limits="Model-space extrapolation below the controls. No measured size, reliable sill, or second-view confirmation.")
(ROOT/"Evidence/Sprint4WindowTerminations20261118/lower-extrapolation.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(trials[0]))
