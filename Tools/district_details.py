"""Reference-based detail layer, executed in create_district's geometry context.
Positions/dimensions inferred from photographs are approximate, not surveyed.
"""
for key,col in {'Door':(.24,.035,.028),'Gold':(.56,.39,.065),'Blue fence':(.045,.12,.25),'Red roof':(.30,.075,.035),'Rubber':(.30,.065,.075),'Light brick':(.63,.52,.34),'Pipe':(.63,.44,.055),'Green utility':(.04,.23,.12),'White stone':(.65,.65,.59)}.items():mat(key,col)
mat('Brown frame',(.14,.115,.09))

def beam(material,a,b,r=.035):
 a,b=Vector(a),Vector(b);delta=b-a
 if delta.length<.001:return
 u=delta.normalized();v=u.cross(Vector((0,0,1)))
 if v.length<.01:v=u.cross(Vector((1,0,0)))
 v.normalize();v*=r;w=u.cross(v).normalized()*r
 for side in [v,w,-v,-w]:
  other=u.cross(side).normalized()*r
  quad(material,[tuple(a+side+other),tuple(a+side-other),tuple(b+side-other),tuple(b+side+other)])
def obox(material,p,u,n,w,d,h):
 p=Vector(p);z=Vector((0,0,h/2));u=Vector(u)*w/2;n=Vector(n)*d/2
 pts=[p-u-n-z,p+u-n-z,p+u+n-z,p-u+n-z,p-u-n+z,p+u-n+z,p+u+n+z,p-u+n+z]
 for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  if u.cross(n).z<0:f=tuple(reversed(f))
  quad(material,[tuple(pts[i]) for i in f])
def window(p,u,n,w=1.3,h=1.6,glazing=True):
 p=Vector(p);up=Vector((0,0,1))
 frame_material='Brown frame' if int(p.x+p.z*2)%3 else 'Frame'
 if glazing:obox('Glass',p,u,n,w,.04,h)
 for dx in [-w/2,0,w/2]:obox(frame_material,p+u*dx+n*.035,u,n,.055,.08,h+.1)
 for dz in [-h/2,h/2]:obox(frame_material,p+up*dz+n*.035,u,n,w+.1,.09,.07)
def balcony(p,u,n,w=2.5,closed=True):
 p=Vector(p);up=Vector((0,0,1));face=p+n*.95
 obox('Balcony',p+n*.50-up*.95,u,n,w+.2,1.2,.16)
 obox('Balcony',face-up*.57,u,n,w,.12,.68)
 for side in [-1,1]:obox('Balcony',p+n*.5+u*(side*w/2)-up*.45,u,n,.09,1.05,.95)
 if closed:window(face+up*.23,u,n,w,1.15)
 else:beam('Metal',face-u*w/2-up*.15,face+u*w/2-up*.15,.035)
def bench(p,u,n):
 p=Vector(p);up=Vector((0,0,1))
 obox('Bark',p+up*.48,u,n,1.65,.48,.12);obox('Bark',p-n*.22+up*.85,u,n,1.65,.08,.48)
 for side in [-1,1]:obox('Metal',p+u*side*.65+up*.24,u,n,.07,.40,.48)
def fence(a,b,material='Blue fence',height=1.7):
 a,b=Vector(a),Vector(b);delta=b-a;count=max(1,int(delta.length/.20));up=Vector((0,0,1))
 for i in range(count+1):
  q=a+delta*(i/count);beam(material,q,q+up*height,.022)
 for z in [.3,height-.1]:beam(material,a+up*z,b+up*z,.035)
def sphere(material,p,r):
 # Geometry is batched, preserving finite, editable low-poly shapes.
 p=Vector(p)
 for i in range(8):
  a=i*math.tau/8;b=(i+1)*math.tau/8
  for j in range(4):
   c=j*math.pi/8;d=(j+1)*math.pi/8
   def pt(t,k):return tuple(p+Vector((r*math.sin(k)*math.cos(t),r*math.sin(k)*math.sin(t),r*math.cos(k))))
   quad(material,[pt(a,c),pt(b,c),pt(b,d),pt(a,d)])
def tree(p,height=8):
 p=Vector(p);beam('Bark',p,p+Vector((0,0,height*.7)),.13)
 for dx,dy,dz in [(0,0,.80),(1.4,.6,.64),(-1.2,-.3,.68),(.5,-1.5,.65),(-.8,1.5,.69),(1,1,.84)]:
  branch=p+Vector((dx,dy,height*dz));beam('Bark',p+Vector((0,0,height*.4)),branch,.06)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=height*.19,location=branch)
  o=bpy.context.object;o.name='Reference mature tree';o.scale.z=1.2;o.data.materials.append(mats['Leaves'])
  for face in o.data.polygons:face.use_smooth=True
def frame(f):
 rect=[Vector((x,y,0)) for x,y in f['rectangle'][:4]];edges=[(rect[(i+1)%4]-rect[i]).length for i in range(4)];i=max(range(4),key=lambda j:edges[j])
 u=(rect[(i+1)%4]-rect[i]).normalized()
 if u.y<0:u=-u
 n=Vector((u.y,-u.x,0));centre=sum(rect,Vector())/4
 return centre,u,n,edges[i],min(edges)
def house4(f,height):
 c,u,n,length,depth=frame(f);up=Vector((0,0,1));counts['house4_reference_layer']=True
 bays=int(length/3.1);step=length/bays
 for side in [-1,1]:
  normal=n*side;edge=c+normal*(depth/2+.06)
  for row in range(9):
   z=1.5 if row==0 else 4.45+(row-1)*2.85
   for j in range(bays):
    t=-length/2+(j+.5)*step;p=edge+u*t+up*z
    if side==-1 and row==0 and any(abs(t-entry)<2.0 for entry in [-length*.30,0,length*.30]):continue
    if side==1 and row==0:
     window(p,u,normal,step-.22,2.45);obox('White stone',p+u*step/2,u,normal,.22,.22,3)
     obox('Metal',p+up*1.55,u,normal,step,.25,.55)
     if j%10==5:
      for k in range(2):obox('Paving',edge+u*t+normal*(.5+k*.25)+up*(.12+k*.12),u,normal,2.0,1.5-k*.4,.20)
      # Arched shop entry canopy follows photo, exact position approximate.
      for k in range(16):
       a=k*math.pi/16;b=(k+1)*math.pi/16
       aa=edge+u*(t+1.4*math.cos(a))+up*(3.1+.7*math.sin(a));bb=edge+u*(t+1.4*math.cos(b))+up*(3.1+.7*math.sin(b))
       quad('Roof',[tuple(aa),tuple(bb),tuple(bb+normal*1.2),tuple(aa+normal*1.2)])
     continue
    pattern=(j%10 in [2,3,4,5,6,7]) if side==1 else j%9==4
    if row>0 and pattern:balcony(p,u,normal,2.6,closed=side==1 or row%3!=1)
    elif row>0 and side==1 and (j<1 or j>=bays-1):balcony(p,u,normal,1.75,False)
    else:window(p,u,normal,1.2 if side==1 else 1.45,1.55)
    if (j+row)%7==0:obox('Frame',p+u*.95-up*.6+normal*.20,u,normal,.55,.45,.40)
  if side==-1:
   for t in [-length*.30,0,length*.30]:
    p=edge+u*t
    obox('Door',p+up*1.05,u,normal,1.4,.18,2.1);window(p+up*2.4,u,normal,1.4,.6)
    obox('Paving',p+normal*.70+up*2.95,u,normal,3.5,1.8,.17)
    # Perforated brick screen rather than a solid entrance slab.
    for row in range(9):
     for col in range(4):
      if row%2 and col%2:continue
      obox('Light brick',p+u*1.6+normal*(col*.32)+up*(.18+row*.32),u,normal,.28,.29,.29)
    obox('Metal',p-u*.85+up*1.4,u,normal,.12,.1,.22)
    obox('Metal',p+u*1.15+up*1.4,u,normal,.5,.12,.55)
    sphere('White stone',p+up*2.87,.12);bench(p-u*2.5+normal*.4,u,normal)
   # External ladder and upper horizontal platforms seen in the gallery.
   for t in [-length*.12,length*.34]:
    p=edge+u*t+normal*.22
    for side in [-1,1]:beam('Metal',p+u*side*.32+up*2,p+u*side*.32+up*(height-.7))
    for z in range(2,int(height),1):beam('Metal',p-u*.32+up*z,p+u*.32+up*z)
    obox('Metal',p+up*(height-3)+u*1.5,u,normal,3.8,.7,.12)
   beam('Pipe',edge-u*length/2+up*2.75,edge+u*length/2+up*2.75,.035)
 # End walls keep their windows; one lower projecting bay at north.
 for end in [-1,1]:
  edge=c+u*end*(length/2+.05);normal=u*end
  for row in range(9):
   for offset in [-depth*.27,depth*.27]:window(edge+n*offset+up*(1.5+row*2.85),n,normal,1.15,1.55)
  if end==1:balcony(edge+up*4.4,n,normal,2.1,True)
 # Front landscape inferred in size, referenced in composition.
 edge=c+n*(depth/2)
 for material,start,width,z in [('Paving',.2,3.0,.015),('Asphalt',3.2,3.0,.025),('Grass',6.2,8.0,.02)]:
  p=edge+n*(start+width/2);obox(material,p+up*z,u,n,length,width,.025)
 for i in range(1,10):
  p=edge+u*(-length/2+i*length/10)+n*2.8;sphere('White stone',p,.25)
 for t in [-40,-12,16,43]:tree(edge+u*t+n*10,5.5)
 for t in [-32,8,35]:
  p=edge+u*t+n*9;obox('Green utility',p+up*.025,u,n,.7,.7,.05)
 obox('Green utility',edge-u*30+n*10+up*.45,u,n,.65,.65,.9)
 # Northern gate and low annex, based on panorama; footprint approximate.
 north=c+u*(length/2+4);fence(north-n*13,north+n*6)
 obox('Ochre brick',c+u*(length/2+1)-n*2+up*.8,u,n,2.0,4.0,1.6)
 for t in [-4,0,4]:sphere('White stone',north+n*t+u*2,.26)
 # Rear green strip and access walkway; tree placement approximate and labelled.
 for t in [-47,-20,15,43]:tree(c+u*t-n*(depth/2+3),8)
 ribbon('Asphalt',[tuple((c-u*length/2-n*(depth/2+6))[:2]),tuple((c+u*length/2-n*(depth/2+6))[:2])],3.6,.04)

def station_details(f,height):
 up=Vector((0,0,1));counts['station_arches']=True
 for poly in polys(f['geometry']):
  ring=poly[0];area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]));sign=1 if area>0 else -1
  for a,b in zip(ring,ring[1:]):
   d=Vector((b[0]-a[0],b[1]-a[1],0));length=d.length
   if length<8:continue
   u=d.normalized();n=Vector((sign*u.y,-sign*u.x,0))
   if n.x<.1:continue
   for j in range(max(1,int(length/5))):
    p=Vector((a[0],a[1],0))+u*((j+.5)*length/max(1,int(length/5)))+n*.12
    window(p+up*8,u,n,2.4,7)
    for k in range(16):
     aa=k*math.pi/16;bb=(k+1)*math.pi/16
     beam('White stone',p+u*(1.45*math.cos(aa))+up*(11.5+1.45*math.sin(aa)),p+u*(1.45*math.cos(bb))+up*(11.5+1.45*math.sin(bb)),.12)
    obox('White stone',p+u*2.0+up*8,u,n,.45,.4,11)
   for z in [.8,2.0,3.3,height-.8]:
    beam('White stone',Vector((a[0],a[1],z))+n*.2,Vector((b[0],b[1],z))+n*.2,.15)

def quay(a,b):
 a,b=Vector((a[0],a[1],0)),Vector((b[0],b[1],0));u=(b-a).normalized();n=Vector((-u.y,u.x,0));up=Vector((0,0,1));length=(b-a).length
 # OSM river outer ring is clockwise here; resolve water side from signed ring in caller.
 water_side=n*quay_water_sign
 lower_a=a+water_side*1.8-up*1.8;lower_b=b+water_side*1.8-up*1.8
 quad('Pale stone',[tuple(lower_a),tuple(lower_b),tuple(b),tuple(a)])
 for z in [.0,.5,1.0,1.5]:
  shift=water_side*z;beam('White stone',a+shift-up*z,b+shift-up*z,.025)
 ribbon('Paving',[(a.x,a.y),(b.x,b.y)],1.2,.02)
 for d in range(0,int(length)+1,4):
  p=a+u*d;box('White stone',p+up*.52,(.32,.32,1.04))
  if p.x>45:
   for dd in [.7,1.4,2.1,2.8,3.5]:
    if d+dd<length:beam('Metal',p+u*dd+up*.2,p+u*dd+up*.92,.018)
 if a.x>45:
  for z in [.2,.95]:beam('Metal',a+up*z,b+up*z,.035)
def supporting_stairs(p,u,n,height=7,width=4):
 # Photographic proportions, not measured elevations.
 for i in range(35):obox('Pale stone',Vector(p)+u*(i*.32)+Vector((0,0,i*height/35)),n,u,width,.36,.20)
 for side in [-1,1]:beam('Gold',Vector(p)+n*side*width/2+Vector((0,0,1)),Vector(p)+u*11.2+n*side*width/2+Vector((0,0,height+1)),.045)
def bridge_stone_arch(q,u,n):
 q=Vector(q);up=Vector((0,0,1))
 # Stone arch under the glazed approach; proportions inferred, not a survey.
 for side in [-1,1]:
  c=q+n*side*3.2
  for j in range(24):
   a=j*math.pi/24;b=(j+1)*math.pi/24
   p0=c+u*(10*math.cos(a))+up*(2.0+4.0*math.sin(a));p1=c+u*(10*math.cos(b))+up*(2.0+4.0*math.sin(b))
   beam('White stone',p0,p1,.30)
 # Lower quay landing and stairs rising from the water-side level to the walk.
 box('Paving',q+u*4-up*1.3,(4.5,3,.25))
 for i in range(9):obox('Pale stone',q+u*(4+i*.30)-up*(1.3-i*.15),n,u,2,.34,.18)

def unlocated_assets():
 global groups
 saved=groups;groups={};u=Vector((1,0,0));n=Vector((0,1,0));up=Vector((0,0,1))
 # These details are photographically confirmed, but lack a reliable map position.
 # Keep them editable in a separate hidden collection rather than invent a location.
 col=bpy.data.collections.new('Reference assets — LOCATION UNCONFIRMED');scene.collection.children.link(col);col['location_status']='unconfirmed';col.hide_render=True;col.hide_viewport=True
 box('Rubber',(0,0,-.03),(28,16,.06))
 # Workout rig, inclined bench and basketball fence.
 for x in [-10,-8,-6]:
  for y in [-2,0]:beam('Metal',(x,y,0),(x,y,2.4),.06)
  beam('Metal',(x,-2,2.4),(x,0,2.4),.035)
 for x in range(-10,-5):beam('Metal',(x,-2,2.4),(x,0,2.4),.035)
 fence(Vector((-13,5,0)),Vector((13,5,0)),'Green utility',3)
 beam('Metal',(9,5,0),(9,5,3.2),.06);box('White stone',(9,4.9,3),(1.2,.12,.8))
 # Nest swing, slide, sandbox.
 for x in [-2,2]:
  beam('Bark',(x,-1,0),(x,0,2.8),.07);beam('Bark',(x,1,0),(x,0,2.8),.07)
 beam('Bark',(-2,0,2.8),(2,0,2.8),.09)
 for x in [-.8,.8]:beam('Metal',(x,0,2.8),(x,0,.7),.015)
 box('Blue fence',(0,0,.65),(1.8,.65,.09))
 box('Bark',(6,0,1.2),(2,2,.15));beam('Blue fence',(6,0,1.2),(9,0,.1),.3)
 for x in [5,7]:
  for y in [-1,1]:beam('Bark',(x,y,0),(x,y,2.5),.07)
 box('Paving',(6,-5,.1),(3,2,.2))
 for y in [-6,-4]:box('Bark',(6,y,.25),(3,.15,.3))
 # Container group seen near houses8/10, and a small shelter.
 for i,material in enumerate(['Green utility','Blue fence','Metal']):box(material,(-10+i*1.5,-6,.7),(1.2,1.1,1.4))
 for x in [-3,3]:box('Metal',(x,-6,1.3),(.12,.12,2.6))
 box('Roof',(0,-6,2.7),(7,2,.13));bench((0,-6,0),u,n)
 for material,(v,f) in groups.items():
  o=mesh('Unlocated reference '+material,v,f,material,col);o['location_status']='unconfirmed';o['source']='References/Photos/DOMCLICK_REVIEW_2026-11-09.md and Yandex panorama review'
 groups=saved;counts['unlocated_reference_assets']=True
