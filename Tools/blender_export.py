"""FBX export with isolated temporary mesh copies for linked vegetation instances."""
import bpy
def export_fbx(path, *, include_selected_empties=False):
 originals={};copies=[]
 for obj in bpy.context.selected_objects:
  if obj.type=='MESH' and obj.data.users>1:
   originals[obj]=obj.data;obj.data=obj.data.copy();copies.append(obj.data)
 try:
  object_types = {'MESH', 'EMPTY'} if include_selected_empties else {'MESH'}
  bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types=object_types,axis_forward='-Z',axis_up='Y',bake_anim=False,path_mode='RELATIVE')
 finally:
  for obj,data in originals.items():obj.data=data
  for data in copies:
   if data.users==0:bpy.data.meshes.remove(data)
