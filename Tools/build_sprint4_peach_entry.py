"""Local peach lower paint on the visible entrance-5 masonry."""
import json
import bpy
from mathutils import Vector
from build_sprint4_stagger_study import ROOT, mesh_state, read, sha

OUT = ROOT / "Evidence/Sprint4PeachEntry20261118"
OBJECTS = ("Entry wall left","Entry wall right","Entry5 joined screen return and flush planter")
MATERIAL = "House4 entry uniform painted masonry — prior"
HEIGHT = .88

def main():
    prior = read("Evidence/Sprint4BoardedWindows20261118/receipt.json")
    source = ROOT/prior["model"]
    candidate = source.with_name("House4Entry5RearSprint4PeachEntryV15.blend")
    assert not candidate.exists() and sha(source)==prior["sha256"]
    refs = [v["path"] for v in prior["sources"]]
    refs.append("References/Sprint4SourceIntake20261116/gallery18.webp")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    meshes = mesh_state()
    assignments = {o.name:tuple(m.name if m else None for m in o.data.materials)
                   for o in bpy.context.scene.objects if o.type=="MESH"}
    mat = bpy.data.materials[MATERIAL].copy()
    mat.name = "Entry5 peach painted base below visible transition"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    color = bsdf.inputs["Base Color"]
    upstream = color.links[0].from_socket
    coords=nodes.new("ShaderNodeNewGeometry")
    position=nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Position"],position.inputs[0])
    height=nodes.new("ShaderNodeMath")
    height.operation="LESS_THAN"
    height.inputs[1].default_value=HEIGHT
    links.new(position.outputs["Z"],height.inputs[0])
    tint=nodes.new("ShaderNodeMixRGB")
    tint.blend_type="MULTIPLY"
    tint.inputs[2].default_value=(.97,.62,.40,1)
    links.new(height.outputs[0],tint.inputs[0])
    links.new(upstream,tint.inputs[1])
    links.new(tint.outputs[0],color)
    for name in OBJECTS:
        obj=bpy.data.objects[name]
        assert obj.data.users==1 and assignments[name]==(MATERIAL,)
        obj.data.materials[0]=mat
    OUT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(candidate))
    bpy.ops.wm.open_mainfile(filepath=str(candidate))
    assert meshes==mesh_state() and sha(source)==prior["sha256"]
    new_assignments={o.name:tuple(m.name if m else None for m in o.data.materials)
                     for o in bpy.context.scene.objects if o.type=="MESH"}
    assert {name for name in assignments if assignments[name]!=new_assignments[name]}==set(OBJECTS)
    scene=bpy.context.scene
    view=prior["renders"][0]
    scene.camera.location=view["position"]
    scene.camera.rotation_euler=(Vector(view["focus"])-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.render.resolution_x=1080
    scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    if scene.render.engine=="CYCLES":
        scene.cycles.samples=24
    render=OUT/"ground-front.png"
    scene.render.filepath=str(render)
    bpy.ops.render.render(write_still=True)
    details=dict(task="H4-003A", model=str(candidate.relative_to(ROOT)),sha256=sha(candidate),
                 baseline=prior["model"],baseline_sha256=prior["sha256"],objects=OBJECTS,
                 sources=[dict(path=p,sha256=sha(ROOT/p)) for p in refs],
                 transition_model_z_m=HEIGHT,tint_multiplier=[.97,.62,.40],dimensions_changed=False,
                 render=render.name,render_sha256=sha(render),reference_view=view,
                 limits="Approximate finish and height from nearby visible parts. Step depth and extent beside window boards remain open.",
                 consultation="a7c3c683-5d0a-4803-8bef-fe0115677f87")
    (OUT/"receipt.json").write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding="utf-8")
    print("PEACH_ENTRY_VERIFIED",len(OBJECTS),flush=True)

if __name__=="__main__":
    main()
