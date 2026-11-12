"""Confirmed southern enclosure presence; dimensions reuse estimated balcony priors."""
from mathutils import Vector

def build_south_gable_enclosure(quad, centre, u, n, length, depth, ground, pitch, priors):
    up=Vector((0,0,1));normal=-u;width_axis=n
    p=centre-u*(length/2+.08)+n*(depth*.24)+up*(ground+.5*pitch)
    width=priors['width'];projection=priors['projection'];slab=.13;rail=priors['parapet_height']
    floor=-pitch/2;bottom=floor+slab/2+rail;top=floor+pitch-slab/2
    def box(material,center,w,d,h):
        a=width_axis*w/2;b=normal*d/2;z=up*h/2
        vertices=[center-a-b-z,center+a-b-z,center+a+b-z,center-a+b-z,
                  center-a-b+z,center+a-b+z,center+a+b+z,center-a+b+z]
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            if width_axis.cross(normal).z<0:face=tuple(reversed(face))
            quad(material,[tuple(vertices[i]) for i in face])
    box('Concrete',p+normal*.47+up*floor,width+.08,projection,slab)
    face=p+normal*.98
    box('Frame white',face+up*(floor+slab/2+rail/2),width,.115,rail)
    for side in [-1,1]:
        box('Frame white',p+normal*.47+width_axis*side*width/2+up*(floor+slab/2+rail/2),.10,1.08,rail)
    # Keep the existing gable window behind the new shell. Do not add a duplicate.
    height=top-bottom;mid=(top+bottom)/2
    box('Glass pale',face+up*mid+normal*.055,width-.08,.035,height)
    for k in range(5):box('Frame white',face+width_axis*width*(k/4-.5)+up*mid+normal*.10,.045,.08,height)
    for z in [bottom,top]:box('Frame white',face+up*z+normal*.10,width,.08,.045)
    box('Balcony weathered brown',face+up*(top+.04)+normal*.06,width,.09,.08)
    for side in [-1,1]:
        box('Glass pale',p+normal*.49+width_axis*side*width/2+up*mid,.025,.93,height)
        for d in [.04,.96]:box('Frame white',p+normal*d+width_axis*side*width/2+up*mid,.045,.045,height)
    for k in range(1,4):
        box('Frame',face+up*(floor+slab/2+rail*k/4)+normal*.061,width,.012,.012)
    return {'anchor_model_m':list(p),'width_m':width,'projection_m':projection,'parapet_height_m':rail,
            'dimensions_status':'existing balcony-family estimates, not measured from photograph',
            'identity_source_ids':['PANO-P001-B','PANO-P003-UP'],
            'pane_count_status':'provisional four-light approximation; exact divisions need closeup',
            'no_duplicate_back_window':True}
