"""Mapped courtyard footprint + photographed equipment, placement estimates labelled."""
def house4_courtyard():
 global groups,DIMENSION_OWNER
 DIMENSION_OWNER='house4_courtyard'
 saved=groups;groups={}
 source=json.loads((ROOT/'References/OSM/house4-courtyard.json').read_text())
 h=next(f for f in DATA['features'] if f['id']=='way/35815252');hc,u,n,ln,dp=frame(h);up=Vector((0,0,1))
 playground=next(f for f in source['features'] if f['tags'].get('leisure')=='playground')
 c=Vector((*playground['centroid'],0))
 for tri in playground['triangles']:quad('Rubber',[(p[0],p[1],.065) for p in tri])
 # Actual mapped outline, not a rectangular pad guessed from a photograph.
 for a,b in zip(playground['coordinates'],playground['coordinates'][1:]):
  beam('White stone',Vector((*a,.08)),Vector((*b,.08)),.065)
 def q(x,y,z=0):return c+u*x+n*y+up*z
 def sports_fence(a,b):
  delta=b-a;length=delta.length;direction=delta.normalized();height=dim('fence.court_height');pitch=dim('fence.post_pitch');radius=dim('fence.wire_diameter')/2
  for k in range(math.ceil(length/pitch)+1):
   base=a+direction*min(length,k*pitch);beam('Green utility',base,base+up*height,.035)
  for k in range(math.ceil(length/dim('fence.cell_width'))+1):
   base=a+direction*min(length,k*dim('fence.cell_width'));beam('Green utility',base,base+up*height,radius)
  for k in range(math.floor(height/dim('fence.cell_height'))+1):beam('Green utility',a+up*k*dim('fence.cell_height'),b+up*k*dim('fence.cell_height'),radius)
 # Timber A-frame, blue circular basket, rope web: photo 19.
 for x in [-1.65,1.65]:
  for y in [-.95,.95]:beam('Play timber',q(x-2,y),q(x-2,0,2.5),.085)
 beam('Play timber',q(-3.8,0,2.5),q(-.2,0,2.5),.10)
 centre=q(-2,0,.60)
 radius=dim('swing.basket_diameter')/2
 for j in range(40):
  a=j*math.tau/40;b=(j+1)*math.tau/40
  beam('Blue fence',centre+u*radius*math.cos(a)+n*radius*math.sin(a),centre+u*radius*math.cos(b)+n*radius*math.sin(b),.035)
 for side in [-1,1]:
  for x in [-.30,.30]:beam('Metal',q(-2+x,side*.42,.65),q(-2+side*.75,0,2.48),.012)
 for k in range(-4,5):
  d=k*.10;span=math.sqrt(max(0,.52**2-d*d))
  beam('Blue fence',centre+u*d-n*span,centre+u*d+n*span,.009)
  beam('Blue fence',centre+n*d-u*span,centre+n*d+u*span,.009)
 # Small two-tower play structure, coloured roof, handrails and slide.
 for x in [3.0,5.2]:
  for dx in [-.65,.65]:
   for dy in [-.65,.65]:beam('Play timber',q(x+dx,-.4+dy),q(x+dx,-.4+dy,2.8),.055)
  obox('Play timber',q(x,-.4,1.15),u,n,1.5,1.5,.12)
  for s in [-1,1]:
   beam('Blue fence',q(x-.7,-.4+s*.7,1.85),q(x+.7,-.4+s*.7,1.85),.035)
   quad('Red roof',[tuple(q(x-.9,-1.3,2.7)),tuple(q(x+.9,-1.3,2.7)),tuple(q(x+.9,-.4,3.15)),tuple(q(x-.9,-.4,3.15))]) if s==1 else quad('Red roof',[tuple(q(x-.9,.5,2.7)),tuple(q(x+.9,.5,2.7)),tuple(q(x+.9,-.4,3.15)),tuple(q(x-.9,-.4,3.15))])
 for k in range(7):obox('Play timber',q(3,-1.2-k*.22,1.1-k*.14),u,n,1.1,.26,.10)
 beam('Frame',q(5.7,-.4,1.16),q(8,1.5,.12),.25)
 for s in [-1,1]:beam('Blue fence',q(5.7,-.4+s*.33,1.40),q(8,1.5+s*.33,.25),.035)
 # Sandbox with blue rim, per photo; exact local placement unverified.
 obox('Paving',q(2,3,.12),u,n,2.7,2,.18)
 for s in [-1,1]:
  obox('Blue fence',q(2+s*1.4,3,.25),u,n,.16,2.2,.16)
  obox('Blue fence',q(2,3+s*1.05,.25),u,n,2.9,.16,.16)
 # Court beside the mapped playground. Extent/orientation are estimates from
 # photo 19 and are checked for building intersections before acceptance.
 cc=c+u*7+n*13.5
 dimension_instance('basketball_court',cc,u,n,{'length':18,'width':10,'fence_height':3.2})
 dimension_instance('nest_swing',q(-2,0),u,n,{'basket_diameter':dim('swing.basket_diameter'),'support_height':dim('swing.support_height')})
 obox('Green utility',cc+up*.035,u,n,18,10,.06)
 def cq(x,y,z=0):return cc+u*x+n*y+up*z
 for x in [-9,9]:sports_fence(cq(x,-5),cq(x,5))
 for y in [-5,5]:sports_fence(cq(-9,y),cq(9,y))
 for x in [-7.8,7.8]:
  beam('Metal',cq(x,0),cq(x,0,3.1),.08);obox('White stone',cq(x,0,3),n,u,1.2,.10,.8)
  ring=cq(x-math.copysign(.42,x),0,2.65)
  for j in range(20):
   a=j*math.tau/20;b=(j+1)*math.tau/20
   beam('Red roof',ring+u*.22*math.cos(a)+n*.22*math.sin(a),ring+u*.22*math.cos(b)+n*.22*math.sin(b),.015)
 # Thin court lines, not large concrete strips.
 for y in [-4.5,4.5]:beam('Markings',cq(-8.5,y,.08),cq(8.5,y,.08),.018)
 for x in [-8.5,0,8.5]:beam('Markings',cq(x,-4.5,.08),cq(x,4.5,.08),.018)
 # Workout analogue: six uprights, monkey bars, vertical ladder, incline bench.
 wc=c-u*12-n*2
 dimension_instance('workout_analogue',wc,u,n,{'post_span_length':3.0,'post_span_width':1.5,'height':2.4,'upright_section':dim('workout.upright_section')})
 def wq(x,y,z=0):return wc+u*x+n*y+up*z
 obox('Rubber',wc-up*.01,u,n,6,5,.08)
 for x in [-1.5,0,1.5]:
  for y in [-.75,.75]:obox('Metal',wq(x,y,1.2),u,n,.08,.08,2.4)
 for y in [-.75,.75]:beam('Frame white',wq(-1.5,y,2.25),wq(1.5,y,2.25),.021)
 for k in range(9):beam('Frame white',wq(-1.5+k*.375,-.75,2.25),wq(-1.5+k*.375,.75,2.25),.0165)
 for k in range(7):beam('Frame white',wq(1.5,-.75,.3+k*.30),wq(1.5,.75,.3+k*.30),.0165)
 for k in range(9):obox('Bark',wq(1.9+k*.10,0,.85-k*.075),u,n,.12,.65,.055)
 # Photographed white-trunk birches and a dense mixed green courtyard.
 for i,(x,y) in enumerate([(-5,-4),(0,2),(7,4),(-8,5),(11,-5),(-12,-4),(-7,9),(4,22),(16,16)]):tree(q(x,y),8+(i%4),birch=i%4!=3)
 for x,y in [(-9,-2),(9,7),(-14,2),(15,7)]:
  bench(q(x,y),u,n)
  for k in range(18):
   a=k*2.399;p=q(x+math.cos(a)*.7,y+1.3+math.sin(a)*.5,.6+k%3*.16)
   quad('Leaf dark',[tuple(p-u*.28),tuple(p+up*.35),tuple(p+u*.28),tuple(p-up*.20)])
 # Mapped boundary wall segments and gates retain exact OSM positions.
 for f in source['features']:
  if f['tags'].get('barrier')=='wall':
   for a,b in zip(f['coordinates'],f['coordinates'][1:]):
    aa=Vector((*a,0));bb=Vector((*b,0));delta=bb-aa
    if delta.length>.01:
     tangent=delta.normalized();obox('Concrete',(aa+bb)/2+up*.9,tangent,Vector((-tangent.y,tangent.x,0)),delta.length,.16,1.8)
  elif f['tags'].get('barrier')=='lift_gate':
   p=Vector((*f['coordinates'],0));obox('Concrete',p+up*.5,u,n,.35,.35,1)
   beam('White stone',p+up*.95,p+n*3.2+up*.95,.045)
   for k in range(5):obox('Door',p+n*(.35+k*.60)+up*.95,u,n,.10,.20,.10)
 col=bpy.data.collections.new('House4 courtyard — mapped boundary, estimated object positions');scene.collection.children.link(col)
 col['osm_playground']='way/1262306780';col['equipment_source']='Domclick photos 04 and 19; exact equipment positions estimated'
 for material,(verts,faces) in groups.items():
  obj=mesh('House4 courtyard — '+material,verts,faces,material,col);obj['placement_status']='playground footprint mapped; equipment/vegetation estimated from address photos'
 groups=saved
 counts['house4_courtyard']={'mapped_playground_area_m2':playground['area_m2'],'objects':'nest swing, two-tower slide, sandbox, basketball court, workout, benches, birches, shrubs, boundary and lift gates','equipment_positions':'estimated','source':'References/OSM/house4-courtyard.json and address photographs'}
 DIMENSION_OWNER=None
