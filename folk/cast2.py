# People kit, part 6b: more clothes, headgear and heads. Tops, trousers and dresses are plain cloth here: the prints come from people.js (PAT), so one cut gives many looks.
from hats import *
import cast
c_=hexc
def tankw(L):  # sleeveless top, linen shorts, cloth bag
    b=Fit('lankyw'); E=.010; o=[b.top(L,hem=.875,neck='wide',ease=E+.005,loose=.026,seed=8),b.pants(L,t1=.30,ease=.024,flare=.030,cuff=.014,stack=.2),b.armhole(L,.012,slot='shirt',C=.86)]
    if L<2: o.append(b.skchest(L,1.27,1.45))
    if L==0: o.append(b.limb('arm',.90,.913,.004,L,10,1,C=A(.92,.76,.42),K='gild'))
    return b,o+limbs(b,L,.0,.26,'sandal',c1=A(.72,.50,.32))
def maxiw(L):  # a long loose dress for a broad figure, thin belt of cord
    b=Fit('solidw'); E=.012; o=[b.top(L,hem=1.02,neck='wide',ease=E,seed=4),b.bothsides(b.sleeve(L,t1=.40,ease=.018,flare=.018,puff=.006)),b.skirt(L,y0=.16,y1=1.04,e0=.014,slot='shirt',kind='cloth',shape=lambda k:.012+.050*k,wrap=0,pleat=.007,npl=15,seed=6)]
    if L<2: o.append(b.skchest(L,1.28,1.45)); o.append(b.ringband(L,1.035,.018,E+.010,.006,slot='accent',kind='belt')); o.append(b.ringband(L,.200,.022,.073,.004,slot='trim',kind='hem'))
    if L==0: # a string of large beads
        n=15; a=np.linspace(-1.5,1.5,n); 
        for t in a: o.append(b.bindt(blob(b.on(t,1.395-.085*np.exp(-(t/.75)**2),.012),(.0095,.0095,.0095),6,4,S='accent',K='rubber')))
    return b,o+limbs(b,L,.34,.86,'sandal',c1=A(.55,.36,.24))
def teem(L):  # wide T-shirt, straight jeans, canvas shoes
    b=Fit('lankym'); E=.016; o=[b.top(L,hem=.83,neck='round',ease=E,loose=.016,seed=7),b.bothsides(b.sleeve(L,t1=.42,ease=.018,flare=.010)),b.pants(L,ease=.014,flare=.008,cuff=.030,stack=1.3,kind='denim',cC=1.25)]
    if L==0: q=b.limb('arm',.885,.918,.005,L,12,1,C=A(.16,.17,.20),K='rubber'); o.append(q)
    return b,o+limbs(b,L,.38,None,'trainer',c1=A(.90,.88,.84),sole=A(.96,.95,.92))
def uncle(L):  # an older man at ease: open collar, shirt over the belly, long linen trousers, loafers
    b=Fit('stockym'); b.belly=1.0; E=.014; o=shirt_out(b,L,t1=.40,ease=E,sease=.013,seed=6,hem=.82,neck='v'); o+=[b.pants(L,ease=.018,flare=.012,cuff=.0,stack=1.1)]; o+=pocket(b,L,.55,1.20,E+.007,flap=False)
    if L==0: o.append(b.limb('arm',.885,.915,.005,L,12,1,C=A(.80,.66,.34),K='metal'))
    return b,o+limbs(b,L,.36,None,'oxford',c1=A(.46,.30,.19),sole=A(.30,.20,.14))
def tunicw(L):  # long tunic with long sleeves over loose trousers
    b=Fit('slimw'); E=.013; o=[b.top(L,hem=.985,neck='round',ease=E,seed=9),b.skirt(L,y0=.56,y1=1.03,e0=.016,slot='shirt',kind='cloth',shape=lambda k:.010+.046*k,wrap=0,seed=4,pleat=.004,npl=9),b.bothsides(b.sleeve(L,t1=.93,ease=.016,cuff=.028,cslot='trim',ckind='cloth')),b.pants(L,t1=.975,ease=.022,flare=.022,cuff=.0,stack=.5)]
    if L<2: o+=[b.ringband(L,.585,.024,.070,.004,slot='trim',kind='hem'),b.placket(L,1.16,1.41,E+.004,nb=4,bc=A(.96,.86,.62)),b.skchest(L,1.36,1.45)]
    return b,o+crossbag(b,L,1,C=A(.34,.26,.30),strap=A(.28,.20,.22),size=.95)+limbs(b,L,.90,.95,'oxford',c1=A(.80,.72,.64),sole=A(.55,.46,.38))
def auntw(L):  # market woman: blouse, wrapped skirt, waist apron with the change in its pockets
    b=Fit('solidw'); E=.013; o=[b.skirt(L,y0=.17,y1=1.03,e0=.013,slot='pants',kind='batik',shape=lambda k:.006-.010*k,seed=7),b.top(L,hem=.87,neck='v',ease=E,loose=.016,seed=9),b.bothsides(b.sleeve(L,t1=.40,ease=.020,flare=.010,cuff=.018,cslot='trim')),b.collar(L,ease=E,h=.022,point=.06)]
    if L<2: o+=[b.skchest(L,1.31,1.45),b.placket(L,.98,1.30,E+.004,nb=4)]
    ap=dict(slot='accent',kind='aprond'); o.append(b.panel(L,lambda y:1.15+0*y,.62,1.01,E+.028,nu=12,nv=6,fold=lambda x,y:.006*np.sin(x*9+y*6),fl=.09,round_=.05,**ap)); o.append(b.ringband(L,1.01,.036,E+.030,.004,slot='accent',kind='denim',C=.85))
    if L<2: o+=[b.panel(L,.36,.78,.90,E+.038,nu=4,nv=3,uc=x,fl=.09,C=A(1,1,1)*1.14,**ap) for x in(-.45,.45)]; o.append(bow(b,L,1.01,pi,E+.036,slot='accent',tail=.16))
    return b,o+limbs(b,L,.36,.84,'flip',c1=A(.70,.28,.26),sole=A(.36,.28,.24))
def kidg(L):  # a small girl: T-shirt and a full skirt
    b=Fit('child'); E=.013; o=[b.top(L,hem=.965,neck='round',ease=E,seed=5,tuck=1),b.bothsides(b.sleeve(L,t1=.26,ease=.018,puff=.014)),b.skirt(L,y0=.52,y1=1.03,e0=.014,slot='pants',shape=lambda k:.012+.105*k**1.1,wrap=0,pleat=.014,npl=12,seed=2)]
    if L<2: o+=[b.ringband(L,1.02,.030,E+.010,.005,slot='accent',kind='cloth'),bow(b,L,1.02,pi,E+.020,slot='accent',tail=.12)]
    o.append(b.bothsides(b.limb('leg',.84,1.05,.006,L,T3(L,12,7,4),T3(L,2,1,1),C=A(.97,.94,.90),K='knit'))); return b,o+limbs(b,L,.22,.46,'trainer',c1=A(.88,.42,.46),sole=A(.96,.93,.88))
def kidb(L):  # a small boy on holiday: T-shirt, long shorts, sandals
    b=Fit('child'); E=.015; o=[b.top(L,hem=.86,neck='round',ease=E,loose=.010,seed=3),b.bothsides(b.sleeve(L,t1=.36,ease=.015,flare=.006)),b.pants(L,t1=.52,ease=.026,flare=.016,cuff=.018,stack=.4)]
    return b,o+limbs(b,L,.33,.48,'sandal',c1=A(.22,.34,.50))
def wetw(L):  # a diver in her full suit, coloured panels at the sides and arms
    b=Fit('slimw'); wet=A(.125,.14,.165); R=dict(slot='none',kind='rubber'); o=[b.top(L,hem=.97,neck='high',ease=.005,seed=2,tuck=1,C=wet,**R),b.pants(L,t1=.97,ease=.006,C=wet,cuff=0,stack=.2,**R),b.bothsides(b.sleeve(L,t1=.92,ease=.007,slot='accent',kind='rubber'))]
    if L<2: o+=[b.bothsides(b.panel(L,lambda y:np.interp(y,[.98,1.10,1.36],[.34,.22,.34]),.98,1.36,.012,slot='accent',kind='rubber',nu=3,nv=6,uc=1.42,skirt=False)),b.placket(L,1.0,1.42,.010,nb=0,C=wet*2.4,slot='none',w=.012,kind='rubber'),b.bothsides(b.limb('leg',.50,.60,.012,L,T3(L,16,9,5),1,C=wet*1.7,K='rubber')),b.ringband(L,1.425,.034,.010,.004,C=wet*.8,kind='rubber')]
    if L==0: o.append(b.limb('arm',.875,.915,.010,L,T3(L,12,7,4),1,C=A(.10,.10,.11),K='rubber'))
    return b,o+limbs(b,L,.90,None,'bare')+[b.bothsides(b.skleg(L,.95,1.1))]
def blazerm(L):  # an open jacket over a plain top: hotel managers, evening guests
    b=Fit('slimm'); E=.011; o=[b.top(L,hem=.96,neck='round',ease=E,tuck=1,seed=2,C=1.),b.pants(L,ease=.012,cuff=0,stack=.9),b.bothsides(b.sleeve(L,t1=.93,ease=.018,cuff=.030,slot='accent',ckind='cloth',cC=.92))]
    us=np.linspace(.20,2*pi-.20,T3(L,26,14,8)+1); vs=np.linspace(0,1,T3(L,9,5,3)+1)
    def P(u,v): y=.835+v*(1.425-.835); g=.42*ss(.45,1,v)+.05*(1-v); a=pi+(u-pi)*(pi-.12-g)/(pi-.20); return b.out(a,y,E+(.014,.020,.024)[L]+.004*np.sin(a*3)*(1-v)+.010*(1-v),.07)
    M=grid(P,us,vs,out=(0,1.1,0),S='accent',K='cloth'); M.U=np.stack([M.u*.155,M.V[:,1]],-1); M.C*=(1-.12*ss(1.05,.85,M.V[:,1]))[:,None]; o.append(b.bindt(M))
    if L<2: # lapels and pocket flaps
        for s in(1,-1): f=[b.on(s*.34,1.02,E+.024),b.on(s*.46,1.16,E+.028),b.on(s*.60,1.29,E+.026),b.on(s*.74,1.40,E+.022)]; k=T3(L,9,5,3); o.append(b.bindt(strip(spline(f)(np.linspace(0,1,k)),np.tile(nrm(A(s*.35,.1,1)),(k,1)),np.interp(np.linspace(0,1,k),[0,.55,1],[.010,.052,.030]) if False else .036,.004,L,S='accent',K='cloth',C=1.10)))
        o+=[b.bothsides(b.panel(L,.20,.915,.940,E+.034,uc=.95,slot='accent',nu=3,nv=1,C=A(1,1,1)*.86,skirt=False))]+belt(b,L,.016)
    return b,o+limbs(b,L,.90,None,'oxford',c1=A(.34,.21,.14),sole=A(.14,.10,.09))
cast.BODIES.update(tankw=tankw,maxiw=maxiw,teem=teem,uncle=uncle,tunicw=tunicw,auntw=auntw,kidg=kidg,kidb=kidb,wetw=wetw,blazerm=blazerm)
# ---- hair ----
def H_long(L,C=1.):  # long and straight, parted in the middle, over the shoulders
    return [shell(hairline(.50,.05,-1.14),lambda a,t:.0135+0*t,L,C=C,part=.0,**BACK),fall(L,1.0,2*pi-1.0,lambda a:-.215+.045*np.cos(a),out=.014,n=9,amp=.0075,flare=.014,curl=.004,C=C,us=(44,16,8)[L]),
      swoop(L,[(.02,1.25,.012),(-.30,1.02,.019),(-.74,.66,.017),(-1.08,.18,.014),(-1.20,-.34,.013),(-1.24,-.62,.012)],.0190,C=C,tip=.3),swoop(L,[(-.02,1.25,.012),(.30,1.02,.019),(.74,.66,.017),(1.08,.18,.014),(1.20,-.34,.013),(1.24,-.62,.012)],.0190,C=C,tip=.3)]
def H_lob(L,C=1.):  # to the shoulders, swept to one side, no fringe
    return [shell(hairline(.50,.05,-1.14),lambda a,t:.0145+0*t,L,C=C,part=-.55,**BACK),fall(L,1.0,2*pi-1.0,lambda a:-.108-.012*np.cos(a),out=.018,n=8,amp=.0090,curl=.012,flare=.004,C=C),
      swoop(L,[(-.52,1.14,.012),(-.05,1.04,.026),(.50,.74,.026),(.95,.32,.020),(1.18,-.14,.017),(1.24,-.52,.014)],.0230,C=C,tip=.25),swoop(L,[(-.56,1.12,.012),(-.84,.78,.018),(-1.08,.30,.015),(-1.20,-.25,.013)],.0160,C=C,tip=.25)]
def curls(L,ed,thick,N,size,deep,seed,n,m,C=1.,ring=0,w=.0085): # one soft mass of curls: rounded tufts that run into each other, dark between them, a few loose ends
    k=np.arange(N); el=np.arcsin(1-(k+.5)/N*1.75); az=(k*2.39996)%(2*pi)-pi; g=np.random.default_rng(seed); Q=nrm(np.stack([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)],-1)+g.normal(size=(N,3))*.05)
    def h(d): a=np.arccos(np.clip(d@Q.T,-1,1)); b=np.sort(a,1); return np.clip(1-(b[:,0]/size)**2,0,1)**.7*ss(.0,.35*size,b[:,1]-b[:,0]+.12*size)
    def th(az,t):
        e1=ed(az); el=1.5685+(e1-1.5685)*t; d=np.stack([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)],-1); return thick*(1-.45*ss(.75,1,t))+deep*(h(d)-.35)*ss(1.02,.9,t)
    M=shell(ed,th,L,ridge=0.,nl=6,thin=.75,scal=.0,n=n,m=m); d=nrm(M.V-C0); q=h(d); M.N=nrm(M.N*.55+nrm(M.V-C0)*.45) if L else M.N; M.C=(C*(.56+.50*q+.10*d[:,1]+.34*np.exp(-((d@nrm(A(-.3,.75,.6))-1)/.14)**2)*q))[:,None]*mix(A(1,1,1),A(1.06,1.,.94),q[:,None]); s=np.sin(d@A(41,23,37)*1.3); M.U=np.stack([d[:,0]*.05+s*.004,d[:,1]*.04],-1); o=[M]
    if L<2:
        for i in range(ring if L==0 else ring//2): # small curls that hang out at the edge
            a=-1.1+2.2*(i+.5)/(ring if L==0 else ring//2); e=float(ed(A(a))[0])+.06; p=on(a,e,thick*.8)[0]; u=nrm(A(math.sin(a),0,math.cos(a))); v=A(u[2],0,-u[0])*(1 if i%2 else -1); o.append(lock([p,p+u*.007-A(0,.010,0)+v*.006,p+u*.004-A(0,.021,0)+v*.015,p-u*.002-A(0,.018,0)+v*.020],w,.7,L,C=C*.95,tip=.35,root=.8,n=(5,4,3)[L],m=(5,3,2)[L],light=.25))
    return o
def H_perm(L,C=1.):  # the short curls of many an aunt
    return curls(L,hairline(.50,.03,-1.02),.0235,64,.235,.0100,11,(72,34,12)[L],(16,8,3)[L],C,8)
def H_curl2(L,C=1.): # a soft cloud
    return curls(L,hairline(.50,.02,-1.14),.0360,46,.285,.0150,3,(72,34,12)[L],(16,8,3)[L],C,7,.0100)
def H_fade(L,C=1.):  # very short at the sides, brushed up in front
    s=shell(hairline(.50,.0,-1.02,temple=.03),lambda a,t:mix(.0150,.0030,ss(.22,.52,t)),L,C=C,ridge=.0012,nl=12); s.C*=(1-.10*ss(.4,.7,s.v))[:,None]; o=[s]
    T=[(-.62,.62),(-.32,.68),(0,.70),(.32,.68),(.62,.62)] if L==0 else [(-.45,.64),(0,.68),(.45,.64)] if L==1 else [(0,.66)]
    for i,(a,e) in enumerate(T): o.append(swoop(L,[(a*.35,1.42,.012),(a*.7,1.14,.021),(a*.95,.92,.026),(a*1.05,e-.06,.020)],.0215,C=C*(1.05-.05*(i%2)),tip=.34,m=(6,4,3)[L]))
    return o
def H_puffs(L,C=1.):  # a little girl's two round knots
    o=[shell(hairline(.50,.05,-1.14),lambda a,t:.0125+0*t,L,C=C,part=.0,nl=8,ridge=.003),fringe(L,-.80,.80,lambda a:.30-.08*np.abs(a)**2,n=4,C=C)]
    for s in(1,-1): o+=bun((s*.066,.292,-.030),.036,L,C); o+=[tube([A(s*.052,.268,-.030)+A(math.cos(t)*.020,0,math.sin(t)*.020) for t in np.linspace(0,2*pi,9)],.0045,4,8,S='accent',K='cloth',B=HB,caps=None)] if L<2 else []
    return o
def G_hijab(L):  # a soft veil, close round the face, its end over one shoulder
    ed=pch([0,.55,.85,1.05,1.5,2.2,pi],[.60,.50,.22,-.10,-.42,-.85,-1.05]); M=shell(lambda a:ed(np.abs(a)),lambda a,t:.0185+.0035*np.sin(a*5+t*4)*ss(.2,.8,t),L,ridge=0.,thin=.8,scal=0.,slot='accent',kind='cloth',C=1.); M.C=np.tile(A(1,1,1),(len(M.V),1))*(1+.10*np.sin((M.u*2-1)*pi*5+M.v*4)-.06*M.v)[:,None]; o=[M]
    n=T3(L,34,16,9); m=T3(L,9,5,3)
    top=pch([0,.35,.7,.95,1.25,1.7,pi],[-1.06,-.96,-.56,-.20,.05,.10,.05])
    def P(u,v): # from the edge of the face under the chin to neck and shoulders
        a=(u*2-1)*pi; k=np.abs(a); q=on(a,top(k),.0135+.004*ss(.9,1.5,k)); f=np.cos(a*.5)**2; y1=-.030-.030*f; r1=np.interp(k,[0,.8,1.57,2.3,pi],[.092,.110,.128,.112,.100]); w=v**.85; e=np.stack([np.sin(a)*r1,y1,np.cos(a)*r1*(.92+.10*f)+.004],-1); r=mix(q,e,w[:,None]); d=nrm(r*A(1,0,1)); return r+d*((-.014*np.sin(v*pi)*(.3+.7*f)+.0040*np.sin(a*7+v*9)*np.sin(v*pi)))[:,None]
    N=grid(P,np.arange(n)/n,np.linspace(0,1,m+1),closed=True,out=(0,.06,-.01),S='accent',K='cloth',B=('head','torso',0.)); a=(N.u*2-1)*pi; N.C=np.tile(A(1,1,1),(len(N.V),1))*(.94+.16*np.sin(a*7+N.v*9)*np.sin(N.v*pi)-.10*ss(.3,.0,N.v))[:,None]; N.U=np.stack([a*.10,N.v*.2],-1); N.bind('head','torso',.75*ss(.12,.0,N.V[:,1])); o.append(N)
    if L<2: c=A(-.045,.020,.098); o.append(lock([A(.060,.055,.078),c,A(-.080,-.030,.092),A(-.094,-.090,.078)],.040,.22,L,slot='accent',kind='cloth',up=(0,0,1),tip=.8,root=.5,light=.10)); o[-1].bind('head','torso',.8*ss(.08,-.02,o[-1].V[:,1]))
    return o
def G_bucket(L): return H_lob2(L)+[crown(L,h=.082,top=.88,slot='accent',kind='cloth',puff=.02),brim(L,R=.152,droop=.045,wave=.004,slot='accent',kind='cloth')]
def H_lob2(L): return under(L)+[fall(L,1.05,2*pi-1.05,lambda a:-.095+0*a,out=.012,n=7,amp=.008,curl=.010,start=.30)]
HAIRS.update(curly=H_curl2,long=H_long,lob=H_lob,perm=H_perm,fade=H_fade,puffs=H_puffs,hijab=G_hijab,bucket=G_bucket)
FACES.update(apple=dict(wide=1.08,long=.94,cheek=1.28,chin=.80,nose=.90,nosew=1.2),strong=dict(wide=1.0,long=1.10,cheek=.96,chin=1.35,jaw=.45,nose=1.15,nosel=1.25,neck=1.05),aged=dict(wide=1.02,long=1.10,cheek=1.10,chin=1.05,jaw=.55,nose=1.25,nosew=1.25,ear=1.2),tot=dict(wide=1.00,long=.96,cheek=1.06,chin=.85,nose=.82,nosew=1.25,ear=1.0,neck=.80))
