"""Add only the four clearly visible ordinary third-column openings to a V20 copy."""
import json
import bmesh
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT,WALL,boolean,mesh_state,read,sha,wall_hit

OUT=ROOT/"Evidence/Sprint4ApartmentTriads20261118"

def main():
    base=read("Evidence/Sprint4AlignedWindows20261118/receipt.json")
    obs=read("Evidence/Sprint4ThirdOpening20261118/report.json")
    source=ROOT/base["model"]
    target=source.with_name("House4Entry5RearSprint4ApartmentTriadsV21.blend")
    assert not target.exists() and sha(source)==base["sha256"]
    for view in obs["views"]:
        assert sha(ROOT/view["source"])==view["source_sha256"]
    eligible={r["ordinal"] for r in obs["views"][0]["rows"] if r["used_for_floor_matching"]
              and r["ordinal"]==r["nearest_B_ordinal"]}
    assert eligible=={2,3,4,5}
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene=bpy.context.scene
    wall=scene.objects[WALL]
    before=mesh_state()
    layout=read("Evidence/Sprint4RearSection20261116/access-correction-receipt.json")["opening_cells"]
    study=read("Evidence/Sprint4StaggerCandidate20261118/receipt.json")["moves"]
    by_id={c["id"]:c for c in layout+study+base["relocated_ordinary_windows"]}
    added=set()
    apertures=[]
    def box(name,x,y,z,w,d,h,material):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        obj=bpy.context.object
        obj.name=name
        obj.dimensions=(w,d,h)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        obj.data.materials.append(bpy.data.materials[material])
        added.add(obj.name)
    for ordinal in sorted(eligible):
        key=f"D-ordinary-{ordinal:02}"
        anchor=by_id[f"B-visibleband{ordinal:02}"]
        x,z,w,h=11.0,anchor["z"],1.26,1.58
        cell=dict(id=key,x=x,z=z,w=w,h=h,kind="ordinary_window_study")
        assert wall_hit(wall,cell)
        boolean(wall,cell,"DIFFERENCE")
        frame="Rear06 aged white frame"
        t=.052
        for i,dx in enumerate((-(w-t)/2,(w-t)/2)):
            box(key+f" jamb {i}",x+dx,.060,z,t,.115,h,frame)
        for i,dz in enumerate((-(h-t)/2,(h-t)/2)):
            box(key+f" rail {i}",x,.060,z+dz,w-2*t,.115,t,frame)
        box(key+" mullion",x,.054,z,.037,.105,h-2*t,frame)
        box(key+" glass",x,.14,z,w-.075,.018,h-.075,"Rear06 exterior glass")
        box(key+" backing",x,.21,z,w-.015,.02,h-.015,"Rear06 occlusion backing no interior")
        box(key+" sill",x,-.04,z-h/2-.025,w+.10,.22,.045,"Rear06 concrete slab")
        apertures.append(cell)
    bm=bmesh.new()
    bm.from_mesh(wall.data)
    assert all(e.is_manifold for e in bm.edges)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()-before.keys()==added and not before.keys()-after.keys()
    assert {n for n in before if before[n]!=after[n]}=={WALL}
    assert all(not wall_hit(bpy.data.objects[WALL],c) for c in list(by_id.values())+apertures)
    assert sha(source)==base["sha256"]
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    renders=[]
    for name,pos,focus,lens,size in (
        ("facade-overview",(7,-34,14),(2.8,0,15),43,(1000,1250)),
        ("three-opening-detail",(9,-20,16),(7.3,0,15),47,(960,1000)),
    ):
        scene.camera.location=pos
        scene.camera.rotation_euler=(Vector(focus)-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.lens=lens
        scene.render.resolution_x,scene.render.resolution_y=size
        p=OUT/(name+".png")
        scene.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
        renders.append(dict(path=p.name,sha256=sha(p),position=pos,focus=focus,lens=lens))
    data=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
              baseline=base["model"],baseline_sha256=base["sha256"],new_openings=apertures,
              checked_openings=len(by_id)+len(apertures),render_pairs=renders,
              limits=["New geometry uses approximate model dimensions. Four lower ordinary windows only.",
                      "D1 cropped. The thresholds of D6/D7 are occluded. Existing upper access and walkway meshes are preserved.",
                      "Two-light appearance and profiles are provisional. No repeated balcony added."])
    (OUT/"receipt.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("APARTMENT_TRIADS_VERIFIED",len(apertures),len(by_id)+len(apertures),flush=True)

if __name__=="__main__":
    main()
