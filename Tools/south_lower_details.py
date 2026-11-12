"""Lower southern facade study: observed topology, explicitly estimated dimensions."""
import math
from mathutils import Vector

def build_south_lower_details(quad,centre,u,n,length,depth,height,priors):
    up=Vector((0,0,1));out=-u;edge=centre-u*(length/2+.08)
    def tube(material,a,b,r,sides=12):
        delta=b-a
        if delta.length<.0001:return
        axis=delta.normalized();right=axis.cross(up)
        if right.length<.01:right=axis.cross(n)
        right.normalize();other=axis.cross(right).normalized()
        rings=[[tuple(c+r*(right*math.cos(k*math.tau/sides)+other*math.sin(k*math.tau/sides))) for k in range(sides)] for c in [a,b]]
        quad(material,list(reversed(rings[0])));quad(material,rings[1])
        for k in range(sides):
            j=(k+1)%sides;quad(material,[rings[0][k],rings[0][j],rings[1][j],rings[1][k]])
    def box(material,c,w,d,h):
        a=n*w/2;b=out*d/2;z=up*h/2
        v=[c-a-b-z,c+a-b-z,c+a+b-z,c-a+b-z,c-a-b+z,c+a-b+z,c+a+b+z,c-a+b+z]
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            if n.cross(out).z<0:face=tuple(reversed(face))
            quad(material,[tuple(v[i]) for i in face])
    w=priors['window_width'];h=priors['window_height'];z=priors['window_center_height']
    for fraction in [-.22,.24]:
        p=edge+n*(depth*fraction)+up*z
        box('Recess',p,w+.14,.055,h+.14)
        box('Glass dark',p+out*.045,w,.025,h)
        for x in [-w/2,0,w/2]:box('Frame white',p+n*x+out*.085,.045,.07,h+.06)
        for y in [-h/2,h/2]:box('Frame white',p+up*y+out*.085,w+.06,.07,.045)
        box('Frame white',p-up*(h/2+.055)+out*.12,w+.16,.22,.05)
        # Diagonal mesh is a provisional simplification of the visible grille.
        for sign in [-1,1]:
            for i in range(-10,11):
                offset=i*.20;points=[]
                for x in [-w/2,w/2]:
                    y=sign*x+offset
                    if -h/2<=y<=h/2:points.append((x,y))
                for y in [-h/2,h/2]:
                    x=(y-offset)/sign
                    if -w/2<=x<=w/2:points.append((x,y))
                if len(points)>=2 and (Vector(points[0])-Vector(points[1])).length>.001:
                    a,b=points[:2];tube('Frame white',p+n*a[0]+up*a[1]+out*.14,p+n*b[0]+up*b[1]+out*.14,.005,6)
    pipe_z=priors['gaspipe_height'];radius=priors['gaspipe_radius']
    path=[(-depth/2,pipe_z),(depth*.33,pipe_z),(depth*.33,.55),(depth*.33+.18,.55),(depth*.33+.18,.28)]
    for (a,za),(b,zb) in zip(path,path[1:]):tube('Pipe',edge+n*a+up*za+out*.18,edge+n*b+up*zb+out*.18,radius)
    tube('Frame white',edge+up*1.0+out*.145,edge+up*(height-.6)+out*.145,priors['cable_radius'],8)
    return {'source_ids':['PANO-P001-B','PANO-P003-N0','PANO-P003-UP'],
            'observed':'Two barred lower windows; yellow horizontal pipe with front downleg; pale vertical line distinct from gaspipe',
            'priors':priors,'geometry_status':'candidate; not surveyed or accepted',
            'not_included':['unreadable labels','AC count/version differences','exact fittings and grille pattern','orange lower paint/side stair enclosure'],
            'limits':'Window offsets follow current upper-column priors. Tube bends, cable endpoints and diameters are estimates.'}
