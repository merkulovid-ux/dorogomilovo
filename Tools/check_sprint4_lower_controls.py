"""Compare placement of the lower aperture against alternative wall-plane controls."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from projective_controls import fit, project

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"Evidence/Sprint4LowerWindowControls20261118"

def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8-sig"))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    source_path="Evidence/Sprint4WallPlane20261117/diagnostic.json"
    study_path="Evidence/Sprint4FacadeCheckpoint20261118/receipt.json"
    move_path="Evidence/Sprint4StaggerCandidate20261118/receipt.json"
    cells_path="Evidence/Sprint4RearSection20261116/access-correction-receipt.json"
    source,study,shift,layout=map(read,(source_path,study_path,move_path,cells_path))
    assert sha(source["source"])==source["source_sha256"]
    assert sha(study["model"])==study["sha256"]
    cells={c["id"]:c for c in layout["opening_cells"]+shift["moves"]}
    names=[f"{col}-visibleband{i:02}" for col in "AB" for i in (1,2,3)]
    px={r["id"]:r["source_px"] for r in source["observations"] if r["id"] in names}
    px.update({"A-low-transom":[262,539],"balcony-low-barred":[134,508]})
    estimations={}
    head=np.array([[344.,498.],[386.,503.]])
    hypotheses={
        "regular_window_centres":names,
        "transom_as_control":names+["A-low-transom"],
        "barred_window_as_control":names+["balcony-low-barred"],
        "both_lower_features_as_controls":list(px),
    }
    for label, controls in hypotheses.items():
        camera=fit([[cells[n]["x"],cells[n]["z"]] for n in controls],[px[n] for n in controls])
        h=project(np.linalg.inv(camera),head)
        z=float(h[:,1].mean())
        width=float(abs(h[1,0]-h[0,0]))
        predicted=project(camera,[[cells[n]["x"],cells[n]["z"]] for n in px])
        errors={n:float(np.linalg.norm(p-px[n])) for n,p in zip(px,predicted)}
        x0,x1=h[:,0]
        floor_pixels=project(camera,[[x0,3.72],[x1,3.72]])
        assumed_sill=project(camera,[[x0,z-1.58],[x1,z-1.58]])
        estimations[label]=dict(control_ids=controls,head_model_xz=h.tolist(),head_mean_model_z=z,
                                  width_model_m=width,residuals_px=errors,
                                  sill_model_z_if_inherited_1_58_m_height=z-1.58,
                                  wall_join_in_source_px=floor_pixels.tolist(),
                                  assumed_sill_in_source_px=assumed_sill.tolist())
    applied=[v["head_mean_model_z"] for v in estimations.values()]
    assert all(3.72<z<6 for z in applied)
    OUT.mkdir(exist_ok=True)
    photo=Image.open(ROOT/source["source"]).convert("RGB")
    crop=(85,430,424,575)
    picture=photo.crop(crop).resize((1017,435))
    canvas=Image.new("RGB",(1080,600),"#f1f4f8")
    canvas.paste(picture,(26,52))
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",21)
    small=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
    draw.text((26,15),"Photo 06 | Lower B opening and wall join",font=font,fill="#19344d")
    def pixels(array):
        return [(26+(x-crop[0])*3,52+(y-crop[1])*3) for x,y in array]
    draw.line(pixels(head),fill="#ffae34",width=5)
    base=estimations["regular_window_centres"]
    for key,color in (("wall_join_in_source_px","#59bef8"),("assumed_sill_in_source_px","#e376ec")):
        draw.line(pixels(base[key]),fill=color,width=4)
    draw.text((26,502),"Orange: visible head. Blue: projected V19 masonry join. Pink: assumed sill at 1.58 m height.",
              font=small,fill="#19344d")
    draw.text((26,533),"Blue and pink depend on model priors. The original photo does not establish the lower edge.",
              font=small,fill="#19344d")
    canvas.save(OUT/"lower-controls.png")
    results=dict(task="H4-003A",model=study["model"],model_sha256=study["sha256"],
                 source=source["source"],source_sha256=source["source_sha256"],visible_head_px=head.tolist(),
                 inputs={p:sha(p) for p in (source_path,study_path,move_path,cells_path)},controls=px,
                 head_z_model_range=[min(applied),max(applied)],estimates=estimations,
                 illustration_sha256=sha("Evidence/Sprint4LowerWindowControls20261118/lower-controls.png"),
                 limits="Single photo, alternative fits of inherited model locations. These are conditional values, not an uncertainty interval or calibrated camera.")
    (OUT/"report.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    for key,v in estimations.items():
        errors=v["residuals_px"]
        print(key,round(v["head_mean_model_z"],3),round(v["width_model_m"],3),
              round(errors["A-low-transom"],2),round(errors["balcony-low-barred"],2),
              round(max(errors[n] for n in names),2))
if __name__=="__main__":
    main()
