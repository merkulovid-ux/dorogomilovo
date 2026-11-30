"""Visual study of boarded ground-floor windows at entrance 5."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, mesh_state, read, sha

OUT=ROOT/"Evidence/Sprint4BoardedWindows20261118"

def material(name,color,roughness):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=mat.diffuse_color
    bsdf.inputs["Roughness"].default_value=roughness
    return mat

def main():
    previous=read("Evidence/Sprint4Equipment20261118/receipt.json")
    refs=read("Evidence/Sprint4GroundWindows20261118/observations.json")
    source=ROOT/previous["model"]
    target=source.with_name("House4Entry5RearSprint4BoardedStudyV14.blend")
    assert not target.exists() and sha(source)==previous["sha256"]
    for view in refs["views"]:
        assert sha(ROOT/view["path"])==view["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene=bpy.context.scene
    before=mesh_state()
    group=bpy.data.collections.new("Entry5 visible window boarding study")
    scene.collection.children.link(group)
    board=material("Entry5 rigid opaque painted sheet",(.73,.726,.686),.85)
    trim=material("Entry5 boarding edge detail",(.63,.624,.588),.83)
    dark=material("Entry5 dark louvre backing",(.024,.024,.020),.87)
    blades=material("Entry5 louvre blades",(.094,.087,.074),.80)
    added={}
    def board_box(name,x0,x1,z0,z1,front,depth,mat):
        bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,front+depth/2,(z0+z1)/2))
        obj=bpy.context.object
        obj.name=name
        obj.dimensions=(x1-x0,depth,z1-z0)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        group.objects.link(obj)
        obj.data.materials.append(mat)
        added[name]=[x0,x1,z0,z1,front,depth]
    # Bounds based on the visible zone and V13 entrance context. The left end
    # stops at the study boundary because both source frames crop this side.
    xl,xr,zl,zh=-5.22,-1.59,.19,3.17
    main_right=-2.05
    seam=-4.34
    board_box("Boarding opaque perimeter backing",xl,xr,zl,zh,-.021,.024,trim)
    for i,(left,right) in enumerate(((xl+.014,seam-.006),(seam+.006,main_right-.008)),1):
        board_box(f"Visible rigid painted sheet {i}",left,right,zl+.022,zh-.022,-.048,.026,board)
    board_box("Painted sheet below louvred insert",main_right+.006,xr-.012,zl+.022,2.03,-.048,.026,board)
    vleft,vright,vbottom,vtop=main_right+.033,xr-.034,2.06,zh-.068
    board_box("Louvred insert opaque recess",vleft,vright,vbottom,vtop,-.050,.024,dark)
    edge=.018
    for side,(a,b) in enumerate(((vleft,vleft+edge),(vright-edge,vright)),1):
        board_box(f"Louvre vertical trim {side}",a,b,vbottom,vtop,-.074,.024,trim)
    for i,(a,b) in enumerate(((vbottom,vbottom+edge),(vtop-edge,vtop)),1):
        board_box(f"Louvre horizontal trim {i}",vleft+edge,vright-edge,a,b,-.074,.024,trim)
    for i in range(15):
        z=vbottom+.045+i*.067
        board_box(f"Louvre blade {i+1:02}",vleft+edge,vright-edge,z,z+.025,-.071,.019,blades)
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    after=mesh_state()
    assert after.keys()-before.keys()==added.keys()
    assert all(before[k]==after[k] for k in before)
    assert sha(source)==previous["sha256"]
    collection=bpy.data.collections["Entry5 visible window boarding study"]
    assert len(collection.objects)==len(added)
    assert all(o.data.materials[0].node_tree.nodes.get("Principled BSDF").inputs["Transmission Weight"].default_value==0 for o in collection.objects)
    assert max(v[1] for v in added.values())<-.72
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1080
    scene.render.resolution_y=800
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    renders=[]
    for name,pos,focus in (("ground-front",(-1.8,-10,2.9),(-1.3,0,2.25)),
                           ("ground-oblique",(-7.4,-8.8,2.7),(-1.9,0,2.13))):
        scene.camera.location=pos
        scene.camera.rotation_euler=(Vector(focus)-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        output=OUT/(name+".png")
        scene.render.filepath=str(output)
        bpy.ops.render.render(write_still=True)
        renders.append(dict(path=output.name,sha256=sha(output),position=pos,focus=focus))
    data=dict(task="H4-003A",model=str(target.relative_to(ROOT)),sha256=sha(target),
              baseline=previous["model"],baseline_sha256=previous["sha256"],sources=refs["views"],
              added=added,renders=renders,existing_mesh_geometry_preserved=True,
              consultation="466436d8-0143-47bf-9fc2-20f4b1063769",
              limits=["Visible surface study. Underlying apertures not reconstructed.",
                      "Left edge is a study boundary. Number of sheets and all metric dimensions are candidate priors.",
                      "The peach profile is a separate feature. Its intersection with this boarding is unresolved."])
    (OUT/"receipt.json").write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
    print("BOARDING_STUDY_VERIFIED",len(added),flush=True)

if __name__=="__main__":
    main()
