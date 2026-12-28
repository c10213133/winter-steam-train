# The heads of the cast: mesh in three versions and a painted tile of the skin for each. python3 heads.py [name ...] makes a picture of the light meshes.
from mesh import *
from skull import *
import cast_faces as cf
TILE=512; PH0,PH1=-1.10,.92; US=1.30/1.2
def uvs(V): r=np.linalg.norm(V,axis=1); th=np.arctan2(V[:,0],V[:,2]); ph=np.arcsin(np.clip(V[:,1]/np.maximum(r,1e-6),-1,1)); return .5+.5*np.tanh(US*th)/np.tanh(US*pi),1-np.clip((ph-PH0)/(PH1-PH0),0,1)
def tile(P,q,n=TILE): # paints the skin, seen from the middle of the head; row 0 is the top
    j,i=np.mgrid[0:n,0:n]; u=((i+.5)/n).ravel(); v=1-((j+.5)/n).ravel(); th=np.arctanh(np.clip((u-.5)*2*np.tanh(US*pi),-.9999999,.9999999))/US; th=np.clip(th,-pi,pi); ph=PH0+(PH1-PH0)*v; d=np.stack([np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)],-1); Q=P.copy(); Q[IX['lid']]=0
    T=trace(d*.17,-d,Q,.17); p=d*.17-d*np.maximum(T,0)[:,None]; N=grads(p,Q,.0003); C=cf.paint(p,N,P,q); ax=np.abs(p[:,0])
    U,yy,yu,yl=cf.lid(P,ax,p[:,1]); ew=P[IX['ew']]; inn=cf.S(-.0002,.0004,np.minimum(yu-yy,yy-yl))*(np.abs((ax-P[IX['ex']])/ew)<1)*(p[:,2]>.05); r=np.hypot(ax-P[IX['ex']],yy); w=np.array([.56,.52,.49]); ir=cf.hx(q.get('iris',cf.PAINT['iris'])); e=np.where((r<.0024)[:,None],.008,np.where((r<.0061)[:,None],ir*(1-.6*cf.S(.0050,.0061,r))[:,None],w)); e=e*(1-.55*cf.S(.0035,.0,yu-yy))[:,None]
    C=C*(1-inn[:,None])+e*inn[:,None]; a=hollow(p,N,Q,.010); C=C*(1-.12*a[:,None]*np.array([.8,1.,1.1])); return C.reshape(n,n,3)
def ball(P,s,n,m): # the ball of the eye; its paint is drawn by the game around the axis of the look
    c=np.array([s*P[IX['ex']],P[IX['ey']],P[IX['ez']]]); R=.0119; V=[c+np.array([0,0,R])]; F=[]; U=[(0,0)]
    for j in range(1,m+1):
        a=j/m*1.25
        for i in range(n): b=i/n*2*pi; q=np.array([math.cos(b)*math.sin(a),math.sin(b)*math.sin(a),math.cos(a)]); V.append(c+q*R); U.append((q[0]*R*1000,q[1]*R*1000))
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]
    for j in range(1,m):
        for i in range(n): a=1+(j-1)*n+i; b=1+(j-1)*n+(i+1)%n; F+=[(a,a+n,b+n),(a,b+n,b)]
    V=np.array(V); return Mesh(V,F,nrm(V-c),C=(1,1,1),S='none',K='eye',U=np.array(U)*.02,B=('head',))
def lashes(P,s,n): # a thin dark edge that stands out from the upper lid
    ex,ew=P[IX['ex']],P[IX['ew']]; u=np.linspace(-.80,1.04,n); a=1-np.clip(u,-1,1)**2; x=ex+u*ew; y=P[IX['ey']]+P[IX['tilt']]*(x-ex)+P[IX['eu']]*a**.62*(1-.16*np.clip(u,-1,1)); R=.0140; z=P[IX['ez']]+np.sqrt(np.maximum(R*R-(x-ex)**2-(y-P[IX['ey']])**2,1e-6)); q=np.stack([x,y+.0002,z-.0004],1); out=nrm(np.stack([(x-ex)*28+.10,0*x+.42,0*x+1],1)); L=(.0012+.0024*cf.S(-.9,.8,u))*cf.S(1.06,.9,u); t=q+out*L[:,None]; V=np.vstack([q,t]); F=[k for i in range(n-1) for k in((i,i+1,n+i+1),(i,n+i+1,n+i))]; N=np.tile(nrm(np.array([0,.6,1.])),(2*n,1)); M=Mesh(V,F,N,C=(.020,.014,.012),S='none',K='plain',B=('head',)); M.L=np.tile(eyeopen(P,u),2); 
    if s<0: M.V[:,0]*=-1; M.F=M.F[:,::-1]
    return M
def eyeopen(P,u): a=1-np.clip(u,-1,1)**2; t=P[IX['eu']]*a**.62*(1-.16*np.clip(u,-1,1))+P[IX['el']]*a**.80*(1+.22*np.clip(u,-1,1)); return np.clip(t/(P[IX['eu']]+P[IX['el']]),0,1)
def teeth(P):
    mw,my,mz=P[IX['mw']],P[IX['my']],P[IX['mz']]; u=np.linspace(-.62,.62,9); x=u*mw; z=mz-.0128-.0165*u*u*(mw/.0235)**2; V=np.vstack([np.stack([x,0*x+my+.0034,z],1),np.stack([x,0*x+my-.0026,z],1)]); n=9; F=[k for i in range(n-1) for k in((i,n+i,n+i+1),(i,n+i+1,i+1))]; return Mesh(V,F,np.tile(A(0,.1,1),(18,1)),C=(.80,.76,.70),S='none',K='plain',B=('head',))
_c={}
def fine(name,shutup): # the fine mesh, once
    if (name,shutup) not in _c:
        P=params(**cf.HEADS[name]); 
        if shutup: P[IX['lid']]=0
        f=lambda V:manyw(V,P) if not shutup else many(V,P); hs=.00125 if shutup else .00085; V,F=polygon(f,(-.105,-.152,-.112),(.105,.128,.122),hs)
        for _ in range(3): 
            e=2e-4; g=np.stack([f(V+A(*d))-f(V-A(*d)) for d in((e,0,0),(0,e,0),(0,0,e))],-1); l=np.linalg.norm(g,axis=1)/(2*e); d=f(V); V=V-nrm(g)*np.clip(d/np.maximum(l,.5),-.0005,.0005)[:,None]
        W=np.zeros(len(V)); 
        if not shutup: O=V; V,W=shutall(V,P)
        _c[name,shutup]=(P,V,F,W)
    return _c[name,shutup]
def head_mesh(name,L):
    P,V,F,W=fine(name,L>0); q=cf.LOOK[name]; N=grads(V,P,.0004); ax=np.abs(V[:,0]); y,z=V[:,1],V[:,2]
    mw=P[IX['mw']]; ym=P[IX['my']]+P[IX['smile']]*.9*(ax/mw)**2; inner=(L==0)&(N[:,2]<.35)&(np.abs(y-ym)<.0012)&(ax<mw)&(z>P[IX['mz']]-.0142-.0165*(ax/.0235)**2)&(z<P[IX['mz']]-.0062-.0165*(ax/.0235)**2)
    face=(z>.02)&(y<.045)&(y>-.105); imp=np.where(face,1.,.30); eye=np.exp(-((ax-P[IX['ex']])/.018)**4-((y-.001)/.011)**4)*(z>.04); lp=np.exp(-(ax/.028)**4-((y-P[IX['my']])/.013)**4)*(z>.05); no=np.exp(-(ax/.02)**4-((y-P[IX['nl']])/.014)**4)*(z>.06); earz=(ax>.066)&(y>-.05)&(y<.025); top=(y>.052)|((z<-.03)&(y>-.06)); imp=np.where(earz,.45,imp)+eye*1.5+lp*1.0+no*.8; imp=np.where(top,.10,imp)
    if L==2: imp=np.ones(len(V))*.5
    keep=~((y<-.146)); f=F[keep[F].any(1)]; bud=(2300,560,96)[L]; ws=(.0050,.0060,.010)[L]; X=np.concatenate([W[:,None]*.003,inner[:,None]*.004],1) if L==0 else np.zeros((len(V),1)); u_,T=light(V,f,N*imp[:,None],bud,ws,X,.004)
    V,N,W,inner=V[u_],N[u_],W[u_],inner[u_]; ax=np.abs(V[:,0]); y,z=V[:,1],V[:,2]; ao=hollow(V,N,P,.030); C=1-.30*ao[:,None]*A(.85,1.,1.08); C=np.where(inner[:,None],A(.16,.05,.05),C)
    # a deep shade under the chin
    M=Mesh(V,T,N,C=C,S='none',K='face',B=('head',)); w=cf.S(-.088,-.135,y)*cf.S(.075,.045,z+.35*(y+.1)); M.B[:,1]=J['torso']; M.B[:,2]=w
    M.L=W*.5; e=(np.hypot(ax-P[IX['ex']],y)<.022)&(z>.045)
    if L==0 and e.any(): U,yy,yu,yl=cf.lid(P,ax,y); ew=(ax-P[IX['ex']])/P[IX['ew']]; k=cf.S(.0105,.0010,yy-yu)*(yy>.4*yu+.6*yl)*cf.S(1.35,.95,np.abs(ew)); M.L=np.where(e,k*np.maximum(eyeopen(P,ew),0),M.L)
    u,v=uvs(V); M.T=np.stack([u,v],1); M.nm=name
    # the seam at the back
    t=M.T[M.F,0]; bad=(t.max(1)-t.min(1))>.5; 
    if bad.any():
        low=M.F[bad]; lo=np.unique(low[M.T[low,0]<.5]); mp=dict(zip(lo,range(len(M.V),len(M.V)+len(lo)))); Tn=M.T[lo].copy(); Tn[:,0]=1.
        for k in 'VNCSKUBLT': setattr(M,k,np.concatenate([getattr(M,k),getattr(M,k)[lo] if k!='T' else Tn]))
        for i in np.nonzero(bad)[0]: M.F[i]=[mp.get(x,x) for x in M.F[i]]
    L_=[M]
    if L==0:
        for s in(1,-1): L_+=[ball(P,s,10,4),lashes(P,s,8)]
        L_.append(teeth(P))
    for m in L_:
        if not hasattr(m,'T'): m.T=np.zeros((len(m.V),2))
    o=join(L_); o.T=np.concatenate([m.T for m in L_]); return o
if __name__=='__main__':
    import time
    for n in sys.argv[1:]:
        t=time.time(); Ms=[head_mesh(n,L) for L in(0,1,2)]; print(n,[len(m.F) for m in Ms],[len(m.V) for m in Ms],round(time.time()-t,1))
