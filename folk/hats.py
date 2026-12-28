# People kit, part 7: headgear, faces, hands and the things people hold.
from cast import *
HB=('head',)
def crown(L,r=.1045,h=.095,y=.248,top=.90,dent=0.,slot='none',kind='straw',C=1.,sz=1.05,tilt=-.10,n=None,puff=0.):
    n=n or T3(L,40,14,8); M=lathe([(r*1.0,-.004),(r*1.01,.018),(r*(1+puff),h*.45),(r*(top+puff),h*.86),(r*top*.80,h*1.0),(r*top*.35,h*(1.02-dent)),(0,h*(1.0-dent))],n,sz=sz,S=slot,K=kind,B=HB,C=C,out=(0,0,0)); a=M.u*2*pi; M.U=np.stack([a*r,M.V[:,1]+np.hypot(M.V[:,0],M.V[:,2])*.6],-1); M.C*=(1+.05*np.sin(M.v*30))[:,None]*(.86+.16*ss(0,.6,M.v))[:,None]; return M.turn(rot(tilt,0,0)).move(0,y,-.012)
def brim(L,r=.1045,R=.20,y=.248,droop=.02,wave=.0,roll=0.,slot='none',kind='straw',C=1.,sz=1.05,tilt=-.10,arc=None,n=None,under=.55,th=.004):
    n=n or T3(L,48,16,9); m=T3(L,4,2,1); us=np.arange(n)/n; o=[]
    for sg in((1,-1) if L<2 else (1,)):
        def P(u,v): a=(u*2-1)*pi; k=v; q=r+(R-r)*k; f=1 if arc is None else np.clip(np.cos(a)*1.3-.2,0,1)**.45; q=r+(R-r)*k*f; yy=-droop*k*k*(.6+.4*np.cos(a*2))+wave*np.sin(a*3+1)*k*k+roll*np.abs(np.sin(a))**3*k*k; return np.stack([np.sin(a)*q,yy+sg*th/2*(1-k**6),np.cos(a)*(q-r+r*sz)],-1)
        M=grid(P,us,np.linspace(0,1,m+1),closed=True,out=(0,-sg*3,0),S=slot,K=kind,B=HB,C=C); a=(M.u*2-1)*pi; M.U=np.stack([a*.11,M.v*(R-r)],-1); M.C*=(1 if sg>0 else under)*(1+(.10*ss(.85,1,M.v)-.12*ss(.25,0,M.v)))[:,None]
        if L==2: M.K[:]=KIND[kind]
        o.append(M)
    M=join(o); return M.turn(rot(tilt,0,0)).move(0,y,-.012)
def hband(L,r=.1065,y=.256,w=.026,slot='accent',kind='cloth',C=1.,sz=1.05,tilt=-.10,h=0.):
    n=T3(L,40,14,8); a=np.arange(n)/n*2*pi-pi; p=np.stack([np.sin(a)*r,0*a+h,np.cos(a)*r*sz],-1); M=strip(p,p*A(1,0,1),w,.004,L,closed=True,S=slot,K=kind,C=C,edge=.6); M.bind('head'); return M.turn(rot(tilt,0,0)).move(0,y,-.012)
def under(L,C=1.): return [shell(hairline(.44,.02,-1.12,temple=.03),lambda a,t:.0085+0*t,L,C=C,m=T3(L,6,3,2),ridge=.002,nl=9)] # hair below a hat
def G_ngob(L): # the wide farmer's hat of palm leaf, on a cloth
    n=T3(L,38,16,9); o=[H_low(L)[0]]; 
    for sg in((1,-1) if L<2 else (1,)):
        M=lathe([(0,.080),(.052,.079),(.060,.067),(.108,.041),(.156,-.001),(.182,-.030)] if sg>0 else [(.096,.040),(.120,.024),(.156,-.007),(.182,-.030)],n,T3(L,5,4,3),S='none',K='straw',B=HB,out=(0,-2*sg,0),C=A(.93,.80,.55) if sg>0 else A(.60,.48,.30)); M.V[:,1]-=(sg<0)*.004; M.U=np.stack([M.u*2*pi*.10,M.v*.22],-1); M.C*=(1+.07*np.cos(M.v*42)*(sg>0)-.10*ss(.9,1,M.v))[:,None]; o.append(M.turn(rot(-.08,0,0)).move(0,.286,-.008))
    if L<2: r=lathe([(.182,-.030),(.186,-.034),(.182,-.038)],n,S='none',K='leather',B=HB,C=A(.62,.42,.24)); o.append(r.turn(rot(-.08,0,0)).move(0,.286,-.008)); o.append(hband(L,.106,.256,.030,slot='accent',kind='check',tilt=-.05)); o+=[lock([on(q*1.35,.10,.010)[0],A(q*.070,.10,.030),A(q*.030,.062,.066),A(0,.056,.074)],.0045,.6,L,slot='accent',kind='cloth',tip=.8,root=1.,light=0) for q in(1,-1)]
    return o
def H_low(L,C=1.): # combed back to a low knot
    return [join([shell(hairline(.50,.04,-1.14),lambda a,t:.0115+0*t,L,C=C,**BACK)]+bun((0,.150,-.108),.040,L,C)+[swoop(L,[(.32,1.18,.013),(-.12,.98,.021),(-.58,.62,.017),(-1.0,.22,.011),(-1.22,-.10,.007)],.0165,C=C)])]
def G_floppy(L): return H_under_long(L)+[crown(L,h=.088,C=A(.90,.78,.56)),brim(L,R=.182,droop=.026,wave=.012,C=A(.92,.80,.58)),hband(L,h=.014,w=.030)]
def H_under_long(L): return under(L)+[fall(L,1.05,2*pi-1.05,lambda a:-.165+.030*np.cos(a),out=.014,n=7,amp=.011,wave=.010,flare=.020,curl=.018,start=.30)]
def G_ranger(L): return under(L)+[crown(L,h=.100,dent=.16,top=.86,kind='leather',C=A(.52,.38,.24)),brim(L,R=.185,droop=.012,roll=.045,kind='leather',C=A(.54,.40,.25)),hband(L,h=.015,w=.024,slot='none',kind='leather',C=A(.24,.16,.10))]
def G_straw(L): return under(L)+[crown(L,h=.082,top=.94,C=A(.90,.76,.52)),brim(L,R=.158,droop=.006,roll=.014,C=A(.92,.78,.54)),hband(L,h=.014,w=.026)]
def G_cap(L,slot='accent',C=1.):
    lo=pch([0,1.2,1.9,pi],[.56,.42,.08,-.08]); ed=lambda a:lo(np.abs(a)); M=shell(ed,lambda a,t:.0185+.010*np.sin(t*pi)*np.cos(a*.5)**2-.0022*np.exp(-((np.abs(np.sin(a*3)))/.10)**2),L,ridge=0.,thin=1.,scal=0.,slot=slot,kind='cloth',tuck=.001,m=T3(L,7,4,2),n=T3(L,36,18,9)); a=(M.u*2-1)*pi; t=M.v; M.C=np.tile(A(1,1,1)*C,(len(M.V),1))*(1-.30*np.exp(-(np.abs(np.sin(a*3))/.07)**2)*(L==0)*ss(.03,.1,t)-.20*np.exp(-((t-.86)/.03)**2)*(L==0)+.10*ss(.6,.1,t))[:,None]; o=under(L)+[M]
    n,m=T3(L,(14,4),(8,2),(5,1)); 
    for sg in((1,-1) if L<2 else (1,)):
        def P(u,v): a=u*1.02; b0=on_(a,.545,.010); f=np.cos(a*1.15)**.7; out=np.stack([np.sin(a)*.35,0*a,np.cos(a)],-1); return b0+out*(v*.062*f)[:,None]+np.stack([0*a,-.014*v*v*f-.030*(np.abs(u)**2.2)*(.35+v*.65)+.006*v+sg*.0022*(1-v**8),0*a],-1)
        q=grid(P,np.linspace(-1,1,n+1),np.linspace(0,1,m+1),S=slot,K='cloth',B=HB,out=(0,.24-sg*2,.1),C=(.90 if sg>0 else .42)*C); q.C*=(1-.18*np.exp(-((q.v-.88)/.04)**2)*(L==0))[:,None]; q.U=np.stack([q.u*.1,q.v*.08],-1); o.append(q)
    if L==0: o.append(blob(on(0,1.5,.0235)[0],(.0075,.0045,.0075),6,3,S=slot,K='cloth',B=HB))
    return o
def on_(a,e,o): return on(a,np.full(np.shape(a),e),o)
def G_peak(L): # officer's cap without a badge
    n=T3(L,40,14,8); M=lathe([(.1045,0),(.1055,.034),(.127,.056),(.133,.064),(.117,.074),(0,.078)],n,sz=1.05,S='pants',K='cloth',B=HB,out=(0,.03,0)); M.V[:,1]+=.020*(M.V[:,2]/.13)*ss(.034,.06,M.V[:,1]); M.C*=(.9+.25*ss(.4,1,M.v))[:,None]; o=under(L)+[M.turn(rot(-.07,0,0)).move(0,.248,-.012),hband(L,.107,.248,.030,slot='trim',kind='cloth',h=.017,C=.8),brim(L,r=.1045,R=.152,y=.250,droop=.030,slot='none',kind='leather',C=A(.09,.09,.10),arc=1,under=.8)]
    if L<2: a=np.linspace(-1.1,1.1,9); p=np.stack([np.sin(a)*.111,.006+0*a,np.cos(a)*.111*1.05],-1); c=tube(p,.0038,4,8,S='none',K='metal',C=A(.98,.80,.38),B=HB); o.append(c.turn(rot(-.07,0,0)).move(0,.254,-.012))
    return o
def G_chef(L): 
    n=T3(L,32,16,8); 
    def P(u,v): a=u*2*pi; t=v; r=np.interp(t,[0,.28,.33,.62,.86,.97,1],[.1045,.1055,.113,.136,.126,.074,0]); y=np.interp(t,[0,.28,.33,.62,.86,.97,1],[0,.050,.056,.098,.128,.134,.134]); r=r*(1+.045*np.sin(a*11)*ss(.30,.45,t)*ss(1.0,.8,t)); return np.stack([np.sin(a)*r+.010*ss(.4,1,t),y,np.cos(a)*r*1.05],-1)
    M=grid(P,np.arange(n)/n,np.array([0,.28,.33,.48,.62,.78,.90,1.]) if L==0 else np.array([0,.28,.6,.9,1.]),closed=True,out=lambda v:np.stack([0*v,.06+0*v,0*v],-1),S='none',K='cloth',B=HB,C=A(.93,.92,.88)); a=M.u*2*pi; M.C*=(1+.13*np.sin(a*11)*ss(.30,.45,M.v))[:,None]; return under(L)+[M.turn(rot(-.08,0,0)).move(0,.248,-.012)]
def G_scarf(L): # a cloth tied over the hair
    ed=lambda az:hairline(.54,.12,-1.10)(az); M=shell(ed,lambda a,t:.018+.004*np.sin(a*6+t*5)*ss(.2,.8,t),L,ridge=.0,thin=.7,scal=0.,slot='accent',kind='batik'); M.C=np.tile(A(1,1,1),(len(M.V),1))*(1+.13*np.sin((M.u*2-1)*pi*6+M.v*5))[:,None]; o=[M]
    if L<2: c=on(pi,-.52,.028)[0]; o.append(blob(c,(.020,.016,.014),7,4,S='accent',K='batik',B=HB)); o+=[lock([c,c+A(.016*q,-.035,-.016),c+A(.030*q,-.085,-.018)],.022,.28,L,slot='accent',kind='batik',tip=.6,root=.4,light=.1,up=(0,0,-1)) for q in(1,-1)]
    o.append(shell(hairline(.555,.03,-.55),lambda a,t:.006+0*t,L,m=T3(L,3,2,1),ridge=.001)) if L==0 else None; return o
def G_twist(L): # white twisted headband
    n=T3(L,30,14,8); a=np.arange(n)/n*2*pi-pi; el=.50-.40*(1-np.cos(a))/2; p=on(a,el,.015); o=H_short(L,seed=4,vol=.85); 
    for k in((0,1) if L<2 else (0,)): q=p+(nrm(p-C0)*(.004*np.cos(a*9+k*pi))[:,None]+A(0,1,0)*(.007*np.sin(a*9+k*pi))[:,None]); q=np.vstack([q,q[:1]]); t=tube(q,.0095,T3(L,5,4,3),n,B=HB,C=A(.93,.91,.86),K='cloth',caps=None); o.append(t)
    return o
def G_dancer(L): # tall tiered crown of our own design, flowers at one side
    G=dict(S='trim',K='gild',B=HB); n=T3(L,20,12,6); o=H_bun(L,knot=(0,.165,-.108),kr=.040,loose=0); prof=[(.1045,0),(.108,.012),(.098,.020),(.101,.030),(.084,.040),(.080,.052),(.062,.060),(.066,.070),(.046,.082),(.049,.092),(.031,.106),(.034,.115),(.018,.135),(.011,.175),(.004,.215),(0,.235)]
    if L: prof=prof[::2]+[prof[-1]]
    M=lathe(prof,n,sz=1.04,out=(0,.05,0),**G); a=M.u*2*pi; M.U=np.stack([a*.09,M.V[:,1]],-1); M.C*=(1+.14*np.sin(M.v*46))[:,None]; o.append(M.turn(rot(-.13,0,0)).move(0,.270,-.018))
    k=T3(L,11,7,4) # upright leaves above the forehead
    for i in range(k):
        a=mix(-1.35,1.35,i/(k-1)); h=.030+.022*np.cos(a*1.1); b0=on(a,.56,.016)[0]; b0[1]=.268+.010*np.cos(a); nn=A(np.sin(a),.15,np.cos(a)); o.append(lock([b0,b0+A(0,h*.5,0)+nn*.004,b0+A(0,h,0)+nn*.010],.0115 if L<2 else .02,.35,L,slot='trim',kind='gild',up=nn,m=3,n=4,tip=.05,root=.9,light=.25))
    if L<2:
        for q in(1,-1): c=A(q*.088,.185,.000); o+=[lock([c,c+A(q*.016,.030,-.004),c+A(q*.020,.075,-.018),c+A(q*.012,.110,-.022)],.013,.35,L,slot='trim',kind='gild',up=(q,0,0),tip=.05,root=.8,light=.25),blob(c+A(q*.004,-.050,.002),(.006,.018,.006),6,4,**G)]
        for i in range(T3(L,7,3,0)): c=on(-1.15-.10*(i%3),.62-.115*i,.022)[0]; o.append(blob(c,(.0125,.0115,.0125),7,4,C=A(.97,.93,.86) if i%3 else A(.85,.35,.50),K='cloth',B=HB))
    return o
def H_flower(L): # low knot with a string of jasmine
    o=H_low(L)
    if L<2:
        n=T3(L,11,6,0); a=np.arange(n)/n*2*pi; o+=[blob(A(math.cos(t)*.043,.150+math.sin(t)*.041,-.122),(.0085,.0085,.0085),5,3,C=A(.97,.95,.88),K='plain',B=HB) for t in a]
    return o
def H_grey(L): return H_bun(L,knot=(0,.170,-.110),kr=.046)
def H_bald(L): # an old man's soft wreath of hair
    return H_shaved(L,bare_=1)+[fall(L,1.02,2*pi-1.02,lambda a:-.046+0*a,out=.010,n=9,amp=.007,start=.36,vs=(6,4,3)[L],curl=.012)]
def cookhair(L): return H_bun(L,knot=(0,.302,-.080),kr=.050)+[headband(L)]+([blob((q*.0935,.150,.004),(.0055,.0085,.0055),9,6,C=A(1.,.78,.34),K='gild',B=HB) for q in(1,-1)] if L<2 else [])+([tube([A(-.062,.318,-.120),A(.0,.304,-.078),A(.066,.290,-.040)],lambda v:.0028-.0012*v,7,4,caps=(1,1),C=A(.55,.30,.17),K='leather',B=HB),blob(A(-.064,.3185,-.1215),(.0068,.0068,.0068),10,6,C=A(.85,.20,.18),K='eye',B=HB)] if L==0 else [])
HAIRS=dict(cook=cookhair,bun=H_bun,low=H_flower,bob=H_bob,pony=H_pony,wavy=H_wavy,braids=H_braids,grey=H_grey,scarf=G_scarf,ngob=G_ngob,floppy=G_floppy,crown=G_dancer,
 short=lambda L:H_short(L,seed=1),messy=lambda L:H_short(L,seed=8,vol=1.35,messy=1.),side=H_side,shaved=H_shaved,curly=H_curly,bald=H_bald,cap=G_cap,peak=G_peak,ranger=G_ranger,straw=G_straw,chef=G_chef,twist=G_twist)
# ---------- heads: a few shapes; the faces are drawn on them from numbers (head.py drawn, jobs.py) ----------
FACES=dict(oval=dict(wide=.97,long=1.05,cheek=.94,chin=.95),round=dict(wide=1.05,long=.96,cheek=1.16,chin=1.05),heart=dict(wide=1.0,long=1.0,cheek=1.0,chin=.82),chubby=dict(wide=1.10,long=1.0,cheek=1.30,chin=1.25,nose=1.1,neck=1.1),
 man=dict(wide=.98,long=1.08,cheek=.96,chin=1.25,jaw=.5,fem=0.,nose=1.12,ear=1.08),square=dict(wide=1.03,long=1.08,cheek=1.0,chin=1.5,jaw=1.,fem=0.,nose=1.2,ear=1.08,neck=1.12),long=dict(wide=.92,long=1.18,cheek=.88,chin=1.1,jaw=.25,fem=0.,nose=1.25,ear=1.1),
 merry=dict(wide=1.10,long=1.02,cheek=1.32,chin=1.4,jaw=.3,fem=0.,nose=1.3,ear=1.05,neck=1.2),old=dict(wide=.98,long=1.04,cheek=1.02,chin=1.0,nose=1.18,ear=1.12),grandpa=dict(wide=.98,long=1.08,cheek=.98,chin=1.15,jaw=.3,fem=0.,nose=1.4,ear=1.28),
 full=dict(wide=1.16,long=1.05,cheek=1.42,chin=1.5,nose=1.1,nosew=1.15,neck=1.35),diamond=dict(wide=.95,long=1.08,cheek=1.05,chin=.78,nose=.95,nosel=1.35),flat=dict(wide=1.02,long=1.02,cheek=1.08,chin=.92,nose=1.1,nosew=1.45,nosel=.75),bulb=dict(wide=1.02,long=1.12,cheek=1.0,chin=1.3,jaw=.5,fem=0.,nose=1.55,nosew=1.12,ear=1.15),lean=dict(wide=.90,long=1.20,cheek=.84,chin=1.05,jaw=.2,fem=0.,nose=1.2,nosel=1.7,ear=1.08),
 child=dict(wide=1.06,long=.90,cheek=1.20,chin=.9,nose=.85,ear=1.05,neck=.78))
# ---------- things to hold: made for the left hand (palm towards -x, thumb side +z, fingers -y), mirrored for the right.
# What is gripped lies on the line x = -(.015 + r), y = -.088, along z; r as in body.py GRIP ----------
def gc(r,z=0.): return A(-.0150-r,-.088,z)
def ztube(r,z0,z1,L,n=9,k=2,bend=0.,rr=None,**kw): c=gc(r); return tube([c+A(0,0,z0),c+A(0,bend,(z0+z1)/2),c+A(0,0,z1)],rr or (lambda v:r+0*v),T3(L,n,4,3),T3(L,k,2,1),up=(1,0,0),**kw)
WOOD=A(.66,.44,.26); DARKW=A(.40,.25,.15); STEEL=A(.80,.80,.82)
def P_ladle(L):
    o=[ztube(.0065,-.055,.12,L,C=WOOD,K='leather'),ztube(.0042,.115,.235,L,n=7,k=1,C=STEEL*.93,K='metal')]; o[1].V[:,0]-=.0023
    q=lathe([(0,-.0262),(.012,-.0250),(.030,-.018),(.043,.002),(.0446,.0045),(.0412,.0045),(.0275,-.0105),(.0,-.0175)],T3(L,24,8,5),C=STEEL,K='metal'); q.C=q.C*(1-.35*(q.v>.6))[:,None]; o.append(q.turn(rot(-1.1,0,0)).move(*(gc(.0065,.270)+A(0,.004,0)))); return join(o).bind('handL')
def P_knife(L):
    c=gc(.0065); o=[ztube(.0088,-.062,.052,L,C=DARKW*.85,K='leather')]; V=[(0,.016,.050),(0,.018,.215),(0,-.046,.200),(0,-.054,.056)]
    for sg in(1,-1): m=facing(Mesh([A(sg*.0022*(1 if i<2 else .1),y,z)+c for i,(x,y,z) in enumerate(V)],[(0,1,2),(0,2,3)],np.tile(A(sg,0,0),(4,1)),C=A(.80,.82,.85),K='metal')); m.C[2:]=1.15; o.append(m)
    return join(o).bind('handL')
def P_wok(L): # in the left hand, the pan beyond the fist; shallow steel bowl with vegetables
    o=[ztube(.0125,-.06,.14,L,C=DARKW,K='leather')]; prof=[(0,-.050),(.060,-.044),(.110,-.018),(.138,.014),(.142,.017),(.135,.014),(.105,-.010),(.055,-.034),(0,-.040)]; q=lathe(prof,T3(L,30,14,7),C=A(.24,.23,.24),K='metal'); q.C=q.C*np.where(q.v<.5,1.,1.6)[:,None]
    f=[]; g=np.random.default_rng(4)
    for i in range(T3(L,9,5,2)): t=i*2.4; r=.018+.052*(i%4)/3; f.append(blob((math.cos(t)*r,-.022+.012*(i%2),math.sin(t)*r),(.024,.013,.018),T3(L,7,4,4),T3(L,4,3,2),R=rot(g.random(),g.random()*3,0),C=[A(.35,.60,.22),A(.90,.45,.16),A(.95,.85,.55),A(.80,.20,.14)][i%4],K='rubber'))
    P=join([q]+f); P.turn(rot(0,0,pi/2)); P.move(*(gc(.0125,.270))); P.move(.012,0,0); return join(o+[P]).bind('handL')   # its opening looks where the palm looks away from: -x is up in the act
def P_fan(L):
    n=T3(L,18,8,5); a=np.linspace(0,2*pi,n,endpoint=False); c=gc(.0065,.185); V=np.vstack([[c],[c+A(.003*math.sin(t*3),math.sin(t)*.092,math.cos(t)*.105) for t in a]]); F=[(0,1+i,1+(i+1)%n) for i in range(n)]; m=facing(Mesh(V,F,np.tile(A(1,0,0),(n+1,1)),C=A(.90,.74,.45),K='straw')); m.U=V[:,1:]; m.C[1:]*=.85; return join([m,ztube(.0065,-.055,.14,L,C=WOOD,K='leather')]).bind('handL')
def P_broom(L): # the brush at the little finger's end
    c=gc(.0125); o=[ztube(.0110,.42,-.78,L,k=3,C=A(.74,.56,.32),K='leather')]; k=T3(L,8,4,2)
    for i in range(k): x=(i/(k-1)-.5); o.append(lock([c+A(x*.02,0,-.74),c+A(x*.12,0,-.88),c+A(x*.25,0,-1.02)],.026,.5,L,slot='none',C=A(.80,.64,.36)*(.9+.2*(i%2)),up=(0,1,0),tip=.5,root=.4,light=.2,kind='straw'))
    o.append(ztube(.019,-.735,-.79,L,n=8,k=1,C=A(.80,.25,.22),K='cloth')); o[-1].V[:,0]+=.0065; return join(o).bind('handL')
def P_paddle(L): c=gc(.0125); return join([ztube(.0120,.40,-.55,L,k=2,C=WOOD,K='leather'),lock([c+A(0,0,-.50),c+A(0,0,-.62),c+A(0,0,-.85),c+A(0,0,-.98)],.055,.16,L,slot='none',C=A(.66,.45,.26),up=(0,1,0),tip=.6,root=.3,light=.15,kind='leather')]).bind('handL')
def P_cane(L): return join([ztube(.0112,.055,-.62,L,k=4,C=A(.52,.33,.19),K='leather'),blob(gc(.0125,.066),(.0195,.0195,.0175),T3(L,12,6,4),T3(L,7,4,3),C=A(.42,.26,.15),K='leather'),ztube(.0135,-.60,-.622,L,n=8,k=1,C=A(.15,.13,.13),K='rubber')]).bind('handL')
def P_flag(L):
    o=[ztube(.0055,-.07,.46,L,n=7,k=1,C=A(.90,.88,.84),K='metal')]; n=T3(L,8,3,1); c=gc(.0065)
    M=grid(lambda u,v:np.stack([.018*np.sin(u*7)*u,-u*.19-.004,.32+.13*v-.02*u],-1)+c,np.linspace(0,1,n+1),np.linspace(0,1,T3(L,3,2,1)+1),out=(-1,.1,.4),S='accent',K='cloth'); M.C*=(1+.18*np.sin(M.u*7))[:,None]; o.append(hang(M,9,1)); M.L=M.u*.8; return join(o).bind('handL')
def P_phone(L): # upright along the thumb, the screen away from the palm
    c=A(-.0195,-.092,.006); o=[box((0,0,0),(.0045,.029,.062),C=A(.12,.13,.16),K='rubber')]; s=facing(Mesh([(-.0051,y,z) for y,z in((-.0255,-.057),(.0255,-.057),(.0255,.057),(-.0255,.057))],[(0,1,2),(0,2,3)],np.tile(A(-1,0,0),(4,1)),C=A(.55,.78,.95),K='eye')); s.C[1:3]=A(.85,.92,1.); o.append(s); return join(o).move(*c).bind('handL')
def P_camera(L): # its side against the palm, the lens where the fingers point
    c=A(-.0150-.050,-.070,.006); o=[box((0,0,0),(.050,.022,.034),C=A(.16,.16,.18),K='leather'),box((0,.002,.039),(.020,.016,.009),C=A(.13,.13,.14),K='leather'),lathe([(0,.048),(.021,.048),(.027,.043),(.027,.0),(.0,.0)],T3(L,18,9,6),C=A(.10,.10,.11),K='metal').turn(rot(pi,0,0)).move(0,-.018,-.002)]
    if L==0: o+=[facing(Mesh(np.vstack([[[0,-.0665,-.002]],[[math.cos(t)*.019,-.0660,math.sin(t)*.019-.002] for t in np.arange(12)/12*2*pi]]),[(0,1+i,1+(i+1)%12) for i in range(12)],np.tile(A(0,-1,0),(13,1)),C=A(.22,.30,.48),K='eye')),box((.036,0,.037),(.007,.007,.005),C=A(.80,.25,.2),K='metal'),tube([(.048,.010,.022),(.075,.060,-.02),(.040,.130,-.10),(-.03,.130,-.10),(-.075,.060,-.02),(-.048,.010,.022)],lambda v:(.007,.002),4,12,C=A(.20,.17,.15),K='belt',caps=None)]
    M=join(o); return M.move(*c).bind('handL')
def P_tray(L): # flat on the open palm: up is -x
    n=T3(L,28,12,7); o=[lathe([(0,.004),(.150,.004),(.166,.014),(.169,.012),(.156,-.004),(0,-.004)],n,C=A(.42,.27,.17),K='leather')]
    if L<2: o+=[lathe([(0,.0),(.020,0),(.028,.030),(.030,.062),(.027,.060),(.022,.020)],T3(L,14,6,4),C=c,K='rubber').move(x,.005,z) for x,z,c in((.05,.04,A(.95,.72,.30)),(-.06,.02,A(.55,.80,.62)),(.0,-.07,A(.90,.45,.42)))]
    else: o.append(blob((0,.035,0),(.075,.035,.055),4,2,C=A(.80,.62,.48),K='rubber'))
    return join(o).turn(rot(0,0,pi/2)).move(-.021,-.080,.004).bind('handL')
def fruits(L,r0,y,n=(9,5,2)): return [blob((math.cos(i*2.4)*(.022+r0*(i%3)/2),y+.020*(i%2),math.sin(i*2.4)*(.022+r0*(i%3)/2)),(.036,.032,.034),T3(L,8,4,4),T3(L,5,3,2),C=[A(.95,.62,.16),A(.80,.20,.18),A(.45,.66,.25),A(.96,.80,.30)][i%4],K='rubber') for i in range(T3(L,*n))]
def P_basket(L): # hangs from the closed hand
    n=T3(L,20,9,6); b=lathe([(0,-.145),(.090,-.145),(.125,-.075),(.140,-.005),(.146,.0),(.140,.003),(.118,-.065),(0,-.095)],n,C=A(.74,.54,.30),K='straw'); b.U=np.stack([b.u*.85,b.V[:,1]],-1); a=np.linspace(0,pi,T3(L,11,6,4)); p=np.stack([0*a,np.sin(a)*.135-.005,np.cos(a)*.138],-1); o=[b,tube(p,.0075,T3(L,6,4,3),len(a)-1,up=(1,0,0),C=A(.60,.40,.22),K='straw')]+fruits(L,.055,.000)
    return join(o).move(*(gc(.0065)+A(0,-.130,0))).bind('handL')
def P_bag(L): # a cloth bag with two handles
    def S(u,v): a=u*2*pi; w=1+.10*np.sin(v*pi); return np.stack([np.sin(a)*.030*w*(1-.35*v),-.20*(1-v)+0*a-.105,np.cos(a)*np.abs(np.cos(a))**-.25*.095*w],-1)
    M=grid(S,np.arange(T3(L,20,10,6))/T3(L,20,10,6),np.linspace(0,1,T3(L,6,3,2)),closed=True,out=(0,-.2,0),S='accent',K='stripe'); M.C*=(.80+.25*M.v+.08*np.sin(M.u*31))[:,None]; bot=blob((0,-.300,0),(.029,.012,.090),T3(L,10,6,4),2,S='accent',K='cloth',C=.7); o=[M,bot]
    for x in(.012,-.012) if L<2 else (0,): o.append(tube([(x,-.115,.055),(x*.6,-.045,.040),(0,.0,0),(x*.6,-.045,-.040),(x,-.115,-.055)],lambda v:(.0065,.0025),4,T3(L,10,5,3),up=(1,0,0),S='accent',K='cloth',caps=None,C=.85))
    return join(o).move(*gc(.0065)).bind('handL')
def P_clip(L): M=join([box((0,0,0),(.006,.120,.085),C=A(.45,.30,.19),K='leather'),box((-.007,-.004,0),(.0025,.108,.076),C=A(.95,.94,.90),K='plain'),box((-.010,.108,0),(.004,.010,.028),C=STEEL,K='metal')]+([box((-.0102,y,-.006),(.0006,.0025,.055 if i%3 else .036),C=A(.45,.45,.52),K='plain') for i,y in enumerate(np.linspace(.07,-.085,8))] if L==0 else [])); return M.turn(rot(0,0,0)).move(-.024,-.115,.010).bind('handL')
def P_pen(L): return join([ztube(.0040,-.03,.085,L,n=7,k=1,C=A(.16,.24,.50),K='rubber')]).bind('handL')
def P_spoon(L): c=gc(.0040); return join([ztube(.0036,-.03,.095,L,n=6,k=1,C=STEEL,K='metal'),blob(c+A(0,0,.115),(.0060,.0135,.0210),T3(L,10,5,4),T3(L,5,3,2),C=STEEL,K='metal')]).bind('handL')
def P_cup(L): # iced tea with a straw
    c=gc(.0270); q=lathe([(0,-.055),(.022,-.055),(.027,.0),(.030,.055),(.0285,.056),(.026,.048),(0,.046)],T3(L,18,8,5),C=A(.86,.55,.26),K='rubber'); q.C=np.where((q.v<.55)[:,None],A(.88,.52,.22)*(.85+.4*q.v[:,None]),A(.97,.88,.74)); q.turn(rot(pi/2,0,0)); o=[q.move(*c)]
    if L<2: o.append(tube([c+A(.004,0,.03),c+A(.010,.010,.105)],.0035,T3(L,6,3,3),1,C=A(.85,.25,.25),K='rubber'))
    return join(o).bind('handL')
def P_map(L): # between both hands; hangs at the left one
    n=T3(L,8,4,2); f=lambda u,v:np.stack([-.020-.29*u,-.100+.105*(1-2*v)*1.,.010+.012*np.abs(np.sin(u*3*pi))+.0*v],-1); o=[]
    for sg in(1,-1): M=grid(f,np.linspace(0,1,n+1),np.linspace(0,1,T3(L,3,2,1)+1),C=A(.93,.89,.76),K='plain'); M.N=np.tile(A(0,0,sg),(len(M.V),1)); M=facing(M); M.C*=(1-.12*np.abs(np.sin(M.u*3*pi+pi/2)))[:,None]; M.C[(np.sin(M.u*11+M.v*5)>.55)]=A(.55,.74,.62); M.C[(np.sin(M.u*7-M.v*9)>.82)]=A(.55,.72,.86); o.append(M)
    return join(o).bind('handL')
def orient(Z,n): Z=nrm(A(*Z)); n=A(*n); q=nrm(np.cross(Z,n)); n=np.cross(q,Z); return np.stack([-n,-q,Z],1)   # hand space -> body space, as rod() in people.js
def P_rod(L): # fishing rod with a line that hangs straight down in the act fish
    c=gc(.0125); d=orient((0,.35,.92),(-.85,-.35,0)).T@A(0,-1,0); tip=c+A(0,0,1.55)+d*.06; o=[tube([c+A(0,0,-.16),c+A(0,0,.5),c+A(0,0,1.1)+d*.01,tip],lambda v:.0105*(1-.82*v),T3(L,7,4,3),T3(L,7,3,2),up=(1,0,0),C=A(.62,.44,.24),K='leather'),ztube(.0135,-.16,.07,L,k=1,C=A(.24,.17,.13),K='belt')]
    e=tip+d*1.05; o.append(tube([tip,(tip+e)/2,e],.0016 if L<2 else .003,3,2,C=A(.92,.92,.90),K='plain'))
    if L<2: o+=[blob(e,(.016,.022,.016),T3(L,8,5,4),T3(L,6,4,2),C=A(.88,.20,.16),K='rubber'),lathe([(.0,-.012),(.020,-.012),(.022,0),(.020,.012),(0,.012)],T3(L,12,6,4),C=A(.3,.3,.32),K='metal').turn(rot(0,0,pi/2)).move(*(c+A(-.032,0,.10)))]
    return join(o).bind('handL')
def P_shaker(L): q=lathe([(0,-.075),(.024,-.075),(.028,.030),(.027,.034),(.022,.062),(.014,.074),(0,.076)],T3(L,16,8,5),C=A(.84,.84,.86),K='metal'); return q.turn(rot(pi/2,0,0)).move(*gc(.0270)).bind('handL')
# ---- on the body
def P_lute(L): # small wooden lute, across the chest
    n=T3(L,18,10,6); Rm=rot(0,0,.38); body=lathe([(0,.034),(.075,.034),(.105,.030),(.112,.0),(.095,-.028),(0,-.036)],n,C=A(.70,.42,.20),K='leather'); body.C*=(1.1-.35*ss(.4,1,body.v))[:,None]; body.turn(rot(pi/2,0,0)); body.V*=A(1.25,.95,1); body.V[:,0]*=(1-.18*ss(0,.13,body.V[:,0])); o=[body,box((.30,0,.018),(.200,.019,.012),C=A(.38,.23,.13),K='leather'),box((.52,.0,.008),(.040,.028,.010),C=A(.55,.33,.17),K='leather')]
    if L<2: o.append(blob((.02,0,.030),(.036,.036,.006),T3(L,12,8,4),3,C=A(.10,.06,.04),K='plain')); o+=[tube([(-.075,y,.038),(.50,y*.6,.034)],.0011,3,1,up=(0,1,0),C=A(.95,.90,.75),K='metal') for y in((-.010,-.003,.004,.011) if L==0 else (-.006,.006))]; o+=[blob((.51+x,y,.012),(.010,.006,.006),5,3,C=A(.95,.88,.70),K='metal') for x in(-.012,.020) for y in(.032,-.032)]
    return join(o).turn(Rm).move(-.10,.020,.190).bind('torso')
def P_glasses(L):
    o=[]; z0=.0865
    for q in(1,-1):
        c=A(q*.0415,-.004,0); n=T3(L,16,9,6); a=np.arange(n+1)/n*2*pi; p=np.stack([c[0]+np.cos(a)*.0205,c[1]+np.sin(a)*.0225,0*a],-1); p=march(lambda x:bare(x),p*A(1,1,0),np.tile(A(0,0,1),(n+1,1)),.2)+A(0,0,.0055); o.append(tube(p,.0017,T3(L,5,4,3),n,up=(0,0,1),caps=None,C=A(.16,.11,.10),K='metal' if False else 'rubber'))
        if L<2: e=p[0] if q>0 else p[n//2]; o.append(tube([e,A(q*.088,.004,.040),A(q*.093,.002,-.008)],.0016,4,3,caps=None,C=A(.16,.11,.10),K='rubber'))
    m=march(lambda x:bare(x),np.array([[x,.001+.0,0] for x in(-.021,0,.021)]),np.tile(A(0,0,1),(3,1)),.2)+A(0,.002,.006); o.append(tube(m,.0017,T3(L,5,4,3),2,caps=None,C=A(.16,.11,.10),K='rubber')); M=join(o); M.V=M.V+EYE+DROP; return M.bind('head')
def P_bowl(L): return join([lathe([(0,-.070),(.050,-.066),(.088,-.030),(.094,.010),(.074,.040),(.070,.044),(.066,.040),(.080,.010),(0,-.050)],T3(L,24,10,6),C=A(.26,.22,.20),K='metal'),lathe([(.0,.062),(.012,.060),(.040,.054),(.074,.042)],T3(L,20,8,5),C=A(.85,.65,.32),K='metal')]).move(0,.02,.225).bind('torso')
def garland(c,rx,ry,L,C,tail=True): # threaded blossoms with a tassel
    o=[]; k=T3(L,13,6,0); a=np.arange(k)/max(k,1)*2*pi
    for i,t in enumerate(a): o.append(blob(c+A(math.sin(t)*rx,math.cos(t)*ry,0),(.0125,.0125,.0125) if L==0 else (.02,.02,.014),T3(L,5,4,3),T3(L,3,2,2),C=C if i%4 else A(.90,.25,.35),K='plain'))
    if tail and L<2: o+=[blob(c+A(0,-ry-.018,0),(.013,.018,.013),5,3,C=A(.85,.25,.42),K='plain'),lock([c+A(0,-ry-.02,0),c+A(0,-ry-.05,0),c+A(0,-ry-.080,0)],.011,.6,L,slot='none',C=A(.95,.92,.85),up=(0,0,1),kind='cloth')]
    return o
def P_flowers(L): # a tray of garlands and orchids before the belly, on a neck strap
    o=[box((0,0,0),(.150,.012,.090),C=A(.62,.44,.26),K='straw'),box((0,.022,.088),(.150,.020,.006),C=A(.70,.50,.30),K='straw')]; J=A(.97,.95,.86); O=A(.96,.70,.18); P=A(.78,.42,.72)
    for i,(x,c) in enumerate(((-.110,O),(-.045,J),(.022,O),(.090,J))): o+=garland(A(x,-.030,.100),.026,.040,L,c) if L<2 else [blob((x,-.02,.10),(.03,.05,.015),4,2,C=c,K='plain')]
    for i in range(T3(L,15,6,2)): t=i*2.4; o.append(blob((-.115+.23*((i*.382)%1),.030+.010*(i%2),-.055+.10*((i*.618)%1)),(.024,.018,.022) if L else (.017,.014,.017),T3(L,6,4,4),T3(L,3,2,2),C=[P,A(.95,.85,.92),O,A(.36,.58,.28)][i%4],K='plain'))
    if L<2:
        for q in(1,-1): o.append(tube([(q*.148,.01,-.03),(q*.120,.16,-.050),(q*.075,.31,-.13),(q*.045,.355,-.21)],lambda v:(.010,.002),4,T3(L,8,4,3),C=A(.80,.30,.28),K='belt',caps=None))
    return hang(join(o),-.03,.10,.7).move(0,-.02,.235).bind('torso')
PROPS={k:v for k,v in dict(ladle=P_ladle,knife=P_knife,wok=P_wok,fan=P_fan,broom=P_broom,paddle=P_paddle,cane=P_cane,flag=P_flag,phone=P_phone,camera=P_camera,tray=P_tray,basket=P_basket,bag=P_bag,clip=P_clip,pen=P_pen,spoon=P_spoon,cup=P_cup,map=P_map,rod=P_rod,shaker=P_shaker,lute=P_lute,glasses=P_glasses,bowl=P_bowl,flowers=P_flowers).items()}
RIGHT='ladle knife fan broom paddle cane flag phone camera pen spoon cup rod shaker'.split()   # usually in the right hand
def handpiece(L,p,k):
    M=Hand(1.,p,k).build(L); M.turn(rot(0,0,math.atan2(.066,.44)*.7)); M.turn(rot(-.10,.10,0)); return M
