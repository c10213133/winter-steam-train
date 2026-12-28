# Hair: smooth sheets that run from the crown, a parting or a knot along the skull, hang where the skull ends and stop at the hairline or at the cut.
# The rows of a sheet are the strands, so the pixel program can draw them: fine strands, clumps that catch the light, thinned tips and a soft outline.
# T.x of a corner: 0 full hair .. 1 the last tips (the strands end there one after the other). U: across and along the strands, metres. Space: the head's own.
from mesh import *
from skull import *
import core; from core import smin,ss
PSk=params(ears=.25,eard=.060) # the skull without ears that stick out
_hd=lambda V:many(np.ascontiguousarray(V),PSk); gradn=lambda V,e=.004:grads(np.ascontiguousarray(V),PSk,e)
LA=[0,.35,.62,.85,1.05,1.22,1.42,1.60,1.85,2.4,3.2] # the hairline by the angle from the front; the same line is painted on the skin (people.js: scalp)
def line(a,front=.066,side=0.,nape=-.070): return np.interp(np.abs(a),LA,[front,front-.001,front-.007,front-.020,front-.034,.018+side,.000+side,-.006+side,-.020,nape+.004,nape])
def hairline(V,**k): return V[:,1]-line(np.arctan2(V[:,0],V[:,2]),**k)
def wob(x,seed,n=3): # a soft closed random line, -1..1; x in turns
    r=np.random.default_rng(seed); return sum(np.sin((k*x+r.random())*2*pi)*(.5+.5*r.random()) for k in range(1,n+1))/(n*.62)
def rnd1(x,seed): r=np.random.default_rng(seed).random(4096); i=np.floor(x).astype(int); f=x-i; f=f*f*(3-2*f); return r[i&4095]*(1-f)+r[(i+1)&4095]*f
def walk(p0,d0,stop,smax,hang=False,ds=.004,bend=None,close=0.): # p0,d0: n starts and directions -> places on the skull (n,m,3), normals, length of each
    n=len(p0); q=p0.copy(); q=q-gradn(q)*_hd(q)[:,None]; N=gradn(q); d=nrm(d0-N*(d0*N).sum(1)[:,None]); Q=[q];NN=[N]; m=int(smax/ds); S=np.full(n,smax); done=np.zeros(n,bool); free=np.zeros(n,bool)
    for k in range(1,m+1):
        s=k*ds; w=d if bend is None else d+bend(q,N,s)*ds
        if hang: free|=(N[:,1]<.10)&(d[:,1]<-.3)
        t=nrm(w-N*(w*N).sum(1)[:,None]); h=nrm(d*.80+A(0,-.35,0)+np.stack([-q[:,0],0*q[:,0],-np.minimum(0,q[:,2]+.03)],1)*close); d=np.where(free[:,None],h,t); q=q+d*ds; e=_hd(q); g=gradn(q); fix=np.where(free,np.minimum(0,e-.002),e); q=q-g*fix[:,None]
        r=nrm(np.stack([q[:,0],0*q[:,0],q[:,2]+.015],1)); N=nrm(np.where(free[:,None],N*.75+r*.25,gradn(q))); Q.append(q);NN.append(N); f=stop(q)
        new=(f<0)&~done; b=np.clip(np.where(new,f,0)/np.minimum(-1e-6,np.where(new,f-old,-1.)),0,1) if k>1 else 0*S; S=np.where(new,s-ds*b,S); done|=new; old=f
        if done.all(): break
    return np.array(Q).transpose(1,0,2),np.array(NN).transpose(1,0,2),S,ds
def take(Q,S,ds,u): # row places u (0..1) along each path
    n=len(Q); x=np.clip(S[:,None]*u/ds,0,Q.shape[1]-1.001); i=x.astype(int); f=(x-i)[...,None]; r=np.arange(n)[:,None]; return Q[r,i]*(1-f)+Q[r,i+1]*f
WARP=(0,0) # waves in the strands themselves: height, length
def arcs(c,front=.066,side=0.,nape=-.070,ds=.004): # ways from a knot at c to the hairline, by the shortest arc round the head, so that they never run together in front
    O=A(0,.012,-.010)
    def f(a):
        th=-pi+2*pi*a; th=th-(.74 if c[1]<-.02 else .45)*np.sin(th); y=line(th,front=front,side=side,nape=nape); E=np.stack([np.sin(th)*.075,y,np.cos(th)*.085-.010],1)
        for _ in range(8): d=nrm(E-O); T=trace(np.ascontiguousarray(O+d*.2),np.ascontiguousarray(-d),PSk,.2); E=O+d*(.2-T)[:,None]; E[:,1]=y
        e=nrm(E-O); k=nrm(A(*c)-O); w=np.arccos(np.clip(e@k,-1,1)); u=np.linspace(0,1,64); D_=nrm((np.sin((1-u)[None]*w[:,None])[...,None]*k+np.sin(u[None]*w[:,None])[...,None]*e[:,None])); D_=D_.reshape(-1,3); T=trace(np.ascontiguousarray(O+D_*.2),np.ascontiguousarray(-D_),PSk,.2); P=(O+D_*(.2-T)[:,None]).reshape(len(a),64,3); N=gradn(P.reshape(-1,3),.006).reshape(P.shape); L=np.concatenate([np.zeros((len(a),1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=-1),1)],1); S=L[:,-1]; m=int(S.max()/ds)+3; Q=np.empty((len(a),m,3)); M_=np.empty_like(Q); s=np.arange(m)*ds
        for i in range(len(a)):
            for j in range(3): Q[i,:,j]=np.interp(s,L[i],P[i,:,j]); M_[i,:,j]=np.interp(s,L[i],N[i,:,j])
        return Q,nrm(M_),S,ds
    return f
def lay(starts,stop,thick,cols,rows,smax=.30,hang=False,closed=True,tip=.016,jag=.003,clump=(.0016,26),seed=1,wave=None,bend=None,close=0.,shade=(.80,1.),edge=.012,curve=1.,C=1.,ext=0.,warp=None,rim=1):
    # starts(a)->(places, directions) for a in 0..1; thick(q,u,a)->height over the skull; cols, rows: how many in this version
    K=4 if cols>=24 else 6; M_=4; na=cols*K+(0 if closed else 1); a=np.arange(na)/(cols*K); m=rows*M_+1; u=np.linspace(0,1,m)**curve; u=np.tile(u,(na,1))
    Q,N,S,ds=starts(a) if stop is None else walk(*starts(a),stop,smax,hang,bend=bend,close=close); S=np.maximum(.006,S+ext+jag*(rnd1(a*cols*1.7,seed)-.5)*2+jag*.6*(rnd1(a*cols*4,seed+1)-.5)*2)
    q=take(Q,S,ds,u); n=nrm(take(N,S,ds,u)); s=S[:,None]*u; amp,fr=clump; wo=.35*np.sin(s*22+rnd1(a*9,seed+2)[:,None]*6); x=a[:,None]*fr*(1. if closed else 1.)+wo; r=rnd1(x*2,seed+3); 
    if closed: k=ss(.93,1.,a)[:,None]; r=r*(1-k)+rnd1((a[:,None]-1)*fr+wo,seed+3)*k
    t=thick(q,u,a[:,None])+amp*(r-.45)*2*np.clip(s/.03,0,1)*(1-.55*ss(.8,1,u)); P=q+n*t[...,None]
    if wave is not None: P=P+wave(P,n,s,a[:,None],u)
    if closed: P_=np.concatenate([P[-1:],P,P[:1]],0); da=(P_[2:]-P_[:-2])
    else: da=np.gradient(P,axis=0)
    du=np.gradient(P,axis=1); nn=nrm(np.cross(da,du)); sg=np.sign((nn*n).sum(-1).sum()); nn*=sg; nn[:,0]=nrm(n[:,0]+nn[:,1:3].mean(1)*.5) if not hang else nrm(n[:,0]*.7+nn[:,1]*.6)
    w=np.linalg.norm(np.diff(np.concatenate([P,P[:1]],0) if closed else P,axis=0),axis=-1)[:,int(m*.62)]; ux=np.concatenate([[0],np.cumsum(w)]); 
    ia=np.arange(cols+1)*K; ia_=ia%na if closed else ia; iu=np.arange(rows+1)*M_; V=P[ia_][:,iu]; Nn=nn[ia_][:,iu]; e=ss(S[:,None]-tip,S[:,None],s)[ia_][:,iu]
    if not closed:
        for i in range(rim if cols>24 else 1): e[i]=np.maximum(e[i],.85*(1-i/rim)); e[-1-i]=np.maximum(e[-1-i],.85*(1-i/rim))
    U=np.stack([np.tile(ux[ia][:,None],(1,rows+1)),s[ia_][:,iu]],-1); U[...,0]+=warp[0]*np.sin(U[...,1]/warp[1]*2*pi+3*wob(a[ia_],seed+9,5)[:,None]) if warp else 0; c=np.interp(u,[0,.35,1],[shade[0],1,shade[1]])*(.94+.12*r); c=c[ia_][:,iu]*C; k=rows+1; F=[]
    for i in range(cols):
        for j in range(rows): b=i*k+j; F+=[(b,b+1,b+k+1),(b,b+k+1,b+k)]
    F=np.array(F); f=np.cross(V.reshape(-1,3)[F[:,1]]-V.reshape(-1,3)[F[:,0]],V.reshape(-1,3)[F[:,2]]-V.reshape(-1,3)[F[:,0]]); F=F[np.linalg.norm(f,axis=1)>1e-10]
    M=Mesh(V.reshape(-1,3),F,Nn.reshape(-1,3),C=np.repeat(c.reshape(-1,1),3,1),S='hair',K='hair',U=U.reshape(-1,2),B=('head',)); M=facing(M,True); M.T=np.stack([e.ravel(),0*e.ravel()],1); return M
def knit(L): # joins and keeps T
    L=[m for m in L if m is not None]; M=join(L); M.T=np.concatenate([m.T for m in L]); return M
def ribbons(P,N,w,segs,tip=.5,root=.15,seed=1,C=1.,thin=.30): # single locks; P (n,m,3)
    n,m,_=P.shape; r=np.random.default_rng(seed); ix=np.linspace(0,m-1,segs+1).round().astype(int); t=np.linspace(0,1,segs+1); V=[];Nn=[];U=[];T=[];F=[];Cc=[];o=0; w=np.broadcast_to(w,(n,))
    for i in range(n):
        p=P[i,ix]; tg=nrm(np.gradient(p,axis=0)); nn=N[i,ix]; nn=nrm(nn-tg*(nn*tg).sum(1)[:,None]); sd=np.cross(tg,nn); ww=w[i]*np.interp(t,[0,.15,.7,1],[.5,1,.9,.35])[:,None]*.5; ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); u0=r.random()*1.5; e=np.maximum(ss(1-tip,1,t),(1-ss(0,root,t))*.8 if root else 0*t); v=C*(.90+.2*r.random())
        for x in (-1,1): V.append(p+sd*ww*x); Nn.append(nrm(nn+sd*x*.35)); U.append(np.stack([u0+x*w[i]*.5+0*t,ln],1)); T.append(np.stack([np.maximum(e,thin),0*e],1)); Cc.append(np.full((segs+1,3),v))
        F+=[q for j in range(segs) for q in((o+j,o+j+1,o+j+segs+2),(o+j,o+j+segs+2,o+j+segs+1))]; o+=2*(segs+1)
    M=Mesh(np.concatenate(V),F,np.concatenate(Nn),C=np.concatenate(Cc),S='hair',K='hair',U=np.concatenate(U),B=('head',)); M=facing(M,True); M.T=np.concatenate(T); return M
# ---- where the strands start
def crown(x=.010,z=-.050,a0=0.): # from a whorl at the back of the top
    def f(a): t=(a+a0)*2*pi; d=np.stack([np.sin(t),0*t,np.cos(t)],1); o=np.stack([x+d[:,0]*.004,0*t+.12,z+d[:,2]*.004],1); return o,d
    return f
def parting(px,z0=.050,z1=-.055,lo=0.,hi=1.): # a line on the top; strands leave it to both sides and fan out at its ends
    L=z0-z1; R=.030; per=2*L+2*pi*R
    def f(a):
        s=((lo+(hi-lo)*a)%1)*per; x=0*s; z=0*s; t=0*s; k=s<L; z[k]=(z1+s[k]); t[k]=pi/2; k2=(~k)&(s<L+pi*R); q=(s-L)/R; z[k2]=z0; t[k2]=pi/2-q[k2]; k3=(~k)&(~k2)&(s<2*L+pi*R); z[k3]=z0-(s[k3]-L-pi*R); t[k3]=-pi/2; k4=s>=2*L+pi*R; z[k4]=z1; t[k4]=-pi/2-(s[k4]-2*L-pi*R)/R
        d=np.stack([np.sin(t),0*t,np.cos(t)],1); return np.stack([px+d[:,0]*.0015,0*t+.12,z+d[:,2]*.0015],1),d
    return f
def knot(c): # from where the hair is tied; strands run back from there to the hairline
    c=A(*c); n=gradn(c[None])[0]; u=nrm(np.cross(A(1,0,0),n)); w=np.cross(n,u)
    def f(a): t=a*2*pi; d=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w; return c+d*.006,d
    return f
ang=lambda q:np.arctan2(np.abs(q[...,0]),q[...,2])
def rows_(L,near,mid,far): return (near,mid,far)[L]
def strays(M_starts,stop,n,seed,lift=.004,w=.006,segs=5,smax=.2,hang=True,C=1.05,thick=None,part=.55,bend=None,close=0.): # single locks a little above the rest, so that the outline is not one line
    r=np.random.default_rng(seed); a=(np.arange(n)+r.random(n)*.7)/n; Q,N,S,ds=M_starts(a) if stop is None else walk(*M_starts(a),stop,smax,hang,bend=bend,close=close); S=S*(1-.04*r.random(n)); u0=(1-part)*r.random(n)[:,None]*.8+.05; u=u0+np.linspace(0,1,12)[None]*np.minimum(part,1.02-u0); q=take(Q,S,ds,u); nn=nrm(take(N,S,ds,u)); t=thick(q,u,a[:,None])+lift*(.35+r.random(n)[:,None])*np.sin(np.linspace(.10,.95,12)*pi)[None]; return ribbons(q+nn*t[...,None],nn,w*(.6+.8*r.random(n)),segs,seed=seed,C=C)
# ---- the cuts
def shortcut(L,seed=11,front=.066,side=0.,nape=-.062,top=.022,sides=.0065,quiff=1.,start=None,clump=(.0022,30),n=40,wave=None,fringe=0.,tip=.012,cols=(48,20,10),rows=(9,5,3),thin=0.,puff=.010,messy=0.,jag=.003,z=-.050,warp=None):
    st=start or crown(z=z); stop=lambda q:hairline(q,front=front,side=side,nape=nape)+fringe*np.exp(-(np.arctan2(q[:,0]-.006,q[:,2])/.62)**4)
    def thick(q,u,a): hi=ss(.005,.075,q[...,1]); fr=np.exp(-(ang(q)/.75)**2)*ss(.03,.06,q[...,1]); T=sides+(top-sides)*hi+quiff*.005*fr; e=2+2.2*fr*np.clip(quiff,0,1); return .0010+T*np.maximum(0,1-u**e)**.75
    O=[lay(st,stop,thick,cols[L],rows[L],clump=(clump[0]*(1,.7,0)[L],clump[1]),seed=seed,tip=tip,jag=jag,wave=wave,curve=.80,warp=warp)]
    if L==0 and n: O.append(strays(st,stop,n,seed+5,lift=.0035+messy,w=.0075,hang=False,thick=thick,part=.45))
    return knit(O)
def hanging(L,px=.016,cut=-.095,fringe=.024,seed=2,cols=(52,22,10),rows=(12,6,3),top=.012,wave=None,tip=.030,close=.7,face=.92,puff=.006,n=14,jag=.003,frame=0.,inward=0.,clump=(.0018,34)): # hair that falls: from a parting to the cut
    z0=.050 if fringe else .070; z1=-.055; L_=z0-z1;R_=.030;per=2*L_+2*pi*R_; mid=(L_+pi*R_/2)/per; w=(pi*R_/2*face)/per if fringe or True else 0
    if not fringe: w=pi*R_/2*.62/per
    side=parting(px,lo=mid+w,hi=mid+1-w,z0=z0,z1=z1)
    def stop(q): return q[:,1]-cut+frame*(.050*ss(.0,.05,q[:,2])+.030*ss(-.05,-.09,q[:,2]))
    def thick(q,u,a): return .0030+(.30+.70*ss(0,.13,np.minimum(a,1-a)))*top*np.sin(np.clip(u*3.2+.10,0,1)*pi*.5)*(1-.35*ss(.7,1,u))+puff*np.exp(-((q[...,1]-.075)/.04)**2)+.0165*np.exp(-(np.maximum(0,np.abs(q[...,2]-.002)-.012)/.026)**2-((q[...,1]+.012)/.050)**2)*(np.abs(q[...,0])>.045)
    def bend(q,N,s): # the front locks go round the forehead and not over the eyes
        k=np.exp(-(np.abs(np.arctan2(q[:,0],q[:,2]))/1.05)**4)*ss(.100,.070,q[:,1])*ss(-.10,-.02,q[:,1]); sg=np.where(q[:,0]>=px*.5,1.,-1.); return np.stack([sg*24*k,4*k,(-7. if not fringe else 3.)*k],1)
    wv=wave
    if inward: 
        def wv(P,n_,s,a,u): o=wave(P,n_,s,a,u) if wave else 0*P; return o-n_*(inward*ss(.72,1,u)**1.5)[...,None]
    O=[lay(side,stop,thick,cols[L],rows[L],smax=.46,hang=True,closed=False,clump=(clump[0]*(1,.7,0)[L],clump[1]),seed=seed,tip=tip,jag=jag,wave=wv,bend=bend,close=close,shade=(.72,1.04),curve=.9)]
    if L<2 or not fringe: O.append(shortcut(L,seed=seed+3,start=parting(px,z0=.050,z1=-.055),top=.0052,sides=.0035,quiff=0,n=0,front=.066,side=-.004,cols=(34,14,7),rows=(5,4,1),clump=(.0006,24),tip=.008,jag=.0015))
    if fringe:
        fw=w*1.42; fr=parting(px*.6,lo=mid-fw,hi=mid+fw,z0=.036); fs=lambda q:q[:,1]-fringe-.010*(np.abs(q[:,0])/.05)**2*-1
        O.append(lay(fr,fs,lambda q,u,a:.0050+.0085*np.sin(np.clip(u*1.05+.08,0,1)*pi)**.7,rows_(L,16,7,4),rows_(L,6,3,2),smax=.13,hang=True,closed=False,clump=(.0014*(L<2),14),seed=seed+7,tip=.022,jag=.0015,shade=(.80,1.04),close=0))
    if L==0 and n: O.append(strays(side,stop,n,seed+5,lift=.0035,w=.0045,segs=6,smax=.46,thick=thick,part=.42,bend=bend,close=close))
    return knit(O)
def waves(amp,l,seed): 
    def f(P,n,s,a,u): k=ss(.05,.14,s)*amp; ph=s/l*2*pi+2.2*wob(a,seed,4)+a*9; t=nrm(np.cross(n,A(0,1,0))); return n*(k*.8*np.sin(ph))[...,None]+t*(k*.9*np.cos(ph))[...,None]
    return f
def bob(L): return hanging(L,cut=-.078,fringe=.024,seed=2,inward=.010,top=.012)
def lob(L): return hanging(L,cut=-.120,fringe=.022,seed=9,px=.014,inward=.008,rows=(13,6,3))
def long(L): return hanging(L,cut=-.165,fringe=0,seed=5,px=-.012,rows=(15,7,3),frame=1.)
def wavy(L): return hanging(L,cut=-.150,frame=.7,fringe=0,seed=7,px=.022,wave=waves((.0055,.004,0)[L],.085,3),rows=(18,8,3),top=.014,cols=(50,22,10))
def bun_(L,c,r): # a coil of hair
    n,m=((22,9),(9,5),(5,2))[L]; c=A(*c); ax=nrm(c-A(0,.01,-.03)); u=nrm(np.cross(A(1,0,0),ax)); w=np.cross(ax,u); V=[];N=[];U=[];F=[]
    for i in range(n+1):
        for j in range(m+1): b=j/m*pi*.93; t=i/n*2*pi+b*.9; rr=r*(1+(.05*math.sin(i/n*2*pi*5+b*4) if L==0 else 0)); d=(u*math.cos(t)+w*math.sin(t))*math.sin(b)+ax*math.cos(b)*.80; V.append(c+d*rr); N.append(d); U.append((i/n*2*pi*r*1.0,b*r))
    k=m+1; F=[q for i in range(n) for j in range(m) for q in((i*k+j,i*k+j+1,(i+1)*k+j+1),(i*k+j,(i+1)*k+j+1,(i+1)*k+j))]; M=facing(Mesh(V,F,nrm(np.array(N)),C=(.95,)*3,S='hair',K='hair',U=np.array(U),B=('head',)),True); M.C*=np.interp(M.V@ax-c@ax,[-r,0,r],[.55,.9,1.05])[:,None]; M.T=np.zeros((len(M.V),2)); return M
def tied(L,c=(0,-.028,-.100),r=.027,seed=3,front=.066,cols=(48,20,10),rows=(9,5,3),top=.0095,n=18,low=True):
    st=arcs(c,front=front,side=.006,nape=-.068); stop=None
    def thick(q,u,a): return .0014+(.0050+top*ss(.0,.085,q[...,1]))*np.clip(hairline(q.reshape(-1,3),front=front,side=.006,nape=-.068).reshape(u.shape)/.050,0,1)**.65*np.clip(u*6+.25,0,1)
    O=[lay(st,stop,thick,cols[L],rows[L],smax=.36,clump=(.0011*(L<2),30),seed=seed,tip=.012,shade=(.70,1.),jag=.002)]
    if r: k=nrm(A(*c)-A(0,.012,-.010)); q=A(0,.012,-.010)+k*(.2-trace((A(0,.012,-.010)+k*.2)[None],-k[None],PSk,.2)[0]); O.append(bun_(L,q+k*r*.50,r))
    if L==0 and n: O.append(strays(st,stop,n,seed+5,lift=.003,w=.006,hang=False,thick=thick,part=.5,smax=.36))
    return knit(O)
def tail(L):
    M=tied(L,(0,.030,-.103),r=0,seed=4); n,m=((16,9),(8,5),(5,3))[L]; V=[];N=[];U=[];T=[]
    for i in range(n+1):
        for j in range(m+1):
            a=i/n*2*pi; t=j/m; r=.009+.022*math.sin(min(1,t*1.25+.05)*pi*.80)**.9*(1-.55*max(0,t-.6)/.4); r*=1+(.10*math.sin(a*4+t*3) if L==0 else 0); c=A(.004*math.sin(t*4),.034-.215*t**1.2,-.098-.050*math.sin(min(1,t*1.9)*pi*.5)+.012*t); d=A(math.sin(a),.25*(t<.1),math.cos(a)); V.append(c+d*A(1,1,.85)*r); N.append(d); U.append((a*.022,t*.22)); T.append((float(ss(.72,1.,t)),0))
    k=m+1; F=[q for i in range(n) for j in range(m) for q in((i*k+j,i*k+j+1,(i+1)*k+j+1),(i*k+j,(i+1)*k+j+1,(i+1)*k+j))]; B=facing(Mesh(V,F,nrm(np.array(N)),C=(.95,)*3,S='hair',K='hair',U=np.array(U),B=('head',)),True); B.T=np.array(T); return knit([M,B])
def tails(L): # two short plaits of a child
    M=tied(L,(0,.0,-.103),r=0,seed=29,front=.064,n=12); O=[M]; n,m=((9,10),(6,5),(4,3))[L]
    for s in(1,-1):
        V=[];N=[];U=[];T=[]
        for i in range(n+1):
            for j in range(m+1): a=i/n*2*pi; t=j/m; r=(.0115-.004*t)*(1+(.20*abs(math.sin(t*pi*5)) if L==0 else 0)); c=A(s*(.050+.034*math.sin(t*2.2)),-.022-.140*t,-.062+.055*t); d=A(math.sin(a),0,math.cos(a)); V.append(c+d*r); N.append(d); U.append((a*.011,t*.13)); T.append((float(ss(.85,1.,t)),0))
        k=m+1; F=[q for i in range(n) for j in range(m) for q in((i*k+j,i*k+j+1,(i+1)*k+j+1),(i*k+j,(i+1)*k+j+1,(i+1)*k+j))]; B=facing(Mesh(V,F,nrm(np.array(N)),C=(.95,)*3,S='hair',K='hair',U=np.array(U),B=('head',)),True); B.T=np.array(T); O.append(B)
    return knit(O)
def curls(L,seed=21,n=250,r=.0100,front=.060,top=.024,sides=.016,w=.0125,turns=.95,side=0.,nape=-.066,low=-.030): # a soft round body and on it rings of hair, each one a real curl
    bump=lambda P,n_,s,a,u:n_*(.0030*np.sin(a*2*pi*13+3*np.sin(s*40))*np.sin(s*170+a*30)*(L<2))[...,None]
    M=shortcut(L,seed=seed,front=front,side=side,nape=nape,top=top-.004*(L==0),sides=sides-.004*(L==0),quiff=.4,n=0,warp=(.0065,.040) if L<2 else None,wave=bump if L else None,clump=(.0010,30),tip=.014,cols=(30,22,11),rows=(9,6,3),jag=.004)
    if L: return M
    M.C*=.55; st=lambda q:hairline(q,front=front,side=side-.004,nape=nape); rg=np.random.default_rng(seed); R=roots(n,seed,front=front-.004,side=side,nape=nape); N=gradn(R,.008); hi=ss(.0,.075,R[:,1]); h=.001+(sides+(top-sides)*hi)*.72*ss(-.002,.022,st(R)); t=np.linspace(0,1,15); down=nrm(A(0,-1,0)-N*(N@A(0,-1,0))[:,None]+A(.02,0,.03)); P=[];NN=[]
    for i in range(n):
        ax=nrm(np.cross(N[i],down[i])*rg.choice([-1,1])+N[i]*.55*rg.random()+down[i]*(rg.random()-.5)); e1=nrm(np.cross(ax,N[i])); e2=np.cross(e1,ax); ph=rg.random()*6.28; rr=r*(.75+.55*rg.random()); a=ph+t*turns*2*pi*(.8+.4*rg.random()); k=rr*(1-.35*t); d=np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2; P.append(R[i]+N[i]*(h[i]+rr*.35)+d*k[:,None]+ax*((t-.5)*w*1.1)[:,None]); NN.append(d)
    B=ribbons(np.array(P),np.array(NN),w,6,tip=.45,root=.16,seed=seed); return knit([M,B])
def roots(n,seed=1,**k): # evenly spread over the hair's ground
    r=np.random.default_rng(seed); m=20000; g=(np.arange(m)+.5)/m; ph=np.arccos(1-2*g); th=pi*(1+5**.5)*np.arange(m); d=np.stack([np.sin(ph)*np.cos(th),np.cos(ph),np.sin(ph)*np.sin(th)],1); o=A(0,.012,-.010); T=trace(np.ascontiguousarray(o+d*.2),np.ascontiguousarray(-d),PSk,.2); p=o+d*(.2-T)[:,None]; p=p[(T>0)&(hairline(p,**k)>0)&(p[:,1]>-.10)]
    p=p[r.permutation(len(p))]; out=[p[0]]; D=np.linalg.norm(p-out[0],axis=1)
    while len(out)<n: i=int(D.argmax()); out.append(p[i]); D=np.minimum(D,np.linalg.norm(p-p[i],axis=1))
    return np.array(out)
def cropped(L): # short hair under a cap: a thin coat; its edge is painted on the skin
    return shortcut(L,seed=31,front=.066,side=-.004,nape=-.058,top=.0055,sides=.0042,quiff=0,n=0,tip=.018,cols=(36,16,9),rows=(6,4,2),clump=(.0006,30))
def thinned(L): # a wreath round a bald top
    st=lambda a:(lambda t:(np.stack([np.sin(t)*.060,.074-.010*np.cos(t)+0*t,np.cos(t)*.066-.016],1),np.stack([np.sin(t)*.4,-1+0*t,np.cos(t)*.4],1)))((.17+.66*a)*2*pi)
    stop=lambda q:hairline(q,front=.05,side=0.,nape=-.060); thick=lambda q,u,a:.0010+.0075*np.sin(np.clip(u*.95+.03,0,1)*pi)**.6
    M=lay(st,stop,thick,(34,16,8)[L],(6,4,2)[L],smax=.17,closed=False,clump=(.0012*(L<2),22),seed=23,tip=.016,jag=.003,rim=4); M.T[:,0]=np.maximum(M.T[:,0],1-ss(.0,.022,M.U[:,1]))
    return M
mess=lambda amp,seed:(lambda P,n,s,a,u:n*(amp*np.sin(s*70+a*40)*np.sin(a*2*pi*7+1)*np.clip(s/.03,0,1))[...,None])
FRONT=dict(thin=-.092,perm=.060,curly=.063,tails=.064,kid=.064) # where the painted line starts; everybody else .066
STYLES=dict(bob=bob,lob=lob,long=long,wavy=wavy,bun=tied,tail=tail,tails=tails,cap=cropped,thin=thinned,
 short=lambda L:shortcut(L,seed=11,top=.020,sides=.0060,quiff=1.1,front=.068),
 side=lambda L:shortcut(L,seed=13,start=parting(.030,z0=.034,z1=-.050),top=.021,sides=.0070,quiff=.9,front=.069,clump=(.0024,26)),
 messy=lambda L:shortcut(L,seed=17,top=.025,sides=.0070,quiff=.8,fringe=.003,start=parting(-.022,z0=.030,z1=-.050),wave=mess(.0035*(L<2),3),messy=.004,n=64,clump=(.0030,24),tip=.018,jag=.006),
 kid=lambda L:shortcut(L,seed=27,top=.016,sides=.0090,quiff=.2,fringe=.026,front=.064,n=44,tip=.016,jag=.005,clump=(.0024,26)),
 curly=lambda L:curls(L,seed=19,front=.063,top=.026,sides=.012,n=230,r=.0085,w=.0100,turns=.9,nape=-.060),
 perm=lambda L:curls(L))
