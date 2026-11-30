"""Projective image registration; no camera/metric calibration claims."""
import numpy as np

def points(value):
    p=np.asarray(value,dtype=float)
    if p.ndim!=2 or p.shape[1]!=2 or not np.all(np.isfinite(p)):
        raise ValueError('Finite Nx2 coordinates required')
    return p

def project(H,value):
    p=points(value);H=np.asarray(H,dtype=float)
    if H.shape!=(3,3) or not np.all(np.isfinite(H)):
        raise ValueError('Finite3x3 homography required')
    q=np.c_[p,np.ones(len(p))]@H.T
    if np.any(np.abs(q[:,2])<1e-12):raise ValueError('Point projects to infinity')
    return q[:,:2]/q[:,2:]

def normalize(value):
    p=points(value)
    if len(p)<4:raise ValueError('At least4 points required')
    centre=p.mean(axis=0);spread=np.mean(np.linalg.norm(p-centre,axis=1))
    if spread<1e-12 or np.linalg.matrix_rank(p-centre)<2:
        raise ValueError('Coincident or collinear controls')
    scale=np.sqrt(2)/spread
    T=np.array([[scale,0,-scale*centre[0]],[0,scale,-scale*centre[1]],[0,0,1.]])
    return project(T,p),T

def fit(source,target):
    a=points(source);b=points(target)
    if len(a)!=len(b):raise ValueError('Correspondence counts differ')
    a,Ta=normalize(a);b,Tb=normalize(b);rows=[]
    for (x,y),(u,v) in zip(a,b):
        rows.extend([[-x,-y,-1,0,0,0,u*x,u*y,u],[0,0,0,-x,-y,-1,v*x,v*y,v]])
    A=np.asarray(rows)
    if np.linalg.matrix_rank(A)<8:raise ValueError('Insufficient independent control constraints')
    _,_,V=np.linalg.svd(A);H=np.linalg.inv(Tb)@V[-1].reshape(3,3)@Ta
    scale=H[2,2] if abs(H[2,2])>1e-12 else np.linalg.norm(H)
    return H/scale

def local_jacobian(H,p):
    H=np.asarray(H);x,y=p;den=H[2]@[x,y,1.];q=H@np.array([x,y,1.]);
    if abs(den)<1e-12:raise ValueError('Point projects to infinity')
    return np.array([[(H[i,j]*den-q[i]*H[2,j])/den**2 for j in range(2)] for i in range(2)])
