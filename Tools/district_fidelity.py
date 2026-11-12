"""Second reference pass. Overrides only explicitly identified detail families.
Building outlines stay OSM-derived. Repetition counts and dimensions remain estimates.
"""
DIMENSIONS={r['key']:r for r in json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))['records']}
DIMENSION_INSTANCES=[]
GLAZING_OBSERVATIONS=json.loads((ROOT/'References/Facade/glazing-observations.json').read_text(encoding='utf-8'))['observations']
GLAZING_BY_CELL={(r['main_column_index'],r['generator_row']):r for r in GLAZING_OBSERVATIONS}
GLAZING_APPLIED=[]
DIMENSION_OWNER=None
def dimension_instance(kind,p,u,n,dimensions):
 if not DIMENSION_OWNER:return
 DIMENSION_INSTANCES.append({'owner':DIMENSION_OWNER,'kind':kind,'position_m':list(p),'axis_u':list(u),'axis_outward':list(n),'dimensions_m':dimensions,'status':'model_parameters_not_surveyed'})
def dim(key):
 record=DIMENSIONS[key]
 if record['unit'] not in ['m','count']:raise ValueError('Unexpected dimension unit: '+key)
 return record['value']
for key,col in {
 'Recess':(.035,.032,.028),'Concrete':(.31,.30,.275),'Curtain':(.53,.51,.44),
 'Glass pale':(.27,.34,.36),'Glass dark':(.055,.095,.12),'Frame white':(.75,.74,.68),
 'Stone base':(.34,.31,.25),'Birch':(.72,.70,.63),'Birch marks':(.10,.105,.09),
 'Leaf light':(.22,.32,.075),'Leaf dark':(.065,.15,.035),'Paving red':(.40,.27,.19),
 'Warm brick':(.58,.42,.23),'Signboard':(.055,.065,.07),'Play timber':(.38,.23,.10),'Corner blue parapet':(.24,.27,.36),'Balcony weathered brown':(.22,.19,.16),'Balcony faded grey':(.34,.33,.29)}.items():mat(key,col)

def reference_materials():
 # Metre UVs are generated per polygon by mesh(); this fixes compressed brick
 # on the end walls and follows each wall's horizontal direction.
 for name,c1,c2 in [('Ochre brick',(.59,.41,.20,1),(.46,.32,.16,1)),
                    ('Light brick',(.61,.52,.36,1),(.49,.43,.30,1)),
                    ('Warm brick',(.61,.37,.20,1),(.49,.28,.14,1))]:
  m=mats[name];nodes=m.node_tree.nodes;nodes.clear();l=m.node_tree.links
  out=nodes.new('ShaderNodeOutputMaterial');p=nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.86
  uv=nodes.new('ShaderNodeTexCoord');b=nodes.new('ShaderNodeTexBrick');b.inputs['Scale'].default_value=1
  b.inputs['Brick Width'].default_value=dim('brick.length');b.inputs['Row Height'].default_value=dim('brick.row_pitch');b.inputs['Mortar Size'].default_value=dim('brick.shader_mortar')
  b.inputs['Color1'].default_value=c1;b.inputs['Color2'].default_value=c2;b.inputs['Mortar'].default_value=(.33,.31,.25,1)
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.009;bump.invert=True
  l.new(uv.outputs['UV'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color']);l.new(b.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal']);l.new(p.outputs[0],out.inputs[0])
 for name,scale,strength in [('Asphalt',65,.12),('Pale stone',9,.08),('Concrete',25,.08),('Paving',16,.07),('Roof',35,.06),('Rubber',80,.13)]:
  m=mats[name];ns=m.node_tree.nodes;ls=m.node_tree.links
  tex=ns.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale
  coord=ns.new('ShaderNodeTexCoord');ls.new(coord.outputs['Object'],tex.inputs['Vector'])
  bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=.018
  ls.new(tex.outputs['Fac'],bump.inputs['Height']);ls.new(bump.outputs[0],ns.get('Principled BSDF').inputs['Normal'])
reference_materials()

def detailed_window(p,u,n,w=1.25,h=1.48,variant=0,frame_material=None,light_count=None):
 p=Vector(p);up=Vector((0,0,1));fm=frame_material or ('Frame white' if variant%5 else 'Brown frame')
 dimension_instance('window',p,u,n,{'width':w,'height':h})
 obox('Recess',p,u,n,w+.16,.07,h+.16)
 obox('Glass pale' if variant%4==0 else 'Glass dark' if variant%4==1 else 'Glass',p+n*.055,u,n,w,.035,h)
 # Curtains and partial blinds are original geometry, not copied image pixels.
 if variant%3==0:obox('Curtain',p+u*w*.23+n*.076,u,n,w*.27,.012,h*.93)
 if variant%7==2:obox('Curtain',p+up*h*.29+n*.077,u,n,w*.95,.013,h*.35)
 if light_count is not None:
  from window_divisions import mullion_offsets
  dividers=mullion_offsets(w,light_count)
 else:dividers=[-w/2,w/2,(-.13 if variant%2 else 0)]
 for dx in dividers:obox(fm,p+u*dx+n*.10,u,n,.045,.08,h+.06)
 for dz in [-h/2,h/2]:obox(fm,p+up*dz+n*.10,u,n,w+.08,.10,.05)
 obox('Frame',p-up*(h/2+.055)+n*.14,u,n,w+.22,.30,.055)

def detailed_balcony(p,u,n,w=2.65,closed=True,variant=0,parapet_material='Concrete',frame_override=None,light_count=4,access_spec=None):
 p=Vector(p);up=Vector((0,0,1));face=p+n*.98
 pitch=(dim('house4.height')-dim('house4.ground_floor_height')-dim('house4.parapet_allowance'))/(dim('house4.floors')-1) if DIMENSION_OWNER=='house4' else 3.0
 slab=.13;rail=.67;floor=-pitch/2
 bottom=floor+slab/2+rail;top=floor+pitch-slab/2
 glass_h=top-bottom;glass_z=(bottom+top)/2
 dimension_instance('balcony',p,u,n,{'width':w,'depth':1.16,'slab_thickness':slab,'floor_pitch':pitch,'enclosure_height':glass_h if closed else 0})
 # Slabs follow storey levels; adjoining panels retain a visible seam.
 obox('Concrete',p+n*.47+up*floor,u,n,w+.08,1.16,slab)
 obox(parapet_material,face+up*(floor+slab/2+rail/2),u,n,w,.115,rail)
 for side in [-1,1]:obox(parapet_material,p+n*.47+u*side*w/2+up*(floor+slab/2+rail/2),u,n,.10,1.08,rail)
 obox('Frame',face+up*bottom+n*.035,u,n,w+.08,.18,.055)
 if access_spec is None:detailed_window(p+n*.035,u,n,1.35,1.52,variant)
 else:
  from balcony_access import build_balcony_access
  build_balcony_access(obox,p+up*(floor+slab/2)+n*.035,u,n,access_spec)
 if closed:
  fm=frame_override or ('Brown frame' if variant%3 else 'Frame white')
  obox('Glass pale' if variant%4==0 else 'Glass dark',face+up*glass_z+n*.055,u,n,w-.08,.035,glass_h)
  # Observed cells can specify their actual number of vertical lights.
  assert light_count>=1
  for dx in [w*(k/light_count-.5) for k in range(light_count+1)]:obox(fm,face+u*dx+up*glass_z+n*.10,u,n,.045,.08,glass_h)
  for z in [bottom,top,top-.48]:obox(fm,face+up*z+n*.10,u,n,w,.08,.045)
  for side in [-1,1]:
   obox('Glass dark',p+n*.49+u*side*w/2+up*glass_z,u,n,.025,.93,glass_h)
   for depth in [.04,.96]:obox(fm,p+n*depth+u*side*w/2+up*glass_z,u,n,.045,.045,glass_h)
 else:
  for side in [-1,1]:beam('Metal',face+u*side*w/2+up*bottom,face+u*side*w/2+up*(bottom+.25),.022)
  beam('Metal',face-u*w/2+up*(bottom+.02),face+u*w/2+up*(bottom+.02),.025)


def aircon(p,u,n):
 p=Vector(p);up=Vector((0,0,1));obox('Frame',p,u,n,.60,.36,.43)
 for dx in [-.24,-.16,-.08,0,.08,.16,.24]:obox('Metal',p+u*dx+n*.20,u,n,.018,.02,.30)
 for side in [-1,1]:beam('Metal',p+u*side*.22-up*.25,p+u*side*.22+n*.22-up*.25,.025)

def residential_entry(p,u,n,door_spec=None):
 p=Vector(p);up=Vector((0,0,1));w=dim('door.width')
 dimension_instance('residential_entry',p,u,n,{'width':w,'leaf_height':dim('door.leaf_height') if door_spec is None else door_spec['height']*door_spec['fractions']['leaf'],'opening_height':dim('door.opening_height'),'canopy_width':3.5,'canopy_depth':1.85})
 if door_spec is not None:
  from entry5_front import build_entry5_front
  observed_front=build_entry5_front(obox,beam,p,u,n,door_spec)
  dimension_instance('residential_entry_observed_front',p,u,n,observed_front)
 else:
  obox('Recess',p+up*1.48,u,n,w+.18,.12,3.10)
  obox('Door',p+up*(dim('door.leaf_height')/2)+n*.09,u,n,w,.10,dim('door.leaf_height'))
  beam('Metal',p+up*.05+n*.16,p+up*2.15+n*.16,.018)
  for side in [-1,1]:
   q=p+u*side*.31+up*1.48+n*.17;obox('Glass dark',q,u,n,.30,.018,.68)
   for dx in [-.10,0,.10]:beam('Metal',q+u*dx-up*.32+n*.02,q+u*dx+up*.32+n*.02,.009)
   for z in [-.30,.30]:beam('Metal',q-u*.14+up*z+n*.02,q+u*.14+up*z+n*.02,.009)
   obox('Metal',p+u*side*.07+up*.95+n*.17,u,n,.025,.05,.17)
   # Recessed lower panels and curved decorative grille observed on photo 07.
   for z in [.25,.97]:obox('Brown frame',p+u*side*.31+up*z+n*.155,u,n,.34,.02,.022)
   for dx in [-.17,.17]:obox('Brown frame',p+u*(side*.31+dx)+up*.61+n*.155,u,n,.022,.02,.74)
   for k in range(16):
    t0=k/16;t1=(k+1)/16
    a=p+u*(side*.31+side*.12*math.sin(t0*math.pi))+up*(1.22+t0*.55)+n*.20
    b=p+u*(side*.31+side*.12*math.sin(t1*math.pi))+up*(1.22+t1*.55)+n*.20
    beam('Metal',a,b,.008)
  # Entrance photos show a two-light transom without domestic curtains.
  h=dim('door.transom_height');q=p+up*(dim('door.leaf_height')+h/2)+n*.07
  obox('Recess',q,u,n,w+.16,.07,h+.16)
  obox('Glass pale',q+n*.055,u,n,w,.035,h)
  for dx in [-w/2,0,w/2]:obox('Frame white',q+u*dx+n*.10,u,n,.045,.08,h+.06)
  for dz in [-h/2,h/2]:obox('Frame white',q+up*dz+n*.10,u,n,w+.08,.10,.05)
 canopy_z=door_spec.get('canopy_height',door_spec['height']+.55) if door_spec else 3.18
 obox('Concrete',p+n*.70+up*canopy_z,u,n,3.5,1.85,.16)
 screen_rows=math.ceil((canopy_z-.20)/.27) if door_spec else 11
 for row in range(screen_rows):
  for col in range(5):
   if row%2 and col%2:continue
   obox('Light brick',p+u*1.58+n*(col*.27)+up*(.15+row*.27),u,n,.27,.25,.25)
 obox('Metal',p-u*.96+up*1.48+n*(.045 if door_spec else .10),u,n,.12,.09,.23)
 if door_spec:
  q=p+u*1.405+n*.65+up*1.53
  obox('Signboard',q,n,-u,.45,.08,.53)
  for s in [-1,1]:obox('Curtain',q+n*(s*.10)-u*.045,n,-u,.15,.01,.40)
 else:
  obox('Signboard',p+u*1.18+up*1.53+n*.10,u,n,.45,.08,.53)
  for s in [-1,1]:obox('Curtain',p+u*(1.18+s*.10)+up*1.53+n*.15,u,n,.15,.01,.40)
 light_z=door_spec.get('light_height',door_spec['height']+.28) if door_spec else 3.02
 sphere('White stone',p+up*light_z+n*.12,.13)
 bench_ground_offset=observed_front['threshold_m']-.12 if door_spec else 0
 bench(p-u*2.25+n*.38+up*bench_ground_offset,u,n)
 # Two small steps and a planted border.
 if door_spec:
  threshold=observed_front['threshold_m']
  for i in range(2):obox('Paving',p+n*(.40+i*.28)+up*(threshold-.06-i*.06),u,n,1.75,.60,.12)
  obox('Paving',p+n*.20+up*(threshold-.08),u,n,1.75,.50,.16)
  obox('Paving',p+n*1.65+up*(threshold-.145),u,n,1.85,3.4,.05)
 else:
  for i in range(2):obox('Paving',p+n*(.40+i*.28)+up*(.12-i*.06),u,n,1.75,.60,.12)
  obox('Paving',p+n*1.65+up*.025,u,n,1.85,3.4,.05)

def bench(p,u,n):
 p=Vector(p);up=Vector((0,0,1));length=dim('bench.length');z=dim('bench.seat_height')
 dimension_instance('bench',p,u,n,{'length':length,'seat_height':z,'seat_depth':dim('bench.seat_depth')})
 for k in range(6):obox('Bark',p+n*(-.20+k*.08)+up*z,u,n,length,.065,.045)
 for k in range(4):obox('Bark',p-n*.24+up*(.65+k*.075),u,n,length,.055,.065)
 for s in [-1,1]:
  a=p+u*s*.65
  for y in [-.18,.18]:beam('Metal',a+n*y,a+n*y+up*(z-.03),.032)
  beam('Metal',a-n*.25+up*.40,a-n*.28+up*.95,.025)
  beam('Metal',a-n*.24+up*.67,a+n*.28+up*.67,.022)

def tree_reference_cards(p,height=8,birch=False):
 p=Vector(p);trunk='Birch' if birch else 'Bark';up=Vector((0,0,1))
 dimension_instance('birch' if birch else 'deciduous_tree',p,Vector((1,0,0)),Vector((0,1,0)),{'height_prior':height})
 rng=random.Random(round(p.x*71+p.y*37))
 beam(trunk,p,p+up*height*.82,.105 if birch else .16)
 if birch:
  for k in range(12):obox('Birch marks',p+Vector((.10,0,.4+k*.45)),Vector((1,0,0)),Vector((0,1,0)),.035,.18,.05+rng.random()*.06)
 for i in range(14):
  a=i*2.399;z=height*(.40+.45*i/14);rad=height*(.18+.08*rng.random())
  q=p+Vector((math.cos(a)*rad,math.sin(a)*rad,z));beam(trunk,p+up*(z*.78),q,.035)
  # Small leaf clusters produce a broken silhouette and translucent light gaps.
  for j in range(70):
   loc=q+Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.8,1)))*height*.12
   size=rng.uniform(.15,.38);vx=Vector((math.cos(a+j)*size,math.sin(a+j)*size,0));vy=Vector((-vx.y,vx.x,size*.55))
   quad('Leaf light' if j%4==0 else 'Leaf dark' if j%3==0 else 'Leaves',[tuple(loc-vx),tuple(loc+vy*.65),tuple(loc+vx),tuple(loc-vy*.65)])

TREE_TEMPLATES={}
def tree(p,height=8,birch=False):
 path=ROOT/'ArtSource/Blender/Library/Vegetation.blend'
 name='Template Birch' if birch else 'Template Maple'
 if name not in TREE_TEMPLATES:
  with bpy.data.libraries.load(str(path),link=False) as (available,loaded):
   assert name in available.objects,name
   loaded.objects=[name]
  TREE_TEMPLATES[name]=loaded.objects[0].data
 col=bpy.data.collections.get('House4 vegetation — Sapling templates')
 if col is None:
  col=bpy.data.collections.new('House4 vegetation — Sapling templates');scene.collection.children.link(col)
  col['source']='Sapling Tree Gen 0.4.0; white_birch and small_maple presets; reduced branching'
 obj=bpy.data.objects.new(('House4 Birch' if birch else 'House4 Maple'),TREE_TEMPLATES[name]);col.objects.link(obj)
 obj.location=p;obj.scale=(height,height,height);obj.rotation_euler.z=random.Random(round(p[0]*71+p[1]*37)).random()*math.tau
 obj['height_prior_m']=height;obj['placement_status']='estimated from photographs';obj['template']=name
 dimension_instance('birch' if birch else 'deciduous_tree',Vector(p),Vector((1,0,0)),Vector((0,1,0)),{'height_prior':height})

def house4(f,height):
 global DIMENSION_OWNER,groups
 DIMENSION_OWNER='house4'
 parent_groups=groups;groups={}
 c,u,n,length,depth=frame(f);up=Vector((0,0,1));ground=dim('house4.ground_floor_height');pitch=(height-ground-dim('house4.parapet_allowance'))/(dim('house4.floors')-1)
 entrance_count=int(dim('house4.entrances'));entries=[length*((k+.5)/entrance_count-.5) for k in range(entrance_count)]
 # Wide panorama22: three broad four-column blocks alternate with two
 # pairs of isolated balcony columns, with a window bay inside each pair.
 # Positions remain estimates; this is not a rectified metric survey.
 layout=[];groups_count=5;column_index=0;blocks=[]
 for fraction,kind in [(-.36,'broad'),(-.18,'pair'),(0,'broad'),(.18,'pair'),(.36,'broad')]:
  centre=length*fraction
  offsets=[-4.125,-1.375,1.375,4.125] if kind=='broad' else [-4.0,4.0]
  for offset in offsets:
   layout.append((centre+offset,'balcony',column_index));column_index+=1
  if kind=='pair':layout.append((centre,'window',50+len(blocks)))
  blocks.append((centre+min(offsets)-1.31,centre+max(offsets)+1.31))
 for left,right in zip(blocks,blocks[1:]):
  for factor in [1/3,2/3]:layout.append((left[1]+(right[0]-left[1])*factor,'window',60+len(layout)))
 # Two ordinary window columns separate each outer broad block and corner stack.
 for side in [-1,1]:
  inner=blocks[0][0] if side==-1 else blocks[-1][1]
  outer=side*(length/2-3.1)
  for factor in [1/3,2/3]:layout.append((inner+(outer-inner)*factor,'window',80+len(layout)))
 for side in [-1,1]:
  normal=n*side;edge=c+normal*(depth/2+.08)
  obox('Stone base',edge+up*.32,u,normal,length,.18,.64)
  obox('Signboard',edge+up*3.40,u,normal,length,.25,.48) if side==1 else None
  # Ground floor: varied retail bays at river side, residential windows behind.
  for j in range(int(length/3.5)):
   step=length/int(length/3.5);t=-length/2+(j+.5)*step;p=edge+u*t+up*1.83
   if side==1:
    # Panorama: commercial glazing has dark frames and no domestic curtains.
    w=step-.28;h=2.55
    obox('Recess',p,u,normal,w+.12,.07,h+.12)
    obox('Glass dark',p+normal*.065,u,normal,w,.035,h)
    for dx in [-w/2,0,w/2]:obox('Signboard',p+u*dx+normal*.105,u,normal,.045,.09,h+.06)
    for dz in [-h/2,h/2,.58]:obox('Signboard',p+up*dz+normal*.105,u,normal,w+.06,.09,.045)
    dimension_instance('retail_glazing',p,u,normal,{'width':w,'height':h})
    obox('White stone',p+u*step/2,u,normal,.24,.22,3.05)
   elif all(abs(t-e)>2.0 for e in entries):detailed_window(p+up*.20,u,normal,1.45,1.65,j)
  for row in range(1,9):
   z=ground+(row-.5)*pitch
   if side==1:
    for t,kind,index in layout:
     p=edge+u*t+up*z
     if kind=='balcony' and row>=2:
      observation=GLAZING_BY_CELL.get((index,row))
      detailed_balcony(p,u,normal,2.62,observation['closed'] if observation else not ((index+row*3)%11==0),index+row,parapet_material='Balcony faded grey' if (index+row)%9==0 else 'Balcony weathered brown',frame_override=observation['frame_material'] if observation else None,light_count=observation.get('vertical_lights',4) if observation else 4)
      if observation:GLAZING_APPLIED.append({'id':observation['id'],'position_m':list(p),'frame_material':observation['frame_material'],'vertical_lights':observation.get('vertical_lights',4),'light_count_status':observation.get('pane_count_status','provisional_default'),'source':observation['source']})
     else:detailed_window(p,u,normal,1.18,1.48,index+row)
    for end in [-1,1]:
     p=edge+u*end*(length/2-1.65)+up*z
     if row>=2:detailed_balcony(p,u,normal,2.30,False,row,parapet_material='Corner blue parapet' if end==1 else 'Concrete')
     else:detailed_window(p,u,normal,1.25,1.48,row)
   else:
    count=int(length/3.1)
    for j in range(count):
     t=-length/2+(j+.5)*length/count;p=edge+u*t+up*z
     if j%10==4 and row>=2:detailed_balcony(p,u,normal,2.48,(j+row)%4!=0,j+row)
     else:detailed_window(p,u,normal,1.45 if j%3 else 1.15,1.52,j+row)
     if (j*3+row)%13==0:aircon(p+u*1.05-up*.48+normal*.18,u,normal)
  if side==-1:
   for k in range(int(length/4)):
    p=edge+u*(-length/2+(k+.5)*length/int(length/4))+up*(height-.48)
    obox('Recess',p,u,normal,.30,.06,.16)
   for index,t in enumerate(entries,1):
    # Independent entrance groups can be moved after exact positions are known.
    saved_groups=globals()['groups'];globals()['groups']={}
    residential_entry(edge+u*t,-u,normal)
    col=bpy.data.collections.new('House4 entrance %02d'%index);scene.collection.children.link(col)
    col['entrance_index']=index;col['count_source']='User correction: house has six entrances';col['position_status']='estimated spacing'
    for material,(verts,faces) in globals()['groups'].items():
     obj=mesh('House4 entrance %02d — %s'%(index,material),verts,faces,material,col)
     obj['entrance_index']=index;obj['position_status']='estimated, pending photographic localization'
    globals()['groups']=saved_groups
   for t in [-length*.12,length*.34]:
    p=edge+u*t+normal*.32
    for dx in [-.28,.28]:beam('Metal',p+u*dx+up*2,p+u*dx+up*(height-.6),.022)
    for k in range(int((height-2)/.30)):beam('Metal',p-u*.28+up*(2+k*.30),p+u*.28+up*(2+k*.30),.016)
    # Upper horizontal maintenance walkway with its own guards.
    for s in [-1,1]:beam('Metal',p+u*(-5)+normal*s*.35+up*(height-3.2),p+u*5+normal*s*.35+up*(height-3.2),.035)
    for k in range(-5,6):
     beam('Metal',p+u*k-normal*.35+up*(height-3.2),p+u*k+normal*.35+up*(height-3.2),.022)
     beam('Metal',p+u*k+normal*.35+up*(height-3.2),p+u*k+normal*.35+up*(height-2.4),.018)
   beam('Pipe',edge-u*length/2+up*2.88,edge+u*length/2+up*2.88,.038)
  else:
   for t in [-length*.23,length*.16]:
    p=edge+u*t
    for k in range(20):
     a=k*math.pi/20;b=(k+1)*math.pi/20
     aa=p+u*(1.45*math.cos(a))+up*(3.04+.68*math.sin(a));bb=p+u*(1.45*math.cos(b))+up*(3.04+.68*math.sin(b))
     quad('Signboard',[tuple(aa),tuple(bb),tuple(bb+normal*1.45),tuple(aa+normal*1.45)])
    for k in range(2):obox('Paving',p+normal*(.6+k*.3)+up*(.20-k*.09),u,normal,2.6,.75,.18)
  obox('Concrete',edge+up*(height-.08),u,normal,length,.25,.16)
 # North gable: asymmetric lower bay, AC units and a sloping annex roof.
 for end in [-1,1]:
  edge=c+u*end*(length/2+.08);normal=u*end
  for row in range(1,9):
   z=ground+(row-.5)*pitch
   for col,off in enumerate([-depth*.22,depth*.24]):
    p=edge+n*off+up*z
    if end==1 and row==1 and col==0:detailed_balcony(p,n,normal,2.3,True,1)
    else:detailed_window(p,n,normal,1.15,1.48,row+col)
    if end==1 and (row+col)%3==0:aircon(p+n*.8-up*.60+normal*.20,n,normal)
  obox('Concrete',edge+up*(height-.22),n,normal,depth+.12,.20,.22)
 # Southern low enclosure is separately observed (P001-B/P003-UP), not a mirrored north bay.
 from south_gable_enclosure import build_south_gable_enclosure
 south_priors={key:dim('house4.south_gable.enclosure.'+key) for key in ['width','projection','parapet_height']}
 south_record=build_south_gable_enclosure(quad,c,u,n,length,depth,ground,pitch,south_priors)
 counts['house4_south_gable_enclosure']=south_record
 north=c+u*(length/2+.25)-n*2
 obox('Ochre brick',north+up*.85,n,u,3.7,2.1,1.7)
 quad('Roof',[tuple(north-n*1.95-u*.1+up*1.75),tuple(north+n*1.95-u*.1+up*1.75),tuple(north+n*1.95+u*2.1+up*.6),tuple(north-n*1.95+u*2.1+up*.6)])
 gate=c+u*(length/2+4);fence(gate-n*13,gate+n*6,height=1.65)
 for t in [-4,0,4]:sphere('White stone',gate+n*t+u*2,.26)
 # Front composition from panoramas, widths and tree spacing remain estimates.
 edge=c+n*(depth/2)
 for material,start,width in [('Paving',.15,3.0),('Asphalt',3.15,3.1),('Grass',6.25,8.0),('Paving',14.25,2.0)]:
  obox(material,edge+n*(start+width/2)+up*.025,u,n,length,width,.04)
 for d in [3.1,6.25,14.25]:obox('White stone',edge+n*d+up*.12,u,n,length,.14,.22)
 for t in range(-int(length/2)+4,int(length/2),8):sphere('White stone',edge+u*t+n*2.85,.23)
 for t in [-40,-12,16,43]:tree(edge+u*t+n*10,6.5)
 for t in [-32,8,35]:obox('Green utility',edge+u*t+n*9+up*.05,u,n,.65,.65,.06)
 obox('Green utility',edge-u*30+n*10+up*.40,u,n,.60,.60,.8)
 # Two shallow flower borders, not an invented recreation ground.
 for t in [-28,22]:
  for k in range(90):
   q=edge+u*(t+(k%30-15)*.20)+n*(9.0+(k//30)*.22)+up*.16
   quad('Red roof',[tuple(q-u*.055),tuple(q+n*.055+up*.07),tuple(q+u*.055),tuple(q-n*.055+up*.07)])
 rear=c-n*(depth/2)
 obox('Grass',rear-n*1.4+up*.02,u,n,length,2.4,.04)
 ribbon('Asphalt',[tuple((rear-u*length/2-n*5)[:2]),tuple((rear+u*length/2-n*5)[:2])],3.5,.05)
 for t in [-47,-20,15,43]:tree(rear+u*t-n*2.6,9,True)
 for s in [2.8,6.8]:obox('White stone',rear-n*s+up*.10,u,n,length,.12,.18)
 sign_p=c+n*(depth/2+.25)+u*(length/2-1.75)+up*3.40
 obox('Blue fence',sign_p,u,n,2.0,.08,.38)
 obox('Blue fence',sign_p+u*1.25,u,n,.40,.08,.40)
 for tri in f.get('triangles',[]):quad('Roof',[(p[0],p[1],height+.02) for p in tri])
 col=bpy.data.collections.new('House4 architecture — reference reconstruction');scene.collection.children.link(col)
 col['osm_id']=f['id'];col['height_status']='dimension library estimate';col['facade_layout_status']='working interpretation of reference photographs'
 for material,(verts,faces) in groups.items():
  obj=mesh('House4 facade — '+material,verts,faces,material,col);obj['owner']='house4'
 body=next(obj for obj in scene.objects if obj.get('osm_id')==f['id'])
 body.data.materials.append(mats['Light brick'])
 for polygon in body.data.polygons:
  if abs(polygon.normal.z)<.5 and (polygon.center-c).dot(n)<-depth*.3:polygon.material_index=1
 col.objects.link(body)
 for other in list(body.users_collection):
  if other!=col:other.objects.unlink(body)
 font_path=Path('C:/Windows/Fonts/arial.ttf');font=bpy.data.fonts.load(str(font_path)) if font_path.exists() else None
 for text,size,position in [('БЕРЕЖКОВСКАЯ',.13,sign_p+up*.055),('НАБЕРЕЖНАЯ',.085,sign_p-up*.085),('4',.32,sign_p+u*1.25)]:
  bpy.ops.object.text_add(location=position+n*.055);obj=bpy.context.object;obj.name='House4 address — '+text;obj.data.body=text;obj.data.size=size;obj.data.align_x='CENTER';obj.data.align_y='CENTER'
  if font:obj.data.font=font
  from mathutils import Matrix
  obj.rotation_euler=Matrix((u,up,n)).transposed().to_euler();obj.data.materials.append(mats['White stone'])
  bpy.ops.object.convert(target='MESH');obj=bpy.context.object
  if not obj.data.uv_layers:obj.data.uv_layers.new(name='Sign UV')
  col.objects.link(obj)
  for other in list(obj.users_collection):
   if other!=col:other.objects.unlink(obj)
  obj['source']='Address sign visible in Domclick photo 02; dimensions and exact mounting position estimated'
 groups=parent_groups
 (ROOT/'Evidence/DistrictFidelity/glazing-application.json').write_text(json.dumps({'applied':GLAZING_APPLIED,'unmapped_remain_estimates':True},indent=2),encoding='utf-8')
 counts['house4_fidelity_v2']={'entrances':6,'entrance_count_source':'user corrected to six; CIAN card agrees','entrance_positions':'estimated','front_balcony_group_working_count':groups_count,'group_types':['broad4','pair2','broad4','pair2','broad4'],'main_balcony_columns':column_index,'pattern_source':'References/Yandex/22-house4-wide-facade-2026.png','positions_status':'estimated, not rectified','balcony_rows':7,'dimensions':'estimated','window_and_door_detail':True}
 DIMENSION_OWNER=None

def substation(f,height):
 # Panorama 19: broad low orange wall, white semicircular arches and round
 # medallions. Do not add the previous generic four rows of apartment windows.
 c,u,n,length,depth=frame(f);up=Vector((0,0,1))
 for side in [-1,1]:
  normal=n*side;edge=c+normal*(depth/2+.08)
  obox('Stone base',edge+up*.65,u,normal,length,.18,1.3)
  for k in range(max(1,int(length/4.7))):
   p=edge+u*(-length/2+(k+.5)*length/max(1,int(length/4.7)))
   obox('Recess',p+up*3.2,u,normal,1.8,.05,3.5)
   for j in range(20):
    a=j*math.pi/20;b=(j+1)*math.pi/20
    beam('White stone',p+u*(1.03*math.cos(a))+up*(4.5+1.03*math.sin(a)),p+u*(1.03*math.cos(b))+up*(4.5+1.03*math.sin(b)),.12)
   for s in [-1,1]:obox('White stone',p+u*s*1.03+up*2.95,u,normal,.23,.22,3.1)
   for j in range(24):
    a=j*math.tau/24;b=(j+1)*math.tau/24
    beam('White stone',p+u*(.44*math.cos(a))+up*(6.9+.44*math.sin(a)),p+u*(.44*math.cos(b))+up*(6.9+.44*math.sin(b)),.085)
  for z in [height-.7,height-.4,height-.15]:obox('White stone',edge+up*z,u,normal,length+.4,.45,.18)
 counts['substation_reference_arches']=True

def residential_neighbours(f,height):
 c,u,n,length,depth=frame(f);up=Vector((0,0,1));pitch=(height-.5)/9
 for side in [-1,1]:
  normal=n*side;edge=c+normal*(depth/2+.08);bays=max(2,int(length/3.2))
  obox('Stone base',edge+up*.35,u,normal,length,.14,.7)
  for row in range(9):
   for j in range(bays):
    p=edge+u*(-length/2+(j+.5)*length/bays)+up*(1.7+row*pitch)
    if row>0 and j%7 in [2,3]:detailed_balcony(p,u,normal,2.55,(j+row)%4!=0,j+row)
    else:detailed_window(p,u,normal,1.45,1.52,j+row)
  beam('Pipe',edge-u*length/2+up*2.7,edge+u*length/2+up*2.7,.035)
  if side==-1:
   for t in [-length*.25,length*.25]:residential_entry(edge+u*t,-u,normal)
 counts['neighbour_residential_detail']=counts.get('neighbour_residential_detail',0)+1

_station_first_pass=station_details
def station_details(f,height):
 _station_first_pass(f,height)
 up=Vector((0,0,1))
 for poly in polys(f['geometry']):
  ring=poly[0];area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]));sign=1 if area>0 else -1
  for a,b in zip(ring,ring[1:]):
   delta=Vector((b[0]-a[0],b[1]-a[1],0));ln=delta.length
   if ln<8:continue
   u=delta.normalized();n=Vector((sign*u.y,-sign*u.x,0))
   if n.x<.1:continue
   # Ground rustication joints and the layered main cornice.
   for z in [.35,.8,1.25,1.7,2.15,2.6,3.05]:beam('Stone base',Vector((a[0],a[1],z))+n*.025,Vector((b[0],b[1],z))+n*.025,.012)
   for row in range(6):
    for k in range(int(ln/1.1)):
     p=Vector((a[0],a[1],row*.45+.35))+u*(k*1.1+(row%2)*.55)+n*.027
     beam('Stone base',p,p+up*.40,.012)
   for z,depth in [(height-.7,.45),(height-.4,.58),(height-.1,.70)]:obox('White stone',Vector((a[0],a[1],z))+u*ln/2,u,n,ln,depth,.16)
 counts['station_rustication_cornices']=True

def bridge_fidelity(p,width,z):
 # Longitudinal roof rise, glazed shell and structural diagonals.
 points=[Vector((q[0],q[1],z)) for q in p];lengths=[(b-a).length for a,b in zip(points,points[1:])];total=sum(lengths)
 if total<10:return
 offset=0
 for a,b,ln in zip(points,points[1:],lengths):
  if ln<.01:continue
  u=(b-a).normalized();n=Vector((-u.y,u.x,0));up=Vector((0,0,1));steps=max(1,math.ceil(ln/4))
  def section(d,j):
   fraction=(offset+d)/total;rise=4.0*math.sin(math.pi*fraction)
   theta=j*math.pi/12
   return a+u*d+n*(width*.60*math.cos(theta))+up*(2.0+rise+2.7*math.sin(theta))
  for k in range(steps):
   d0=ln*k/steps;d1=ln*(k+1)/steps
   for j in range(12):
    quad('Glass pale',[tuple(section(d0,j)),tuple(section(d1,j)),tuple(section(d1,j+1)),tuple(section(d0,j+1))])
    beam('Gold',section(d0,j),section(d0,j+1),.045)
   for side,j in [(-1,12),(1,0)]:
    q0=a+u*d0+n*side*width*.6;q1=a+u*d1+n*side*width*.6
    quad('Glass',[tuple(q0),tuple(q1),tuple(section(d1,j)),tuple(section(d0,j))])
    beam('Rail',section(d0,j),section(d1,j),.16)
    beam('Gold',q0,section(d0,j),.045)
    beam('Rail',q0-up*.7,q1-up*.7,.14)
    beam('Rail',q0-up*.7,q1+up*.50,.08)
    beam('Rail',q0+up*.50,q1-up*.7,.08)
  offset+=ln
 counts['bridge_longitudinal_arch_glazing']=True
