"""Blender: isolate and correct the E5 Q07 asset from Gallery28 without overwriting the district."""
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

assert Path(bpy.data.filepath).name == 'Gallery28.blend'
objects=[o for o in bpy.context.scene.objects if o.name.endswith(' :: Q07 lawn border (photo estimate)') and not o.hide_render]
print('Q07 sources',[o.name for o in objects])
assert len(objects)==6
for o in objects:
    o.data=o.data.copy()
    mesh=o.data
    along=Vector((53.57,91.37,0)).normalized()
    outward=Vector((-91.37,53.57,0)).normalized()
    def world(v):
        return o.matrix_world @ v.co
    s=[world(v).dot(along) for v in mesh.vertices]
    assert abs(max(s)-min(s)-.68)<.001
    axis=min(s)+.09
    for v in mesh.vertices:
        p=world(v)
        v.co=o.matrix_world.inverted() @ (p+2*(axis-p.dot(along))*along)
    mesh.flip_normals()
    mesh.update()
    uv=mesh.uv_layers.active.data
    for poly in mesh.polygons:
        up=abs((o.matrix_world.to_3x3() @ poly.normal).normalized().z)>.9
        for i in poly.loop_indices:
            p=world(mesh.vertices[mesh.loops[i].vertex_index])
            if up:
                uv[i].uv=(p.dot(along),p.dot(outward))
            else:
                uv[i].uv.x=3.58-uv[i].uv.x
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.free()
    assert abs(min(world(v).dot(along) for v in mesh.vertices)-(axis-.59))<.001
out=Path.cwd()/'Evidence/Sprint29/BenchFixed/Q07All.blend'
out.parent.mkdir(exist_ok=True)
assert not out.exists()
transform=o.matrix_world.copy()
o.parent=None
o.matrix_world=transform
bpy.data.libraries.write(str(out),set(objects),path_remap='RELATIVE_ALL',compress=True)
print('Q07 asset',out,out.stat().st_size)
