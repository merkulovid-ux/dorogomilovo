from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'ArtSource/Blender/Studies/Entry5PaintedBrickCandidateV10.blend';h=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(src));sc=bpy.context.scene;out=R/'Evidence/Entry5PaintedBrick20261113';cam=sc.camera;cam.location=(-1.3,-3,1.8);cam.rotation_euler=(Vector((-1.3,0,1.8))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.85;sc.render.resolution_x=800;sc.render.resolution_y=800;sc.cycles.samples=24
m=bpy.data.materials['Entry5 painted brick — candidate'];uvnode=m.node_tree.nodes.new('ShaderNodeUVMap');uvnode.uv_map='UVMap';tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE');m.node_tree.links.new(uvnode.outputs['UV'],tex.inputs['Vector']);nm=next(n for n in m.node_tree.nodes if n.type=='NORMAL_MAP');bs=m.node_tree.nodes['Principled BSDF'];lights=[o for o in sc.objects if o.type=='LIGHT'];assert len(lights)==1;light=lights[0];light.location=(-3,-.55,2.5);light.rotation_euler=(Vector((-1.3,0,1.8))-light.location).to_track_quat('-Z','Y').to_euler();light.data.size=.5;light.data.energy=75
sc.render.filepath=str(out/'closeup-explicit-uv-on.png');bpy.ops.render.render(write_still=True)
link=bs.inputs['Normal'].links[0];m.node_tree.links.remove(link);sc.render.filepath=str(out/'closeup-explicit-uv-off.png');bpy.ops.render.render(write_still=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==h
rows=[]
for o in sc.objects:
 if o.type=='MESH' and o.data.materials and o.data.materials[0]==m:
  uv=o.data.uv_layers.active;rows.append({'object':o.name,'active_uv':uv.name,'uv_min':[min(l.uv[i] for l in uv.data) for i in range(2)],'uv_max':[max(l.uv[i] for l in uv.data) for i in range(2)]})
(out/'closeup-explicit-uv-receipt.json').write_text(json.dumps({'task':'H4-005','source_unchanged':True,'source_sha256':h,'uv_audit':rows,'normal_strength':nm.inputs['Strength'].default_value,'method':'same camera/light/material; normal connection only toggled','scale_status':'existing analogue prior; raking light diagnostic not photograph illumination'},indent=2),encoding='utf-8')
