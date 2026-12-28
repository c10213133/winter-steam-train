# People kit, part 6: the clothes of every job. Each function gives the pieces of one body at one level of detail (0 near, 1 usual, 2 far).
from cook import *
c_=hexc
def limbs(b,L,arm=.30,leg=None,foot='sandal',c1=A(.35,.22,.15),c2=A(.2,.15,.12),slot='none',sole=A(.55,.45,.36)):
    o=[b.bothsides(b.skarm(L,arm))] if arm is not None else []
    if leg is not None: o.append(b.bothsides(b.skleg(L,leg,1.1)))
    if foot: o.append(b.bothsides(b.mfoot(L,foot,c1=c1,c2=c2,slot=slot,sole=sole)))
    return o
def badge(b,L,u=.50,y=1.275,e=.018,C=A(.93,.86,.62),w=.13,h=.016): return None if L else b.panel(L,w,y,y+h,e,C=C,kind='metal',nu=2,nv=1,uc=u,skirt=False)
def pocket(b,L,u,y,e,w=.20,h=.075,slot='shirt',kind='cloth',C=1.,flap=True):
    if L==2: return []
    o=[b.panel(L,w,y,y+h,e,slot=slot,kind='apron' if kind in('cloth','denim') else kind,C=A(1,1,1)*C*.96,nu=4,nv=2,uc=u,skirt=False)]
    if flap and L==0: o.append(b.panel(L,w*1.06,y+h-.022,y+h+.004,e+.004,slot=slot,kind='apron' if kind in('cloth','denim') else kind,C=A(1,1,1)*C*1.04,nu=4,nv=2,uc=u,skirt=False)); o.append(b.bindt(button(b.on(u,y+h-.012,e+.008),b.onn(u,y+h-.012),.005,A(.85,.78,.62))))
    return o
def belt(b,L,e,C=A(.24,.15,.10),y=1.0,buckle=A(.92,.78,.42),w=.036):
    o=[b.ringband(L,y,w,e,.005,C=C,kind='belt')]
    if L<2: o.append(b.panel(L,.13,y-.022,y+.022,e+.008,C=buckle,kind='metal',nu=2,nv=2,skirt=False))
    if L==0: o.append(b.panel(L,.08,y-.012,y+.012,e+.012,C=C*.7,kind='leather',nu=1,nv=1,skirt=False))
    return o
def crossbag(b,L,side=1,C=A(.55,.36,.22),strap=A(.40,.26,.16),e=.026,size=1.): # strap from the far shoulder, bag at the hip
    n=T3(L,20,10,5); t=np.linspace(0,1,n); P=[]; N=[]
    front=[(-side*.50,1.40),(-side*.30,1.33),(side*.10,1.20),(side*.62,1.06),(side*1.15,.97)]; back=[(side*1.75,.955),(side*2.5,1.06),(side*3.0,1.20),(side*3.45,1.34),(side*3.62,1.405)]
    top=A(-side*.092,1.432+e,-.002); f=[b.on(u,y,e) for u,y in front]; k=[b.on(u,y,e) for u,y in back]; pts=[top,*f]; q=[*k,top]
    o=[]
    for Q in(pts,q): s=spline(Q)(np.linspace(0,1,max(4,n//2+2))); o.append(b.bindt(strip(s,s-np.stack([s[:,0]*.2,np.minimum(s[:,1],1.33),0*s[:,0]],-1),.026,.004,L,C=strap,K='belt')))
    c=b.on(side*1.42,.90,e+.034); R=rot(0,side*1.42,0); w=.085*size; m=box((0,-.01,0),(w,.066*size,.030),C=C,K='leather'); f=box((0,.026*size,.030),(w*1.03,.038*size,.006),C=C*1.12,K='leather'); parts=[m,f]
    if L==0: parts+=[button(A(0,.0,.037),A(0,0,1),.009,A(.95,.80,.45),K='metal')]
    for x in parts: o.append(x.turn(R).move(*c).bind('hips'))
    return o
def backpack(b,L,C=A(.22,.42,.46),C2=A(.85,.55,.25),e=.03,size=1.):
    z=-float(b.fb(1.22))-e-.055*size; o=[]; n,m=T3(L,(12,8),(8,5),(6,3)); S=lambda u,v:(lambda a,t:np.stack([np.sin(a)*(np.abs(np.sin(a))+1e-9)**-.35*.118*size*(1-.25*t**4),1.215+t*.175*size,z+np.cos(a)*(np.abs(np.cos(a))+1e-9)**-.35*.070*size*(1-.30*np.abs(t)**3)],-1))(u*2*pi,(v*2-1)); 
    M=grid(S,ring(L,14,8,6),np.linspace(0,1,m+1),closed=True,out=(0,1.215,z),K='cloth',C=C); M.C*=(1+.10*np.sin(M.V[:,1]*70)*(L==0))[:,None]; o.append(M); top=lathe([(0,1.0),(.6,.95),(1.,.0)],T3(L,14,8,6),K='cloth',C=C*1.1); top.V=top.V*A(.092*size,.045*size,.052*size)+A(0,1.375+.012*size,z); o.append(top)
    o.append(box((0,1.13,z-.072*size),(.080*size,.058*size,.018),C=C2,K='cloth'))
    if L<2: o.append(box((0,1.187,z-.074*size),(.084*size,.010,.022),C=C2*.75,K='leather')); o.append(tube([(-.12*size,1.09,z),(-.12*size,1.055,z-.02),(.12*size,1.055,z-.02),(.12*size,1.09,z)],.030,T3(L,8,5,4),4,up=(0,1,0),C=A(.62,.60,.48),K='cloth'))
    for x in o: x.bind('torso')
    o+=[b.bothsides(b.over(L,.100,1.06,1.16,.036,e-.010,.007,n=16,x1=.125,C=C*.72,kind='hem'))]; return o
def lanyard(b,L,C=A(.20,.40,.62),e=.018,card=A(.95,.95,.95)):
    if L==2: return []
    o=[b.bothsides(b.over(L,.066,1.15,1.40,.009,e,.002,n=10,x1=.012,C=C))]; o.append(b.panel(L,.21,1.065,1.150,e+.004,C=card,nu=2,nv=2,skirt=False)); 
    if L==0: o.append(b.panel(L,.20,1.128,1.149,e+.0055,C=C,nu=2,nv=1,skirt=False)); o.append(b.panel(L,.075,1.086,1.120,e+.0055,uc=-.08,C=A(.75,.58,.46),nu=1,nv=1,skirt=False))
    return o
def sash(b,L,e,slot='accent',kind='silk',y=1.02,w=.075,knot=True,u=.9,tail=.22,C=1.): # soft cloth belt with a knot
    e+=(0,.014,.020)[L]; o=[b.ringband(L,y,w,e,.007,slot=slot,kind=kind,C=C,tilt=lambda a:.010*np.sin(a*2+1))]
    if L<2: o.append(b.ringband(L,y+.012,w*.55,e+.005,.006,slot=slot,kind=kind,C=C*1.08 if np.ndim(C)==0 else C,tilt=lambda a:.014*np.sin(a*2+2.2)))
    if knot and L<2:
        p=b.on(u,y,e+.012); n=b.onn(u,y); o.append(b.bindt(blob(p,(.026,.022,.018),7,4,S=slot,K='cloth',C=C)))
        for q in(-1,1): f=[p,p+n*.018+A(.012*q,-.05,0),p+n*.020+A(.022*q,-tail*.6,0),p+n*.012+A(.020*q+.004,-tail,0)]; o.append(b.bindt(strip(spline(f)(np.linspace(0,1,T3(L,7,4,3))),n,.046,.004,L,S=slot,K=kind,C=C))); hang(o[-1],y-.02,tail,.9)
    return o
def shirt_tucked(b,L,t1=.36,ease=.013,neck='v',slot='shirt',kind='cloth',C=1.,collar=True,roll=0,cuff=0,placket=True,seed=0,hem=.97,sease=.016,bc=A(.92,.88,.80),closed=False):
    o=[b.top(L,hem=hem,neck='high' if closed else neck if not collar else 'v',ease=ease,tuck=1,slot=slot,kind=kind,C=C,seed=seed),b.bothsides(b.sleeve(L,t1=t1,ease=sease,slot=slot,kind=kind,C=C,roll=roll,cuff=cuff,seed=seed))]
    if collar: o.append(b.collar(L,slot=slot,kind=kind,C=C,ease=ease)); o.append(b.skchest(L,1.33,1.45) if L<2 and not closed else None)
    if placket and L<2: o.append(b.placket(L,hem+.02,1.42 if closed else 1.325,ease+.004,C=C,slot=slot,kind=kind,bc=bc))
    return o
def shirt_out(b,L,**k): o=shirt_tucked(b,L,hem=k.pop('hem',.86),**k); return o
# ---------- women ----------
def fruit(L):
    b=Fit('solidw'); E=.013; o=[b.top(L,hem=.86,neck='v',ease=E,loose=.014,kind='check',seed=3),b.bothsides(b.sleeve(L,t1=.93,ease=.013,kind='check',cuff=.05)),b.collar(L,kind='check',ease=E),b.pants(L,t1=.93,ease=.022,flare=.022,kind='batik',cuff=0)]
    if L<2: o+=[b.skchest(L,1.32,1.45),b.placket(L,.90,1.31,E+.004,kind='check')]
    f=lambda x,y:.007*np.sin(x*9+y*8)+.012*np.sin(np.clip((x+1)*1.5,0,3)*pi*1.0)**2*ss(.92,.80,y)*0; ap=A(.30,.46,.34); o.append(b.panel(L,lambda y:1.05+0*y,.72,1.00,E+.026,C=ap,kind='aprond',nu=12,nv=6,fold=f,fl=.10,round_=.04)); o.append(b.ringband(L,1.00,.040,E+.028,.004,C=ap*.8,kind='denim'))
    for x in(-.40,.40): o.append(b.panel(L,.34,.77,.90,E+.034,C=ap*1.12,kind='aprond',nu=4,nv=3,uc=x,fl=.10,fold=lambda x,y:.012*ss(.80,.9,y)*(1-x**4)))
    if L<2: o.append(bow(b,L,1.0,pi,E+.036,C=ap*.95,tail=.16)); o.append(b.over(L,-.062,1.22,1.33,.060,E+.018,.010,n=18,x1=-.072,C=1.,slot='accent',kind='stripe'))
    return b,o+limbs(b,L,.90,.88,'sandal',c1=A(.45,.28,.17))
def silkw(L):  # hostess: long silk skirt, fitted blouse, a sash across the breast
    b=Fit('slimw'); E=.009; o=[b.skirt(L,y0=.085,y1=1.03,e0=.011,slot='pants',kind='silk',shape=lambda k:.004*np.sin(k*pi)-.026*k,seed=2),b.top(L,hem=.965,neck='round',ease=E,seed=1,kind='cloth',tuck=0),b.bothsides(b.sleeve(L,t1=.50,ease=.010,cuff=.018,cslot='trim',ckind='silk'))]
    P=[(-.05,.985),(.30,1.12),(.40,1.24),(.52,1.34)]; p=[b.on(-.62,1.0,E+.007),b.on(-.30,1.10,E+.008),b.on(.12,1.21,E+.012),b.on(.42,1.31,E+.010),A(.118,1.405+.018,.024),A(.118,1.400+.018,-.028),b.on(pi-.52,1.30,E+.008),b.on(pi-.46,1.10,E+.008),b.on(pi-.50,.90,E+.012),b.on(pi-.54,.70,E+.02,)]; o.append(band(b,L,p,.115,E+.007,.005))
    o+=[b.ringband(L,1.012,.042,E+.010,.005,slot='trim',kind='gild')]
    if L<2: o.append(b.panel(L,.20,.985,1.040,E+.018,slot='trim',kind='gild',nu=4,nv=3,skirt=False)); o.append(b.bindt(blob(b.on(.46,1.30,E+.016),(.014,.017,.008),7,4,S='trim',K='gild')))
    if L==0: q=b.limb('arm',.92,.94,.004,L,10,1,C=A(1.,.8,.4),K='gild'); o.append(q)
    return b,o+limbs(b,L,.46,.80,'sandal',c1=A(.80,.62,.36),sole=A(.5,.36,.25))
def airw(L):  # airline and airport staff: short jacket, straight skirt, silk scarf
    b=Fit('slimw'); E=.011; o=[b.skirt(L,y0=.47,y1=1.02,e0=.010,slot='pants',kind='cloth',shape=lambda k:.004-.012*k,wrap=0),b.top(L,hem=.93,neck='v',ease=E,loose=.004,seed=2),b.bothsides(b.sleeve(L,t1=.90,ease=.010,cuff=.045,cslot='trim',ckind='cloth')),b.collar(L,ease=E,h=.026,point=.09,open_=.5)]
    if L<2: o+=[b.skchest(L,1.31,1.45),b.placket(L,.94,1.31,E+.004,nb=3,bc=A(.95,.80,.45)),b.ringband(L,1.055,.030,E+.004,.004,slot='pants',C=.9)]
    n=T3(L,20,10,6); a=np.arange(n)/n*2*pi-pi; p=b.out(a,1.424-.022*np.exp(-(a/.6)**2),.012); o.append(b.bindt(strip(p,b.outn(a,1.40+0*a)+A(0,.5,0),.030,.008,L,closed=True,S='accent',K='silk')))
    if L<2:
        c=b.on(.20,1.395,.020); o.append(b.bindt(blob(c,(.018,.016,.014),7,4,S='accent',K='cloth')))
        for q in((.040,-.030),(.012,-.052)): o.append(b.bindt(lock([c,c+A(q[0]*.6,q[1]*.5,.014),c+A(q[0],q[1],.012)],.020,.25,L,slot='accent',kind='cloth',up=(0,0,1),tip=.7,root=.4,light=.15)))
    o+=[badge(b,L,-.42,1.27,E+.004),b.bothsides(b.panel(L,.24,.965,.985,E+.006,nu=3,nv=1,uc=.72,C=A(1,1,1)*.85,slot='shirt',skirt=False)) if L==0 else None]
    legs=b.bothsides(b.skleg(L,.44,1.1)); legs.C*=A(.92,.88,.86); o.append(legs)
    return b,o+limbs(b,L,.88,None,'oxford',c1=A(.16,.15,.18),sole=A(.12,.11,.12))
def therap(L):
    b=Fit('slimw'); E=.013; o=[b.top(L,hem=.80,neck='deepv',ease=E,loose=.014,seed=4,C=1.),b.bothsides(b.sleeve(L,t1=.44,ease=.018,flare=.010,cuff=.026,cslot='trim')),b.pants(L,t1=.95,ease=.026,flare=.020,cuff=0)]
    if L<2: o.append(b.skchest(L,1.22,1.45)); q=[(.62,1.445),(.40,1.40),(.10,1.255),(-.22,1.13),(-.55,1.03)]; 
    if L<2: o.append(b.drape(L,[(-.62,1.428),(-.44,1.39),(-.12,1.25),(.22,1.12),(.55,1.03)],.032,E+.006,.004,slot='trim')); o.append(b.drape(L,[(.62,1.428),(.44,1.39),(.12,1.25),(-.22,1.12),(-.55,1.03)],.032,E+.010,.004,slot='trim')); o.append(b.hemring(lambda a:.80+0*a,lambda a:E+.016,L,'trim','cloth'))
    o+=sash(b,L,E+.010,slot='accent',kind='cloth',y=1.03,w=.060,u=-.95,tail=.20)
    return b,o+limbs(b,L,.40,.90,'sandal',c1=A(.70,.56,.38),sole=A(.6,.48,.34))
def dancer(L):  # classical dress of our own design: wrapped silk, golden collar, girdle and bracelets
    b=Fit('slimw'); E=.006; o=[b.skchest(L,1.24,1.45,full=True),b.top(L,hem=.985,neck='tube',ease=E,slot='shirt',kind='silk',seed=2),b.skirt(L,y0=.075,y1=1.03,e0=.012,slot='pants',kind='silk',shape=lambda k:.004*np.sin(k*pi)-.022*k,seed=5)]
    G=dict(slot='trim',kind='gild')
    # pleated front fall of the skirt, golden girdle with a long tongue
    o.append(b.panel(L,lambda y:.30+.10*(1-y),.10,.98,.026,slot='accent',kind='silk',nu=10,nv=10,fold=lambda x,y:.007*np.sin(x*14),fl=-.02)); o.append(b.ringband(L,1.018,.050,.018,.007,**G)); o.append(b.bindt(blob(b.on(0,1.018,.028),(.026,.024,.010),T3(L,10,6,4),T3(L,5,4,2),**dict(S='trim',K='gild')))); o.append(b.panel(L,lambda y:.16+.05*(1-y),.42,.985,.036,slot='trim',kind='silk',C=A(.62,.30,.26),nu=4,nv=6,fl=-.01))
    # breast cloth over the left shoulder, and the broad collar
    p=[b.on(-.75,1.06,E+.006),b.on(-.30,1.15,E+.008),b.on(.12,1.24,E+.012),b.on(.44,1.33,E+.008),A(.115,1.405+.010,.022),A(.115,1.400+.010,-.028),b.on(pi-.52,1.30,.012),b.on(pi-.42,1.05,.014),b.on(pi-.40,.80,.030),b.on(pi-.40,.55,.045)]; o.append(band(b,L,p,.125,E+.009,.005))
    n=T3(L,28,14,8); a=np.arange(n)/n*2*pi-pi
    for y,w,e in((1.405,.030,.010),(1.378,.034,.007)) if L<2 else ((1.39,.05,.012),): yy=y-.030*np.exp(-(a/.8)**2); o.append(b.bindt(strip(b.out(a,yy,e),b.outn(a,yy)+A(0,.4,0),w,.006,L,closed=True,S='trim',K='gild')))
    if L<2: o.append(b.panel(L,.17,1.262,1.338,.018,nu=4,nv=4,skirt=False,round_=0,**G)); o.append(b.bindt(blob(b.on(0,1.305,.028),(.012,.015,.008),7,4,C=A(.75,.12,.16),K='eye')))
    for t0,t1,e in((.255,.300,.006),(.86,.885,.005),(.895,.925,.006)): o.append(b.bothsides(b.limb('arm',t0,t1,e,L,T3(L,12,7,4),1,lip=.12 if L<2 else 0,S='trim',K='gild')))
    o.append(b.bothsides(b.limb('leg',.93,.975,.008,L,T3(L,12,7,4),1,S='trim',K='gild'))); return b,o+limbs(b,L,.0,.80,'bare')
def tourw(L):  # traveller: loose top, elephant trousers, cross bag
    b=Fit('slimw'); E=.012; o=[b.top(L,hem=.92,neck='wide',ease=E,loose=.016,seed=6),b.bothsides(b.sleeve(L,t1=.22,ease=.016,flare=.012)),b.pants(L,t1=.97,ease=.026,flare=.050,taper=.0,kind='elephant',cuff=.030,stack=.6)]
    if L<2: o.append(b.skchest(L,1.30,1.45))
    o+=crossbag(b,L,1,C=A(.72,.50,.30)); 
    if L==0: o.append(b.limb('arm',.90,.915,.004,L,10,1,C=A(.25,.55,.60))); o.append(b.limb('arm',.92,.935,.004,L,10,1,C=A(.85,.45,.25)))
    return b,o+limbs(b,L,.18,.92,'sandal',c1=A(.50,.32,.20))
def dressw(L):  # traveller in a flowered summer dress
    b=Fit('slimw'); E=.009; o=[b.top(L,hem=1.02,neck='wide',ease=E,seed=2,kind='floral'),b.bothsides(b.sleeve(L,t1=.15,ease=.014,puff=.016,kind='floral')),b.skirt(L,y0=.42,y1=1.04,e0=.012,slot='shirt',kind='floral',shape=lambda k:.010+.085*k**1.2,wrap=0,pleat=.010,npl=13,seed=3)]
    if L<2: o.append(b.skchest(L,1.28,1.45)); o.append(b.ringband(L,1.03,.030,E+.008,.005,slot='accent',C=1.)); o.append(bow(b,L,1.03,pi,E+.018,slot='accent',tail=.14))
    o+=crossbag(b,L,-1,C=A(.78,.62,.40),strap=A(.55,.38,.24),size=.9); return b,o+limbs(b,L,.10,.42,'sandal',c1=A(.86,.80,.70))
def officew(L):
    b=Fit('lankyw'); E=.010; o=shirt_tucked(b,L,t1=.52,ease=E,cuff=.03,seed=1,neck='v'); o+=[b.skirt(L,y0=.44,y1=1.035,e0=.012,slot='pants',kind='pinstripe',shape=lambda k:.004-.010*k,wrap=0)]; o+=[b.ringband(L,1.03,.028,.018,.004,C=A(.18,.13,.12),kind='leather')]
    o+=lanyard(b,L,C=A(.80,.35,.28)); legs=b.bothsides(b.skleg(L,.46,1.1)); o.append(legs); return b,o+limbs(b,L,.48,None,'oxford',c1=A(.55,.32,.28),sole=A(.2,.15,.14))
def girl(L):  # schoolgirl: white blouse with a bow, navy pleats
    b=Fit('teen'); E=.012; o=shirt_tucked(b,L,t1=.32,ease=E,sease=.020,seed=3,slot='shirt'); o+=[b.skirt(L,y0=.50,y1=1.03,e0=.012,slot='pants',shape=lambda k:.008+.060*k,wrap=0,pleat=.012,npl=16)]; o+=belt(b,L,.018,C=A(.20,.13,.10),y=1.015,w=.030)
    if L<2: o.append(bow(b,L,1.385,.02,E+.016,slot='accent',size=.8,tail=.08))
    o+=backpack(b,L,C=A(.62,.22,.26),C2=A(.80,.36,.34),size=.92); q=b.limb('leg',.80,1.06,.004,L,T3(L,12,7,4),T3(L,3,2,1),C=A(.95,.94,.92),K='knit'); o.append(b.bothsides(q)); return b,o+limbs(b,L,.28,.50,'oxford',c1=A(.12,.11,.12),sole=A(.10,.10,.10))
def granny(L):
    b=Fit('elder'); E=.013; o=[b.skirt(L,y0=.11,y1=1.03,e0=.013,slot='pants',kind='batik',shape=lambda k:.006-.018*k,seed=2),b.top(L,hem=.88,neck='v',ease=E,loose=.012,seed=5,kind='dots' if False else 'cloth'),b.bothsides(b.sleeve(L,t1=.55,ease=.015,flare=.006,cuff=.02,cslot='trim')),b.collar(L,ease=E,h=.020,point=.05)]
    if L<2: o+=[b.skchest(L,1.33,1.45),b.placket(L,.90,1.31,E+.004,nb=5,bc=A(.95,.90,.80))]
    p=[b.on(-.55,1.02,E+.010),b.on(-.50,1.18,E+.012),b.on(-.60,1.33,E+.008),A(-.118,1.405+.018,.016),A(-.05,1.44+.020,-.060),A(.05,1.44+.020,-.062),A(.118,1.405+.018,.016),b.on(.60,1.33,E+.008),b.on(.50,1.18,E+.012),b.on(.52,.96,E+.010)]; o.append(band(b,L,p,.092,E+.008,.006,n=T3(L,30,15,9)))
    return b,o+limbs(b,L,.52,.82,'flip',c1=A(.42,.26,.20),sole=A(.40,.30,.24))
def barist(L):
    b=Fit('lankyw'); E=.012; o=[b.top(L,hem=.90,neck='round',ease=E,loose=.006,seed=2,kind='knit'),b.bothsides(b.sleeve(L,t1=.40,ease=.012,roll=1,kind='knit')),b.pants(L,t1=.965,ease=.008,taper=.004,kind='denim',cuff=.035,cC=1.35)]
    ap=dict(slot='accent',kind='aprond'); wd=lambda y:np.interp(y,[.52,.95,1.03,1.10,1.30],[1.0,1.15,1.1,.62,.42]); o.append(b.panel(L,wd,.52,1.30,E+.016,nu=12,nv=12,fold=lambda x,y:.005*np.sin(x*8+y*5)*ss(1.0,.75,y),fl=.07,round_=.02,**ap))
    if L<2: o+=[b.ringband(L,1.035,.024,E+.020,.004,C=A(.45,.28,.17),kind='leather'),b.panel(L,.42,.76,.89,E+.026,nu=5,nv=3,fl=.07,C=A(1,1,1)*1.12,**ap),b.panel(L,.20,1.13,1.215,E+.024,nu=3,nv=2,uc=.10,C=A(1,1,1)*1.12,skirt=False,**ap),b.bothsides(b.over(L,.066,1.272,1.05,.020,E+.026,.004,eb=E+.004,n=26,C=A(.48,.30,.18),kind='belt',x1=float(b.on(.33,1.27)[0]))),bow(b,L,1.035,pi,E+.030,C=A(.45,.28,.17),tail=.12)]
    if L==0: o+=[b.bothsides(b.bindt(button(b.on(.40,1.285,E+.024),b.onn(.4,1.285),.008,A(.95,.72,.40),K='metal'))),b.panel(L,.02,1.15,1.235,E+.030,uc=.06,nu=1,nv=1,C=A(.9,.3,.2),skirt=False)]
    return b,o+limbs(b,L,.40,None,'trainer',c1=A(.92,.90,.86),sole=A(.95,.93,.88))
# ---------- men ----------
def tuk(L):  # driver of tuk-tuks and longtail boats: open vest, checked waist cloth, rolled trousers
    b=Fit('squarem'); E=.011; o=[b.top(L,hem=.90,neck='round',ease=E,slot='trim',seed=2,loose=.004),b.bothsides(b.sleeve(L,t1=.30,ease=.015,slot='trim')),b.pants(L,t1=.80,ease=.020,flare=.012,cuff=.045)]
    us=np.linspace(.42,2*pi-.42,T3(L,26,13,8)+1); vs=np.linspace(0,1,T3(L,9,5,3)+1); f=lambda a,y:.006*np.sin(a*5+1)*ss(1.1,.9,y)
    def P(u,v): y=.885+v*(1.425-.885); a=pi+(u-pi)*(1-.12*ss(.6,1,v)+.05*ss(.3,0,v)); return b.out(a,y,E+(.021,.027,.030)[L]+.010*ss(1.1,.88,y)+f(a,y),.05)
    M=grid(P,us,vs,out=(0,1.1,0),S='shirt',K='cloth'); y=M.V[:,1]; M.U=np.stack([M.u*.155,y],-1); M.C*=(1-.10*ss(1.1,.9,y)+.10*np.sin(M.u*5+1)*ss(1.1,.9,y))[:,None]; o.append(b.bindt(M))
    o.append(b.armhole(L,.0305,slot='shirt'))
    if L<2:
        for q in(0,-1): r=M.V[np.isclose(M.u,us[q])]; o.append(b.bindt(strip(r,b.outn(np.full(len(r),us[q]),r[:,1]),.024,.005,L,S='shirt',C=.72))) 
        o+=pocket(b,L,-.80,1.20,E+.034,w=.24,h=.075); o+=pocket(b,L,.80,.94,E+.042,w=.27,h=.09)
        if L==0: o.append(b.panel(L,.10,1.235,1.285,E+.038,uc=.80,C=A(.95,.93,.88),nu=2,nv=1,skirt=False))
    o+=sash(b,L,E+.019,slot='accent',kind='check',y=1.0,w=.080,u=-.35,tail=.26); return b,o+limbs(b,L,.26,.76,'sandal',c1=A(.34,.21,.14))
def officer(L):  # uniform: shoulder pieces, pockets with flaps, belt
    b=Fit('broadm'); E=.012; o=shirt_tucked(b,L,t1=.36,ease=E,cuff=.030,seed=2,bc=A(.88,.80,.55)); o+=[b.pants(L,ease=.012,cuff=0,stack=.8)]; o+=belt(b,L,.020)
    o+=[*(b.bothsides(p) for p in pocket(b,L,.62,1.215,E+.006,w=.21,h=.080)),badge(b,L,.62,1.308,E+.008,w=.12)]
    if L<2: e=b.over(L,.125,1.392,1.392,.044,E+.012,.007,n=8,slot='trim',x1=.125); o.append(b.bothsides(e))
    if L==0:
        for x in(.105,.145): o.append(b.bothsides(b.bindt(button(A(x,1.42-(x-.105)*.55+.012,.004),A(.2,1,.1),.007,A(.98,.82,.42),K='metal'))))
        c=[b.on(-.66,1.29,E+.012),b.on(-.80,1.23,E+.014),b.on(-.95,1.28,E+.012),b.on(-1.12,1.345,E+.012)]; o.append(b.bindt(tube(c,.0038,5,8,C=A(.95,.92,.85),K='cloth')))
    return b,o+limbs(b,L,.33,None,'oxford',c1=A(.13,.12,.13),sole=A(.09,.08,.09))
def monk(L):  # saffron robe over the left shoulder, long folds
    b=Fit('slimm'); o=[]; S=dict(slot='shirt',kind='cloth'); f0=lambda a,y:.0075*np.sin(a*7+y*22)+.004*np.sin(a*13-y*30)
    us=ring(L,40,18,10); ys=np.array([.13,.16,.30,.46,.62,.78,.92,1.04,1.14,1.23,1.30,1.36,1.405]) if L==0 else np.array([.13,.35,.65,.92,1.12,1.28,1.40]) if L==1 else np.array([.13,.6,1.05,1.40]); top=lambda a:1.408-.20*ss(.15,1.0,np.sin(-a))
    def P(u,v): a=(u*2-1)*pi; y0=np.interp(v,np.linspace(0,1,len(ys)),ys); y=np.where(y0>1.0,1.0+(y0-1.0)*(top(a)-1.0)/.405,y0); k=ss(.95,.13,y); return b.out(a,y,.016+.018*k+(.0085*np.sin(a*2-y*24+1)+.0035*np.sin(a*5-y*41))*ss(.13,.35,y)*(1.0 if L<2 else .4)+.012*ss(.22,.13,y)*np.sin(a*9),.030)
    M=grid(P,us,np.linspace(0,1,len(ys)),closed=True,out=(0,.8,0),S='shirt',K='cloth'); a=(M.u*2-1)*pi; y=M.V[:,1]; b.bindskirt(M); t=b.bindt(M.copy()); k=y>.86; M.B[k]=t.B[k]; M.U=np.stack([a*.16,y],-1); h=np.sin(a*2-y*24+1); M.C*=(1+.17*h+.07*np.sin(a*5-y*41)-.12*ss(.5,.1,y))[:,None]; o.append(M)
    if L<2: o.append(b.hemring(lambda a:.13+0*a,lambda a:.034+.012*np.sin(a*9)*(1 if L==0 else .5),L,'shirt','cloth',fl=.03,inn=.02))
    # the thick folded band over the shoulder and down the left side
    for i,(w,e,x) in enumerate(((.105,.030,0.),(.060,.040,.030))[:T3(L,2,1,1)]):
        p=[b.on(.95+x,.62,e+.030,.03),b.on(.70+x,.90,e+.010),b.on(.42+x,1.14,e),b.on(.46+x,1.32,e-.006),A(.122+x*.4,1.408+e*.6,.018),A(.124+x*.4,1.402+e*.6,-.030),b.on(pi-.55,1.28,e-.004),b.on(pi-.62,1.05,e)]; m=band(b,L,p,w,e-.002,.010,slot='shirt',kind='cloth',C=1.08-.08*i); b.bindt(m); lo=m.V[:,1]<.85; m.B[lo]=b.bindskirt(m.copy()).B[lo]; o.append(m)
    o.append(b.bothsides(b.skarm(L,0.))); o.append(b.skchest(L,1.16,1.45,full=True)); sl=b.sleeve(L,t1=.20,ease=.020,slot='shirt'); o.append(sl)
    q=[A(.150,1.36,.02),A(.21,1.20,-.01),A(.255,1.05,-.02)]; return b,o+limbs(b,L,None,.80,'sandal',c1=A(.50,.30,.18))
def waiter(L):
    b=Fit('lankym'); E=.010; o=shirt_tucked(b,L,t1=.93,ease=E,sease=.012,cuff=.05,seed=1,placket=True,closed=True); o+=[b.pants(L,ease=.010,cuff=0,stack=.8)]
    us=np.linspace(.20,2*pi-.20,T3(L,24,12,8)+1); vs=np.linspace(0,1,T3(L,8,4,3)+1)
    def P(u,v): y=.955+v*(1.42-.955); g=.70*ss(.35,.95,v)+.06*(1-v); a=pi+(u-pi)*(pi-.10-g*.72)/(pi-.20)*1.0; return b.out(a,y-.030*(np.abs(u-pi)/(pi-.2))**8*(1-v),E+(.010,.017,.022)[L]+.003*np.sin(a*4),.05)
    M=grid(P,us,vs,out=(0,1.1,0),S='accent',K='cloth'); M.U=np.stack([M.u*.155,M.V[:,1]],-1); M.C*=(1-.12*ss(1.1,.96,M.V[:,1]))[:,None]; o.append(b.bindt(M))
    o.append(b.armhole(L,.0205))
    if L==0:
        for y in(1.0,1.06,1.12): o.append(b.bindt(button(b.on(.0,y,E+.016),b.onn(0,y),.007,A(.90,.76,.45),K='metal')))
    wd=lambda y:1.18+0*y; o.append(b.panel(L,wd,.42,1.0,E+.022,C=A(.13,.13,.15),kind='apron',nu=12,nv=8,fold=lambda x,y:.006*np.sin(x*8+y*5)*ss(1.0,.75,y),fl=.06)); 
    if L<2: o.append(b.ringband(L,1.0,.030,E+.024,.004,C=A(.17,.17,.19))); p=b.on(0,1.402,E+.018); n=b.onn(0,1.40); o+=[b.bindt(lock([p+A(-.036*q,.0,0),p+A(-.018*q,0,.004),p],.017,.4,L,slot='trim',kind='cloth',up=(0,0,1),tip=.45,root=1.,light=.2)) for q in(1,-1)]+[b.bindt(blob(p+n*.004,(.008,.010,.007),6,4,S='trim',K='cloth'))]; o.append(bow(b,L,1.0,pi,E+.032,C=A(.17,.17,.19),tail=.18))
    return b,o+limbs(b,L,.90,None,'oxford',c1=A(.11,.10,.11),sole=A(.08,.07,.08))
def chef(L):  # very stocky cook: double breasted jacket, neckerchief, apron, towel
    b=Fit('stockym'); E=.013; o=[b.top(L,hem=.88,neck='high',ease=E,loose=.008,seed=3),b.bothsides(b.sleeve(L,t1=.56,ease=.018,roll=1,cslot='trim')),b.pants(L,ease=.014,kind='check',cuff=0,stack=1.1)]
    if L<2:
        o.append(b.panel(L,lambda y:np.interp(y,[.95,1.36],[.34,.46]),.95,1.385,E+.006,slot='shirt',C=A(1,1,1)*1.03,nu=6,nv=7,uc=.04,skirt=False)); o.append(b.ringband(L,1.425,.032,.014,.006,slot='shirt'))
        if L==0: o+=[b.bindt(button(b.on(x,y,E+.013),b.onn(x,y),.0085,A(.20,.18,.18))) for x in(-.22,.30) for y in(1.08,1.17,1.26,1.34)]
    n=T3(L,20,10,6); a=np.arange(n)/n*2*pi-pi; o.append(b.bindt(strip(b.out(a,1.418-.030*np.exp(-(a/.6)**2),.022),b.outn(a,1.40+0*a)+A(0,.5,0),.036,.012,L,closed=True,S='accent',K='cloth')))
    if L<2: c=b.on(0,1.375,.036); o.append(b.bindt(blob(c,(.018,.016,.014),7,4,S='accent',K='cloth'))); o+=[b.bindt(lock([c,c+A(.016*q,-.034,.010),c+A(.026*q,-.066,.004)],.020,.3,L,slot='accent',kind='cloth',up=(0,0,1),tip=.6,root=.4,light=.15)) for q in(1,-1)]
    ap=A(.90,.87,.80); st=lambda M:mix(A(1,1,1),A(.80,.60,.42),(.5*ss(.62,.85,noise(M.V*19+5))*ss(1.0,.7,M.V[:,1]))[:,None]); o.append(b.panel(L,lambda y:1.18+0*y,.46,1.0,E+.022,C=ap,kind='apron',nu=14,nv=9,fold=lambda x,y:.007*np.sin(x*8+y*5)*ss(1.0,.75,y),fl=.08,paint=st)); o.append(b.ringband(L,1.0,.050,E+.024,.006,C=ap*.94)); 
    if L<2: o.append(bow(b,L,1.0,pi,E+.034,C=ap*.95)); o.append(b.panel(L,.20,.70,1.01,E+.038,uc=-.85,C=A(.95,.93,.88),kind='stripe',nu=3,nv=5,fl=.08,fold=lambda x,y:.010*np.sin(x*4)))
    return b,o+limbs(b,L,.52,None,'oxford',c1=A(.13,.12,.12),sole=A(.09,.08,.08))
def sushi(L):  # wrapped jacket, apron with a broad band
    b=Fit('slimm'); E=.013; o=[b.top(L,hem=.88,neck='deepv',ease=E,loose=.010,seed=2),b.bothsides(b.sleeve(L,t1=.50,ease=.026,flare=.016)),b.pants(L,ease=.014,cuff=0)]
    if L<2: o.append(b.skchest(L,1.22,1.45)); o.append(b.drape(L,[(-.60,1.430),(-.44,1.39),(-.10,1.25),(.24,1.12),(.50,1.03)],.044,E+.007,.006,slot='accent')); o.append(b.drape(L,[(.60,1.430),(.44,1.39),(.10,1.25),(-.24,1.12),(-.50,1.03)],.044,E+.012,.006,slot='accent'))
    ap=A(.17,.20,.30); o.append(b.panel(L,lambda y:1.16+0*y,.42,1.0,E+.022,C=ap,kind='aprond',nu=12,nv=8,fold=lambda x,y:.006*np.sin(x*8+y*5)*ss(1.0,.75,y),fl=.06)); o.append(b.ringband(L,1.0,.055,E+.024,.006,C=ap*1.2,kind='denim')); 
    if L<2: o.append(bow(b,L,1.0,-.35,E+.034,C=ap*1.25,size=.9,tail=.14))
    return b,o+limbs(b,L,.44,None,'sandal',c1=A(.20,.16,.15))
def diver(L):  # wetsuit rolled down to the hips, sleeves knotted in front, tooth on a cord
    b=Fit('broadm'); wet=.13; o=[b.skchest(L,.98,1.45,full=True)]; m=o[0]; x,y=m.V[:,0],m.V[:,1]; ax=np.abs(x); fr=(m.V[:,2]>0)*1.; k=.30*np.exp(-((y-1.195-.02*np.abs(ax/.07-1))/.013)**2)*ss(.012,.04,ax)*ss(.16,.12,ax)+.22*np.exp(-(ax/.010)**2)*ss(1.30,1.22,y)+.14*(np.exp(-((y-1.13)/.007)**2)+np.exp(-((y-1.075)/.007)**2))*ss(.012,.02,ax)*ss(.075,.05,ax); m.C*=mix(A(1,1,1),A(.72,.60,.58),(k*fr)[:,None]); 
    R=dict(slot='none',kind='rubber'); wet=A(.115,.13,.155); o+=[b.pants(L,t1=.97,ease=.006,C=wet,cuff=0,stack=.25,y1=.99,**R)]
    o.append(b.ringband(L,.985,.075,.020,.020,C=wet*1.25,kind='rubber',tilt=lambda a:.008*np.sin(a*3))); o.append(b.ringband(L,.955,.022,.034,.006,slot='accent',kind='rubber'))
    if L<2:
        for s in(1,-1): p=[b.on(s*.75,.985,.034),b.on(s*.35,.965,.046),b.on(-s*.06,.950,.052+.010*s),b.on(-s*.20,.87,.050,.05),b.on(-s*.26,.75,.052,.05)]; o.append(b.bindt(tube(p,lambda v:(.030+.006*np.sin(v*9),.013),T3(L,8,5,4),T3(L,8,4,3),C=wet*1.35,K='rubber')))
        n=T3(L,20,10,6); a=np.arange(n)/n*2*pi-pi; o.append(b.bindt(strip(b.out(a,1.425-.075*np.exp(-(a/.5)**2),.003),b.outn(a,1.38+0*a)+A(0,.4,0),.005,.003,L,closed=True,C=A(.16,.12,.10)))); o.append(b.bindt(lock([b.on(0,1.352,.006),b.on(0,1.335,.010),b.on(0,1.310,.008)],.008,.6,L,slot='none',C=1.,up=(0,0,1)))); o[-1].C[:]=A(.95,.92,.84)
        q=b.limb('arm',.885,.925,.005,L,T3(L,12,7,4),1,C=A(.10,.10,.11),K='rubber'); o.append(q); o.append(b.bindarm(blob(b.armp(A(.905))[0]+A(.030,0,.0),(.011,.021,.020),8,4,C=A(.85,.55,.15),K='metal'),np.full(45,.905)) if L==0 else None)
    o.append(b.bothsides(b.skarm(L,0.))); return b,o+limbs(b,L,None,None,'bare')
def ranger(L):
    b=Fit('broadm'); E=.013; o=shirt_tucked(b,L,t1=.50,ease=E,sease=.018,roll=1,seed=4); o+=[b.pants(L,t1=.56,ease=.024,flare=.012,cuff=.040,stack=.5)]; o+=belt(b,L,.021,C=A(.36,.22,.13),w=.042)
    for u in(.60,-.60): o+=pocket(b,L,u,1.20,E+.007,w=.22,h=.090)
    if L<2:
        for s in(1,-1): o.append(b.bothsides(b.limb('leg',.30,.44,lambda t,a:.024+.012*ss(.1,.56,t)+.013*np.exp(-((np.abs(a)-1.57)/.55)**8)*(np.sin(a)>0),L,T3(L,16,9,5),2,S='pants',K='cloth',C=.95)) if s>0 else None)
        o.append(b.over(L,-.10,1.05,1.05,.030,E+.016,.005,x1=-.115,C=A(.36,.22,.13),kind='leather'))
        for q in(1,-1): c=b.on(0,1.13,.055)+A(.030*q,0,0); o.append(b.bindt(tube([c+A(0,.045,-.012),c,c+A(0,-.045,.010)],lambda v:.020+.010*v,T3(L,9,6,4),2,C=A(.16,.17,.15),K='rubber')))
        o.append(b.bothsides(b.over(L,.062,1.17,1.40,.012,E+.014,.003,n=12,x1=.030,C=A(.14,.13,.12),kind='leather')))
        o.append(b.panel(L,.24,.88,.995,.034,uc=1.35,C=A(.34,.21,.13),kind='leather',nu=4,nv=3,skirt=False))
    q=b.limb('leg',.80,1.03,lambda t,a:.010+.006*np.exp(-((t-.80)/.02)**2),L,T3(L,12,7,4),T3(L,3,2,1),C=A(.42,.30,.19),K='leather'); so=b.limb('leg',.76,.81,.012,L,T3(L,12,7,4),1,C=A(.70,.66,.52),K='knit'); o+=[b.bothsides(q),b.bothsides(so)]
    return b,o+limbs(b,L,.48,.52,'boot',c1=A(.44,.31,.19),c2=A(.85,.72,.45),sole=A(.20,.15,.11))
def tourm(L):  # backpacker
    b=Fit('slimm'); E=.013; o=[b.top(L,hem=.88,neck='round',ease=E,loose=.008,seed=3),b.bothsides(b.sleeve(L,t1=.33,ease=.018)),b.pants(L,t1=.54,ease=.026,flare=.014,cuff=.030,stack=.4)]
    if L<2: o.append(b.bothsides(b.limb('leg',.28,.42,lambda t,a:.026+.014*ss(.1,.54,t)+.012*np.exp(-((np.abs(a)-1.57)/.55)**8)*(np.sin(a)>0),L,T3(L,16,9,5),2,S='pants',K='cloth',C=.94))); o.append(b.ringband(L,1.165,.034,E+.0035,.0008,slot='trim')); o.append(b.ringband(L,1.115,.012,E+.0035,.0008,slot='trim'))
    o+=backpack(b,L); o.append(b.bothsides(b.limb('leg',.86,1.05,.005,L,T3(L,12,7,4),T3(L,2,1,1),C=A(.93,.92,.88),K='knit'))); return b,o+limbs(b,L,.30,.50,'trainer',c1=A(.50,.52,.56),sole=A(.93,.91,.86))
def tourh(L):  # holiday shirt, shorts, sandals
    b=Fit('broadm'); E=.014; o=[b.top(L,hem=.84,neck='v',ease=E,loose=.018,kind='floral',seed=1),b.bothsides(b.sleeve(L,t1=.38,ease=.022,flare=.008,kind='floral')),b.collar(L,kind='floral',ease=E,open_=.55,point=.06),b.pants(L,t1=.52,ease=.024,flare=.014,cuff=.012,stack=.4)]
    if L<2: o+=[b.skchest(L,1.28,1.45),b.placket(L,.86,1.29,E+.004,kind='floral',nb=5)]; o+=pocket(b,L,.55,1.20,E+.007,kind='floral',flap=False)
    if L==0: q=b.limb('arm',.885,.915,.005,L,12,1,C=A(.35,.22,.15),K='leather'); o.append(q)
    return b,o+limbs(b,L,.34,.48,'sandal',c1=A(.30,.20,.14))
def officem(L):
    b=Fit('lankym'); E=.011; o=shirt_tucked(b,L,t1=.93,ease=E,sease=.012,cuff=.045,seed=5,closed=True); o+=[b.pants(L,ease=.010,cuff=0,kind='cloth')]; o+=belt(b,L,.018)
    if L<2: o.append(b.panel(L,lambda y:np.interp(y,[1.03,1.075,1.33],[.02,.17,.10]),1.03,1.350,E+.010,slot='accent',kind='stripe' if False else 'dots',nu=2,nv=6,skirt=False)); o.append(b.panel(L,.085,1.345,1.392,E+.014,slot='accent',kind='dots',C=A(1,1,1)*.9,nu=2,nv=2,skirt=False)); o+=pocket(b,L,.62,1.215,E+.006,flap=False)
    o+=crossbag(b,L,-1,C=A(.22,.20,.22),strap=A(.16,.15,.16),size=1.35); return b,o+limbs(b,L,.90,None,'oxford',c1=A(.26,.17,.12),sole=A(.12,.09,.08))
def boy(L):  # schoolboy: white shirt, brown shorts, satchel
    b=Fit('child'); E=.014; o=shirt_tucked(b,L,t1=.36,ease=E,sease=.022,seed=3); o+=[b.pants(L,t1=.46,ease=.024,flare=.014,cuff=.020,stack=.4)]; o+=belt(b,L,.022,C=A(.25,.16,.10)); o+=backpack(b,L,C=A(.25,.38,.62),C2=A(.92,.72,.25),size=1.05); o.append(b.bothsides(b.limb('leg',.74,1.05,.006,L,T3(L,12,7,4),T3(L,3,2,1),C=A(.94,.93,.90),K='knit'))); return b,o+limbs(b,L,.32,.42,'trainer',c1=A(.93,.92,.90),sole=A(.90,.88,.84))
def grandpa(L):
    b=Fit('elderm'); E=.015; o=[b.top(L,hem=.86,neck='v',ease=E,loose=.014,seed=2,kind='pinstripe'),b.bothsides(b.sleeve(L,t1=.42,ease=.024,flare=.006,kind='pinstripe')),b.collar(L,kind='pinstripe',ease=E),b.pants(L,ease=.022,flare=.010,cuff=.02)]
    if L<2: o+=[b.skchest(L,1.33,1.45),b.placket(L,.88,1.32,E+.004,kind='pinstripe')]; o+=pocket(b,L,.60,1.20,E+.007,kind='pinstripe',flap=False)
    o+=[b.over(L,.118,1.16,1.20,.080,E+.020,.008,n=20,x1=.130,slot='accent',kind='check')]; return b,o+limbs(b,L,.38,.92,'sandal',c1=A(.34,.22,.15))
def music(L):  # indigo farmer's shirt, checked cloth round the waist
    b=Fit('slimm'); E=.014; o=[b.top(L,hem=.85,neck='v',ease=E,loose=.014,seed=6,kind='denim'),b.bothsides(b.sleeve(L,t1=.46,ease=.024,flare=.008,kind='denim')),b.pants(L,t1=.93,ease=.024,flare=.016,cuff=0)]
    if L<2: o+=[b.skchest(L,1.30,1.45),b.placket(L,.87,1.31,E+.004,kind='denim',nb=0)]; o+=[bow(b,L,y,.0,E+.010,C=A(.92,.90,.84),size=.36,tail=.05) for y in((1.30,1.19,1.08) if L==0 else ())]; o+=pocket(b,L,.55,.93,E+.026,kind='denim',flap=False,w=.26,h=.10)
    o+=sash(b,L,E+.012,slot='accent',kind='check',y=1.0,w=.075,u=.55,tail=.22); return b,o+limbs(b,L,.42,.90,'sandal',c1=A(.40,.25,.16))
def polo(L):  # crews and guides: polo shirt, radio, cargo trousers
    b=Fit('slimm'); E=.012; o=[b.top(L,hem=.88,neck='v',ease=E,loose=.006,seed=2,kind='knit'),b.bothsides(b.sleeve(L,t1=.32,ease=.016,cuff=.028,cslot='trim',ckind='knit',kind='knit')),b.collar(L,slot='trim',kind='knit',ease=E,h=.030,point=.05),b.pants(L,ease=.016,flare=.004,cuff=.02,stack=.9)]
    if L<2: o+=[b.skchest(L,1.33,1.45),b.placket(L,1.20,1.32,E+.004,kind='knit',nb=2)]; o+=[b.bothsides(b.limb('leg',.30,.44,lambda t,a:.020+.012*np.exp(-((np.abs(a)-1.57)/.55)**8)*(np.sin(a)>0),L,T3(L,16,9,5),2,S='pants',K='cloth',C=.95)),b.panel(L,.13,.885,.985,.034,uc=-1.3,C=A(.13,.13,.14),kind='rubber',nu=2,nv=2,skirt=False)]
    o+=lanyard(b,L,C=A(.95,.80,.35)); return b,o+limbs(b,L,.29,None,'trainer',c1=A(.20,.24,.30),sole=A(.90,.88,.84))
def porter(L):  # high-collared silk jacket and wrapped knee trousers
    b=Fit('slimm'); E=.012; o=[b.top(L,hem=.90,neck='high',ease=E,loose=.004,seed=1),b.bothsides(b.sleeve(L,t1=.93,ease=.011,cuff=.045,cslot='trim',ckind='silk')),b.pants(L,t1=.60,ease=.034,flare=-.004,kind='silk',cuff=.030,stack=.8,lowc=.05)]
    if L<2: o+=[b.ringband(L,1.430,.034,.011,.005,slot='trim',kind='silk'),b.placket(L,.92,1.415,E+.004,nb=6,bc=A(.98,.80,.40))]
    o+=[b.panel(L,lambda y:.16+0*y,.56,.97,.030,slot='pants',kind='silk',nu=6,nv=6,fold=lambda x,y:.008*np.sin(x*9),fl=.0)]; o+=sash(b,L,E+.010,slot='accent',kind='silk',y=1.02,w=.070,u=.8,tail=.30); return b,o+limbs(b,L,.90,.56,'sandal',c1=A(.40,.26,.16))
# ---------- winter: early trains, cool mornings ----------
def snood(b,L,e=.016,slot='accent',kind='knit',C=1.,ends=True): # a knitted scarf, twice round the neck, one end in front
    n=T3(L,20,10,6); a=np.arange(n)/n*2*pi-pi; o=[]
    for y,w,q in(((1.405,.050,e+.010),(1.440,.044,e+.002)) if L<2 else ((1.420,.075,e+.006),)): p=b.out(a,y-.020*np.exp(-(a/.7)**2),q); o.append(b.bindt(strip(p,b.outn(a,1.40+0*a)+A(0,.45,0),w,.014,L,closed=True,S=slot,K=kind,C=C)))
    if ends and L<2: c=b.on(.24,1.385,e+.020); n0=b.onn(.24,1.30); o.append(b.bindt(strip(spline([c,c+A(.006,-.07,.022),c+A(.010,-.16,.018),c+A(.012,-.25,.012)])(np.linspace(0,1,T3(L,7,4,3))),n0,.066,.010,L,S=slot,K=kind,C=C*.96)))
    return o
def hoodm(L):  # hooded jacket with a zip, jeans, trainers
    b=Fit('slimm'); E=.022; o=[b.top(L,hem=.85,neck='high',ease=E,loose=.010,seed=4,kind='knit'),b.bothsides(b.sleeve(L,t1=.93,ease=.022,cuff=.045,kind='knit',ckind='knit',cC=.86)),b.pants(L,ease=.016,flare=.004,cuff=.02,stack=1.2,kind='denim')]
    o.append(b.bindt(blob((0,1.392,-.086),(.116,.070,.062),T3(L,16,9,6),T3(L,9,5,4),S='shirt',K='knit',C=.96))); n=T3(L,18,10,6); a=np.arange(n)/n*2*pi-pi; o.append(b.bindt(strip(b.out(a,1.418-.020*np.exp(-(a/.6)**2),.020),b.outn(a,1.40+0*a)+A(0,.6,0),.052,.018,L,closed=True,S='shirt',K='knit',C=1.03)))
    if L<2: o+=[b.placket(L,.87,1.385,E+.004,nb=0,slot='trim',w=.018),b.ringband(L,.872,.040,E+.012,.006,slot='shirt',kind='knit',C=.86)]; o+=[b.bothsides(b.panel(L,.20,.91,1.02,E+.012,uc=.46,slot='shirt',kind='knit',C=A(1,1,1)*.92,nu=3,nv=3,skirt=False))]
    o+=backpack(b,L,C=A(.17,.19,.23),C2=A(.34,.37,.42),e=E+.006); return b,o+limbs(b,L,.90,None,'trainer',c1=A(.86,.86,.84),sole=A(.95,.94,.91))
def coatm(L):  # wool coat to the knee, scarf, dark trousers
    b=Fit('lankym'); E=.020; o=[b.top(L,hem=.96,neck='v',ease=E,loose=.004,seed=2),b.bothsides(b.sleeve(L,t1=.93,ease=.020,cuff=.040)),b.skirt(L,y0=.56,y1=1.03,e0=.026,slot='shirt',kind='cloth',shape=lambda k:.004+.030*k,wrap=0,seed=4),b.collar(L,ease=E,h=.040,point=.10,open_=.5),b.pants(L,ease=.010,cuff=0)]
    if L<2: o+=[b.skchest(L,1.31,1.45),b.placket(L,.96,1.30,E+.006,nb=3,bc=A(.16,.14,.14)),b.bothsides(b.panel(L,.22,.90,.925,E+.024,uc=.78,slot='shirt',C=A(1,1,1)*.82,nu=3,nv=1,skirt=False))]
    o+=snood(b,L,E); o+=crossbag(b,L,-1,C=A(.20,.17,.16),strap=A(.14,.13,.13),size=1.25); return b,o+limbs(b,L,.90,None,'oxford',c1=A(.20,.13,.10),sole=A(.10,.08,.08))
def coatw(L):  # belted coat, thick scarf, tights, ankle boots
    b=Fit('lankyw'); E=.018; o=[b.top(L,hem=.98,neck='v',ease=E,seed=1),b.bothsides(b.sleeve(L,t1=.91,ease=.018,flare=.006,cuff=.040)),b.skirt(L,y0=.47,y1=1.04,e0=.022,slot='shirt',kind='cloth',shape=lambda k:.006+.048*k,wrap=0,seed=5),b.collar(L,ease=E,h=.036,point=.09,open_=.5),b.ringband(L,1.035,.034,E+.012,.006,slot='shirt',kind='cloth',C=.74)]
    if L<2: o+=[b.skchest(L,1.31,1.45),b.placket(L,1.06,1.30,E+.006,nb=2,bc=A(.20,.15,.12)),b.panel(L,.09,1.012,1.058,E+.022,C=A(.60,.48,.30),kind='metal',nu=2,nv=1,skirt=False)]
    o+=snood(b,L,E); legs=b.bothsides(b.skleg(L,.44,1.1)); legs.C=legs.C*0+A(.13,.12,.14); legs.K[:]=legs.K; legs.S[:]=SLOT['none']; o.append(legs); return b,o+limbs(b,L,.88,None,'boot',c1=A(.17,.13,.12),c2=A(.30,.24,.20),sole=A(.10,.08,.08))
BODIES=dict(hoodm=hoodm,coatm=coatm,coatw=coatw,cook=cook,fruit=fruit,silkw=silkw,airw=airw,therap=therap,dancer=dancer,tourw=tourw,dressw=dressw,officew=officew,girl=girl,granny=granny,barist=barist,tuk=tuk,officer=officer,monk=monk,waiter=waiter,chef=chef,sushi=sushi,diver=diver,ranger=ranger,tourm=tourm,tourh=tourh,officem=officem,boy=boy,grandpa=grandpa,music=music,polo=polo,porter=porter)
def shoulder(b,L): # the round muscle over the joint, where the arm is bare
    c=b.sho+A(-.008,-.010,-.002); r=.0535*(.45+.55*b.arm)*(1.06-.06*b.fem); M=blob(c,(r*.98,r*1.02,r*1.0),T3(L,12,7,4),T3(L,8,4,3),S='skin',K='skin'); M.bind('torso','armL',ss(-.05,.03,M.V[:,0]-b.sho[0])*.75); return b.bothsides(M)
def soften(M,c,r,reach=.034): # one skin over the seam: the light runs on from the body to the arm
    from scipy.spatial import cKDTree
    k=np.nonzero((M.S==SLOT['skin'])&(np.linalg.norm(M.V-c,axis=1)<r))[0]
    if len(k)<4: return M
    T=cKDTree(M.V[k]); N=M.N.copy(); C=M.C.copy()
    for i,q in zip(k,T.query_ball_point(M.V[k],reach)):
        j=k[q]; w=np.exp(-(np.linalg.norm(M.V[j]-M.V[i],axis=1)/(reach*.5))**2)*np.clip((M.N[j]@M.N[i])+.35,0,1); f=ss(r,r*.6,np.linalg.norm(M.V[i]-c)); N[i]=nrm(mix(M.N[i],nrm((M.N[j]*w[:,None]).sum(0)),f)); C[i]=mix(M.C[i],(M.C[j]*w[:,None]).sum(0)/w.sum(),f*.8)
    M.N=N; M.C=C; return M
BARE=('monk','diver','dancer')
def make(n,L):  # twice, because the lower clothes want to know how far down the upper ones reach
    CUR.update(L=L,hem=None); BODIES[n](L); b,o=BODIES[n](L); o=[m for m in o if m is not None]
    if n in BARE:
        M=join(o+[shoulder(b,L)])
        for q in(1,-1): M=soften(M,b.sho*A(q,1,1)+A(-.01*q,-.01,0),.115)
        o=[M]
    return b,o
if __name__=='__main__':
    names=sys.argv[1:] or list(BODIES); ims=[]; T=dict(shirt='#7fb0a8',pants='#5a4a3a',accent='#c9402f',trim='#e0b25a')
    for n in names:
        t=time.time(); Ls=[]
        for L in(0,1,2): b,o=make(n,L); Ls.append(join(o))
        print(n,[len(m.F) for m in Ls],round(time.time()-t,1),flush=True); k=0; S=(300,470)
        for m,y in((Ls[0],-.35),(Ls[0],2.6),(Ls[1],-.35),(Ls[2],-.35)): ims.append(shot(m,S,y,.04,(0,.76,0),1.62,tint=T,q=1))
    sheet('/tmp/cast.png',ims,8)
