"""Image-line directions and bounded endpoint sensitivity, not survey angles."""
import itertools,math
import numpy as np

def angle(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float)
    if a.shape!=(2,) or b.shape!=(2,) or not np.all(np.isfinite([a,b])):raise ValueError('Finite2D endpoints required')
    d=b-a
    if np.linalg.norm(d)<1e-12:raise ValueError('Zero-length edge')
    if d[0]<0:d=-d
    return math.degrees(math.atan2(d[1],d[0]))

def endpoint_interval(a,b,radius):
    a=np.asarray(a,float);b=np.asarray(b,float)
    if not math.isfinite(radius) or radius<0:raise ValueError('Nonnegative finite endpoint radius required')
    if abs(b[0]-a[0])<=2*radius:raise ValueError('Near-vertical or x-ambiguous edge is outside this direction interval')
    values=[angle(a+np.array(da)*radius,b+np.array(db)*radius) for da in itertools.product([-1,1],repeat=2) for db in itertools.product([-1,1],repeat=2)]
    return min(values),max(values)

def vp_direction(vp,at):
    vp=np.asarray(vp,float);at=np.asarray(at,float)
    if vp.shape!=(3,) or not np.all(np.isfinite(vp)):raise ValueError('Finite homogeneous vanishing point required')
    d=vp[:2]-at*vp[2]
    return angle([0,0],d)

def fit_vp(edges,centre,scale):
    if len(edges)<3:raise ValueError('At least3 separately observed edges required')
    T=np.array([[1/scale,0,-centre[0]/scale],[0,1/scale,-centre[1]/scale],[0,0,1.]])
    lines=[]
    for a,b in edges:
        l=np.cross(T@[*a,1],T@[*b,1]);n=np.linalg.norm(l[:2])
        if n<1e-12:raise ValueError('Zero-length edge')
        lines.append(l/n)
    if np.linalg.matrix_rank(lines)<2:raise ValueError('No independent line directions')
    _,singular,V=np.linalg.svd(lines);vp=np.linalg.inv(T)@V[-1]
    return vp/np.linalg.norm(vp),singular.tolist()
