# From a distance field to a light mesh that is shaded like a fine one.
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../folk']
from core import *
from pack import MO
import ctypes
KIND.update(wool=6,knit=7,rib=8,denim=9,serge=10,down=11,zip=12,button=13,hat=14,band=15,eye=16,rubber=17,face=20) # numbers of the paints in people.js
from skimage.measure import marching_cubes
def polygon(f,lo,hi,h,pad=3): # f: places -> distance. A coarse look first, then only the cells near the skin
    lo=np.asarray(lo,float); hi=np.asarray(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1; k=4; m=n//k+2; ax=[lo[i]+np.arange(m[i])*h*k for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); D=f(G).reshape(m); near=np.abs(D)<h*k*3.4
    v=np.full(n,1.,'f4'); up=np.repeat(np.repeat(np.repeat(D,k,0),k,1),k,2)[:n[0],:n[1],:n[2]]; v[:]=np.sign(up)*h*4; mask=np.repeat(np.repeat(np.repeat(near,k,0),k,1),k,2)
    from scipy.ndimage import binary_dilation
    mask=np.roll(np.repeat(np.repeat(np.repeat(binary_dilation(near),k,0),k,1),k,2),0)[:n[0],:n[1],:n[2]]; I=np.argwhere(mask); 
    for i in range(0,len(I),4000000): J_=I[i:i+4000000]; v[J_[:,0],J_[:,1],J_[:,2]]=f(lo+J_*h)
    V,F,_,_=marching_cubes(v,0.); return lo+V*h,F[:,::-1].astype(int)
def meshopt_simplify(V,F,X,tris,err,lock=None):
    P=V.astype('f4').copy(); ix=F.ravel().astype(np.uint32); out=np.zeros_like(ix); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); X=np.ascontiguousarray(X,'f4'); w=np.ones(X.shape[1],'f4'); z=ctypes.c_size_t; e=ctypes.c_float(0); fn=MO.meshopt_simplifyWithAttributes; fn.restype=z; ext=float((V.max(0)-V.min(0)).max()); L=np.asarray(lock,np.uint8).copy() if lock is not None else None
    n=fn(p(out),p(ix),z(len(ix)),p(P),z(len(P)),z(12),p(X),z(X.shape[1]*4),p(w),z(X.shape[1]),p(L) if L is not None else None,z(int(tris)*3),ctypes.c_float(err/ext),ctypes.c_uint(0),ctypes.byref(e)); return out[:n].reshape(-1,3).astype(int),e.value*ext
def light(V,F,N,tris,wn=.012,extra=None,err=.02,lock=None): # attributes count as metres
    X=N*wn if extra is None else np.concatenate([N*wn,extra],1); T=F
    for k in (1,3,9): 
        T,e=meshopt_simplify(V,F,X,tris,err*k,lock)
        if len(T)<=tris*1.1: break
    u,i=np.unique(T,return_inverse=True); return u,i.reshape(-1,3)
