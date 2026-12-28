# People kit, part 4: builds, limbs, hands, feet and the tools clothes are cut with.
from core import *
FINE=1.10 # the near version is this much rounder
def T3(L,a,b,c): return (int(round(a*FINE)) if isinstance(a,int) and a>=10 else a,b,c)[L]
def hang(M,y0,length,amt=1.): M.L=np.maximum(M.L,amt*ss(y0,y0-length,M.V[:,1])); return M   # how much of it swings
CUR=dict(L=0,hem=None)   # the version that is being made, and how far down the top reaches
# ---------- hands: the left one, wrist at 0, fingers down (-y), palm towards the body (-x), thumb in front (+z) ----------
FING=[(.0275,.0760,.0088,.05),(.0095,.0840,.0090,.01),(-.0088,.0780,.0086,-.03),(-.0255,.0610,.0076,-.08)]   # z, length, radius, spread
POSE=dict(relax=dict(c=[(.22,.38,.25),(.30,.46,.30),(.36,.52,.34),(.42,.55,.36)],th=(.40,.10,.25)),grip=dict(c=[(1.05,1.30,.75),(1.15,1.35,.8),(1.2,1.4,.85),(1.25,1.4,.9)],th=(.05,1.05,.65)),
 flat=dict(c=[(.03,.05,.04)]*4,th=(.10,.02,.05)),hold=dict(c=[(.55,.80,.45),(.62,.85,.5),(.70,.9,.5),(.75,.9,.5)],th=(.10,.62,.35)),mudra=dict(c=[(.55,.75,.35),(-.28,-.18,-.22),(-.34,-.24,-.24),(-.42,-.28,-.26)],th=(.15,.75,.30)))
# things a hand closes round, as distance fields in the space of the left hand (palm towards -x, thumb side +z)
rodf=lambda r:(lambda p:np.hypot(p[:,0]+.0150+r,p[:,1]+.088)-r)
boxf=lambda hx,hy,hz,cy=-.092:(lambda p:np.linalg.norm(np.maximum(np.abs(p-A(-.0150-hx,cy,.006))-A(hx,hy,hz),0),axis=1)+np.minimum((np.abs(p-A(-.0150-hx,cy,.006))-A(hx,hy,hz)).max(1),0))
GRIP=dict(rod=rodf(.0065),pole=rodf(.0125),cup=rodf(.0270),phone=boxf(.0045,.029,.062),cam=boxf(.050,.022,.034,-.070))
POSE['pinch']=dict(c=[(.78,.92,.42),(.86,.98,.5),(1.0,1.15,.6),(1.1,1.2,.65)],th=(.10,.62,.42))
def close(k,slim): # bends every joint until the finger lies on the thing
    f=GRIP[k]; out=[]
    def pts(q,l,r,sp,c):
        P=[]; a=0; q=q.copy()
        for sl,da in zip((.46,.30,.24),c): a+=da; d=A(-math.sin(a),-math.cos(a),math.sin(sp)*(1 if a<1 else -.4)); P.append(q+d*l*sl*np.linspace(.15,1,5)[:,None]); q=q+l*sl*d
        return P
    for z,l,r,sp in FING:
        q=A(0,-.0890+.10*abs(z-.005),z); c=[.0,.0,.0]
        for j,top in enumerate((1.45,1.75,1.05)):
            best=0
            for a in np.linspace(0,top,60):
                t=list(c); t[j]=a; g=f(pts(q,l,r,sp,t)[j])-r*slim*.96
                if g.min()<0 and a>.05: break
                best=a
            c[j]=best
        out.append(tuple(c))
    return out
for k_ in GRIP: POSE[k_]=dict(c=close(k_,1.02),th=None,f=GRIP[k_])
class Hand:
    def __init__(s,k=1.,pose='relax',slim=1.):
        s.k=k; s.slim=slim; p=POSE[pose]; s.f=[]
        for (z,l,r,sp),c in zip(FING,p['c']):
            q=A(.000,-.0890+.10*abs(z-.005),z); pts=[q+A(.001,.030,-.15*z),q]; a=0; z1=z
            for sl,da in zip((.46,.30,.24),c): a+=da; q=q+l*sl*A(-math.sin(a),-math.cos(a),math.sin(sp)*(1 if a<1 else -.4)); pts.append(q)
            s.f.append((np.array(pts),r*slim))
        def thumb(o,b1,b2,x=0.):
            q=A(-.004,-.020,.019); T=[q]; d=nrm(A(-.35-.3*b1*.5-x,-.80,.62-.25*b1+o*.4-x*.6))
            for l,b in zip((.036,.029,.022),(0,b1,b2)): d=nrm(d+A(-.75,-.25,-.35)*b); q=q+d*l; T.append(q)
            return T
        if p['th'] is None: # the thumb comes round from the other side
            f=p['f']; best=(9,None); tip=s.f[0][0][-1]
            for o in np.linspace(-1.2,1.,7):
                for x in np.linspace(-.2,2.0 if pose=='cup' else 1.4,9 if pose!='cup' else 12):
                    for b1 in np.linspace(-.3,1.4,9):
                        for b2 in np.linspace(-.2,1.2,6):
                            T=np.array(thumb(o,b1,b2,x)); Q=np.concatenate([T[i]+(T[i+1]-T[i])*np.linspace(0,1,5)[:,None] for i in range(3)]); g=f(Q)-.0118*slim; e=3e4*(np.minimum(g[3:],0)**2).sum()+3e3*max(0,g[-1])**2+1e3*max(0,g[9])**2+.02*(b1*b1+b2*b2+x*x*.5)+(.02 if b1*b2<0 else 0)+(4e3*max(0,T[-1][2]-.022)**2 if pose=='cup' else 0)
                            if e<best[0]: best=(e,T)
            pts=list(best[1])
        else: pts=thumb(*p['th'])
        s.th=(np.array(pts),.0108*slim); c=np.cross(pts[1]-pts[0],pts[3]-pts[1]); s.tup=nrm(c) if np.linalg.norm(c)>1e-5 else A(1,0,-.5)
    def sdf(s,p):
        d=ell(p,(.000,-.048,-.001),(.0120*s.slim,.050,.0385*s.slim)); d=smin(d,ell(p,(.0005,-.082,.001),(.0098,.020,.0365*s.slim)),.010); d=smin(d,ell(p,(-.0060,-.045,.022),(.0112,.032,.0150)),.014); d=smin(d,ell(p,(-.0050,-.050,-.024),(.0095,.032,.0120)),.012); d=smin(d,cap(p,(0,.012,0),(0,-.020,0),.0215*s.slim,.0200*s.slim)+.0*p[:,0],.016)
        for P,r in s.f+[s.th]:
            for i in range(len(P)-1): d=smin(d,cap(p,P[i],P[i+1],r*(1.0 if i<2 else .95-.05*i),r*(.97 if i<1 else .90-.05*i)),.0055)
        return d
    def build(s,L=0,C=1.,nails=A(1.13,1.0,.97)):
        out=[]; n,m=T3(L,(10,5),(6,2),(4,1))
        def P(u,v): a=u*2*pi; y=.040-.131*v; w=np.interp(v,[0,.10,.21,.33,.49,.76,.94,1],[.008,.0185,.0225,.0235,.037,.0420,.0390,.027])*s.slim; t=np.interp(v,[0,.10,.21,.33,.53,.76,.94,1],[.007,.0160,.0195,.0185,.0165,.0145,.0115,.004])*s.slim; return np.stack([np.cos(a)*t,y,np.sin(a)*w],-1)
        M=grid(P,np.arange(n)/n,np.linspace(0,1,m+1+(L==0)),closed=True,out=lambda v:np.stack([0*v,.012-.103*v,0*v],-1)); out.append(M)
        if L<2:
            for i,(P_,r) in enumerate(s.f+[s.th]):
                th=i==4; P_=P_ if th else P_[1:]; q=np.vstack([P_[0]-(P_[1]-P_[0])*(.45 if not th else .1),P_[0:]]); f=pch(np.linspace(0,1,len(q)),q) if False else spline(q); mm=T3(L,7,2,2); ts=np.array([0,.24,.44,.64,.82,.95,1.]) if L==0 else np.linspace(0,1,mm+1)
                rr=pch([0,.3,.5,.62,.85,.95,1.],[r*1.02,r*1.0,r*.95,r*1.0,r*.88,r*.70,r*.22]) if L==0 else pch([0,.6,.9,1.],[r*1.12,r*1.12,r*.95,r*.45]); t=tube(f,rr,T3(L,5,3,3),mm,up=(0,0,1) if not th else s.tup,caps=(0,1),ts=ts); out.append(t)
        else: 
            tip=np.mean([P_[-1] for P_,_ in s.f],0); b=np.mean([P_[1] for P_,_ in s.f],0); mid=np.mean([P_[2] for P_,_ in s.f],0); out.append(tube([b+A(0,.015,0),mid,tip],lambda v:(.036*(1-.35*v),.011*(1-.3*v)),3,1,up=(1,0,0),caps=(0,1))); out.append(tube([s.th[0][0],s.th[0][-1]],.0115,3,1,caps=None))
        H=join(out)
        if L<2: q=grad(s.sdf,H.V); k=(q*H.N).sum(1)>.05; H.N=np.where(k[:,None],q,H.N)
        H.S[:]=SLOT['skin']; H.K[:]=KIND['skin']; V=H.V; kn=np.zeros(len(V))
        for P_,r in s.f+[s.th]:
            for i in range(1,len(P_)-1): kn=np.maximum(kn,np.exp(-((V-P_[i]-A(.008,0,0))**2).sum(1)/(.0085**2)))
        H.C=(.95+.06*H.N[:,1:2]+.05*H.N[:,0:1])*mix(A(1,1,1),A(1.03,.80,.75),.62*kn[:,None])*mix(A(1,1,1),A(1.04,.90,.86),(ss(0,-.8,H.N[:,0]))[:,None])
        if L<2:   # between the fingers
            g=np.min([np.abs(V[:,2]-z) for z in(.0202,.0005,-.0185)],0); H.C*=mix(A(1,1,1),A(.62,.48,.46),(np.exp(-(g/.0026)**2)*ss(-.080,-.092,V[:,1])*.9)[:,None])
        if L==0:
            for i,(P_,r) in enumerate(s.f+[s.th]):
                a,b=P_[-2],P_[-1]; d=nrm(b-a); out_=nrm(np.cross(d,A(0,0,1)))*(1 if i<4 else 1); out_=out_ if out_[0]>0 or i==4 else -out_
                if i==4: out_=nrm(A(.75,.25,.6)-d*(A(.75,.25,.6)@d))
                sd=np.cross(d,out_); c=b-d*r*.95; w=r*.60; P3=[c+sd*x*w+d*y*r*.75+out_*r*(.93-.20*abs(x)-(.16 if y>0 else 0)) for y,x in((-.8,-.8),(-.9,0),(-.8,.8),(.85,-.7),(1.1,0),(.85,.7))]; out_m=facing(Mesh(P3,[(0,1,4),(0,4,3),(1,2,5),(1,5,4)],np.array([nrm(out_+sd*x*.5) for x in(-1,0,1,-1,0,1)]),C=nails,S='skin',K='skin')); H=join([H,out_m])
        H.C*=C; H.scale(s.k); return H.bind('handL')
# ---------- builds ----------
def B_(**k): return k
# lf, tf: how long the legs and the body are drawn (see squash)
STD=dict(k=.90,fem=1.,sh=.142,neck=1.,head=1.86,hand=1.12,foot=1.08,arm=1.,leg=1.,belly=0.,bust=1.,hip=1.,waist=1.,chest=1.,stoop=0.,lf=1.,tf=1.)
BUILD=dict(slimw=B_(sh=.138,arm=.86,leg=.92,waist=.92,hip=.97,bust=.75,k=.900,lf=.97),lankyw=B_(sh=.130,arm=.76,leg=.80,waist=.86,hip=.88,bust=.45,head=1.74,k=.970,lf=1.08,tf=1.02),
 solidw=B_(sh=.162,arm=1.30,leg=1.22,waist=1.52,hip=1.42,bust=1.05,belly=1.15,chest=1.16,hand=1.20,head=1.96,k=.850,lf=.84,tf=.95),
 slimm=B_(fem=0.,sh=.154,arm=.94,leg=.96,bust=0,head=1.88,hand=1.22,foot=1.16,k=.930,lf=.98),lankym=B_(fem=0.,sh=.150,arm=.84,leg=.86,chest=.94,waist=.90,bust=0,head=1.78,hand=1.22,foot=1.16,k=.985,lf=1.08,tf=1.03),
 squarem=B_(fem=0.,sh=.192,arm=1.32,leg=1.20,bust=0,chest=1.24,waist=1.36,hip=1.18,belly=.3,head=2.00,hand=1.34,foot=1.24,k=.875,lf=.86,tf=.96),broadm=B_(fem=0.,sh=.186,arm=1.28,leg=1.10,bust=0,chest=1.18,waist=1.08,head=1.86,hand=1.30,foot=1.22,k=.945),
 stockym=B_(fem=0.,sh=.180,arm=1.38,leg=1.26,bust=0,chest=1.30,waist=1.72,hip=1.32,belly=2.1,head=2.00,hand=1.32,foot=1.20,k=.880,lf=.80,tf=.98),
 elder=B_(sh=.142,arm=.96,leg=.98,waist=1.34,hip=1.18,bust=.7,belly=.6,head=2.06,hand=1.16,k=.755,stoop=1.,lf=.86,tf=.96),elderm=B_(fem=0.,sh=.152,arm=.92,leg=.95,waist=1.16,belly=.65,bust=0,head=1.98,hand=1.22,foot=1.14,k=.840,stoop=.8,lf=.94),
 teen=B_(sh=.136,arm=.80,leg=.86,waist=.92,hip=.92,bust=.4,head=2.00,hand=1.10,k=.810,lf=.96),child=B_(sh=.140,arm=.94,leg=1.02,waist=1.16,hip=1.0,bust=0,belly=.4,head=2.60,hand=1.28,foot=1.26,k=.625,lf=.82,tf=.94))
def squash(b,V): # longer or shorter legs and body: heights are stretched, widths stay
    y=V[...,1]; V=V.copy(); H=.905; V[...,1]=np.where(y<.10,y,np.where(y<H,.10+(y-.10)*b.lf,.10+(H-.10)*b.lf+(y-H)*b.tf)); return V
class Build:
    def __init__(s,name):
        s.name=name; b={**STD,**BUILD[name]}; s.__dict__.update(b); f=s.fem; Y=[.80,.86,.92,.99,1.07,1.15,1.235,1.31,1.365,1.40,1.435,1.47]; c=s.chest; w=s.waist; h=s.hip; sh=s.sh
        W=[.140*h,.166*h,.170*h,.152*(h+w)/2,.122*w,.130*(w+c)/2,.146*c,(sh-.004)*(.6+.4*c),sh,sh-.032,.070,.056]; WM=[.140*h,.160*h,.162*h,.156*h,.146*w,.153*(w+c)/2,.168*c,(sh-.006)*(.6+.4*c),sh,sh-.032,.076,.060]
        F=[.080*h,.092*h,.094*h,.092*w,.086*w,.092*w,.098*c,.090*c,.072,.060,.052,.050]; FM=[.080*h,.094*h,.096*h,.098*w,.100*w,.106*w,.112*c,.104*c,.082,.068,.056,.053]
        K=[.092*h,.112*h,.112*h,.094*h,.078*w,.084*c,.094*c,.096*c,.086*c,.074,.058,.054]; KM=[.090*h,.106*h,.108*h,.096*h,.088*w,.094*c,.106*c,.108*c,.096*c,.082,.064,.058]
        m=lambda a,b:pch(Y,np.array(b)+(np.array(a)-np.array(b))*f); s.fw=m(W,WM); s.ff=m(F,FM); s.fb=m(K,KM); a=.10
        s.sho=A(sh-.004,1.348,-.004); s.elb=A(sh+.044+.010*(s.arm-1),1.092,-.018); s.wri=A(sh+.066+.022*(s.arm-1),.852,.020); s.hipj=A(.086*(.5+.5*h),.905,0); s.kne=A(.094*(.6+.4*h),.495,.010); s.ank=A(.098*(.7+.3*h),.085,-.016)
        s.armp=pch([0,.12,.5,1.],np.array([s.sho+A(-.046,-.014,0),s.sho+A(-.004,-.028,0),s.elb,s.wri])); s.legp=pch([0,.5,1.,1.1],np.array([s.hipj,s.kne,s.ank,s.ank+A(0,-.04,.006)])); s.joint=dict(hips=A(0,.92,0),torso=A(0,1.03,0),head=A(0,1.384,-.006),armL=s.sho,foreL=s.elb,handL=s.wri,legL=s.hipj,shinL=s.kne,footL=s.ank)
    def tor(s,u,y,e=0.):  # u: angle from the front, towards the left hand; e: how far off the skin
        u=np.asarray(u,float); y=np.broadcast_to(np.asarray(y,float),u.shape); e=np.broadcast_to(np.asarray(e,float),u.shape); w=s.fw(y); c=np.cos(u); d=np.where(c>0,s.ff(y),s.fb(y)); sn=np.sin(u); q=(np.abs(sn)**2.35+np.abs(c)**2.35)**(-1/2.35); x=sn*q*w; z=c*q*d
        if s.bust: z=z+.040*s.bust*(np.exp(-((np.abs(x)-.062)/.050)**2)*np.exp(-((y-1.232)/np.where(y>1.232,.075,.042))**2)+.25*np.exp(-(x/.05)**2-((y-1.235)/.05)**2))*(c>0)*ss(0,.35,c)
        else: z=z+.010*s.chest*np.exp(-((np.abs(x)-.070)/.055)**2-((y-1.262)/.045)**2)*(c>0)*ss(0,.35,c)*(1-s.fem)*(s.name!='child')
        z=z+.062*s.belly*np.exp(-((y-1.045)/.115)**2)*np.exp(-(x/.13)**2)*(c>0)*ss(0,.4,c)+.0*x
        z=z-.020*s.hip*np.exp(-((np.abs(x)-.070)/.05)**2-((y-.885)/.055)**2)*(c<0)*ss(0,.35,-c)-.016*np.exp(-((np.abs(x)-.075)/.05)**2-((y-1.31)/.06)**2)*(c<0)*ss(0,.35,-c)
        n=nrm(np.stack([sn/np.maximum(w,.03),0*sn,c/np.maximum(d,.03)],-1)); p=np.stack([x,y,z],-1)+n*e[...,None]; p[...,2]-=s.stoop*.030*ss(1.15,1.45,y)*0; return p
    def bindt(s,M):  # hips to chest, a little of the arm near the armpit
        y=M.V[:,1]; x=np.abs(M.V[:,0]); M.B[:,0]=J['hips']; M.B[:,1]=J['torso']; M.B[:,2]=ss(.96,1.12,y); a=.42*ss(s.sh-.040,s.sh+.012,x)*ss(1.20,1.30,y); k=a>.02; M.B[k,0]=J['torso']; M.B[k,1]=np.where(M.V[k,0]>0,J['armL'],J['armR']); M.B[k,2]=a[k]; return M
    def armr(s,t): return np.interp(t,[0,.12,.28,.44,.50,.62,.85,1.],[.050,.052,.046,.040,.0385,.0410,.0300,.0245])*(.35+.65*s.arm)*(1.10-.10*s.fem)
    def bindarm(s,M,t): M.B[:,0]=np.where(t<.30,J['torso'],J['armL']); M.B[:,1]=np.where(t<.30,J['armL'],np.where(t<.8,J['foreL'],J['foreL'])); M.B[:,2]=np.where(t<.30,.30+.70*ss(.0,.14,t),ss(.43,.57,t)); return M
    def limb(s,which,t0,t1,ease,L,n,m,fold=None,ts=None,caps=(0,0),lip=0.,**kw):
        path,rad,bind=(s.armp,s.armr,s.bindarm) if which=='arm' else (s.legp,s.legr,s.bindleg); ts=np.linspace(0,1,m+1) if ts is None else np.asarray(ts,float); n_=n
        def P(u,v):
            t=t0+(t1-t0)*v; c=path(t); d=nrm(path(np.minimum(t+.01,1.2))-path(np.maximum(t-.01,0))); f=nrm(np.cross(np.cross(d,A(0,0,1)),d)*1.0); f=nrm(A(0,0,1)-d*(d@A(0,0,1))[:,None]); x=np.cross(d,f)*-1; a=u*2*pi; r=rad(t)+(ease(t,a) if callable(ease) else ease); 
            if which=='arm': r=r*(.66+.34*ss(-.02,.13,t)); r=r*(1+.05*np.cos(a)*np.exp(-((t-.30)/.12)**2)); sx,sz=1.0,1.04
            else: r=r*(1+.13*np.cos(a+pi)*np.exp(-((t-.68)/.11)**2)); sx,sz=1.0,1.05
            if fold is not None: r=r+fold(a,t)
            return c+x*(np.sin(a)*r*sx)[:,None]+f*(np.cos(a)*r*sz)[:,None]
        M=grid(P,np.arange(n)/n,ts,closed=True,out=lambda v:path(t0+(t1-t0)*v),**kw); M.a=M.u*2*pi; M.t=t0+(t1-t0)*M.v; bind(M,M.t); r=rad(M.t); M.U=np.stack([(M.a-pi)*r,M.V[:,1]],-1)
        if fold is not None: h=fold(M.a,M.t); M.C*=(1+np.clip(h*34,-.30,.16))[:,None]
        if lip:   # the cloth turns in at its end, so one sees that it has a thickness
            n=n+1; k=len(M.V)-n; c=path(np.array([t1]))[0]; I=M.copy(); V=M.V[k:]; W=c+(V-c)*(1-lip); d=nrm(path(np.array([t1]))[0]-path(np.array([t1-.02]))[0]); X=np.vstack([V,W-d*.012]); F=[q for i in range(n-1) for q in((i,i+1,n+i+1),(i,n+i+1,n+i))]; q=Mesh(X,F,np.vstack([np.tile(d,(n,1))*.6+M.N[k:]*.4,-M.N[k:]]),C=np.vstack([M.C[k:]*.95,M.C[k:]*.38]),S=int(M.S[0]),K=int(M.K[0]),U=np.vstack([M.U[k:]]*2)); bind(q,np.full(2*n,t1)); a,t=M.a,M.t; M=join([M,facing(q)]); M.a=np.concatenate([a,a[-n:],a[-n:]]); M.t=np.concatenate([t,np.full(2*n,t1)])
        return M
    def legr(s,t): return np.interp(t,[0,.12,.30,.46,.52,.66,.86,1.],[.082,.081,.070,.053,.052,.053,.036,.033])*(.35+.65*s.leg)*(1-.12*ss(1.0,1.1,t))
    def bindleg(s,M,t): M.B[:,0]=np.where(t<.25,J['hips'],J['legL']); M.B[:,1]=np.where(t<.25,J['legL'],J['shinL']); M.B[:,2]=np.where(t<.25,.35+.65*ss(.0,.16,t),ss(.42,.58,t)); return M
    def skin(s,C,V=None): return C
    # ---- skin that shows
    def skarm(s,L,t0=0.,skinc=1.):
        n,m=T3(L,(13,7),(6,4),(4,3)); ts=np.unique(np.clip(np.concatenate([np.linspace(0,1,m+1)]),0,1)); M=s.limb('arm',t0,1.0,0.,L,n,m,ts=ts,S='skin',K='skin'); a,t=M.a,M.t; M.C=(.96+.05*np.cos(a)*0+.05*M.N[:,1])[:,None]*mix(A(1,1,1),A(1.02,.84,.79),(.55*np.exp(-((t-.5)/.05)**2)*ss(.2,-1,np.cos(a)))[:,None])*(1-.12*np.exp(-((t-.5)/.025)**2)*ss(.2,1,np.cos(a)))[:,None]; return M
    def skleg(s,L,t0=.4,t1=1.):
        n,m=T3(L,(14,6),(6,3),(4,2)); M=s.limb('leg',t0,t1,0.,L,n,m,S='skin',K='skin'); M.C=M.C*mix(A(1,1,1),A(1.02,.86,.82),(.5*np.exp(-((M.t-.5)/.05)**2)*ss(0,1,np.cos(M.a)))[:,None]); return M
    def skchest(s,L,y0=1.20,y1=1.45,full=False):  # the skin at an open collar
        n,m=T3(L,(20,6),(8,3),(8,2)); us=np.linspace(-pi,pi,n+1) if full else np.linspace(-1,1,n+1)*(1.25 if L==0 else .85); M=grid(lambda u,v:s.tor(u,y0+(y1-y0)*v,0. if full else -.002-.003*ss(.5,1,np.abs(u))),us,np.linspace(0,1,m+1),out=(0,1.3,0),S='skin',K='skin'); s.bindt(M); x,y=M.V[:,0],M.V[:,1]; M.C=(1-.10*np.exp(-(x/.010)**2)*ss(1.36,1.26,y)-.16*np.exp(-((y-(1.405-.18*np.abs(x)))/.008)**2)*ss(.012,.03,np.abs(x)))[:,None]*A(1,1,1)*mix(A(1,1,1),A(1.02,.90,.86),.4); return M
    def mhand(s,L,pose='relax',**kw):
        M=Hand(s.hand,pose,1.06-.10*s.fem).build(L,**kw); d=s.wri-s.elb; M.turn(rot(0,0,math.atan2(d[0],-d[1])*.7)); M.turn(rot(-.10,.10,0)); M.V=M.V+s.wri; return M
    # ---- feet and shoes, left; origin under the ankle
    def mfoot(s,L,kind='sandal',c1=A(.35,.24,.18),c2=A(.2,.15,.12),slot='none',sole=A(.86,.80,.70)):
        k=s.foot; ln=.246*k; w=.047*k; x0=s.ank[0]+.004; z0=s.ank[2]-.050*k; o=[]; bare=kind in('sandal','flip','bare'); n,m=T3(L,(11,7),(7,4),(5,3)); hs=.024 if kind in('trainer','boot') else .016 if kind!='bare' else .0
        wd=pch([0,.10,.28,.50,.70,.86,.96,1.],[.35,.66,.70,.80,1.0,.93,.62,.16]); ht=pch([0,.10,.24,.42,.62,.80,.94,1.],[.045,.070,.080,.064,.045,.034,.026,.010] if bare else [.052,.088,.092,.074,.055,.048,.036,.014]); cx=lambda v:-.004*np.sin(v*pi)+.006*v
        def P(u,v): a=u*2*pi; W=w*wd(v)*(1.0 if bare else 1.10); h=ht(v)*k*(1 if bare else 1.05); up=np.sin(a); x=np.cos(a)*W*np.where(up>0,(1-.25*up*up),1); y=np.where(up>0,np.abs(up)**.85*h,-.004*np.abs(up)**.5); return np.stack([x0+cx(v)+x,hs+y+.002,z0+v*ln*(1 if bare else 1.06)],-1)
        M=grid(P,np.arange(n)/n,np.linspace(0,1,m+1)**.95,closed=True,out=lambda v:np.stack([x0+0*v,hs+.02+0*v,z0+v*ln],-1),S='skin' if bare else slot,K='skin' if bare else 'leather'); M.a=M.u*2*pi
        if bare:
            M.C=M.C*(.95+.08*M.N[:,1:2]); o.append(M)
            if L<2:
                for i in range(5): r=(.0135,.0100,.0094,.0088,.0082)[i]*k; b=blob((x0+cx(.93)-w*.74+w*(.0,.52,.88,1.20,1.48)[i],hs+r*.85,z0+ln*(.985,.975,.945,.905,.86)[i]),(r,r*.85,r*1.5),T3(L,5,4,3),T3(L,2,3,2),S='skin',K='skin'); b.C=b.C*mix(A(1,1,1),A(1.05,.84,.80),ss(-.2,.6,b.N[:,2:3])*.6)*(1+.10*ss(.3,.9,b.N[:,1:2])*ss(.0,.6,b.N[:,2:3])); o.append(b)
                an=blob((x0+.030*k,.088,z0+.050*k),(.010,.013,.012),5,3,S='skin',K='skin'); o.append(an)
        else:
            v=M.v; up=np.sin(M.a); M.C=np.tile(c1,(len(M.V),1))*(.82+.28*ss(0,1,up))[:,None]*(1+.18*np.exp(-((v-.93)/.05)**2)*ss(0,1,up))[:,None]*(1-.35*np.exp(-((v-.80)/.018)**2)*ss(.1,.6,up))[:,None]; M.U=np.stack([M.V[:,0],M.V[:,2]],-1); o.append(M)
            if L==0 and kind in('trainer','boot','oxford'):
                for i in range(4): vv=.36+i*.085; q=[P(A(a),A(vv))[0]+A(0,.0035,0) for a in(.13,.25,.37)]; o.append(tube(q,.0030,4,3,up=(0,1,0),C=c2 if kind!='trainer' else A(.92,.90,.86)))
        if kind!='bare':
            ns=T3(L,13,9,6); t=np.arange(ns)/ns*2*pi; v=(1-np.cos(t))/2; sd=np.sign(np.sin(t)); q=np.stack([x0+cx(v)+sd*w*wd(np.clip(v,.02,.985))*1.16,z0-.006+v*(ln*1.075+.004)],-1); h=hs+.004; e=A(1.0,.97)[0]; ct=q.mean(0); R=[np.insert(ct+(q-ct)*f,1,y,1) for f,y in((.93,.0),(1.0,.004),(1.0,h-.004),(.96,h))]; F=[]; 
            for j in range(3):
                for i in range(ns): a0,b0=j*ns+i,j*ns+(i+1)%ns; F+=[(a0,b0,b0+ns),(a0,b0+ns,a0+ns)]
            F+=[(3*ns+i,3*ns+(i+1)%ns,4*ns) for i in range(ns)]; V=np.vstack(R+[A(ct[0],h,ct[1])[None]]); D=np.vstack([nrm(np.insert(q-ct,1,0,1)*A(2,1,1))]*4+[A(0,1,0)[None]]); D[3*ns:]=A(0,1,0); D[:ns,1]=-.8; Q=Mesh(V,F,nrm(D),C=sole,K='rubber'); Q.C[:ns]*=.45; Q.C[ns:2*ns]*=.75; Q.C[3*ns:]*=.82; o.append(facing(Q))
        if kind=='flip': 
            for q in(1,-1): o.append(tube([P(A(.25),A(.90))[0]+A(-.008,.002,.004),P(A(.25-.08*q),A(.76))[0]+A(0,.006,0),P(A(.25-.22*q),A(.54))[0]+A(q*.004,.001,0)],lambda v:(.0030+.0040*v,.0024),T3(L,5,4,3),T3(L,5,3,2),up=(0,1,0),C=c1,K='rubber'))
        if kind=='sandal':
            for vv,wdt in((.72,.017),(.46,.013)): q=[P(A(a),A(vv))[0]+(P(A(a),A(vv))[0]-A(x0,hs+.012,z0+vv*ln))*.05 for a in(.015,.12,.25,.38,.485)]; o.append(tube(q,lambda v,wdt=wdt:(wdt+0*v,.0028+0*v),T3(L,6,4,3),T3(L,6,4,3),up=(0,1,0),C=c1,K='leather',caps=None))
        M=join(o); return M.bind('footL')
# ---------- cloth ----------
def wrinkle(s,a,b): return np.sin(a)*b
def strip(P,N,w,th,L=0,closed=False,C=1.,S='none',K='cloth',bind=None,edge=.55,us=0.):  # flat band through points P, facing N; w width (number or per point)
    P=np.asarray(P,float); N=nrm(np.broadcast_to(np.asarray(N,float),(len(P),3)).copy())
    if closed: P=np.vstack([P,P[:1]]); N=np.vstack([N,N[:1]])
    n=len(P); T=np.gradient(P,axis=0)
    if closed: T[0]=T[-1]=P[1]-P[-2]
    T=nrm(T); N=nrm(N-T*(N*T).sum(1)[:,None]); D=np.cross(T,N); w=np.asarray(w,float); w=np.append(w,w[0]) if closed and w.ndim else w; W=np.broadcast_to(w,(n,))[:,None]/2; ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    rows=[(P-D*W-N*th*.3,-D,-1.),(P-D*W*.86+N*th,N-D*.35,-.86),(P+D*W*.86+N*th,N+D*.35,.86),(P+D*W-N*th*.3,D,1.)] if L<2 else [(P-D*W,N,-1),(P+D*W,N,1)]
    k=len(rows); V=np.concatenate([r[0] for r in rows]); Q=nrm(np.concatenate([r[1] for r in rows])); F=[t for j in range(k-1) for i in range(n-1) for t in((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n),(j*n+i,(j+1)*n+(i+1)%n,(j+1)*n+i))]
    sew=K in('hem','belt'); M=Mesh(V,F,Q,S=S,K=K); M.C=np.tile(np.asarray(C,float)*A(1,1,1),(k*n,1)); M.U=np.concatenate([np.stack([r[2]*np.broadcast_to(W[:,0],(n,))+us,ln],-1) for r in rows])
    if sew: M.U=np.concatenate([np.stack([np.full(n,r[2]),ln],-1) for r in rows])
    if k==4: M.C[:n]*=edge; M.C[3*n:]*=edge
    M.F=np.array(F); return facing(M)
def button(p,n,r,C,L=0,K='button',S='none'):
    if L: return None
    n=nrm(A(*n)); sd=nrm(np.cross(n,A(0,1,0.01))); q=np.cross(sd,n); k=10; a=np.arange(k)/k*2*pi; rim=lambda f,h:[p+sd*math.cos(t)*r*f+q*math.sin(t)*r*f+n*h for t in a]
    V=np.array(rim(1.,-r*.05)+rim(.96,r*.34)+[p+n*r*.30]); d=[sd*math.cos(t)+q*math.sin(t) for t in a]; M=facing(Mesh(V,[t for i in range(k) for t in((i,(i+1)%k,k+(i+1)%k),(i,k+(i+1)%k,k+i),(k+i,k+(i+1)%k,2*k))],np.vstack([d,[nrm(n+.8*x) for x in d],[n]]),C=C,K=K,S=S)); u=np.array([[math.cos(t),math.sin(t)] for t in a]); M.U=np.vstack([u*1.0,u*.95,[[0,0]]]); M.C[:k]*=.6; return M
