"""Explicit exterior balcony door/window block. Caller supplies source-specific dimensions."""
from mathutils import Vector

def build_balcony_access(obox,origin,u,n,spec):
    required=['door_width','door_height','window_width','window_height','door_side']
    if any(k not in spec for k in required):raise ValueError('Explicit balcony access specification required')
    if spec['door_side'] not in ['left','right']:raise ValueError('Door side must be left or right')
    if any(spec[k]<=0 for k in required[:-1]):raise ValueError('Dimensions must be positive')
    if spec['window_height']>spec['door_height']:raise ValueError('Window height exceeds door height')
    p=Vector(origin);up=Vector((0,0,1));dw=spec['door_width'];ww=spec['window_width'];dh=spec['door_height'];wh=spec['window_height'];sign=-1 if spec['door_side']=='left' else 1
    door=p+u*sign*ww/2+up*dh/2;window=p-u*sign*dw/2+up*(dh-wh/2)
    def frame(c,w,h):
        obox('Recess',c,u,n,w+.12,.07,h+.12)
        obox('Glass',c+n*.055,u,n,w,.035,h)
        for dx in [-w/2,w/2]:obox('Frame white',c+u*dx+n*.10,u,n,.045,.08,h+.06)
        for dz in [-h/2,h/2]:obox('Frame white',c+up*dz+n*.10,u,n,w+.08,.08,.045)
    frame(door,dw,dh);frame(window,ww,wh)
    # Provisional opaque lower leaf and handle; do not claim source-specific paneling.
    panel=spec.get('lower_panel_height',.55)
    obox('Frame white',p+u*sign*ww/2+up*panel/2+n*.08,u,n,dw-.08,.035,panel)
    obox('Metal',door-u*sign*(dw/2-.10)+up*(1.0-dh/2)+n*.16,u,n,.025,.04,.14)
    obox('Frame',window-up*(wh/2+.055)+n*.14,u,n,ww+.18,.26,.055)
    return {'kind':'balcony_access','door_side':spec['door_side'],'door_width':dw,'window_width':ww,'door_height':dh,'window_height':wh,'limits':'Frame layout and panel/handle are provisional; source placement and wall opening must be verified separately'}
