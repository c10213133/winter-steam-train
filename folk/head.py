# People kit, part 2: heads. One smooth, rounded form with a button nose and small ears. The face itself (eyes, brows, mouth, blush) is
# drawn per pixel by the game (people.js, kind "face"), from a handful of numbers for each person: see DRAWN. Here only the shape is made.
from core import *
from scipy.spatial import cKDTree
EYE=A(0,.19,.015)      # the middle of the head at eye height, while the parts are made
DROP=A(0,-.052,-.004)  # in the end everything on the head goes down to a short neck
SHAPE=dict(wide=1.,long=1.,deep=1.,cheek=1.,jaw=0.,chin=1.,top=1.,ear=1.,neck=1.,nose=1.,nosew=1.,nosel=1.,fem=1.)
def bare(p,f=SHAPE): # skull, full cheeks, small soft chin
    w=f['wide']; q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],-1)
    d=ell(q,(0,.026*f['top'],-.010),(.0865*w,.0850*f['top'],.0900*f['deep']))
    d=smin(d,ell(q,(0,-.034,.006),(.0765*w*(.92+.08*f['cheek']),.0520*f['long'],.0765)),.045)
    d=smin(d,ell(q,(.036*w,-.040,.026),(.0385*f['cheek'],.0340,.0410)),.035)
    d=smin(d,ell(q,(0,-.0790*f['long'],.0320),(.0240*f['chin'],.0190,.0270)),.042)
    if f['jaw']>0: d=smin(d,ell(q,(.036*w,-.060*f['long'],.008),(.0300*f['jaw']**.3,.0260,.0360)),.035)
    return d
class Head:
    def __init__(s,**k): s.f={**SHAPE,**k}
    def sdf(s,p):
        f=s.f; d=bare(p,f); n=f['nose']; z=s.zn
        return smin(d,ell(p,(0,-.0230,z+.0010),(.0072*n*f['nosew'],.0060*n*(.6+.4*f['nosel']),.0074*n*f['nosel'])),.0095)
    def build(s,L=0):
        f=s.f; s.zn=0; o=A(0,0,0)[None]; s.zn=float(march(lambda p:bare(p,f),o+A(0,-.023,0),A(0,0,1)[None],.2)[0,2])
        c0=A(0,0,-.004); g=(.118,.235,.42)[L]; ring=[]; r=0; 
        while r<2.75: m=1 if r==0 else max(3,int(round(pi*r*(np.sinc(r/pi) if r<2.2 else .36)/g))); a=np.linspace(-pi/2,pi/2,m+1) if r else A(0); ring.append(np.stack([r*np.cos(a),r*np.sin(a)],-1)); r+=g*(1 if r<1.5 else 1.35)
        G=np.concatenate(ring); G[np.abs(G[:,0])<1e-6,0]=0
        if L<2: # the button nose has corners of its own
            t=np.linspace(-pi/2,pi/2,(7,4)[L]); P=[[0,-.023]]+[[math.cos(a)*q,-.023+math.sin(a)*q*.85] for q in((.0032,.0064,.0096,.0140) if L==0 else (.0095,)) for a in t]; P=np.array(P); P[np.abs(P[:,0])<1e-6,0]=0; fr=march(s.sdf,np.stack([P[:,0],P[:,1],0*P[:,0]],-1),np.tile(A(0,0,1),(len(P),1)),.2); d=nrm(fr-c0); Q=np.stack([d[:,0],d[:,1]],-1)/np.maximum(1e-9,np.hypot(d[:,0],d[:,1]))[:,None]*np.arccos(np.clip(d[:,2],-1,1))[:,None]; Q[P[:,0]==0,0]=0; G=np.vstack([Q,G[cKDTree(Q).query(G)[0]>g*.62]])
        a=np.linalg.norm(G,axis=1); D=np.stack([G[:,0]*np.sinc(a/pi),G[:,1]*np.sinc(a/pi),np.cos(a)],-1); V=march(s.sdf,np.tile(c0,(len(G),1)),D,.2); V[G[:,0]==0,0]=0
        from scipy.spatial import Delaunay
        F=Delaunay(G).simplices; ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); F=F[ar>1e-9]; d=nrm(V-A(0,.020,-.012)); el=np.arcsin(np.clip(d[:,1],-1,1)); az=np.abs(np.arctan2(d[:,0],d[:,2])); F=F[~(el>edge(az)+.24)[F].all(1)]
        N=grad(s.sdf,V); N[V[:,0]==0,0]=0; N=nrm(N); x,y,z=V.T; C=np.ones((len(V),3))*(1.0+.035*N[:,1:2])*mix(A(1,1,1),A(.80,.70,.70),(.55*ss(-.45,-.95,N[:,1])*(y<-.05))[:,None])
        M=facing(Mesh(V,F,N,S='skin',K='skin',C=C,B=('head',)),True); front=(M.V[M.F][:,:,2]>.012).all(1); a=Mesh(V,M.F[front],N,S='skin',K='face',C=C,B=('head',)); a.U=V[:,:2]*10.; b=Mesh(V,M.F[~front],N,S='skin',K='skin',C=C,B=('head',)); all_=np.ones; parts=[drop(a,np.ones(len(a.F),bool)),drop(b,np.ones(len(b.F),bool))]
        H=join(parts); m=H.mirror(); m.U[:,0]*=-1; H=join([H,m]); n,k=((15,6),(7,4),(5,3))[L]; e=f['ear']; w=float(march(s.sdf,A(0,-.012,-.010)[None],A(1,0,0)[None],.2)[0,0])
        if L: E=blob((0,0,0),(.0095*e,.0195*e,.0130*e),n,k,S='skin',K='skin',B=('head',)); E.C=E.C*mix(A(1.,.88,.85),A(.92,.66,.62),(.8*np.exp(-((E.V[:,1]/e+.001)/.0095)**2-((E.V[:,2]/e-.002)/.0065)**2)*(E.V[:,0]>0))[:,None])
        else: # rim, inner fold, bowl and lobe
            def EP(u,v):
                a=u*2*pi; r=np.sin(v*pi/2)**.9; dn=ss(-.5,-1,np.sin(a)); y=np.sin(a)*r*.0200*(1-.06*dn); z=np.cos(a)*r*.0132*(1-.28*dn); h=.0075*np.sqrt(np.clip(1-r**6,0,1)); rim=np.exp(-((r-.83)/.11)**2)*(1-.75*dn*ss(.2,-.6,np.cos(a))); fold=np.exp(-((r-.52-.06*np.sin(a))/.09)**2)*ss(-.7,.5,np.cos(a+2.6))*.7; bowl=np.exp(-((r)/.40)**2); return np.stack([h+.0032*rim+.0020*fold-.0062*bowl*(1-dn),y,z],-1)*e
            E=grid(EP,np.arange(n)/n,np.linspace(0,1,k+1),closed=True,out=(-.01,0,0),S='skin',K='skin',B=('head',)); r=np.sin(E.v*pi/2)**.9; E.C=E.C*mix(A(1.02,.90,.87),A(.80,.50,.46),(.85*np.exp(-(r/.36)**2)+.35*np.exp(-((r-.68)/.07)**2))[:,None])
            B_=blob((-.001,0,0),(.0085*e,.0198*e,.0130*e),10,4,S='skin',K='skin',B=('head',)); B_=drop(B_,(B_.V[B_.F][:,:,0]<.0005).any(1)); E=join([E,B_])
        E.turn(rot(0,.35,-.12)).move(w+.0030,-.012,-.010)
        n,k=((20,6),(9,2),(5,1))[L]; r=.0300*f['neck']*(1.12-.12*f['fem'])
        def P(u,v): a=u*2*pi; R=r*(1+.24*v**3); return np.stack([np.sin(a)*R,-.040-.165*v,np.cos(a)*R*1.02-.018+.004*v],-1)
        K_=grid(P,np.arange(n)/n,np.linspace(0,1,k+1),closed=True,out=lambda v:np.stack([0*v,-.04-.165*v,-.018+0*v],-1),S='skin',K='skin',B=('head',)); K_.C*=mix(A(.78,.68,.68),A(1,1,1),ss(.22,.62,K_.v)[:,None]); K_.bind('head','torso',ss(.35,.95,K_.v))
        H=weld(join([H,E,E.mirror(),K_])); H.V=H.V+EYE; return H
def edge(az): return np.interp(np.abs(az),[0,.45,.85,1.15,1.45,1.75,2.2,pi],[.50,.50,.42,.20,-.30,-.30,-.70,-.86])   # where hair begins, seen from the middle of the skull
def weld(M):  # joins the halves along the middle
    k=np.round(np.concatenate([M.V*5e3,M.N*20,M.C*60,M.S[:,None],M.K[:,None]],1)).astype(np.int64); mid=np.abs(M.V[:,0])<1e-7; k[~mid,0]=np.arange((~mid).sum())+10**7; _,f,i=np.unique(k,axis=0,return_index=True,return_inverse=True); i=i.ravel(); M.F=i[M.F]
    for a in 'VNCSKUBL': setattr(M,a,getattr(M,a)[f])
    return M
# ---- the drawn face, in the measures of the head (metres before scaling, from the middle between the eyes)
DRAWN=dict(ex=.0415,ey=-.0040,ew=.0140,eh=.0190,  by=.0300,bt=.0030,ba=-.3,bl=.0290,  my=-.0470,mw=.0160,smile=.0060,freckle=0.,  blush=1.,mous=0.,stub=0.,laugh=0.,  lash=1.,iris='#4a2a17',  dimple=0.,grin=0.,crook=0.,  slant=0.,hood=0.,bag=0.)
def drawn(**k): f={**DRAWN,**k}; c=hexc(f['iris'])**2.2; return [round(float(x),5) for x in(f['ex'],f['ey'],f['ew'],f['eh'],f['by'],f['bt'],f['ba'],f['bl'],f['my'],f['mw'],f['smile'],f['freckle'],f['blush'],f['mous'],f['stub'],f['laugh'],*c,f['lash'],f['dimple'],f['grin'],f['crook'],0.,f['slant'],f['hood'],f['bag'],0.)]
def dabs(x): return np.abs(x)
def paint_face(px,py,skin,hair,f,blink=0.,talk=0.): # the same drawing as in people.js, for the quick preview; px, py arrays
    a=.0008; S=lambda e0,e1,x:ss(e0,e1,x); ex,ey,ew,eh,by,bt,ba,bl,my,mw,sm,fr,bs,mo,st,la,ir,ig,ib,lash,dim,grin,crook,_,sl,hood,bag,_=f; talk=max(talk,grin); c=np.tile(skin,(len(px),1)); q=np.abs(px); M=lambda c,k,t:c+(k-c)*np.clip(t,0,1)[:,None]
    c=c*M(np.ones_like(c),A(1.0,.60,.56),.55*bs*np.exp(-((q-.054)/.0170)**2-((py+.030)/.0125)**2)); c=c*M(np.ones_like(c),A(1.0,.66,.62),.40*bs*np.exp(-(px/.0095)**2-((py+.0225)/.0080)**2))
    c=M(c,c*A(.72,.52,.48),.55*S(.0022,.0,np.abs(py+.0318-.0022*(px/.007)**2))*S(.0085,.0050,q))
    if mo: y=py-(my+.0105); d=np.hypot((q-.0095)/.0125,(y+.10*(q-.009)-.0+.25*np.maximum(0,q-.012))/.0052); c=M(c,hair*1.1,S(1.08,.95,d)*mo)
    e=np.stack([(q-ex)/ew,(py-ey)/eh],-1); e=np.stack([e[:,0]+sl*e[:,1],e[:,1]-sl*e[:,0]],-1); ei=e; e=np.stack([e[:,0],np.where(e[:,1]>0,e[:,1]/(1-hood),e[:,1])],-1); r=np.hypot(e[:,0],e[:,1]); w=a/ew; o=1-blink
    sx=px*np.sign(1.)-np.sign(px)*ex; lid=e[:,1]-( -.35+1.6*o); inn=S(1+w,1-w,r)*S(.06,-.06,lid)*(o>.12)
    eye=np.tile(A(.93,.90,.86),(len(px),1)); ir_=np.hypot((e[:,0]+.03)/.92,(e[:,1]+.02)/.93); I=A(ir,ig,ib); col=M(np.tile(I*.55,(len(px),1)),I*2.6,S(.15,-.75,e[:,1])*.85); col=M(col,A(.010,.006,.005),S(.60,.52,np.hypot((e[:,0]+.03)/.92,(e[:,1]+.0)/.94))); col=M(col,I*.18,S(.86,.99,ir_)); eye=M(eye,col,S(1+w,1-w,ir_)); eye=eye*(1-.45*S(.35,1.0,e[:,1]))[:,None]
    h1=np.hypot((sx/ew+.26)/.30,(e[:,1]-.40)/.27); h2=np.hypot((sx/ew-.30)/.13,(e[:,1]+.42)/.12); eye=M(eye,A(1,1,1)*1.25,S(1.12,.90,h1)); eye=M(eye,A(1,1,1)*.8,S(1.2,.8,h2)*.8); c=M(c,eye,inn)
    up=S(-.10,.35,e[:,1]); th=.085+.10*lash*S(-.6,.9,e[:,0]); c=M(c,A(.030,.016,.012),S(1+th+w,1+th-w,r)*S(1-2*w,1.0,r)*up*(o>.5)); fl=S(.10,.0,np.abs(e[:,1]-.52-.55*(e[:,0]-.80))-.05*(1.35-e[:,0]))*S(.72,.80,e[:,0])*S(1.34,1.26,e[:,0]); c=M(c,A(.030,.016,.012),fl*lash*(o>.5))
    ya=.10+.42*(1-e[:,0]**2)-.25; c=M(c,A(.035,.018,.014),S(.10+w,.10-w,np.abs(e[:,1]-ya))*S(1.10,1.0,np.abs(e[:,0]))*(o<.35))
    bx=(q-(ex-.0135))/bl; yb=by+ba*(bx-.5)*.010+.0055*(1-(2*bx-1)**2); th=bt*(.62+.38*np.sin(np.clip(bx*1.1+.25,0,1)*pi)); dx=np.maximum(0,np.maximum(-bx,bx-1))*bl; c=M(c,hair*1.15,S(th+a,th-a,np.hypot(dx,py-yb)))
    t=px/mw; ym=my+sm*t*t+crook*t; ends=S(1.06,.98,np.abs(t)); 
    if talk>.05: op=talk*.0165*np.clip(1-t*t,0,1)**.6; ins=S(-a,a,ym-py)*S(-a,a,py-ym+op)*ends; m=np.tile(A(.16,.022,.022),(len(px),1)); m=M(m,A(.62,.16,.15),S(1.1,.9,np.hypot(px/(mw*.62),(py-(my-talk*.0165))/.0075))); m=M(m,A(.95,.92,.86),S(-a,a,py-(ym-.0042))*(talk>.3)); c=M(c,m,ins)
    lw=.00135*(1.15-.35*t*t); c=M(c,skin*A(.30,.13,.12),S(lw+a,lw-a,np.abs(py-ym))*ends); c=M(c,skin*A(.62,.40,.38),S(.0021,.0008,np.hypot(np.abs(t)*mw-mw*1.02,py-my-sm*1.05)));  c=c*(1-.13*np.exp(-(px/(mw*.55))**2-((py-my+.0085+.012*talk)/.0032)**2))[:,None]
    if la: 
        for k in(.0032,-.0022): lx=q-(ex+ew*1.32); c=M(c,skin*A(.55,.36,.33),S(.0010+a,.0010-a,np.abs(py-ey-k*1.4-lx*k*55))*S(0,.001,lx)*S(.0085,.0070,lx)*.75*la)
    if fr: n=noise(np.stack([px*430,py*430,0*px],-1)); c=M(c,c*A(.66,.44,.36),S(.70,.78,n)*np.exp(-((q-.032)/.026)**2-((py+.024)/.011)**2)*fr)
    if st: c=c*(1-.20*st*S(-.034,-.055,py+.35*np.maximum(0,.03-q)*0)*S(.0,.012,np.hypot(px/1.5,py-my)-.008))[:,None]
    return c
