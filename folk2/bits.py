# Hands, hats, glasses and the things people hold. Hands: the wrist is 0, fingers down, palm towards the body; the left one is made, the right one is its mirror.
from mesh import *
from garb import hol
import body as B0
def hand(pose,L,man=0):
    H=B0.Hand(1.,pose,1.0); f=H.sdf; key=pose
    if key not in _h:
        P=np.concatenate([q for q,_ in H.f+[H.th]]); V,F=polygon(f,np.minimum(P.min(0),A(-.03,-.12,-.05))-.018,np.maximum(P.max(0),A(.03,.055,.05))+.018,.0013); V=B0.__dict__['snap'](f,V,2) if 'snap' in B0.__dict__ else V; N=grad(f,V,.0006); _h[key]=(V,F,N,hol(f,V+N*.0008,N,.018))
    V,F,N,a=_h[key]; F=F[(V[F][:,:,1]<.050).any(1)]; u,T=light(V,F,N,(520,120,26)[L],(.0026,.003,.004)[L],None,.002); V,N,a=V[u],N[u],a[u]; kn=np.zeros(len(V)); nail=np.zeros(len(V))
    for i,(P,r) in enumerate(H.f+[H.th]):
        for j in range(1,len(P)-1): kn=np.maximum(kn,np.exp(-((V-P[j]-A(.007,0,0))**2).sum(1)/.008**2))
    M=Mesh(V,T,N,S='skin',K='skin',B=('handL',)); M.C=(1-.55*a[:,None]*A(.8,1.,1.1))*mix(A(1,1,1),A(1.03,.80,.75),.5*kn[:,None])*mix(A(1,1,1),A(1.04,.88,.84),ss(0,-.8,N[:,0])[:,None]); M.U=V[:,:2].copy(); O=[M]
    if L==0:
        for i,(P,r) in enumerate(H.f+[H.th]):
            a_,b=P[-2],P[-1]; d=nrm(b-a_); 
            if i<4: o=nrm(np.cross(A(0,0,1),d))
            else: o=nrm(A(.75,.25,.6)-d*(A(.75,.25,.6)@d))
            sd=np.cross(d,o); c=b-d*r*.55; P3=[c+sd*x*r*.62+d*y*r*.78+o*r*(.93-.22*abs(x)-(.14 if y>0 else 0)) for y,x in((-.8,-.8),(-.95,0),(-.8,.8),(.85,-.7),(1.12,0),(.85,.7))]; q=facing(Mesh(P3,[(0,1,4),(0,4,3),(1,2,5),(1,5,4)],np.array([nrm(o+sd*x*.6) for x in(-1,0,1,-1,0,1)]),C=(1.10,1.0,.98),S='skin',K='skin',B=('handL',))); q.U=q.V[:,:2].copy(); O.append(q)
    return join(O)
_h={}
def beanie(ball=1): # knitted: ribs, a turned-up edge, a woollen ball; the hair below is pressed in by the game
    def go(L):
        n=(40,12,7)[L]; O=[]; c=A(0,.031,-.012)
        prof=[(.080,.022,0,.45),(.0925,.020,0,.7),(.0965,.030,0,1.),(.0960,.050,0,1.),(.0925,.060,0,.75),(.0905,.056,0,.42)]; dome=[(.0900,.052,1,.45),(.0915,.066,1,.85),(.0890,.086,1,1.),(.0790,.108,1,1.),(.0610,.126,1,1.),(.0340,.137,1,.95),(.0005,.140,1,.9)]
        if L==2: prof=prof[1:4]; dome=dome[2::2]
        if L==1: prof=[prof[0],prof[2],prof[3],prof[5]]; dome=[dome[0],dome[2],dome[3],dome[4],dome[6]]
        for part,P in enumerate((prof,dome)):
            P=np.array(P); m=len(P)
            def S_(u,v,P=P,m=m,part=part): t=np.linspace(0,1,m); r=np.interp(v,t,P[:,0]); y=np.interp(v,t,P[:,1])-.020; a=u*2*pi; rr=r*(1+(.012*np.cos(a*(20 if L==0 else 0)) if L==0 else 0)*(r>.03))+.0022*np.sin(a*3+y*70)*part; return np.stack([np.sin(a)*rr*.985,y+.007*np.cos(a)*np.clip(1-y/.08,0,1)-.006*(1-np.cos(a))*0,np.cos(a)*rr*1.19-.010*np.clip(y/.11,0,1)],-1)+c
            M=grid(S_,np.arange(n)/n,np.linspace(0,1,m),closed=True,S='hat' if part or ball!=2 else 'hat2',K='hat',B=('head',)); M.C=np.tile(np.interp(M.v,np.linspace(0,1,m),P[:,3])[:,None]*(1+.16*np.cos(M.u*2*pi*20)*(L==0))[:,None],(1,3)); M.U=np.stack([M.u*.60,M.V[:,1]],1); O.append(M)
        if ball:
            r=np.random.default_rng(4); k=(230,0,0)[L]; q=A(0,.170,-.030); b=blob(q,(.0215,)*3,(8,6,4)[L],(5,3,2)[L],C=(.62 if L==0 else .85,)*3,S='hat2',K='hat',B=('head',)); O.append(b)
            for i in range(k): d=nrm(r.normal(size=3)); s_=nrm(np.cross(d,r.normal(size=3))); p=q+d*.015; l=.014+.006*r.random(); w=.0017; O.append(Mesh([p-s_*w,p+s_*w,p+d*l],[(0,1,2)],np.tile(d,(3,1)),C=[(.5,)*3,(.5,)*3,(1.05,)*3],S='hat2',K='plain',B=('head',)))
        return join(O)
    return go
_kc={}
def _k(n,f,lo,hi,h):
    if n not in _kc: V,F=polygon(f,lo,hi,h); N=grad(f,V,.0008); _kc[n]=(V,F,N,hol(f,V+N*.001,N,.03))
    return _kc[n]
def railcap(col): # peaked cap: a wide flat top, a band with gold, a shining peak, a round badge without a sign
    def go(L):
        O=[]; n=(32,14,7)[L]; c=A(0,0,-.008)
        def ring(P,**k): 
            P=np.array(P,float); m=len(P)-1; f=lambda v:np.stack([np.interp(v,np.linspace(0,1,len(P)),P[:,i]) for i in range(P.shape[1])],-1)
            def S_(u,v): q=f(v); a=u*2*pi; fr=np.cos(a); return np.stack([np.sin(a)*q[:,0],q[:,2]+q[:,3]*fr,np.cos(a)*q[:,1]],-1)+c
            return grid(S_,np.arange(n)/n,np.linspace(0,1,m+1),closed=True,B=('head',),**k)
        # x radius, z radius, height, rise in front
        O.append(ring([(.0800,.0985,.040,.004),(.0835,.1020,.041,.004),(.0835,.1020,.080,.008)],S='none',K='band',C=(.030,.034,.052)))
        O.append(ring([(.0835,.1020,.080,.008),(.0900,.1080,.090,.012),(.1090,.1270,.104,.019),(.1160,.1330,.110,.021),(.1140,.1310,.114,.022),(.0900,.1050,.116,.022),(.0400,.0480,.114,.018),(.0005,.0005,.113,.017)],S='hat',K='serge'))
        O.append(ring([(.0842,.1027,.062,.006),(.0850,.1035,.064,.006),(.0850,.1035,.075,.0075),(.0842,.1027,.077,.0075)],S='none',K='metal',C=(.62,.42,.13)))
        k=(14,8,5)[L]; V=[];N=[];F=[]
        for j,(e,d) in enumerate(((0,0),(.35,-.006),(.72,-.018),(1,-.032))):
            for i in range(k): a=(i/(k-1)-.5)*2.25; w=math.cos(a/2.25*pi)**.55 if abs(a)<1.12 else 0; V.append(c+A(math.sin(a)*(.0838+.018*e*w),.045+.004*math.cos(a)+d*w,math.cos(a)*(.1022)+.052*e*w)); 
        F=[t for j in range(3) for i in range(k-1) for t in((j*k+i,j*k+i+1,(j+1)*k+i+1),(j*k+i,(j+1)*k+i+1,(j+1)*k+i))]; V=np.array(V); nn=normals(V,np.array(F)); nn*=np.sign(nn[:,1:2]+1e-9); O.append(Mesh(V,F,nn,C=(.012,.012,.014),S='none',K='rubber',B=('head',)))
        if L<2: O.append(blob(c+A(0,.090,.119),(.0125,.0125,.004),(14,7)[L],(5,3)[L],C=(.70,.48,.16),S='none',K='metal',B=('head',))); O.append(blob(c+A(0,.090,.1215),(.0070,.0070,.0032),(10,5)[L],(4,3)[L],C=(.05,.09,.20),S='none',K='rubber',B=('head',)))
        for M in O: 
            if M.K[0]==KIND['serge']: M.C*=np.where(M.N[:,1:2]<0,.5,1.)
        return join(O)
    return go
def glasses(L):
    O=[]; col=(.035,.030,.030)
    if L==2: return blob((0,.0,.02),(.0005,)*3,3,2,S='none',B=('head',))
    for s in(1,-1):
        n=(16,8)[L]; a=np.arange(n)/n*2*pi; P=np.stack([s*.0325+np.sign(np.cos(a))*np.abs(np.cos(a))**.75*.0225,-.0035+np.sign(np.sin(a))*np.abs(np.sin(a))**.75*.0170,.0925-.10*(np.abs(s*.0325+np.cos(a)*.0225)-.010)**1.*.16-.0*a],1); t=np.append(np.arange(n),0); f=lambda v,P=P:np.stack([np.interp(v,np.linspace(0,1,n+1),P[t,i]) for i in range(3)],-1); O.append(tube(f,.0011 if L==0 else .0014,(5,3)[L],n,up=(0,0,1),caps=None,C=col,S='none',K='rubber',B=('head',)))
        O.append(tube([(s*.0545,.004,.0885),(s*.0690,.003,.070),(s*.0770,.001,.010),(s*.0765,-.004,-.004)],.0012,(5,3)[L],(6,3)[L],up=(0,1,0),C=col,S='none',K='rubber',B=('head',)))
    O.append(tube([(-.0105,.001,.0935),(0,.0035,.0955),(.0105,.001,.0935)],.0011,(5,3)[L],(4,2)[L],up=(0,1,0),C=col,S='none',K='rubber',B=('head',))); return join(O)
SLOT.update(hat=7,hat2=8)

def cup(L): # a paper cup with a lid, warm in both hands
    c=B0.gc(.0270) if hasattr(B0,'gc') else A(-.0150-.027,-.088,0); n=(18,8,4)[L]; q=lathe([(0,-.055),(.0225,-.055),(.0235,-.052),(.0285,.040),(.0290,.0405)],n,C=(.62,.55,.44),K='plain'); q.C=np.where((q.V[:,1:2]>-.034)&(q.V[:,1:2]<.030),A(.17,.10,.065),A(.70,.66,.58)); l=lathe([(.0290,.040),(.0302,.0405),(.0302,.0455),(.0270,.0475),(.0262,.0515),(.0,.0510)],n,C=(.030,.026,.025),K='rubber'); O=[q,l]
    if L==0: O.append(lathe([(.0258,-.030),(.0275,-.030),(.0300,.027),(.0290,.027)],n,C=(.27,.17,.10),K='cloth'))
    return join(O).turn(rot(pi/2,0,0)).move(*c).bind('handL')
def sticks(L): c=A(-.0150-.0040,-.088,0); return join([tube([c+A(x,y0,-.075),c+A(x*.2,0,.130)],lambda v:.0026-.0010*v,(5,3,3)[L],1,C=(.30,.13,.06),K='leather',S='none') for x,y0 in((.0035,.004),(-.0035,-.003))]).bind('handL')
def bento(L): # a wooden box: rice with black sesame and a plum, salmon, egg, greens
    bx=lambda c,h,C,**k:_box(c,h,C,**k); c=A(-.030,-.075,0); O=[]; wood=(.42,.24,.12)
    O+=[bx((0,-.012,0),(.062,.003,.090),wood),bx((.060,.002,0),(.0025,.016,.090),wood),bx((-.060,.002,0),(.0025,.016,.090),wood),bx((0,.002,.088),(.062,.016,.0025),wood),bx((0,.002,-.088),(.062,.016,.0025),wood)]
    if L==2: O.append(bx((0,.004,0),(.056,.007,.084),(.55,.45,.35)))
    else:
        O.append(bx((0,.003,.042),(.056,.008,.042),(.80,.78,.72)))
        if L==0:
            r=np.random.default_rng(2); O+=[blob((-.05+.1*r.random(),.011,.008+.07*r.random()),(.0030,.0014,.0018),4,2,C=(.02,.02,.02),K='plain') for i in range(16)]+[blob((-.05+.1*r.random(),.0095,.006+.072*r.random()),(.006,.0035,.005),5,2,C=(.82,.80,.75),K='rubber') for i in range(18)]
        O+=[blob((0,.012,.042),(.0085,.006,.0085),(8,5)[L],(4,3)[L],C=(.45,.03,.05),K='rubber'),bx((-.030,.006,-.026),(.024,.010,.022),(.72,.28,.13)),bx((.030,.008,-.022),(.020,.010,.018),(.78,.55,.12))]+[blob((-.040+.020*i,.006,-.066),(.013,.010,.014),(7,5)[L],(4,3)[L],C=((.10,.22,.05),(.50,.10,.05),(.12,.26,.06),(.35,.22,.08),(.10,.20,.05))[i],K='rubber') for i in range(5)]
    M=join(O); M.turn(rot(0,0,pi/2)); return M.move(*c).bind('handL')
def _box(c,h,C,K='leather'):
    P=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); V=[];N=[];F=[]
    for ax in range(3):
        for s in(-1,1): f=[p for p in P if p[ax]==s]; f=[f[0],f[1],f[3],f[2]]; o=len(V); V+=f; n=np.zeros(3); n[ax]=s; N+=[n]*4; F+=[(o,o+1,o+2),(o,o+2,o+3)]
    return facing(Mesh(np.array(V)*A(*h)+A(*c),F,np.array(N),C=C,K=K,S='none'),True)
def book(L): # open in the left hand
    O=[]; n=(8,4,2)[L]
    for s in(1,-1):
        def S_(u,v,s=s): return np.stack([-.020-.012*np.sin(np.clip(u*1.3,0,1)*pi)*1.-.0*u,(v-.5)*.150-.085,s*u*.105+.004],-1)
        for sg,C in((-1,(.72,.69,.60)),(1,(.10,.16,.22))): M=grid(S_,np.linspace(0,1,n+1),np.linspace(0,1,2),C=C,K='page' if sg<0 else 'cloth',S='none'); M.N=np.tile(A(sg,0,0),(len(M.V),1)); M=facing(M); M.V[:,0]+=sg*.0015; M.U=np.stack([M.u*.105,M.v*.150],1); O.append(M)
    return join(O).bind('handL')
KIND['page']=18
