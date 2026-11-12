"""FBX export with isolated temporary mesh copies for linked vegetation instances."""
import bpy
def export_fbx(path):
 originals={};copies=[]
 for obj in bpy.context.selected_objects:
  if obj.type=='MESH' and obj.data.users>1:
   originals[obj]=obj.data;obj.data=obj.data.copy();copies.append(obj.data)
 try:
  bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,path_mode='RELATIVE')
 finally:
  for obj,data in originals.items():obj.data=data
  for data in copies:
   if data.users==0:bpy.data.meshes.remove(data)
