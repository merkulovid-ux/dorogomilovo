"""Entrance-five exterior front: source-relative bands, explicit model scale."""
from mathutils import Vector
import math

def build_entry5_front(obox,beam,origin,u,n,spec):
 p=Vector(origin);up=Vector((0,0,1));w=spec['width'];h=spec['height'];f=spec['fractions']
 if w<=0 or h<=0 or any(f[k]<=0 for k in ['white_transom','fixed_header','leaf']):raise ValueError('Invalid entrance dimensions')
 if sum(f.values())>1.001:raise ValueError('Band fractions exceed opening height')
 transom=h*f['white_transom'];header=h*f['fixed_header'];leaf=h*f['leaf'];threshold=h-transom-header-leaf
 if threshold<0:raise ValueError('Negative threshold')
 for side in [-1,1]:
  center=p+u*(side*w/4)+up*(threshold+leaf/2)
  obox('Door',center,u,n,w/2-.012,.10,leaf)
  # Door glazing and lower panel limits are provisional source-shaped details.
  details=spec.get('detail_ratios',{});prefix='left' if side<0 else 'right'
  glass=details.get(prefix+'_glazing',{});panel=details.get(prefix+'_lower_panel',{})
  gx=(glass.get('center_fraction_opening',[.5+side*.25])[0]-.5)*w
  q=p+u*gx+up*(threshold+leaf*glass.get('center_height_fraction_leaf_from_bottom',.73))+n*.065
  gw=w*glass.get('width_fraction_opening',.23);gh=leaf*glass.get('height_fraction_leaf',.40)
  obox('Glass dark',q,u,n,gw,.018,gh)
  for dx in [-gw/2,gw/2]:obox('Brown frame',q+u*dx+n*.015,u,n,.025,.018,gh+.04)
  for dz in [-gh/2,gh/2]:obox('Brown frame',q+up*dz+n*.015,u,n,gw+.04,.018,.025)
  for dx in [-.075,0,.075]:beam('Metal',q+u*dx-up*gh*.47+n*.025,q+u*dx+up*gh*.47+n*.025,.008)
  for k in range(12):
   t=k/12;t2=(k+1)/12
   beam('Metal',q+u*(side*.10*math.sin(t*math.pi))+up*(gh*(-.4+t*.8))+n*.03,q+u*(side*.10*math.sin(t2*math.pi))+up*(gh*(-.4+t2*.8))+n*.03,.008)
  px=(panel.get('center_fraction_opening',[.5+side*.25])[0]-.5)*w
  pw=w*panel.get('width_fraction_opening',gw/w);ph=leaf*panel.get('height_fraction_leaf',.36)
  lower=p+u*px+up*(threshold+leaf*panel.get('center_height_fraction_leaf_from_bottom',.26))+n*.061
  for dx in [-pw/2,pw/2]:obox('Brown frame',lower+u*dx,u,n,.018,.02,ph)
  for dz in [-ph/2,ph/2]:obox('Brown frame',lower+up*dz,u,n,pw,.02,.018)
  obox('Metal',p+u*(side*.055)+up*(threshold+leaf*.50)+n*.095,u,n,.025,.045,.12)
 header_z=threshold+leaf+header/2
 obox('Door',p+up*header_z,u,n,w,.10,header)
 for z in [threshold+leaf,threshold+leaf+header]:obox('Brown frame',p+up*z+n*.065,u,n,w,.02,.024)
 # Blank identity plate: no apartment details/interior information copied.
 obox('Brown frame',p+up*header_z+n*.07,u,n,w*.24,.02,header*.45)
 t=p+up*(h-transom/2)
 obox('Glass pale',t+n*.02,u,n,w-.05,.035,transom-.05)
 for dx in [-w/2,0,w/2]:obox('Frame white',t+u*dx+n*.065,u,n,.045,.07,transom)
 for dz in [-transom/2,transom/2]:obox('Frame white',t+up*dz+n*.065,u,n,w+.04,.07,.045)
 return {'width_prior_m':w,'height_prior_m':h,'leaf_m':leaf,'fixed_header_m':header,'transom_m':transom,'threshold_m':threshold,'source':'REF024 original07','metric_status':'relative_photo_candidate_scaled_by_existing_model_prior','hardware_status':'provisional detail geometry','identity_text':'not copied'}
