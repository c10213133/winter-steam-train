# Pieces -> people.json. Every number is one character: the vertices are welded, the triangles sorted for the vertex cache, the vertices numbered by first use,
# then every channel is stored as differences; the web server's gzip does the rest.
from core import *
import ctypes, json, gzip
def meshopt():
    try: import importlib.util,os; d=os.path.dirname(importlib.util.find_spec('bpy').origin); return ctypes.CDLL(d+'/lib/libmeshoptimizer.so')
    except Exception: return None
MO=meshopt()
def text(v): o=np.asarray(v,np.int64).ravel()+35; o[o>=92]+=1; assert o.min(initial=35)>=35 and o.max(initial=0)<0xD800; return o.astype('<u2').tobytes().decode('utf-16-le')
def zig(d,m): d=(d+m//2)%m-m//2; return np.where(d>=0,2*d,-2*d-1)
PM=16384
def octa(n):
    n=np.nan_to_num(n); n=np.where(np.linalg.norm(n,axis=1,keepdims=True)<.1,A(0,1,0),n)
    n=n/np.abs(n).sum(1,keepdims=True); x,y=n[:,0],n[:,1]; sx=np.where(x>=0,1,-1); sy=np.where(y>=0,1,-1); q=n[:,2]<0; return np.stack([np.where(q,(1-np.abs(y))*sx,x),np.where(q,(1-np.abs(x))*sy,y)],1)
CH=[PM]*3+[256]*2+[256]*3+[256]*1+[4096]*2+[256]+[64]*2   # place 0.2 mm, normal, paint, slot*32+kind, cloth mm, joints, weight, blink
def channels(M):
    p=np.rint((M.V+A(1.4,1.25,1.4))/2e-4).astype(int); assert p.min()>=0 and p.max()<PM,(M.V.min(0),M.V.max(0)); n=np.clip(np.rint(octa(M.N)*127)+127,0,254).astype(int); c=np.clip(np.rint(np.clip(M.C,0,1.6)/1.6*255),0,255).astype(int); u=np.rint(M.U*1000).astype(int)%4096
    a=M.B[:,0].astype(int); b=M.B[:,1].astype(int); w=np.rint(M.B[:,2]*63).astype(int); a,b,w=np.where(w==63,b,a),np.where(w==63,a,b),np.where(w==63,0,w); b=np.where(w==0,a,b); return np.concatenate([p,n,c,(M.S*32+M.K)[:,None],u,(a*16+b)[:,None],w[:,None],np.rint(np.clip(M.L,0,1)*63).astype(int)[:,None]],1)
def pack(M):
    V,inv=np.unique(channels(M),axis=0,return_inverse=True); t=inv.ravel()[M.F]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; ix=t.ravel().astype(np.uint32)
    if MO: d=np.zeros_like(ix); MO.meshopt_optimizeVertexCache(d.ctypes.data_as(ctypes.c_void_p),ix.ctypes.data_as(ctypes.c_void_p),ctypes.c_size_t(len(ix)),ctypes.c_size_t(len(V))); ix=d
    u,first=np.unique(ix,return_index=True); order=u[np.argsort(first)]; new=np.zeros(len(V),np.int64); new[order]=np.arange(len(order)); ix=new[ix]; V=V[order]; high=np.maximum.accumulate(np.concatenate([[-1],ix[:-1]]))+1
    return [len(V),len(ix)],text(high-ix)+''.join(text(zig(np.diff(V[:,k],prepend=0),CH[k])) for k in range(V.shape[1]))
def simplify(M,tris,err=.02,wn=.35,wc=.6): # fewer triangles where nobody misses them: corners are only left out, never moved, so paint, joints and pattern stay
    if len(M.F)<=tris or not MO: return M
    c=channels(M); _,f,i=np.unique(c,axis=0,return_index=True,return_inverse=True); F=i.ravel()[M.F]; V=M.V[f]; X=np.concatenate([M.N[f]*wn,M.C[f]*wc,(np.eye(16)[M.B[f,0].astype(int)]*(1-M.B[f,2:3])+np.eye(16)[M.B[f,1].astype(int)]*M.B[f,2:3])[:,[1,2,3,4,5,6,7,8,9,10]]*.25],1).astype('f4'); P=V.astype('f4'); ix=F.ravel().astype(np.uint32); out=np.zeros_like(ix); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); w=np.ones(X.shape[1],'f4'); z=ctypes.c_size_t; e=ctypes.c_float(0); fn=MO.meshopt_simplifyWithAttributes; fn.restype=z; ext=float((V.max(0)-V.min(0)).max())
    n=fn(p(out),p(ix),z(len(ix)),p(P),z(len(P)),z(12),p(X),z(X.shape[1]*4),p(w),z(X.shape[1]),None,z(int(tris)*3),ctypes.c_float(err/ext),ctypes.c_uint(0),ctypes.byref(e)); t=out[:n].reshape(-1,3); m=M.copy()
    for k in 'VNCSKUBL': setattr(m,k,getattr(M,k)[f])
    m.F=t.astype(int); return drop(m,np.ones(len(t),bool))
def write(path,pieces,meta): # pieces: name -> [near, usual, far]; the near ones go into a file of their own
    for f,a,b,m in((path,1,3,meta),(path.replace('.json','_near.json'),0,1,{})):
        idx={}; data=[]
        for n,Ls in pieces.items():
            idx[n]=[]
            for M in Ls[a:b]: h,t=pack(M); idx[n].append(h); data.append(t)
        s=json.dumps({**m,'first':a,'pieces':idx,'data':''.join(data)},ensure_ascii=False,separators=(',',':')).encode(); open(f,'wb').write(s); print(f,len(s),'bytes,',len(gzip.compress(s,6)),'on the wire,',len(pieces),'pieces')
