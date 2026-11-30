"""Assess the B/C alignment alternatives against the actual V19 walkway geometry."""
import json
import bpy

from build_sprint4_stagger_study import ROOT, read, sha
from fix_sprint4_door_joints import bounds

OUT=ROOT/"Evidence/Sprint4WalkwayClearance20261118"

def main():
    checkpoint=read("Evidence/Sprint4FacadeCheckpoint20261118/receipt.json")
    source=ROOT/checkpoint["model"]
    assert sha(source)==checkpoint["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    layout=read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")
    cells={c["id"]:c for c in layout["opening_cells"]}
    baseline=read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")
    paired={c["id"].replace("B-","C-",1):c["z"] for c in baseline["moves"]}
    assert len(paired)==7
    def overlap(a,b):
        return max(0.0,min(a[1],b[1])-max(a[0],b[0]))
    scene=bpy.context.scene
    kinds={"deck":["Upper walkway edge beam","Upper walkway open tread"],
           "guard":["Upper walkway continuous rail","Upper walkway guard post"],
           "brace":["Upper walkway support brace"]}
    obstructions={k:[(o.name,bounds(o)) for o in scene.objects
                      if o.type=="MESH" and o.name.startswith(tuple(prefixes))]
                  for k,prefixes in kinds.items()}
    assert all(obstructions.values())
    trials=[]
    for label,num in (("v19",0),("move_six_leave_top",6),("move_all_seven",7)):
        openings=[]
        for i,(name,z) in enumerate(sorted(paired.items())):
            cell=cells[name]
            old=cell["z"]
            target=z if i<num else old
            aperture_x=(cell["x"]-cell["w"]/2,cell["x"]+cell["w"]/2)
            aperture_z=(target-cell["h"]/2,target+cell["h"]/2)
            projected={k:[dict(part=part,z_overlap_m=overlap(aperture_z,box[2]))
                          for part,box in objects
                          if overlap(aperture_x,box[0])>1e-5 and overlap(aperture_z,box[2])>1e-5]
                       for k,objects in obstructions.items()}
            openings.append(dict(id=name,paired_B_center_model_m=z,center_model_m=target,
                                 rectangle_z=aperture_z,projected_walkway_overlaps=projected))
        webs=[round(b["rectangle_z"][0]-a["rectangle_z"][1],4) for a,b in zip(openings,openings[1:])]
        trials.append(dict(variant=label,openings=openings,masonry_web_m=webs))
    assert abs(trials[1]["masonry_web_m"][-1]-.045)<1e-5
    assert all(abs(web-1.67)<1e-5 for web in trials[2]["masonry_web_m"])
    OUT.mkdir(exist_ok=True)
    data=dict(task="H4-003A",model=checkpoint["model"],model_sha256=checkpoint["sha256"],
              read_from_meshes={k:len(v) for k,v in obstructions.items()}, variants=trials,
              limits="All metres are model coordinates. Overlaps are in X/Z frontal projection only. Does not infer physical collisions, hidden doorways, walkway length, or clearance to real hardware.",
              consultation="7d1f40e4-6809-498f-ad0f-c6207f5130bf")
    (OUT/"report.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    for t in trials:
        print(t["variant"],t["masonry_web_m"],
              [(o["id"],{k:len(v) for k,v in o["projected_walkway_overlaps"].items()})
               for o in t["openings"] if any(o["projected_walkway_overlaps"].values())])

if __name__=="__main__":
    main()
