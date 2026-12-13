import csv,math,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(sys.argv[1])
rows=list(csv.DictReader((p/'tour.csv').open()))
assert 'TOUR30_COMPLETE' in (p/'player.log').read_text(errors='replace')
report={}
routes=dict(zip(('yard','park','bench','garage','north','river','quay','gate'),(4,4,2,3,3,4,1,2)))
if rows[0]['route']=='wicket':routes=dict(zip(('wicket','south','glass1','glass2','glass3','glass4','guard','seat'),(4,3,1,1,1,1,2,1)))
for name,legs in routes.items():
 r=[a for a in rows if a['route']==name]
 def pos(a):return float(a['x']),float(a['z'])
 dist=sum(math.dist(pos(a),pos(b)) for a,b in zip(r,r[1:]))
 x,z=pos(r[-1]);x-=31.85;z-=40.27
 s=(-53.57*x-91.37*z)/math.hypot(53.57,91.37)
 d=(91.37*x-53.57*z)/math.hypot(53.57,91.37)
 stats=dict(distance=round(dist,2),leg=int(r[-1]['leg']),legs=legs,remain=round(float(r[-1]['remaining']),2),hits=sum(int(a['flags'])&1 for a in r),air=sum(a['grounded']=='False' and int(a['frame'])>=8 for a in r),sd=[round(s,2),round(d,2)])
 report[name]=stats
 print(name,stats)
 files=sorted(p.glob(name+'_*_ahead.jpg'))
 samples=[files[0],files[len(files)//2],files[-1]]
 samples+=[files[-1].with_name(files[-1].name.replace('ahead',k)) for k in ('left','right')]
 sheet=Image.new('RGB',(1000,125))
 for i,f in enumerate(samples):
  if f.exists():sheet.paste(Image.open(f).resize((200,125)),(200*i,0))
 sheet.save(p/(name+'.png'))
out=Image.new('RGB',(1000,1000))
for i,name in enumerate(report):out.paste(Image.open(p/(name+'.png')),(0,125*i))
out.save(p/'overview.jpg',quality=92)
(p/'result.json').write_text(json.dumps(report,indent=2))
