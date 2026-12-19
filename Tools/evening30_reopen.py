import bpy
sc=bpy.context.scene
shop=sc.objects['H4010E :: River Storefront Gallery, Frieze & Baxter']
front=shop.data.materials[2].node_tree.nodes['Dusk']
side=next(n for n in sc.objects['REF066HReturn'].data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
lamps=[o.data for o in sc.objects if o.name.startswith('Window bounce')]
assert len(lamps)==6
assert sc['ShopDusk']==1.0
for v in [0,.5,1]:
 sc['ShopDusk']=float(v);sc.update_tag();bpy.context.view_layer.update()
 assert abs(front.outputs[0].default_value-v)<.0001
 assert abs(side.inputs['Emission Strength'].default_value-.074*v)<.0001
 assert all(abs(l.energy-1.7*v)<.001 for l in lamps)
 print('REOPEN',v,front.outputs[0].default_value,side.inputs['Emission Strength'].default_value,lamps[0].energy)
print("QA_OK")
