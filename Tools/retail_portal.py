"""Exterior portal composition helper; no default production placement."""
def build_retail_portal(box,w,h,fractions,door_side):
 if w<=0 or h<=0 or len(fractions)!=3 or abs(sum(fractions)-1)>.00001 or min(fractions)<=0:raise ValueError('Invalid portal proportions')
 if door_side not in ['left','right']:raise ValueError('Door side required')
 widths=[w*f for f in fractions];cursor=-w/2;records=[]
 kinds=['doors','panel','display'] if door_side=='left' else ['display','panel','doors']
 for width,kind in zip(widths,kinds):
  x=cursor+width/2;cursor+=width;box('Panel' if kind=='panel' else 'Glass',(x,0,h/2),(width,.025*w,h));records.append({'kind':kind,'width_fraction':width/w,'center_fraction':x/w})
  for xx in [x-width/2,x+width/2]:box('Frame',(xx,-.02*w,h/2),(.012*w,.035*w,h))
  if kind=='doors':
   box('Frame',(x,-.025*w,h/2),(.012*w,.04*w,h))
   for side in [-1,1]:
    box('Metal',(x+side*.045*width,-.05*w,.45*h),(.004*w,.025*w,.25*h))
    for z in [.12,.50,.9]:box('Metal',(x+side*(width/2-.01*w),-.045*w,z*h),(.008*w,.02*w,.055*h))
 for z in [0,h]:box('Frame',(0,-.02*w,z),(w+.02*w,.035*w,.012*w))
 return records
