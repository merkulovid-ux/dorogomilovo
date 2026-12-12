# Executed in the unified builder context after A-H are complete.
# Keep the existing horizontal axes. Trial level derived from adjacent balcony slab.
for obj in meshes:
    if obj.name.startswith(('REF066F','H4010D :: Courtyard Upper')):
        inv=obj.matrix_world.inverted()
        moved=0
        for vert in obj.data.vertices:
            pt=obj.matrix_world@vert.co
            s,d,z=cf.world_to_sdz(pt)
            if 26.48<s<33.82 and -.26<d<.8 and 24.19<z<28.8:
                pt.z-=1.09
                vert.co=inv@pt
                moved+=1
        assert moved>100
        obj.data.update()
start('FDoors')
for level in (23.41,26.66):
    for x,w in ((28.78,1.16),(31.955,1.45)):
        # Extend existing glazing to the threshold. Exterior only.
        box(x,.137,level+.455,w,.045,.78,glass)
        for dx in (-w/2,0,w/2):
            box(x+dx,.169,level+1.175,.047,.049,2.24,white)
        for dz in (.09,.78,2.245):
            box(x,.171,level+dz,w+.046,.052,.054,white)
        box(x-.066,.206,level+1.09,.025,.048,.154,metal)
finish()
view('F_face',(30.2,9,25.9),(30.2,.2,25.9),47)
view('F_e5',(21.2,13,25.6),(21.2,0,25.6),39)
view('G_side',(38.32,4.4,15.25),(35.2,1,15.12),43)
for mat in bpy.data.materials:
    if 'Balcony Cold Glass' in mat.name:
        mat.diffuse_color=(.14,.205,.26,.44)
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':node.inputs['Alpha'].default_value=.44
prune('H4010E :: River Store',lambda x,y,z,w,d,h:116.13<x<116.17 and w>.15 and 2.15<d<2.24 and 3<h<3.1)
meshes.pop() # Unity cuts the corresponding cap on a copy, preserving original UVs.
start('HReturn')
for y in (-14.29,-13.21):
    box(116.254,y,1.745,.016,1.023,2.947,'456072')
finish()
view('H_side',(120.41,-12.86,1.65),(116.21,-13.78,1.7),54)
prune('YARD029 :: Green Garage',lambda x,y,z,w,d,h:abs(x-33.78)<.01 and abs(y-28.41)<.01 and abs(h-.32)<.01)
meshes.pop()
start('EHouse')
box(33.52,28.41,.2,.04,.5,.32,wood)
box(33.78,28.41,.057,.56,.5,.034,dark)
for sign in (-1,1):
    box(33.78,28.41+sign*.232,.2,.56,.036,.32,wood)
    box(34.04,28.41+sign*.17,.2,.04,.119,.32,'536035')
box(34.04,28.41,.335,.04,.23,.05,'536035')
for j in range(14):
    def arch(t):
        return [(28.41+.111*cos(t),.206+.104*sin(t)),(28.41+.111*cos(t),.315)]
    a0,a1=arch(pi*j/14),arch(pi*(j+1)/14)
    solid([[P(x,y,z) for y,z in a0+a1[::-1]] for x in (34.02,34.06)],'536035')
for j in range(16):
    def fabric(i):
        t=i/8-1
        return [P(x,28.41+t*.21,.515+.095*t*t+h) for x,h in ((33.55,0),(34.01,0),(34.01,.014),(33.55,.014))]
    solid([fabric(j),fabric(j+1)],'785946')
finish()
view('E_low',(35.45,28.86,.46),(33.79,28.41,.42),36)
view('D_reverse',(29.27,28.28,1.63),(29.98,33.05,1.34),62)
view('D_plan',(33,32,49),(33,32.01,0),48)
view('D_end',(26.6,34.4,1.6),(26.6,41.4,1.25),62)
