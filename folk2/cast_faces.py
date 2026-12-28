# Who is who: sixteen people nobody knows. Shape (skull.py) and colour of each head, and the painting of the skin.
from skull import *
_r=np.random.default_rng(3); _T=_r.random((64,64,64)).astype('f4')
def noise(p):
    p=np.asarray(p,float); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+_T[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return o
def S(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def G(x,s): return np.exp(-(x/s)**2)
def hx(h): h=h.lstrip('#'); return (np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]))**2.2
PAINT=dict(skin='#e2b598',lips='#b9655c',lipk=.75,hair='#1d1512',bt=.0038,bl=.0200,ba=.25,bw=1.,brow=.85,red=1.,stub=0.,dark=.35,freck=0.,spots=0.,line=0.,lash=1.,make=0.,seed=0,iris='#2a1810')
def lid(P,ax,y):
    u=np.clip((ax-P[IX['ex']])/P[IX['ew']],-1,1); a=1-u*u; yy=y-P[IX['ey']]-P[IX['tilt']]*(ax-P[IX['ex']]); return u,yy,P[IX['eu']]*a**.62*(1-.16*u),-P[IX['el']]*a**.80*(1+.22*u)
def lips(P,ax,y):
    mw,my,c=P[IX['mw']],P[IX['my']],P[IX['smile']]; u=ax/mw; ym=my+c*u*u*.9-.0008*G(u,.22)+.0004*G(u-.45,.25); t=np.maximum(0,1-u*u*.92)**.55; bow=1+.10*G(u-.26,.16)-.16*G(u,.12); return u,ym,ym+P[IX['ul']]*1.34*t*bow,ym-P[IX['ll']]*1.36*t
def paint(p,n,P,q=PAINT,brows=True):
    q={**PAINT,**q}; x,y,z=p.T; ax=np.abs(x); sd=q['seed']*7.3; I=lambda k:P[IX[k]]; c=np.tile(hx(q['skin']),(len(p),1)); fr=S(.02,.05,z)
    mul=lambda c,m,col:c*(1+(np.array(col)-1)*np.asarray(m)[:,None])
    f=lambda k,o=0.:noise(p*k+sd+o)
    c=mul(c,.3*(f(38)-.5)+.25*(f(95,9)-.5),(1.06,1.18,1.22)); c=mul(c,(f(330,3)-.5)*.6,(1.08,1.14,1.16))                      # patches, pores
    r=q['red']; blot=.75+.5*f(150,5)
    c=mul(c,r*.62*G(ax-.043,.019)*G(y+.033,.017)*fr*(.6+.4*blot),(1.04,.74,.72)); c=mul(c,r*.40*np.exp(-((ax/.012)**2+((y-I('nl')+.002)/.010)**2))*S(.075,.09,z)*blot,(1.02,.76,.74)); c=mul(c,r*.35*G(ax,.02)*G(y+.095,.012)*fr,(1.02,.80,.78))
    c=mul(c,.65*S(.066,.074,ax)*S(-.05,-.03,y)*S(.03,.01,y)*S(.03,.0,z),(1.03,.76,.72)); c=mul(c,.35*S(.02,.06,y)*fr,(.99,1.0,.93))
    c=mul(c,.55*S(.0045,.0012,np.abs(y-I('nl')+.0095))*S(.019,.013,ax)*S(.0125,.0145,ax)*S(.07,.08,z),(.88,.72,.68))        # crease of the wing
    c=mul(c,S(.0042,.0008,np.sqrt((ax-.0064)**2+((y-I('nl')+.0108)*.9)**2))*S(.075,.085,z)*S(-.05,-.6,n[:,1]),(.48,.30,.27))      # nostrils
    # round the eyes
    u,yy,yu,yl=lid(P,ax,y); ew=I('ew'); near=S(.030,.018,np.hypot(ax-I('ex'),y-I('ey')))*S(.045,.06,z)
    c=mul(c,.6*q['dark']*near*S(.0,-.004,yy-yl)*S(-.013,-.005,yy-yl),(.84,.70,.74)); c=mul(c,.45*near*S(0,.002,yy-yu)*S(.012,.003,yy-yu),(.88,.74,.70))
    c=mul(c,.55*near*G(yy-(yu+.0030+.0012*I('crease')),.0007)*I('crease')*S(1.12,.8,np.abs(u)),(.62,.46,.42)); c=mul(c,.6*near*S(.0022,.0004,np.hypot(ax-I('ex')+ew*1.0,yy)),(1.02,.66,.62))
    if q['make']: c=mul(c,q['make']*near*S(0,.001,yy-yu)*S(.009,.002,yy-yu),(.78,.62,.60))
    e=np.where(yy>.25*(yu+yl),yy-yu,9.); la=near*S(.0013,.0005,np.abs(e-.0002))*S(1.10,.98,np.abs((ax-I('ex'))/ew)); c=c*(1-.93*np.clip(la*q['lash'],0,1))[:,None]+.012*la[:,None]
    e=np.where(yy<.25*(yu+yl),yl-yy,9.); la=near*S(.0011,.0003,np.abs(e-.0004))*S(1.0,.9,np.abs((ax-I('ex'))/ew)); c=mul(c,.55*la*q['lash'],(.45,.34,.32))
    # lips
    u,ym,y1,y2=lips(P,ax,y); m=S(.0013,-.0012,y-y1)*S(-.0016,.0012,y-y2)*S(1.05,.90,np.abs(u))*S(.055,.065,z); L=hx(q['lips']); v=noise(np.stack([x*900,y*60,0*x+sd],1)); lc=L*(.80+.35*v)[:,None]; lc=lc*(1-.14*S(-.0003,.0008,y-ym))[:,None]; k=(m*q['lipk'])[:,None]; c=c*(1-k)+lc*k
    c=mul(c,S(.0015,.0001,np.abs(y-ym))*S(1.06,.88,np.abs(u))*S(.055,.065,z),(.46,.27,.26)); c=mul(c,.16*S(.0045,.001,np.hypot(ax-I('mw')*1.02,y-I('my')-I('smile')*.9)),(.75,.58,.56))
    inn=0*(np.abs(u)<1)*S(I('mz')-.004,I('mz')-.007,z+.0165*u*u)*(np.abs(y-I('my'))<.012)*(z>.05); c=c*(1-inn[:,None])+np.array([.035,.008,.008])*inn[:,None]
    if q['stub']: b=S(-.045,-.060,y+.35*(ax-.02)*(ax>.02))*S(.055,.048,ax)*S(.0,.02,z)*(1-m)*S(-.125,-.108,y); b=np.maximum(b,S(.026,.018,ax)*S(I('nl')-.013,I('nl')-.016,y)*S(I('my')-.0,I('my')+.004,y)*fr*(1-m)); c=mul(c,.55*q['stub']*b*(.7+.6*f(700,1)),(.76,.76,.80))
    if q['freck']: c=mul(c,.55*q['freck']*S(.62,.80,f(420,8))*G(y+.022,.022)*fr,(.74,.55,.44))
    if q['spots']: c=mul(c,.45*q['spots']*S(.76,.90,f(150,6))*S(.02,.05,ax+.6*y+.02)*(.4+.6*f(60,4)),(.72,.58,.48))
    if q['line']: # fine lines
        a=q['line']*.45; c=mul(c,a*.5*np.clip(sum(G(y-(.034+.0095*i+.0025*np.sin(ax*70+i)),.0008) for i in range(4)),0,1)*S(.045,.02,ax)*fr*f(60,2),(.72,.58,.52)); w=np.arctan2(y-I('ey')+.002,ax-I('ex')-ew*.6); rr=np.hypot(y-I('ey')+.002,ax-I('ex')-ew*.6); c=mul(c,a*.6*sum(G(w-k,.05) for k in(-.50,-.20,.12,.42))*S(.009,.012,rr)*S(.026,.015,rr)*(z>.02),(.70,.55,.50))
    if brows and q['brow']: b=browmask(p,P,q); h=hx(q['hair'])*1.15; c=c*(1-b[:,None])+h*b[:,None]
    return np.clip(c,.002,1)
def browmask(p,P,q):
    x,y,z=p.T; ax=np.abs(x); by=P[IX['browy']]+.0035; x0=.0118; bl=q['bl']*1.75; t=(ax-x0)/bl; arc=by-.0012+.0062*np.sin(np.clip(t*.95,0,1.2)*np.pi*.62)*(.55+1.2*q['ba'])-.006*np.maximum(0,t-.72); T=q['bt']*np.clip(np.where(t<.12,.62+3.2*t,1.0),0,1)*np.clip(1.12-.92*np.maximum(0,t-.30)**1.25,0,1); v=(y-arc)/np.maximum(T,1e-4)
    a=.95-.95*np.clip(t*1.5,0,1); su=ax*np.cos(a)+y*np.sin(a); sv=-ax*np.sin(a)+y*np.cos(a); sd=q['seed']*3.1
    h=noise(np.stack([su*170,sv*1650,0*x+sd],1))*.65+noise(np.stack([su*330,sv*3100,0*x+sd+7],1))*.35
    dens=S(1.55,.15,np.abs(v))*S(-.08,.30,t)*S(1.06,.72,t); return np.clip(dens*S(.34,.66,h+.24*dens-.03)*q['brow']*.85+dens*.24*q['brow'],0,.9)*S(.03,.05,z)

W_=dict(smile=.0040,mw=.0250,ew=.0148,cheek=1.06,crease=.8); M_=dict(fem=0,hw=.0765,hh=.084,jaww=.0520,chinw=.0170,chiny=-.1010,brow=.0014,nw=.0082,nr=.0087,ala=.0128,nz=.0995,neck=.0550,adam=1.,ew=.0140,eu=.0046,hood=.6,crease=.6,mw=.0262,ears=1.05,smile=.0034,cheek=.98)
HEADS=dict(
 mei=dict(W_,ul=.0044,ll=.0058,ew=.0147,eu=.0055,jaww=.0445,chinw=.0110),
 kwan=dict(W_,hw=.0760,cheek=1.12,jaww=.0480,chiny=-.0940,ew=.0142,eu=.0047,crease=.45,hood=.6,nz=.0970,bridge=.0775,nr=.0086,mw=0.0238,ul=.0040),
 jit=dict(W_,hw=.0725,zyg=.0500,cheek=.90,jaww=.0465,chiny=-.1005,hh=.083,ew=.0146,eu=.0042,tilt=.15,crease=0.,hood=.85,nz=.0985,mw=0.0244,ul=.0036,ll=.0050),
 nan=dict(W_,smile=.0048,hw=.0748,cheek=1.08,jaww=.0470,chiny=-.0965,ew=.0145,eu=.0050,el=.0040,mw=0.0263,naso=0.19,ul=.0040,ll=.0054),
 orn=dict(W_,hw=.0755,cheek=1.02,jaww=.0490,chiny=-.0975,naso=0.39,fold=0.19,bag=0.33,hood=.7,crease=.7,eu=.0045,el=.0040,mw=0.0254,ul=.0034,ll=.0048),
 yai=dict(hood=1.,crease=.6,bag=0.55,naso=0.47,fold=0.39,ul=.0028,ll=.0040,eu=.0040,el=.0036,cheek=1.03,neck=.0470,ears=1.10,smile=.0044,jowl=0.42,chiny=-.0955,nz=.0975),
 krit=dict(M_,hw=.0745,jaww=.0480,chinw=.0140,neck=.0520,ew=.0143),
 sun=dict(M_,hw=.0780,jaww=.0550,zyg=.0505,chiny=-.0990,eu=.0042,crease=0.,hood=.9,nr=.0092,ala=.0136,nw=.0086),
 arthit=dict(M_,jaww=.0525,naso=0.30,fold=0.14,bag=0.28,eu=.0045,smile=.0038,mw=0.0270),
 wichai=dict(M_,hw=.0775,cheek=1.05,naso=0.44,fold=0.33,bag=0.44,jowl=0.42,eu=.0040,hood=.9,ul=.0034,ll=.0048,neck=.0580,smile=.0040,ears=1.10),
 ta=dict(M_,hw=.0750,cheek=.88,naso=0.52,fold=0.47,bag=0.61,eu=.0037,el=.0036,hood=1.,crease=.5,ul=.0026,ll=.0038,neck=.0500,ears=1.18,nr=.0092,jaww=.0490,smile=.0040),
 lena=dict(W_,hw=.0730,hl=.0950,nz=.1035,bridge=.0835,nw=.0066,nr=.0078,ala=.0112,ez=.0645,ew=.0145,eu=.0055,tilt=.05,crease=1.2,hood=.1,jaww=.0470,mw=0.0260,ul=.0036,ll=.0054,zyg=.0465,brow=.0006),
 edith=dict(W_,hw=.0735,hl=.0950,nz=.1040,bridge=.0835,nl=-.0360,nw=.0072,nr=.0086,ez=.0640,naso=0.44,fold=0.33,bag=0.50,eu=.0040,tilt=.02,crease=1.1,hood=.6,ul=.0028,ll=.0042,jowl=0.42,smile=.0046,mw=0.0260),
 hugo=dict(M_,hw=.0755,hl=.0970,nz=.1065,bridge=.0845,nl=-.0365,nw=.0082,nr=.0092,ala=.0128,ez=.0635,tilt=.02,crease=1.,hood=.5,brow=.0030,jaww=.0545,chiny=-.1050,naso=0.30,bag=0.28,ul=.0032,eu=.0041,el=.0040),
 mateo=dict(M_,hw=.0745,hl=.0950,nz=.1030,bridge=.0825,nr=.0092,ala=.0136,nw=.0082,ez=.0645,tilt=.06,crease=1.1,hood=.3,brow=.0022,ew=.0146,eu=.0052,ul=.0048,ll=.0064,mw=0.0270),
 mimi=dict(W_,hw=.0745,hl=.0900,hh=.086,nz=.0905,bridge=.0745,nl=-.0290,nw=.0062,nr=.0074,ala=.0100,ew=.0140,eu=.0056,el=.0050,ez=.0655,chiny=-.0880,chinz=.0560,chinw=.0110,jaww=.0420,jawy=-.056,my=-.0540,mz=.0830,mw=0.0217,ul=.0040,ll=.0050,cheek=1.14,neck=.0400,naso=0.00,bag=0.00,crease=.6,browy=.0190,smile=.0040,ears=1.0),
)
_yw=dict(skin='#e4bb9f',lips='#bd6a68',bt=.0027,ba=.20,brow=.75,make=.35)
LOOK=dict(
 mei=_yw,kwan={**_yw,'skin':'#dfb192','lips':'#b8696a','seed':2,'ba':.12,'bt':.0031},jit={**_yw,'skin':'#e8c4aa','seed':3,'ba':.10,'lips':'#b0635f','dark':.5},nan={**_yw,'skin':'#dcae8d','seed':4,'lips':'#c0605e','red':1.15},
 orn={**_yw,'skin':'#d9ab8b','seed':5,'line':.35,'dark':.6,'lips':'#ad5a58','bt':.0024,'spots':.2},yai=dict(skin='#d8ad8d',lips='#ab7068',lipk=.5,hair='#8d8680',bt=.0022,brow=.5,line=.9,spots=.6,dark=.8,red=1.1,seed=6),
 krit=dict(skin='#d5a582',lips='#a9695c',lipk=.5,bt=.0040,ba=.10,brow=.9,stub=.22,red=.8,seed=7),sun=dict(skin='#cb9771',lips='#9d6052',lipk=.5,bt=.0046,ba=.06,brow=.95,stub=.55,red=.8,seed=8),
 arthit=dict(skin='#cf9e7a',lips='#a06458',lipk=.5,bt=.0042,ba=.12,brow=.9,stub=.42,red=.9,seed=9,line=.35,dark=.6),wichai=dict(skin='#cb9874',lips='#99625a',lipk=.45,hair='#5a524c',bt=.0044,ba=.16,brow=.75,stub=.35,red=1.2,seed=10,line=.65,spots=.35,dark=.7),
 ta=dict(skin='#c9987a',lips='#97665e',lipk=.4,hair='#a9a39c',bt=.0046,ba=.2,brow=.6,stub=.3,red=1.2,seed=11,line=1.,spots=.8,dark=.9),
 lena=dict(skin='#ecc3b0',lips='#c4706c',hair='#7a5232',bt=.0028,ba=.24,brow=.65,red=1.45,freck=.75,seed=12,iris='#5a6a70',make=.2),edith=dict(skin='#e8bfac',lips='#b9716c',lipk=.55,hair='#a08d7c',bt=.0022,ba=.22,brow=.5,red=1.6,seed=13,line=.9,spots=.5,dark=.7,iris='#667068'),
 hugo=dict(skin='#e0b09a',lips='#b0706a',lipk=.45,hair='#6a4a30',bt=.0044,ba=.08,brow=.75,stub=.75,red=1.5,seed=14,line=.45,iris='#66747a',dark=.5),mateo=dict(skin='#a8714d',lips='#8c4c40',lipk=.5,hair='#19110e',bt=.0048,ba=.12,brow=.95,stub=.6,red=.6,seed=15,iris='#2e1a10'),
 mimi=dict(skin='#e8bb9f',lips='#c8706c',lipk=.6,bt=.0028,ba=.14,brow=.6,red=1.6,dark=.15,lash=.85,seed=16))
