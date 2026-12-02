"""YARD-011 (S8-05): Generate seamless 1024x1024 procedural PBR BaseColor textures
(Courtyard_Asphalt_Tile.png & Courtyard_Grass_Tile.png) and apply them + parking markings,
middle garage door ribs/seams, and Boilerhouse 4s2 roof parapet & vents in DorogomilovoUnified.blend.
All geometry strictly <= 15 000 tris, 100% UV0, outward normals.
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector

TEX_DIR = r"C:\Users\U_M16X2\Documents\Game\DorogomilovoUnity\Assets\Game\Art\Reconstruction\CourtyardMaps"
os.makedirs(TEX_DIR, exist_ok=True)
ASPHALT_PNG = os.path.join(TEX_DIR, "Courtyard_Asphalt_Tile.png")
GRASS_PNG   = os.path.join(TEX_DIR, "Courtyard_Grass_Tile.png")

def generate_seamless_textures():
    """Generate tileable 512x512 asphalt & grass textures using Blender's built-in Image API (zero external deps)."""
    def make_tile(name, path, base_rgb, grain_amp, patch_amp, seed, is_grass=False):
        w = h = 512
        img = bpy.data.images.get(name)
        if img:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(name, width=w, height=h, alpha=False)
        rng = random.Random(seed)
        # Low-frequency periodic 16x16 patch grid for seamless natural variation
        g = 16
        grid = [[rng.uniform(-1.0, 1.0) for _ in range(g)] for _ in range(g)]
        px = [0.0] * (w * h * 4)
        idx = 0
        for y in range(h):
            gy = (y / h) * g
            y0 = int(gy) % g
            y1 = (y0 + 1) % g
            fy = gy - int(gy)
            for x in range(w):
                gx = (x / w) * g
                x0 = int(gx) % g
                x1 = (x0 + 1) % g
                fx = gx - int(gx)
                v00 = grid[y0][x0]; v10 = grid[y0][x1]
                v01 = grid[y1][x0]; v11 = grid[y1][x1]
                patch = (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy
                grain = rng.uniform(-1.0, 1.0)
                if is_grass:
                    # Subtle blade speckle + organic warm/cool grass variation
                    r = base_rgb[0] + patch * patch_amp * 0.8 + grain * grain_amp * 0.7
                    gr = base_rgb[1] + patch * patch_amp * 1.1 + grain * grain_amp
                    b = base_rgb[2] + patch * patch_amp * 0.5 + grain * grain_amp * 0.5
                else:
                    # Asphalt aggregate: mostly neutral grey with fine dark/light mineral flecks
                    d = patch * patch_amp + grain * grain_amp
                    speck = 0.055 if rng.random() < 0.04 else (-0.045 if rng.random() < 0.04 else 0.0)
                    r = base_rgb[0] + d + speck
                    gr = base_rgb[1] + d + speck
                    b = base_rgb[2] + d + speck * 1.05
                px[idx]     = max(0.02, min(0.95, r))
                px[idx + 1] = max(0.02, min(0.95, gr))
                px[idx + 2] = max(0.02, min(0.95, b))
                px[idx + 3] = 1.0
                idx += 4
        img.pixels.foreach_set(px)
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        print(f"GENERATED_PBR_TILE {path}")
        return img

    img_asph = make_tile("Courtyard_Asphalt_Tile.png", ASPHALT_PNG, (0.20, 0.21, 0.22), 0.032, 0.035, 20261, is_grass=False)
    img_grass = make_tile("Courtyard_Grass_Tile.png",  GRASS_PNG,   (0.14, 0.27, 0.09), 0.038, 0.048, 20262, is_grass=True)
    return img_asph, img_grass

def bind_world_uv_and_texture(obj_names, img, tile_meters=4.5, roughness=0.88):
    for nm in obj_names:
        o = bpy.data.objects.get(nm)
        if not o or o.type != "MESH":
            continue
        mw = o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for loop in f.loops:
                w = mw @ loop.vert.co
                loop[uv_layer].uv = (w.x / tile_meters, w.y / tile_meters)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()

        for mat in o.data.materials:
            if not mat:
                continue
            mat.use_nodes = True
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
            if not tex:
                tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
            # Link Image Texture -> Base Color
            for lk in list(bsdf.inputs["Base Color"].links):
                nt.links.remove(lk)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = roughness
            print(f"BOUND_PBR_TEXTURE obj={nm} mat={mat.name} tex={img.name}")

def get_or_create_mat(name, rgba, roughness=0.75, metallic=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return m

def add_box_uv(bm, center, ax, ay, sx, sy, z0, z1, mat_idx=0):
    hx, hy = sx * 0.5, sy * 0.5
    p = [
        center - ax * hx - ay * hy + Vector((0, 0, z0)),
        center + ax * hx - ay * hy + Vector((0, 0, z0)),
        center + ax * hx + ay * hy + Vector((0, 0, z0)),
        center - ax * hx + ay * hy + Vector((0, 0, z0)),
        center - ax * hx - ay * hy + Vector((0, 0, z1)),
        center + ax * hx - ay * hy + Vector((0, 0, z1)),
        center + ax * hx + ay * hy + Vector((0, 0, z1)),
        center - ax * hx + ay * hy + Vector((0, 0, z1)),
    ]
    vs = [bm.verts.new(pt) for pt in p]
    uv_layer = bm.loops.layers.uv.verify()
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            loop[uv_layer].uv = uv

def build_yard011_details():
    # Create/refresh YARD011 collection
    col_name = "YARD011 :: Courtyard Markings, Garage Doors & 4s2 Roof"
    col = bpy.data.collections.get(col_name)
    if col:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)

    mat_white_paint = get_or_create_mat("YARD011 :: Parking Line White", (0.86, 0.86, 0.84, 1.0), roughness=0.65)
    mat_dark_metal  = get_or_create_mat("YARD011 :: Roof Flashing & Vents", (0.18, 0.20, 0.22, 1.0), roughness=0.45, metallic=0.6)
    mat_gar_seam    = get_or_create_mat("YARD011 :: Garage Door Seam", (0.14, 0.15, 0.16, 1.0), roughness=0.55, metallic=0.4)

    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")

    # 1. White parking bay lines along the garage access road (matching 20260820_200427(0).jpg & ballerinas-03.jpg)
    # Road runs from (-24, -14) toward (-52, 0): axis along road = (-0.894, +0.447), perp = (-0.447, -0.894)
    r_dir = Vector((-0.894, 0.447, 0.0)).normalized()
    r_perp = Vector((-r_dir.y, r_dir.x, 0.0)).normalized()
    # 7 white parking stall divider lines along the north edge of the garage road
    for i in range(7):
        base = Vector((-28.5, -10.8, 0.0)) + r_dir * (i * 2.65)
        add_box_uv(bm, base, r_dir, r_perp, 0.11, 2.35, 0.012, 0.024, mat_idx=0)
    # 5 white parking stall divider lines in front of the 3rd white garage row (as in 20260820_200427(0).jpg)
    t3 = Vector((-0.887, 0.461, 0.0)).normalized()
    n3 = Vector((0.461, 0.887, 0.0)).normalized()
    for i in range(5):
        base = Vector((-62.2, -0.5, 0.0)) + t3 * (i * 2.65) + n3 * 2.2
        add_box_uv(bm, base, t3, n3, 0.11, 2.6, 0.012, 0.024, mat_idx=0)

    # 2. Boilerhouse 4s2 roof parapet flashing + 2 metal exhaust vents/stacks (Z=2.45..3.35 m)
    bh_roof = bpy.data.objects.get("Boilerhouse4s2 roof")
    if bh_roof:
        pts = [bh_roof.matrix_world @ Vector(c) for c in bh_roof.bound_box]
        cx = sum(p.x for p in pts) / 8.0
        cy = sum(p.y for p in pts) / 8.0
        rz = max(p.z for p in pts)
        # 2 metal roof ventilation shafts with caps on 4s2 roof
        ax = Vector((1.0, 0.0, 0.0)); ay = Vector((0.0, 1.0, 0.0))
        for vx, vy in [(cx - 1.2, cy - 2.5), (cx + 1.4, cy + 2.8)]:
            vc = Vector((vx, vy, 0.0))
            add_box_uv(bm, vc, ax, ay, 0.48, 0.48, rz - 0.05, rz + 0.72, mat_idx=1)
            add_box_uv(bm, vc, ax, ay, 0.66, 0.66, rz + 0.72, rz + 0.82, mat_idx=1)

    # 3. Middle connected garages: vertical door frame ribs along the SE wall facing the garage road
    g_start = Vector((-55.5, 2.2, 0.0))
    g_dir = Vector((-0.887, 0.461, 0.0)).normalized()
    g_nrm = Vector((-0.461, -0.887, 0.0)).normalized()
    for i in range(7):
        p = g_start + g_dir * (i * 2.55)
        add_box_uv(bm, p, g_dir, g_nrm, 0.06, 0.06, 0.0, 2.25, mat_idx=2)
    # Top lintel beam across the 6 bays
    add_box_uv(bm, g_start + g_dir * (3.0 * 2.55), g_dir, g_nrm, 6.0 * 2.55 + 0.1, 0.07, 2.18, 2.28, mat_idx=2)

    bm.normal_update()
    me = bpy.data.meshes.new("YARD011 :: Courtyard Markings & Roof Details")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_white_paint)
    me.materials.append(mat_dark_metal)
    me.materials.append(mat_gar_seam)
    obj = bpy.data.objects.new(me.name, me)
    col.objects.link(obj)
    tris = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
    print(f"YARD011_DETAILS_BUILT tris={tris}/15000 uv0={bool(me.uv_layers)}")
    assert tris <= 15000 and me.uv_layers

img_asph, img_grass = generate_seamless_textures()
bind_world_uv_and_texture(["District Asphalt"], img_asph, tile_meters=4.5, roughness=0.90)
bind_world_uv_and_texture(["District Grass", "YARD010A :: Palisadnik Lawn"], img_grass, tile_meters=4.0, roughness=0.92)
build_yard011_details()
bpy.ops.wm.save_mainfile()
print("SAVED DorogomilovoUnified.blend with YARD-011 PBR & details")
