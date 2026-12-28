# People kit, part 1: meshes with paint, sculpting with distance fields, and a quick preview.
# Space: metres, y up, the person looks along +z, its left hand is on +x (the game's own axes).
# Paint is written as the eye sees it (0..1); the packer turns it into linear light. Slots 1..6 multiply it with a colour of the person.
import math, copy, numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
pi=math.pi
SLOT=dict(none=0,shirt=1,pants=2,skin=3,hair=4,accent=5,trim=6)
KIND=dict(plain=0,skin=1,hair=2,cloth=3,leather=4,metal=5,check=6,stripe=7,elephant=8,batik=9,silk=10,denim=11,straw=12,knit=13,floral=14,gild=15,eye=16,rubber=17,pinstripe=18,dots=19,face=20,hem=21,belt=22,apron=23,button=24,aprond=25)
J=dict(hips=0,torso=1,head=2,armL=3,foreL=4,handL=5,armR=6,foreR=7,handR=8,legL=9,shinL=10,legR=11,shinR=12,footL=13,footR=14)
_SW={3:6,4:7,5:8,6:3,7:4,8:5,9:11,10:12,11:9,12:10,13:14,14:13}
def A(*a): return np.array(a,float)
def hexc(h): h=h.lstrip('#'); return A(*[int(h[i:i+2],16)/255 for i in(0,2,4)])
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t
def nrm(v): return v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def gau(p,c,r): return np.exp(-(((p-A(*c))/r)**2).sum(-1))
_rng=np.random.default_rng(5); _P=_rng.permutation(256); _P=np.concatenate([_P,_P]); _G=_rng.random(512)
def noise(p):  # smooth value noise, 0..1
    p=np.asarray(p,float); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); i&=255
    h=lambda a,b,c:_G[_P[_P[_P[(i[...,0]+a)&255]+((i[...,1]+b)&255)]+((i[...,2]+c)&255)]]
    x,y,z=f[...,0],f[...,1],f[...,2]; L=lambda a,b,t:a+(b-a)*t
    return L(L(L(h(0,0,0),h(1,0,0),x),L(h(0,1,0),h(1,1,0),x),y),L(L(h(0,0,1),h(1,0,1),x),L(h(0,1,1),h(1,1,1),x),y),z)

class Mesh:
    # V points, N normals, F triangles, C paint, S slot, K kind, U place on the cloth in metres, B two joints + weight of the second, L blink
    def __init__(s,V,F,N=None,C=(1,1,1),S='none',K='plain',U=None,B=('torso',),L=None):
        s.V=np.asarray(V,float).reshape(-1,3); s.F=np.asarray(F,int).reshape(-1,3); n=len(s.V)
        s.N=normals(s.V,s.F) if N is None else np.asarray(N,float)
        s.C=np.broadcast_to(np.asarray(C,float),(n,3)).copy(); s.S=np.broadcast_to(np.asarray(SLOT[S] if isinstance(S,str) else S,int),(n,)).copy()
        s.K=np.broadcast_to(np.asarray(KIND[K] if isinstance(K,str) else K,int),(n,)).copy(); s.U=np.zeros((n,2)) if U is None else np.asarray(U,float)
        s.L=np.zeros(n) if L is None else np.asarray(L,float); s.B=np.zeros((n,3)); s.bind(*B)
    def bind(s,a,b=None,w=None):
        s.B[:,0]=J[a]; s.B[:,1]=J[b if b else a]; s.B[:,2]=0 if w is None else np.clip(w,0,1); return s
    def copy(s): return copy.deepcopy(s)
    def move(s,*d): s.V=s.V+A(*d); return s
    def turn(s,R): s.V=s.V@R.T; s.N=s.N@R.T; return s
    def scale(s,k): k=np.broadcast_to(np.asarray(k,float),3); s.V=s.V*k; s.N=nrm(s.N/k); return s
    def mirror(s):
        m=s.copy(); m.V[:,0]*=-1; m.N[:,0]*=-1; m.F=m.F[:,::-1].copy()
        for c in(0,1): m.B[:,c]=[_SW.get(int(x),int(x)) for x in m.B[:,c]]
        return m
    def paint(s,f): s.C=np.clip(s.C*f,0,1.6); return s
def normals(V,F):
    n=np.zeros_like(V); f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for i in range(3): np.add.at(n,F[:,i],f)
    return nrm(n)
def join(L):
    L=[m for m in L if m is not None and len(m.F)]; r=L[0].copy(); o=0; F=[]
    for m in L: F.append(m.F+o); o+=len(m.V)
    for k in 'VNCSKUBL': setattr(r,k,np.concatenate([getattr(m,k) for m in L]))
    r.F=np.concatenate(F); return r
def rot(x=0,y=0,z=0):
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[cy*cz,cz*sx*sy-cx*sz,sx*sz+cx*cz*sy],[cy*sz,cx*cz+sx*sy*sz,cx*sy*sz-cz*sx],[-sy,cy*sx,cx*cy]])
def facing(M,each=False):  # triangles turned to agree with their normals: the whole piece at once (its triangles are wound alike), or each on its own
    f=np.cross(M.V[M.F[:,1]]-M.V[M.F[:,0]],M.V[M.F[:,2]]-M.V[M.F[:,0]]); d=(f*M.N[M.F].sum(1)).sum(1)
    if each: M.F[d<0]=M.F[d<0][:,::-1]
    elif d.sum()<0: M.F=M.F[:,::-1].copy()
    return M
def drop(M,keep):  # keep: True for the triangles that stay
    M.F=M.F[keep]; u,i=np.unique(M.F,return_inverse=True); M.F=i.reshape(-1,3)
    for k in 'VNCSKUBL': setattr(M,k,getattr(M,k)[u])
    return M

# ---- distance fields ----
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r,R=None):
    q=p-A(*c); r=A(*r)
    if R is not None: q=q@R
    k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
def cap(p,a,b,ra,rb=None):
    a=A(*a); b=A(*b); rb=ra if rb is None else rb; d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def grad(f,p,e=4e-4): return nrm(np.stack([f(p+A(*d))-f(p-A(*d)) for d in((e,0,0),(0,e,0),(0,0,e))],-1))
def march(f,o,d,far=.3,it=70):  # from far outside back along d towards o
    t=np.full(len(o),far)
    for _ in range(it): t=np.clip(t-f(o+d*t[:,None])*.8,0,far)
    return o+d*t[:,None]
def snap(f,p,it=6):
    for _ in range(it): p=p-grad(f,p)*f(p)[:,None]*.9
    return p

# ---- surfaces from a function ----
def grid(P,us,vs,closed=False,e=1e-3,out=None,**kw):
    # P(u,v) -> points. Normals come from the function itself, so a coarse mesh is still shaded like a fine one. out: a point (or function of v) inside
    us=np.asarray(us,float); vs=np.asarray(vs,float); us=np.append(us,us[0]+1.) if closed else us; nu,nv=len(us),len(vs); U,V=[x.ravel() for x in np.meshgrid(us,vs)]
    p=P(U,V); du=P(U+e,V)-P(U-e,V) if closed else P(np.minimum(U+e,us[-1]),V)-P(np.maximum(U-e,us[0]),V); dv=P(U,np.minimum(V+e,vs[-1]))-P(U,np.maximum(V-e,vs[0])); n=nrm(np.cross(du,dv)); F=[]
    for j in range(nv-1):
        for i in range(nu-1):
            a=j*nu+i; b=j*nu+i+1; c=a+nu; d=b+nu; F+=[(a,b,d),(a,d,c)]
    F=np.array(F); f=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]]); F=F[np.linalg.norm(f,axis=1)>1e-11]
    bad=np.linalg.norm(n,axis=1)<.5
    if bad.any(): n[bad]=normals(p,F)[bad]
    if out is not None:
        c=out(V) if callable(out) else A(*out)
        if ((p-c)*n).sum()<0: n=-n
    if closed: # both sides of the seam share place and normal
        p=p.copy(); k=np.arange(nv)*nu; p[k+nu-1]=p[k]; n[k+nu-1]=n[k]
    M=Mesh(p,F,n,**kw); M.u=U; M.v=V; return facing(M)
def spline(P):  # smooth function 0..1 through the points
    P=np.asarray(P,float); n=len(P); d=np.concatenate([[0],np.cumsum(np.maximum(1e-6,np.linalg.norm(np.diff(P.reshape(n,-1),axis=0),axis=1)))]); d/=d[-1]
    return CubicSpline(d,P,bc_type='natural') if n>2 else (lambda t:P[0]+(P[-1]-P[0])*np.asarray(t,float)[...,None])
def pch(x,y): f=PchipInterpolator(np.asarray(x,float),np.asarray(y,float),axis=0); a,b=x[0],x[-1]; return lambda t:f(np.clip(t,a,b))
def tube(path,rad,n=8,m=8,up=(0,0,1),caps=(1,1),ts=None,**kw):
    # path: points or function 0..1; rad: number or function(t) -> r or (across, along up)
    f=path if callable(path) else spline(path); ts=np.linspace(0,1,m+1) if ts is None else ts; up=A(*up)
    def P(u,v):
        c=f(v); t=nrm(f(np.minimum(v+.002,1))-f(np.maximum(v-.002,0))); s=nrm(np.cross(t,up)); q=np.cross(s,t); r=rad(v) if callable(rad) else rad
        rx,ry=(r if isinstance(r,tuple) else (r,r)); a=u*2*pi; return c+s*(np.cos(a)*rx)[:,None]+q*(np.sin(a)*ry)[:,None]
    M=grid(P,np.arange(n)/n,ts,closed=True,out=f,**kw); L=[M]
    for on,v,sgn in((caps[0],0.,-1),(caps[1],1.,1)) if caps else ():
        if not on: continue
        c=f(A(v))[0]; d=nrm(f(A(min(v+.002,1)))-f(A(max(v-.002,0))))[0]*sgn; ring=P(np.arange(n)/n,np.full(n,v))
        if np.linalg.norm(ring-c,axis=1).max()<4e-4: continue
        q=Mesh(np.vstack([ring,c[None]]),[(i,(i+1)%n,n) for i in range(n)],np.tile(d,(n+1,1)),**{k:x for k,x in kw.items() if k!='U'}); q.u=np.append(np.arange(n)/n,0); q.v=np.full(n+1,v); L.append(facing(q))
    M=join(L); M.u=np.concatenate([q.u for q in L]); M.v=np.concatenate([q.v for q in L]); return M
def lathe(prof,n=16,m=None,sx=1,sz=1,smooth=False,**kw):
    P=np.asarray(prof,float); L=np.linspace(0,1,len(P)); f=spline(P) if smooth else (lambda v:np.stack([np.interp(v,L,P[:,0]),np.interp(v,L,P[:,1])],-1))
    def S(u,v): q=f(v); a=u*2*pi; return np.stack([np.sin(a)*q[:,0]*sx,q[:,1],np.cos(a)*q[:,0]*sz],-1)
    return grid(S,np.arange(n)/n,np.linspace(0,1,(m or len(P)-1)+1),closed=True,**kw)
def blob(c,r,n=8,m=5,R=None,**kw):
    def S(u,v): a=u*2*pi; b=(v-.5)*pi; q=np.stack([np.sin(a)*np.cos(b)*r[0],np.sin(b)*r[1],np.cos(a)*np.cos(b)*r[2]],-1); return (q@R.T if R is not None else q)+A(*c)
    return grid(S,np.arange(n)/n,np.linspace(0,1,m+1),closed=True,out=c,**kw)

# ---- soft shade in corners: every triangle is a small disc that takes light from the corners it faces ----
def shade(M,others=(),reach=.16,strength=.62,cool=(.97,1.0,1.05),lift=.003,gain=1.0):
    S=join([M,*others]) if others else M; a,b,c=[S.V[S.F[:,i]] for i in range(3)]; q=(a+b+c)/3; n=np.cross(b-a,c-a); ar=np.linalg.norm(n,axis=1)/2; n=nrm(n); occ=np.zeros(len(M.V))
    for i in range(0,len(M.V),400):
        p=M.V[i:i+400]+M.N[i:i+400]*lift; d=q[None]-p[:,None]; r2=(d*d).sum(-1)+1e-9; r=np.sqrt(r2); d/=r[...,None]; cr=np.clip((d*M.N[i:i+400,None]).sum(-1)-.05,0,1); ce=np.abs((d*n[None]).sum(-1)); up=1+.35*d[...,1]
        w=np.where(r<reach,ar*cr*ce*up/(pi*r2+ar)*(1-r/reach),0); occ[i:i+400]=np.minimum(w,.5).sum(1)
    occ=1-np.exp(-occ*1.5*gain); M.occ=occ; k=1-strength*occ[:,None]*np.where(M.K==KIND['eye'],.3,1)[:,None]; M.C=M.C*k*(A(*cool)**(occ[:,None]*1.5)); return M

# ---- what nobody can see is not kept: cloth under cloth ----
def cull(M,reach=.05,keep=None):
    a,b,c=[M.V[M.F[:,i]] for i in range(3)]; q=(a+b+c)/3; fn=nrm(np.cross(b-a,c-a)); nn=nrm(M.N[M.F].sum(1)); arm=np.isin(M.B[:,0],[3,4,5,6,7,8])[M.F].any(1); O=np.nonzero(~arm)[0]
    from scipy.spatial import cKDTree
    T=cKDTree(q[O]); size=np.max([np.linalg.norm(a-q,axis=1),np.linalg.norm(b-q,axis=1),np.linalg.norm(c-q,axis=1)],0); rmax=min(.11,np.percentile(size[O],99.5)+reach); hid=np.ones(len(M.F),bool); t1=nrm(np.cross(nn,A(.31,.9,.27))); t2=np.cross(nn,t1); e1,e2=b-a,c-a
    near=T.query_ball_point(q,rmax)
    for i in range(len(M.F)):
        if arm[i] or (keep is not None and keep[M.F[i]].any()): hid[i]=False; continue
        k=O[near[i]]; k=k[k!=i]
        if not len(k): hid[i]=False; continue
        o=np.array([q[i],a[i]*.8+q[i]*.2,b[i]*.8+q[i]*.2,c[i]*.8+q[i]*.2])+nn[i]*.0006
        for d in (nn[i],nrm(nn[i]+t1[i]*1.1),nrm(nn[i]-t1[i]*1.1),nrm(nn[i]+t2[i]*1.1),nrm(nn[i]-t2[i]*1.1)):
            f=(fn[k]@d)>.05; K=k[f]
            if not len(K): hid[i]=False; break
            h=np.cross(d,e2[K]); D=(e1[K]*h).sum(1); D=np.where(np.abs(D)<1e-12,1e-12,D); S=o[:,None]-a[K][None]; u=(S*h).sum(-1)/D; Q=np.cross(S,e1[K][None]); v=(Q@d)/D; t=(Q*e2[K]).sum(-1)/D; ok=((u>=-.02)&(v>=-.02)&(u+v<=1.02)&(t>0)&(t<reach*1.6)).any(1)
            if not ok.all(): hid[i]=False; break
    return drop(M,~hid)
# ---- joints: the same two-weight blend the game does in its vertex shader ----
TREE=dict(hips=None,torso='hips',head='torso',armL='torso',foreL='armL',handL='foreL',armR='torso',foreR='armR',handR='foreR',legL='hips',shinL='legL',legR='hips',shinR='legR',footL='shinL',footR='shinR')
def pose(M,joint,ang,hip=(0,0,0)):  # ang: joint -> (x, y, z) turns, as three.js Euler XYZ
    W={}; at=lambda n:A(*joint[n]) if n in joint else A(*joint[n[:-1]+'L'])*A(-1,1,1)
    def eu(x,y,z): return rot(x,0,0)@rot(0,y,0)@rot(0,0,z)
    for n in J:
        p=TREE[n]; R=eu(*ang.get(n,(0,0,0))); o=at(n)
        if p is None: W[n]=(R,o+A(*hip)-R@o)
        else: Rp,tp=W[p]; W[n]=(Rp@R,Rp@(o-R@o)+tp)
    L=list(J); Rs=np.array([W[n][0] for n in L]); ts=np.array([W[n][1] for n in L]); a=M.B[:,0].astype(int); b=M.B[:,1].astype(int); w=M.B[:,2][:,None]; m=M.copy(); f=lambda R,t,v:np.einsum('nij,nj->ni',R,v)+t
    m.V=f(Rs[a],ts[a],M.V)*(1-w)+f(Rs[b],ts[b],M.V)*w; m.N=nrm(np.einsum('nij,nj->ni',Rs[a],M.N)*(1-w)+np.einsum('nij,nj->ni',Rs[b],M.N)*w); return m
IDLE=dict(hips=(0,.05,.03),torso=(.02,-.06,-.045),head=(.03,.10,.03),armL=(.10,0,.07),foreL=(-.38,.0,-.05),armR=(-.12,0,-.10),foreR=(-.75,.15,.10),handR=(-.1,0,0),legL=(-.06,.14,.02),shinL=(.12,0,0),legR=(.03,-.16,-.05),shinR=(.02,0,0))
# ---- quick preview without a browser ----
TINT={1:'#ffffff',2:'#2b3440',3:'#b9794f',4:'#15100e',5:'#c23b2e',6:'#e0b04c'}
def shot(M,size=(420,560),yaw=0.,pitch=0.,centre=(0,1,0),height=1.9,tint=None,face=None,blink=0.,talk=0.,bg=(.60,.56,.52),q=2,key=(-.45,.65,.62)):
    W,H=size[0]*q,size[1]*q; tl=np.ones((7,3))
    for k,v in {**TINT,**(tint or {})}.items(): tl[SLOT[k] if isinstance(k,str) else k]=hexc(v)**2.2
    R=rot(pitch,0,0)@rot(0,yaw,0); p=(M.V-A(*centre))@R.T; n=M.N@R.T; s=H/height; x=p[:,0]*s+W/2; y=H/2-p[:,1]*s; z=p[:,2]; F=M.F
    col=np.clip(M.C,0,2)**2.2*tl[M.S]; img=np.tile((A(*bg)**2.2)[None,None],(H,W,1))*np.linspace(1.25,.75,H)[:,None,None]; zb=np.full((H,W),-1e9); kd=nrm(A(*key)); hv=nrm(kd+A(0,0,1))
    ar=(x[F[:,1]]-x[F[:,0]])*(y[F[:,2]]-y[F[:,0]])-(x[F[:,2]]-x[F[:,0]])*(y[F[:,1]]-y[F[:,0]])
    for f in np.nonzero(ar<-1e-9)[0]:
        i=F[f]; X=x[i]; Y=y[i]; x0,x1=max(0,int(X.min())),min(W-1,int(X.max())+1); y0,y1=max(0,int(Y.min())),min(H-1,int(Y.max())+1)
        if x0>x1 or y0>y1: continue
        gx=np.arange(x0,x1+1)[None]+.5; gy=np.arange(y0,y1+1)[:,None]+.5; a=((X[1]-gx)*(Y[2]-gy)-(X[2]-gx)*(Y[1]-gy))/ar[f]; b=((X[2]-gx)*(Y[0]-gy)-(X[0]-gx)*(Y[2]-gy))/ar[f]; c=1-a-b
        m=(a>=-1e-4)&(b>=-1e-4)&(c>=-1e-4); sy,sx=np.nonzero(m)
        if not len(sy): continue
        w=np.stack([a[m],b[m],c[m]],-1); zz=w@z[i]; sy=sy+y0; sx=sx+x0; k=zz>zb[sy,sx]
        if not k.any(): continue
        w=w[k]; sy=sy[k]; sx=sx[k]; zb[sy,sx]=zz[k]; N=nrm(w@n[i]); C=w@col[i]; d=np.clip(N@kd,0,1)[:,None]; h=N[:,1:2]*.5+.5; rim=np.clip(1-N[:,2:3],0,1)**3; kn=M.K[i[0]]
        if kn==20 and face is not None: from head import paint_face; u=w@M.U[i]*.1; C=paint_face(u[:,0],u[:,1],C.mean(0),tl[4],face,blink,talk)
        if kn in(1,20): d=np.clip((N@kd+.35)/1.35,0,1)[:,None]
        L=C*(d*A(1.9,1.72,1.45)+h*A(.62,.72,.92)+(1-h)*A(.42,.34,.28))+rim*.05*A(.8,.9,1)*h+np.clip(N@hv,0,1)[:,None]**24*(.012+.05*C)
        if kn==KIND['eye']: L=C*(1.3+.6*d)
        img[sy,sx]=L
    img=np.clip(img/(1+img*.22),0,1)**(1/2.2); img=img.reshape(H//q,q,W//q,q,3).mean((1,3)); return (img*255).astype(np.uint8)
def sheet(path,ims,cols=None):
    from PIL import Image
    cols=cols or len(ims); rows=[np.concatenate(ims[i:i+cols]+[np.zeros_like(ims[0])]*max(0,cols-len(ims[i:i+cols])),1) for i in range(0,len(ims),cols)]; Image.fromarray(np.concatenate(rows,0)).save(path)
