# People kit, part 3: hair and headgear. A combed shell with an edge that lifts off the skin, plus solid locks that taper to a point.
from head import *
C0=EYE+A(0,.020,-.012)            # the middle of the skull
def skull(d): return march(lambda p:bare(p-EYE),np.tile(C0,(len(d),1)),d,.2)   # the skin of the plain head in direction d
_az=np.linspace(-pi,pi,49); _el=np.linspace(-1.45,pi/2,30); _S=None
def skullr(az,el):
    global _S
    if _S is None:
        from scipy.interpolate import RegularGridInterpolator
        a,e=np.meshgrid(_az,_el,indexing='ij'); d=np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1).reshape(-1,3); r=np.linalg.norm(skull(d)-C0,axis=1).reshape(a.shape); _S=RegularGridInterpolator((_az,_el),r)
    a=(np.asarray(az)+pi)%(2*pi)-pi; return _S(np.stack([a,np.clip(el,_el[0],_el[-1])],-1))
def on(az,el,off=0.): az=np.atleast_1d(np.asarray(az,float)); el=np.broadcast_to(np.asarray(el,float),az.shape); r=skullr(az,el)+off; return C0+np.stack([np.sin(az)*np.cos(el)*r,np.sin(el)*r,np.cos(az)*np.cos(el)*r],-1)
def strands(u,seed=0): return noise(np.stack([u*9+seed,0*u+seed*.7,0*u],-1))
def lobe(x): return np.clip(np.abs(np.sin(x)),0,1)**.8     # broad strands: round backs with narrow furrows between them
def shell(edge,thick,L=0,ridge=.0030,nl=9,sweep=0.,n=None,m=None,tuck=.0012,C=1.,slot='hair',kind='hair',thin=.45,part=None,twist=0.,scal=.03):
    # the cap of hair. edge(az): elevation of the hairline; thick(az,t): thickness, t 0 at the crown .. 1 at the edge; nl broad strands run from the crown (or the parting) to the edge
    n=n or (40,20,11)[L]; m=m or (8,5,3)[L]; ts=np.concatenate([np.linspace(0,1,m)**1.1*.94,[1.0]])
    st=lambda az,t:lobe(az*nl/2+twist*t+.35*np.sin(az*2))
    def P(u,v):
        az=(u*2-1)*pi; t=v; g=st(az,t); e1=edge(az)-scal*(g-.7)*(np.abs(az)<1.3); el=1.5685+(e1-1.5685)*t; k=thick(az,t)*mix(1,thin,ss(.55,.98,t)*ss(1.5,.9,np.abs(az))); lk=ridge*(g-.6)*np.sin(np.clip(t*1.15,0,1)*pi*.55)**.8; k=k-(.0075*np.exp(-((az-part)/.05)**2)*ss(.02,.12,t)*ss(.85,.60,t) if part is not None else 0); roll=np.where(t>.88,np.sqrt(np.clip(1-((t-.88)/.12)**2,0,1)),1); return on(az,el,(k+lk)*roll-tuck*(1-roll))
    M=grid(P,np.arange(n)/n,ts,closed=True,out=tuple(C0),S=slot,K=kind,B=('head',)); az=(M.u*2-1)*pi; t=M.v; g=st(az,t); band=np.exp(-((t-.40+.06*np.sin(az*nl/2))/.12)**2)
    dp=np.exp(-((az-part)/.055)**2)*ss(.02,.12,t)*ss(.85,.60,t) if part is not None else 0*az; C=C*(1-.42*dp); M.C=(C*(.82+.24*g*ss(0,.25,t)+.52*band*g-.10*ss(.8,1,t)))[:,None]*mix(A(1,1,1),A(1.06,1.0,.94),band[:,None]); M.U=np.stack([az*.10,t*.18],-1); return M
def cat(K,v): # smooth way through the points K (k, n, 3) at v (n)
    k=len(K); x=np.clip(v,0,1)*(k-1); i=np.minimum(x.astype(int),k-2); f=(x-i)[:,None]; a=np.arange(len(v)); g=lambda j:K[np.clip(i+j,0,k-1),a]; p0,p1,p2,p3=g(-1),g(0),g(1),g(2); return .5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3)
def fall(L,a0,a1,hem,out=.020,n=7,amp=.0075,curl=.0,flare=0.,wave=0.,C=1.,start=1.5,us=None,vs=None,depth=0.,slot='hair',B=('head','torso',0.),edge=.10):
    # one broad curtain of hair from a0 round to a1, down to the height hem(az) (from the middle of the eyes), in n strands
    us=us or (46,18,9)[L]; vs=vs or (10,6,4)[L]
    def P(u,v):
        az=a0+(a1-a0)*u; g=lobe(u*n*pi/2*1.0); end=np.clip(np.minimum(u,1-u)/edge,0,1)**.5; s,c=np.sin(az),np.cos(az); y1=EYE[1]+hem(az)-.012*(g-.6); base=on(az,-.10,0.); rb=np.hypot(base[:,0],base[:,2]-C0[2]); yb=base[:,1]
        o=lambda k:(.004+(out+amp*(g-.6)*k)*end); K=[on(az,start,.005*end),on(az,min(.72,start*.62),o(.7)),on(az,min(.28,start*.24),o(1.)*1.12)]
        for q in(.0,.36,.70,1.0): y=yb+(y1-yb)*q; r=rb+o(1.)*1.15+flare*q-curl*q**3+wave*np.sin(q*7+az*2)*q; K.append(np.stack([s*r,y,C0[2]+c*r-depth*q],-1))
        return cat(np.array(K),v)
    M=grid(P,np.linspace(0,1,us+1),np.linspace(0,1,vs+1),out=tuple(C0-A(0,.05,0)),S=slot,K='hair' if slot=='hair' else 'cloth',B=B); g=lobe(M.u*n*pi/2); v=M.v; band=np.exp(-((v-.36)/.10)**2); M.C=(C*(.80+.24*g+.50*band*g-.16*ss(.75,1,v)))[:,None]*mix(A(1,1,1),A(1.06,1.0,.94),band[:,None]); M.U=np.stack([M.u*.4,v*.2],-1); M.bind('head','torso',.6*ss(.10,-.02,M.V[:,1])); return hang(M,.13,.16,.45)
def lock(P,w,th=.45,L=0,n=None,m=None,up=None,curl=0.,C=1.,B=('head',),slot='hair',tip=.12,root=.55,kind='hair',light=.5,shape=None):
    # one lock: a flat drop, w wide, th thick (part of w)
    f=spline(P); n=n or (6,4,3)[L]; m=m or (9,5,3)[L]
    if up is None: c=np.asarray(P,float).mean(0)-C0; up=c/np.linalg.norm(c)
    sh=shape or (lambda v:np.clip((root+(1-root)*np.sin(np.clip(v/.45,0,1)*pi/2))*(1-ss(.45,1.0,v)*(1-tip)),.02,2))
    M=tube(f,lambda v:(w*sh(v),w*th*sh(v)),n,m,up=up,caps=(0,0),S=slot,K=kind,B=B); a=M.u*2*pi; v=M.v; M.C=(.92+.16*np.sin(a)+light*np.exp(-((v-.38)/.16)**2)*(.5+.5*np.sin(a))-.20*ss(.7,1,v))[:,None]*A(1,1,1)*C; M.U=np.stack([M.u*w*2.4,v*.16],-1); return M
def hairline(front=.50,side=.05,back=-1.12,peak=0.,temple=.08):  # usual edge: forehead, before the ear, nape
    f=pch([0,.45,.85,1.15,1.45,1.75,2.2,pi],[front+peak,front,front-temple,side+.15,side-.35,side-.42,back+.16,back]); return lambda az:f(np.abs(az))
def fringe(L,a0,a1,low,n=5,out=.0150,amp=.0050,start=1.5,sweep=0.,C=1.,us=None): # hair over the forehead; low(az): elevation of its lower edge
    us=us or (30,12,6)[L]; vs=(6,4,2)[L]
    def P(u,v):
        az=a0+(a1-a0)*u; g=lobe(u*n*pi/2); end=np.clip(np.minimum(u,1-u)/.10,0,1)**.5; e1=low(az)-.055*(g-.5); el=start+(e1-start)*v; k=(.006+(out+amp*(g-.6))*end)*np.where(v>.8,np.sqrt(np.clip(1-((v-.8)/.2)**2*.85,0,1)),1); return on(az+sweep*np.sin(v*pi/2),el,k)
    M=grid(P,np.linspace(0,1,us+1),np.linspace(0,1,vs+1),out=tuple(C0),S='hair',K='hair',B=('head',)); g=lobe(M.u*n*pi/2); v=M.v; band=np.exp(-((v-.42)/.16)**2); M.C=(C*(.84+.20*g+.46*band*g-.06*ss(.7,1,v)))[:,None]*mix(A(1,1,1),A(1.06,1.0,.94),band[:,None]); M.U=np.stack([M.u*.2,v*.12],-1); return M
def swoop(L,pts,w,th=.45,C=1.,off=None,tip=.10,root=.55,m=None): # one broad strand over the head: (azimuth, elevation, lift)
    p=np.array(pts,float); q=on(p[:,0],p[:,1],p[:,2]); return lock(q,w*(1,1.1,1.4)[L],th,L,C=C,tip=tip,root=root,n=(8,5,3)[L],m=m or (10,5,3)[L],light=.45)
def bun(c,r,L=0,C=1.,tie=None):  # wound hair: a round knot with a few broad turns
    f=lambda a,b:lobe(a*1.5+b*2.2)
    def S(u,v): a=u*2*pi; b=(v-.5)*pi*.98; g=.93+.10*f(a,b); return np.stack([np.sin(a)*np.cos(b)*r*g,np.sin(b)*r*.88*g,np.cos(a)*np.cos(b)*r*g],-1)
    n=(22,10,6)[L]; M=grid(S,np.arange(n)/n,np.linspace(0,1,(10,6,4)[L]),closed=True,out=(0,0,0),S='hair',K='hair',B=('head',)); a=M.u*2*pi; b=(M.v-.5)*pi; M.C=(C*(.74+.34*f(a,b)+.35*ss(.45,.85,M.v)*ss(1,.8,M.v)))[:,None]*A(1,1,1); M.U=np.stack([(a*1.5+b*2.2)*.012,M.v*.1],-1); return [M.turn(rot(-1.0,0,0)).move(*c)]
def wisps(L,C=1.,nape=False): # single loose hairs at the temples and the neck
    if L: return []
    o=[]
    for q in(1,-1):
        for i,(a,e,d) in enumerate(((1.16,.12,.030),(1.22,.02,.040),(1.10,.30,.018))): p0=on(q*a,e,.006)[0]; o.append(lock([p0,p0+A(q*.006,-d*.5,.006),p0+A(q*(.004+.004*i),-d,.004+.004*i)],.0019,.7,0,C=C,n=3,m=4,tip=.1,light=.2))
    if nape:
        for a in(-.5,-.2,.15,.45): p0=on(pi+a,-.70,.006)[0]; o.append(lock([p0,p0+A(math.sin(a)*-.006,-.012,-.005),p0+A(math.sin(a)*-.012,-.026,-.002)],.0021,.7,0,C=C,n=3,m=3,tip=.1,light=.2))
    return [m if m is None else hang(m,m.V[:,1].max(),.03,.5) for m in o]
from body import hang
# ---- the styles ----
BACK=dict(nl=8,ridge=.0032)
def H_bun(L,C=1.,front=.50,vol=1.,knot=(0,.300,-.078),kr=.050,loose=1):  # combed back into a knot
    o=(wisps(L,C) if loose else [])+[shell(hairline(front,.04,-1.14),lambda a,t:(.0125+.004*np.cos(a*.5))*vol,L,C=C,**BACK)]+bun(knot,kr,L,C)
    if loose: o+=[swoop(L,[(-.30,1.15,.014),(.15,.95,.022),(.62,.62,.017),(1.02,.22,.012),(1.22,-.10,.008)],.0165,C=C,tip=.12)]+([swoop(L,[(-.34,1.12,.014),(-.70,.78,.018),(-1.02,.36,.014),(-1.20,.02,.008)],.0140,C=C,tip=.12)] if L<2 else [])
    return o
def H_bob(L,C=1.,length=-.078,fr=1):  # to the chin, turned in, with a fringe
    o=[shell(hairline(.50,.05,-1.14),lambda a,t:.015+0*t,L,C=C,**BACK),fall(L,.98,2*pi-.98,lambda a:length-.006*np.cos(a),out=.022,n=8,amp=.0105,curl=.030,flare=.014,C=C)]
    if fr: o.append(fringe(L,-1.08,1.08,lambda a:.245-.12*np.abs(a)**2.,n=6,C=C))
    return o
def H_pony(L,C=1.,front=.50,high=.42):
    o=wisps(L,C)+[shell(hairline(front,.04,-1.14),lambda a,t:.0125+0*t,L,C=C,part=.38,**BACK)]; r=on(pi,high,.014)[0]
    for k,(x,w) in enumerate(((0,.0300),(.024,.0215),(-.024,.0215)) if L<2 else ((0,.036),)): o.append(lock([r+A(x*.2,-.002,.010),r+A(x*.6,.022,-.026),r+A(x*1.1,-.020,-.056),r+A(x*1.3,-.090,-.058),r+A(x*.9+.006,-.150-.02*(k==0),-.030),r+A(x*.4+.010,-.178-.02*(k==0),-.006)],w,.62,L,up=(0,.3,-1),C=C*(1-.07*(k>0)),B=('head','torso',0),tip=.10,root=.5,n=(11,5,4)[L])); hang(o[-1],r[1]-.01,.17,1.)
    if L<2: b=lathe([(.0,-.011),(.019,-.010),(.0225,0),(.019,.010),(0,.011)],(10,6)[L],S='accent',K='cloth',B=('head',)); o.append(b.turn(rot(1.0,0,0)).move(*(r+A(0,.012,-.012))))
    o+=[swoop(L,[(.35,1.18,.014),(-.10,.98,.024),(-.55,.62,.019),(-.98,.22,.012),(-1.20,-.12,.007)],.0190,C=C)]+([swoop(L,[(.38,1.15,.014),(.72,.80,.018),(1.04,.36,.013),(1.20,.02,.008)],.0140,C=C)] if L<2 else []); return o
def H_wavy(L,C=1.,length=-.165):  # long, soft waves, parted at the side
    return [shell(hairline(.50,.05,-1.14),lambda a,t:.016+0*t,L,C=C,part=.44,**BACK),fall(L,1.02,2*pi-1.02,lambda a:length+.030*np.cos(a),out=.024,n=8,amp=.0125,wave=.012,flare=.020,curl=.018,C=C,us=(44,16,8)[L],vs=(12,7,4)[L]),
      swoop(L,[(.42,1.15,.016),(-.05,1.0,.027),(-.55,.66,.025),(-.98,.20,.021),(-1.20,-.30,.020),(-1.28,-.62,.016)],.0230,C=C,tip=.25),swoop(L,[(.44,1.12,.016),(.75,.80,.024),(1.02,.34,.022),(1.18,-.20,.020),(1.26,-.58,.015)],.0190,C=C,tip=.25)]
def H_short(L,C=1.,vol=1.,seed=0,messy=0.,**k):  # short at the sides, a soft tuft on top
    o=[shell(hairline(.50,.0,-1.10,temple=.05),lambda a,t:mix(.0190*vol,.0085,ss(.30,.72,t)),L,C=C,ridge=.0028,nl=10)]; g=np.random.default_rng(seed)
    T=[(-.62,.45),(-.20,.52),(.25,.50),(.66,.40)] if L==0 else [(-.45,.47),(.25,.50)]
    for i,(a,e) in enumerate(T): j=messy*(g.random()-.5); o.append(swoop(L,[(a*.25+.5,1.28,.012*vol),(a*.55+.30,1.08,.028*vol),(a*.85+.08+j*.3,.84,.030*vol+.008*messy),(a-.10+j*.4,e+.10+.10*messy*g.random(),.020*vol+.012*messy)],.0225,C=C*(1.04-.05*(i%2)),tip=.16,m=(7,4,3)[L]))
    return o
def H_shaved(L,C=.8,front=.50,bare_=0):
    s=shell(hairline(front,.02,-.86),lambda a,t:.0011+0*t,L,ridge=0.,tuck=-.0004,slot='skin',kind='skin',scal=0.); k=ss(.0,.34,1-s.v)[:,None]*(1-bare_); s.C=mix(A(1.0,.985,.98),A(.86,.85,.88),k)*(1+.035*s.N[:,1:2]); return [s]  # only a soft shadow of stubble
def H_side(L,C=1.,vol=1.):  # neat side parting
    o=[shell(hairline(.50,.0,-1.10,temple=.05),lambda a,t:mix(.0170*vol,.0085,ss(.35,.78,t)),L,C=C,ridge=.0024,nl=9,part=-.66)]
    for k in((0.,.5,1.) if L==0 else (.2,.9) if L==1 else (.5,)): o.append(swoop(L,[(-.62,1.02+.14*k,.010),(-.20+.2*k,1.08+.10*k,.026),(.42+.25*k,.88+.02*k,.026),(.98+.30*k,.50+.12*k,.012)],.0225,C=C*(1.05-.06*k),tip=.22,m=(8,4,3)[L]))
    return o
def H_curly(L,C=1.,vol=1.):  # a soft cloud
    ed=hairline(.50,.02,-1.14); o=[shell(ed,lambda a,t:.020*vol+0*t,L,C=C*.8,ridge=.0,nl=6)]; g=np.random.default_rng(3); N=(44,26,10)[L]
    for i in range(N):
        el=math.asin(1-(i+.5)/N*1.62); a=(i*2.39996)%(2*pi)-pi
        if el<ed(A(a))[0]+.04: continue
        r=(.0295,.034,.050)[L]*(.88+.24*g.random())*vol; b=blob(on(a,el,.019*vol)[0],(r,r*.9,r),(8,5,4)[L],(5,3,2)[L],S='hair',K='cloth',B=('head',)); d=nrm(b.V-on(a,el,-.02)[0]); b.C=(C*(.84+.22*b.N[:,1]+.40*np.exp(-((b.N@nrm(A(-.3,.7,.6))-1)/.16)**2)))[:,None]*A(1,1,1); o.append(b)
    return o
def H_braids(L,C=1.):  # two plaits, schoolgirl
    o=[shell(hairline(.50,.05,-1.14),lambda a,t:.0135+0*t,L,C=C,nl=8,ridge=.003),fringe(L,-.95,.95,lambda a:.26-.10*np.abs(a)**2,n=5,C=C)]
    for s in(1,-1):
        p=spline([on(s*1.95,-.20,.010)[0],A(s*.100,.110,-.028),A(s*.104,.070,-.006),A(s*.098,.030,.012),A(s*.092,-.008,.020)]); n=(7,5,3)[L]
        for i in range(n): t=(i+.35)/n; c=p(A(t))[0]; r=.0190*(1-.22*t); b=blob(c+A(.0045*(-1)**i,0,.003),(r,r*.92,r*.95),(9,5,4)[L],(5,3,2)[L],S='hair',K='hair',B=('head','torso',0.)); b.C=(C*(.95+.35*b.N[:,1]))[:,None]*A(1,1,1); b.L[:]=.8*t*t; o.append(b)
        if L<2: e=p(A(1.))[0]; o.append(blob(e+A(0,.003,0),(.0145,.007,.0145),8,3,S='accent',K='cloth',B=('head',))); o.append(lock([e,e+A(0,-.016,.002),e+A(0,-.034,0)],.0125,.8,L,C=C)); o+=[lock([e,e+A(.018*q,.010,.010),e+A(.030*q,.004,.010)],.009,.4,L,slot='accent',kind='cloth',tip=.7,root=.4,light=.1,up=(0,0,1)) for q in(1,-1)]
    return o
STY=dict(bun=H_bun,bob=H_bob,pony=H_pony,wavy=H_wavy,short=H_short,shaved=H_shaved,side=H_side,curly=H_curly,braids=H_braids)
