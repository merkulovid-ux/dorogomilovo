"""F0009 trial only. Rebuild E6 upper levels in a separate district copy."""
import bpy,bmesh,json,sys,hashlib,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Tools'))
from courtyard_frame import sd_to_world as P,world_to_sdz as W,AXIS_ALONG as S
src=Path(bpy.data.filepath)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)=='5ee45902e41fbc3d1475e0d7bc344364d0c30798abaace0984e0dee986ec3473'
out=src.parents[1]/'BalconyTrial'
out.mkdir(exist_ok=True)
sc=bpy.context.scene
report={'src':sha(src),'removed':{}}
def prune(o,test):
 bm=bmesh.new();bm.from_mesh(o.data)
 kill=[f for f in bm.faces if all(test(*W(o.matrix_world@v.co)) for v in f.verts)]
 print(o.name,len(kill),flush=True)
 assert kill
 report['removed'][o.name]=report['removed'].get(o.name,0)+len(kill)
 bmesh.ops.delete(bm,geom=kill,context='FACES')
 o.data=o.data.copy();bm.to_mesh(o.data);bm.free()
for label in ['Frame','Brown frame','Frame white','Curtain','Glass','Glass pale','Glass dark','Recess']:
 o=sc.objects['House4 facade — '+label]
 prune(o,lambda s,d,z:-7.1<s<7.5 and -.08<d<.27 and (24.07<z<25.78 or 27.32<z<29.03))
for label in ['Brown frame','Glass dark','Frame white']:
 prune(sc.objects['House4 facade — '+label],lambda s,d,z:(2.095<s<2.15 or 4.57<s<4.63) and -.014<d<.035 and 6.9<z<30)
prune(sc.objects['House4 facade — Concrete'],lambda s,d,z:2.06<s<4.66 and -.15<d<.041 and 6.9<z<30)
g=next(o for o in sc.objects if o.name.startswith('H4010D :: Courtyard Upper'))
prune(g,lambda s,d,z:(4.68<s<8.68 and -.13<d<.7 and 24.3<z<28.71) or (-.8<s<.8 and -.15<d<.04 and 28.4<z<28.84))
tower=next(o for o in sc.objects if o.name.startswith('H4010D :: Courtyard Balconies'))
tower.data=tower.data.copy()
sel={v.index for v in tower.data.vertices if 1.98<W(tower.matrix_world@v.co)[0]<4.76 and W(tower.matrix_world@v.co)[2]>6.9}
assert sel and all(len({i in sel for i in p.vertices})==1 for p in tower.data.polygons)
for i in sel:
 v=tower.data.vertices[i]
 v.co=tower.matrix_world.inverted()@(tower.matrix_world@v.co-S*12.375)
tower.data.update()
report['moved']=len(sel)
old=[o for o in sc.objects if o.name.startswith('V41 :: Upper walkway') or (o.name.startswith('V41 :: D-walkway-access') and ('uncertain lower' in o.name or 'upper leaf division' in o.name))]
for o in old:o.hide_render=o.hide_viewport=True
report['hidden']=[o.name for o in old]
print('hidden',len(old),flush=True)
assert len(old)>30
mats=[g.data.materials[1],g.data.materials[5],tower.data.materials[4],tower.data.materials[2],g.data.materials[3]]
for j,col in enumerate([(.041,.038,.036),(.77,.78,.76),(.085,.14,.18),(.135,.076,.057),(.06,.05,.04)]):
 mats[j]=mats[j].copy()
 mats[j].diffuse_color=(*col,1)
def start():
 global vs,fs,ms
 vs=[];fs=[];ms=[]
def box(s,d,z,w,b,h,m=0,tilt=0):
 k=len(vs)
 for c in (-.5,.5):
  for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]:
   vs.append(P(s+x*w,d+y*b,z+c*h+tilt*y))
 for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  fs.append(tuple(k+i for i in f));ms.append(m)
def finish(name):
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(vs,[],fs)
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',ms)
 mesh.update()
 o=bpy.data.objects.new('Trial E6 '+name,mesh);sc.collection.objects.link(o)
def window(s,w,l,h,n,m,grid=False):
 z=l+h/2
 box(s,-.044,z,w+.08,.14,h+.08,4)
 box(s,.047,z,w,.034,h,2)
 for j in range(n+1):box(s+(j/n-.5)*(w-.055),.084,z,.055,.06,h,m)
 for t in (l+.03,l+h-.03):box(s,.084,t,w,.06,.06,m)
 if grid:
  for i in range(10):box(s+w*((i+.5)/10-.5),.135,z,.017,.024,h)
  for i in range(4):box(s,.135,l+(i+.5)*h/4,w,.022,.021)
  box(s,.04,l-.018,w+.1,.33,.035,1)
 elif n==2 and s<0:box(s+w/4,.086,l+h-.48,w/2,.063,.045,m)
start()
box(-9.01,1.005,28.475,2.50,.033,1.85,2)
box(-9.01,1.052,27.015,2.564,.014,.873,3)
for j in range(5):box(-10.267+j*.6285,1.037,28.47,.051,.066,1.89,3)
for h in (27.55,29.395):box(-9.01,1.037,h,2.56,.067,.056,3)
for s in [-10.266,-7.754]:
 box(s,.45,28.47,.032,1.09,1.84,2)
 for d in (-.08,.46):box(s,d,28.50,.061,.055,1.98,3)
 box(s,.465,29.49,.064,1.13,.14,3,-.185)
 box(s,.465,27.55,.064,1.13,.055,3)
finish('Corner')
for k,z in enumerate([24.55,27.80]):
 start()
 for i,(s,w,n) in enumerate([(6.539,1.08,2),(3.36,1.66,3),(-2.993,1.09,2),(-6.17,1.08,2)]):
  window(s,w,z+.03,2.1,n,1)
 box(10.187,-.171,z+1.05,.043,.058,2.06,3 if k==0 else 1)
 finish('Doors'+str(k))
 start()
 window(.184,1.66,z-1.6,1.75,3,3,True)
 if k:window(.184,1.65,29.55,.53,3,1,True)
 finish('Stair'+str(k))
 start()
 a,b=-7.55,10.94
 for d in (-.065,.76):box((a+b)/2,d,z-.054,b-a,.055,.1)
 for j in range(270):
  s=a+(j+.5)*(b-a)/270
  if abs(s-8.15)>.115:box(s,.35,z-.022,.033,.82,.04)
 for j in range(14):box(a+.045+j*(b-a-.09)/13,.344,z-.134,.084,.91,.08)
 for t in (.055,.99):box((a+b)/2,.76,z+t,b-a,.04,.043)
 for j in range(155):box(a+j*(b-a)/154,.76,z+.52,.019,.023,.94)
 for s in (a,b):
  for t in (.055,.99):box(s,.33,z+t,.04,.88,.04)
  for j in range(7):box(s,j*.11,z+.52,.022,.022,.94)
 for j in range(9):box(b-.16-j*.065,.33,z-.25-j*.038,.026,.81,.032)
 for d in (-.07,.73):
  for j in range(9):box(b-.16-j*.065,d,z-.249-j*.038,.081,.04,.056)
  box(b-.16,d,z-.165,.042,.041,.19)
 finish('Deck'+str(k))
# F0012+13. Separate variant. Retain the old V41 apertures for comparison.
def hide(o):
 o.hide_render=o.hide_viewport=True
 report['hidden'].append(o.name)
for o in sc.objects:
 if o.hide_render: continue
 n=o.name
 if n.startswith(('V41 :: Q02 infill','V41 :: Q02 near-side','V41 :: Visible left end post')):hide(o)
 if n.startswith('V41 :: BAL-0') and any(w in n for w in ('enclosed',' open ','siding lap','canopy above')):hide(o)
 if n=='REF066G':hide(o)
prune(tower,lambda s,d,z:33.69<s<36.59 and -.14<d<1.17 and 6.9<z<30)
prune(g,lambda s,d,z:26.48<s<33.82 and -.26<d<.8 and 23.09<z<27.73)
start()
for level in [23.41,26.66]:
 box(29.845,.623,level+.91,7.85,.042,.044)
 for edge in [25.94,33.75]:box(edge,.31,level+.91,.042,.66,.044)
finish('Short rails')
short=sc.objects['REF066F']
short.data=short.data.copy()
pos=[W(short.matrix_world@v.co) for v in short.data.vertices]
a=min(p[0] for p in pos);b=max(p[0] for p in pos)
assert 26.5<a<26.7 and 33.65<b<33.85,(a,b)
for v,(s,d,z) in zip(short.data.vertices,pos):
 v.co=short.matrix_world.inverted()@P(25.92+(s-a)*(33.77-25.92)/(b-a),d,z)
short.data.update()
for side,s,modes in [('L',35.145,'WWWOOWO'),('R',24.54,'BOOBWWO')]:
 for i,mode in enumerate(modes):
  start()
  z=7.16+3.25*i
  w=2.76
  box(s,.50,z-.08,w+.04,1.24,.16,1)
  panel=1 if mode=='W' and side=='R' else (3 if mode=='B' else 0)
  if side=='L' and i==1:panel=3
  clear=side=='L' and i==2
  if not clear:box(s,1.057,z+.46,w,.052,.89,panel)
  box(s,1.064,z+.928,w+.025,.067,.046,0)
  for sign in (-1,1):
   x=s+sign*(w/2-.022)
   box(x,.49,z+.93,.046,1.18,.041)
   for j in range(10):box(x,-.045+j*.118,z+.46,.021,.022,.92)
  if mode!='O':
   frame=3 if mode=='B' else 1
   low=.02 if clear else .95
   h=3.09-low
   mid=z+low+h/2
   box(s,1.032,mid,w-.05,.024,h,2)
   for j in range(5):box(s-w/2+.028+j*(w-.056)/4,1.066,mid,.055,.064,h,frame)
   for t in (low+.026,3.066,2.52 if mode=='B' or side=='L' else 2.43):box(s,1.07,z+t,w,.059,.049,frame)
   for sign in (-1,1):
    x=s+sign*(w/2-.024)
    box(x,.47,mid,.03,1.13,h,2)
    for d in (-.08,1.02):box(x,d,mid,.061,.055,h,frame)
    for t in (low+.026,3.066,2.52):box(x,.47,z+t,.06,1.16,.045,frame)
    if not clear:box(x,.48,z+.46,.046,1.14,.91,panel)
   if panel==1:
    for j in range(9):box(s,1.09,z+.062+j*.099,w,.027,.088,1)
   if side=='L' and i==5:box(s+.997,1.06,mid,.605,.043,h,1)
  if side=='L' and i==6:
   for x in [-.94,.94]:box(s+x,.075,z+1.23,.078,.38,2.38,1)
   box(s,.075,z+2.42,1.96,.38,.07,1)
   box(s,.277,z+1.23,1.9,.05,2.36,2)
   for x in [-.94,-.31,.31,.94]:box(s+x,.315,z+1.23,.055,.05,2.36,1)
   box(s,.315,z+2.41,1.94,.05,.061,1)
  if i==6 and side=='R':
   box(s,.52,z+2.68,3.07,1.42,.09,0,-.116)
   box(s,1.221,z+2.61,3.08,.044,.084,1)
   for x in (s-1.11,s+1.11):box(x,.43,z+2.58,.055,1.08,.08,0,-.084)
   window(s,1.83,z+.025,2.32,3,1)
  finish('Short '+side+str(i+1)+' '+mode)
# F0012 condenser at right of lower short exit, approximate dimensions.
start()
box(27.475,.17,24.86,.755,.36,.53,1)
box(27.56,.357,24.86,.44,.026,.434,4)
for i in range(13):box(27.36+i*.033,.38,24.86,.011,.021,.414,1)
for x in (27.2,27.75):
 box(x,.15,24.558,.049,.52,.049)
 box(x,-.081,24.76,.049,.054,.46)
finish('Short AC')
# F0009 horizontal cladding, dark second row and cap.
start()
for i in range(10):box(-9.01,1.069,26.68+i*.085,2.556,.025,.073,3)
for j in range(4):box(-10.265+.857*j,1.069,25.19,.063,.045,1.81,3)
for z in [24.32,25.67,26.055]:box(-9.01,1.066,z,2.56,.04,.055,3)
box(-9.01,1.067,23.74,2.56,.038,.86,3)
box(-9.01,1.142,29.415,2.73,.048,.077,3)
finish('Corner trim')

sc['E6_trial']='F0009 + 35.9s. Estimated axis positions and stack relocation. No export.'
dest=out/'District30Balconies.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
report['sha']=sha(dest)
(out/'report.json').write_text(json.dumps(report,indent=2))
print('SUCCESS',report['sha'])
