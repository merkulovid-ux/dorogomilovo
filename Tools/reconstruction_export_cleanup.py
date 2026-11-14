"""Remove decorations of a replaced OSM body, including material-merged islands."""
import bmesh
from mathutils import Vector
from mathutils.geometry import convex_hull_2d


def inside_or_near(point, polygon, margin=.45):
    x, y = point
    inside = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a.y > y) != (b.y > y) and x < (b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:
            inside = not inside
        edge = b-a
        ratio = max(0, min(1, (point-a).dot(edge)/edge.length_squared)) if edge.length_squared else 0
        if (point-(a+edge*ratio)).length <= margin:
            return True
    return inside


def remove_replaced_building_details(scene, source_body):
    source_body.data.update()
    points = [source_body.matrix_world @ v.co for v in source_body.data.vertices]
    z_min = min(p.z for p in points)
    base = sorted({(round(p.x,6),round(p.y,6)) for p in points if abs(p.z-z_min)<.001})
    assert len(base)==4, 'Expected rectangular old4s2 footprint; review a different footprint explicitly'
    base = [Vector(p) for p in base]
    polygon = [base[i] for i in convex_hull_2d(base)]
    height = max((source_body.matrix_world @ v.co).z for v in source_body.data.vertices)
    allowed = ('District Roof','District Glass','District Frame','District Brown frame',
               'District Stone base','District Recess','District Pale stone','District White stone','District Metal')
    removed = {}
    for ob in scene.objects:
        if ob.type != 'MESH' or not ob.name.startswith(allowed): continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        faces = []
        for face in bm.faces:
            points = [ob.matrix_world @ v.co for v in face.verts]
            center = sum(points,Vector())/len(points)
            if -.1 <= center.z <= height+.5 and all(inside_or_near(Vector((p.x,p.y)),polygon) for p in points):
                faces.append(face)
        if faces:
            removed[ob.name] = len(faces)
            bmesh.ops.delete(bm,geom=faces,context='FACES')
            loose = [v for v in bm.verts if not v.link_faces]
            if loose: bmesh.ops.delete(bm,geom=loose,context='VERTS')
            bm.to_mesh(ob.data); ob.data.update()
        bm.free()
    return dict(source_osm_id=source_body.get('osm_id'), removed_faces=removed,
                footprint_xy=[list(p) for p in polygon], boundary_margin_m=.45,
                scope='Only merged building decorations within replaced body footprint; road/trees/house4 unchanged')
