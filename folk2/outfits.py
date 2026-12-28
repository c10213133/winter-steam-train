# What people wear on a winter train. Every outfit is a list of pieces in three versions; budgets are triangles for near, middle, far.
from garb import *
BOX={0:((-.60,.0,-.26),(.60,1.44,.26)),1:((-.66,.0,-.28),(.66,1.58,.28))}
class Fit2:
    def __init__(s,male,L): s.b=Body(male); s.m=male; s.L=L; s.o=[]; s.y=(lambda y:float(np.interp(y,JYW,JYM))) if male else (lambda y:y); s.x=1.12 if male else 1.
    def add(s,f,bud,name,lo=None,hi=None,h=.0035,bind=None,cloth=True,**k):
        t=bud[s.L]
        if not t: return None
        a,b=BOX[s.m]; M=make(f,lo or a,hi or b,h,t,s.L,key=(name,s.m),wn=(.007,.007,.005)[s.L],err=(.003,.006,.02)[s.L],**k)
        if M is None: return None
        if bind: M.bind(*bind)
        else: s.b.bind(M,True)
        M.trousers=name.startswith('leg'); 
        if cloth:
            if not hasattr(M,'sa'): M.sa=np.full(len(M.V),-1.)
            s.b.cloth(M)
        s.o.append(M); return M
    def poly(s,P,mir=False): Q=[(x*s.x,s.y(y)) for x,y in P]; f=shape(Q); return (lambda x,y:f(np.abs(x),y)) if mir else f
    def patch(s,f,P,name,th=.003,off=.003,bud=(90,24,0),mir=False,zs=1,h=.0022,back=0,**k):
        Q=np.array([(x*s.x,s.y(y)) for x,y in P]); m=.012; x0=-Q[:,0].max() if mir else Q[:,0].min(); lo=(x0-m,Q[:,1].min()-m,-.24 if zs<0 else -.01+back); hi=(Q[:,0].max()+m,Q[:,1].max()+m,.01 if zs<0 else .24); off=off+.007*(s.L==2); M=s.add(laid(f,s.poly(P,mir),th,off,zs,back),bud,name,lo,hi,h,on=f,**k)
        if M is not None: g=grad(f,M.V,.003); M.N=nrm(g+M.N*.30) # the light of a flat piece is that of the cloth beneath
        return M
    def done(s):
        o=join(s.o); o.J_=s.b.J; return lower_arms(o)
JYW=[0,.078,.450,.845,1.02,1.19,1.290,1.36,1.42]; JYM=[0,.082,.480,.905,1.09,1.28,1.395,1.475,1.54]
def shoes(w,c=(.035,.028,.024),sh=0.,sr=.046,ln=.262,wd=1.,th=1.,sole=(.02,.02,.02),so=.016,bud=(320,90,22)):
    b=w.b; o=dict(bind=None,cloth=False,slot='none',kind='leather',h=.0028); lo,hi=(-.18,-.004,-.12),(.18,max(.16,sh+.02),.24); foot=[w.add(b.shoe(0,ln,wd,sh,sr,th,so),bud,'shoe%s'%sh,lo,hi,C=c,**o),w.add(b.shoe(1,ln,wd,sh,sr,th,so),(84,20,0),'sole%s'%sh,lo,(.18,.05,.24),C=sole,**o)]
    ky,ay=b.JL[1,1],b.JL[2,1]
    for M in foot:
        if M is None: continue
        x,y=M.V[:,0],M.V[:,1]; L=x>=0; M.B[:,0]=np.where(L,J['footL'],J['footR']); M.B[:,1]=np.where(L,J['shinL'],J['shinR']); M.B[:,2]=ss(ay-.005,ay+.055,y); M.U=np.stack([M.V[:,0],M.V[:,2]],1)
def buttons_(w,f,P,r=.011,C=(.05,.04,.035),**k): w.o+=[w.b.bind(m) for m in buttons(f,[(x*w.x,w.y(y)) for x,y in P],r,C,w.L,**k)]
def front(f,x,y,off,lo=.0,hi=.26): # how far in front the cloth f lies at x, y
    x=np.asarray(x,float); y=np.asarray(y,float); z=np.linspace(hi,lo,131); P=np.stack([np.repeat(x.ravel()[:,None],131,1),np.repeat(y.ravel()[:,None],131,1),np.tile(z,(x.size,1))],-1); d=f(P.reshape(-1,3)).reshape(x.size,131)<off; k=np.where(d.any(1),d.argmax(1),130); return z[k].reshape(x.shape)
def scarf(w,f,ends=1,slot='accent',kind='knit',fat=1.,y=1.345,lift=.011): # wound twice round the neck, close to it; the ends hang down, folded, with a fringe
    L=w.L; b=w.b; c=A(0,w.y(y),-.012); hw,hz=(.071,.063) if not w.m else (.081,.074); O=[]
    def coil(n,m,R0,h,rr,rh,ph,sd,top): # one turn: a soft roll with folds along it
        def P(u,v): a=v*2*pi; q=u*2*pi; fo=1+(.10*np.sin(3*q+2*a+sd)+.07*np.sin(5*q-3*a+sd*2)+.05*np.sin(a*5+sd))*(L<2); Rx=hw+R0+np.sin(q)*rr*fo; Rz=hz+R0+np.sin(q)*rr*fo; yy=h+ph(a)+np.cos(q)*rh*fo; return np.stack([np.sin(a)*Rx,yy,np.cos(a)*Rz],-1)+c
        cen=lambda v:np.stack([np.sin(v*2*pi)*(hw+R0),h+ph(v*2*pi),np.cos(v*2*pi)*(hz+R0)],-1)+c
        M=grid(P,np.arange(n)/n,np.linspace(0,1,m+1),closed=True,S=slot,K=kind,B=('torso',)); q=M.V-cen(M.v); M.N=np.where(((M.N*q).sum(1)<0)[:,None],-M.N,M.N); M=facing(M,True); k=M.v==1; M.N[k]=M.N[M.v==0]; M.U=np.stack([M.u*2*pi*(rr+rh)*.5,M.v*2*pi*(hw+R0)],1); hid=np.clip(-np.sin(M.u*2*pi),0,1); M.C=np.tile((1-.42*hid-.22*np.clip(-np.cos(M.u*2*pi),0,1))[:,None],(1,3)); return M
    n,m=((9,26),(6,13),(3,6))[L]; F_=fat
    if L<2: O+=[coil(n,m,.004*F_,-.014,.0235*F_,.027,lambda a:.014*np.sin(a+.6)-.016*np.cos(a),0.,0),coil(n,m,.007*F_,.020,.0225*F_,.024,lambda a:-.010*np.sin(a+2.2)-.012*np.cos(a)-.004,2.,1)]
    else: O+=[coil(n,m,.006*F_,.002,.026*F_,.042,lambda a:-.014*np.cos(a),0.,0)]
    def end(x0,x1,y1,sd,wd=.066,off=.010): # one end
        nx,ny=((7,11),(3,4),(1,2))[L]; ya=w.y(1.346); yb=w.y(y1); x0*=w.x; x1*=w.x; u=np.linspace(-1,1,nx+1); t=np.linspace(0,1,ny+1); T,U_=np.meshgrid(t,u,indexing='ij'); W=wd*(.60+.40*ss(0,.35,T))*.5; X=x0+(x1-x0)*T**1.2+U_*W+.004*np.sin(T*5+sd); Y=ya+(yb-ya)*T+.004*np.sin(U_*2+sd); fo=(.0085*(1-.55*T)*np.cos(U_*2.3*pi*.5+sd)+.004*np.sin(T*9+U_*2+sd))*(L<2)
        z0=front(f,X,Y,0.); z0=np.maximum(z0,np.maximum.accumulate(z0-.02*0,0)-.03*T); z0=np.stack([np.convolve(np.pad(z0[:,i],2,mode='edge'),np.ones(5)/5,'valid') for i in range(nx+1)],1) if ny>4 else z0; z0=np.maximum(z0,z0.mean(1,keepdims=True)-.004); Z=np.maximum(z0+off+.007+fo,(c[2]+hz+.024-1.2*np.abs(X)**1.6)*(1-ss(.10,.34,T))); Z[0]-=.014; P=np.stack([X,Y,Z],-1); du=np.gradient(P,axis=1); dt=np.gradient(P,axis=0); Nn=nrm(np.cross(du,-dt)); Nn*=np.sign(Nn[...,2:3]+1e-9); th=.0085
        k=nx+1; V=[P.reshape(-1,3)]; NN=[Nn.reshape(-1,3)]; Fc=[q for j in range(ny) for i in range(nx) for q in((j*k+i,(j+1)*k+i,(j+1)*k+i+1),(j*k+i,(j+1)*k+i+1,j*k+i+1))]; C=[(1-.25*np.clip(-fo/.009,0,1)-.35*ss(.16,0,T)).ravel()]; UU=[np.stack([(U_*wd*.5).ravel(),Y.ravel()],1)]; o=k*(ny+1)
        for s_,i in((-1,0),(1,nx)): # the thickness at both sides
            e=P[:,i]; g=e-Nn[:,i]*th; sn=np.tile(A(s_,0,0),(ny+1,1)); V+=[e,g]; NN+=[nrm(sn+Nn[:,i]*.5),nrm(sn-Nn[:,i]*.3)]; C+=[np.full(ny+1,.92),np.full(ny+1,.55)]; UU+=[np.stack([0*e[:,0]+s_*wd*.5,e[:,1]],1),np.stack([0*e[:,0]+s_*(wd*.5+th),e[:,1]],1)]; Fc+=[q for j in range(ny) for q in((o+j,o+j+1,o+ny+1+j+1),(o+j,o+ny+1+j+1,o+ny+1+j))]; o+=2*(ny+1)
        if L<2: # fringe
            r=np.random.default_rng(int(sd*7)+3); nf=(11,5)[L]; fw=wd/nf*.42
            for i in range(nf):
                q=(i+.5)/nf*(nx); a0=int(q); fr=q-a0; e=P[-1,a0]*(1-fr)+P[-1,min(nx,a0+1)]*fr; ln=.034+.010*r.random(); sw=(r.random()-.5)*.010; v0=[e+A(-fw*.8,.003,-.002),e+A(fw*.8,.003,-.002),e+A(sw*.5-fw,-ln*.5,-.003),e+A(sw*.5+fw,-ln*.5,-.003),e+A(sw-fw*1.1,-ln,-.004),e+A(sw+fw*1.1,-ln,-.004)]; V.append(np.array(v0)); NN.append(nrm(np.array([(-.5,0,1),(.5,0,1)]*3,float))); C.append(np.array([.62,.62,.95,.95,.85,.85])); UU.append(np.stack([np.full(6,.01*i),np.array(v0)[:,1]],1)); Fc+=[(o,o+2,o+3),(o,o+3,o+1),(o+2,o+4,o+5),(o+2,o+5,o+3)]; o+=6
        M=Mesh(np.concatenate(V),Fc,np.concatenate(NN),C=np.repeat(np.concatenate(C)[:,None],3,1),S=slot,K=kind,B=('torso',),U=np.concatenate(UU)); return facing(M,True)
    if ends: O.append(end(.036,.058,1.085,.4,off=lift+.002))
    if ends>1: O.append(end(-.034,-.050,1.130,2.,off=lift))
    for M in O: w.b.bind(M,True); M.sa=np.full(len(M.V),-1.); up=ss(b.J['torso'][1]+.02,b.J['torso'][1]+.10,M.V[:,1]); M.B[:,0]=J['hips']; M.B[:,1]=J['torso']; M.B[:,2]=up; w.o.append(M)
def strip(w,f,P,off,rows,cols=2,bow=.0015,**k): # a ribbon laid down the front of the cloth f; P: (y, middle, width) from the top
    P=np.array(P,float); t=np.linspace(0,1,rows*3+1); y,x,b=[np.interp(t,np.linspace(0,1,len(P)),P[:,i]) for i in range(3)]; y=np.array([w.y(q) for q in y]); u=np.linspace(-1,1,cols+1); X=x[:,None]*w.x+u*b[:,None]*.5; Y=np.repeat(y[:,None],cols+1,1); Z=front(f,X,Y,0.); q=np.pad(Z,((3,3),(0,0)),mode='edge'); Z=np.max([q[i:i+len(Z)] for i in range(7)],0); Z=np.stack([np.convolve(np.pad(Z[:,i],2,mode='edge'),np.ones(5)/5,'valid') for i in range(cols+1)],1); Z=Z.max(1,keepdims=True)*.6+Z*.4+off+bow*(1-u*u); Q=np.stack([X,Y,Z],-1); N=nrm(np.cross(np.gradient(Q,axis=1),-np.gradient(Q,axis=0))); N*=np.sign(N[...,2:]+1e-9); N[:,0]=nrm(N[:,0]+A(-.5,0,0)); N[:,-1]=nrm(N[:,-1]+A(.5,0,0)); Q=Q[::3];N=N[::3]; n=cols+1; F=[q for j in range(rows) for i in range(cols) for q in((j*n+i,(j+1)*n+i,(j+1)*n+i+1),(j*n+i,(j+1)*n+i+1,j*n+i+1))]; M=facing(Mesh(Q.reshape(-1,3),F,N.reshape(-1,3),U=Q.reshape(-1,3)[:,:2],B=('torso',),**k),True); w.b.bind(M,True); M.sa=np.full(len(M.V),-1.); w.o.append(M); return M
def trousers(w,slot='pants',kind='cloth',bud=(640,200,44),**k): w.add(w.b.low(**k),bud,'leg'+str(sorted(k.items())),(-.27,.05,-.22),(.27,1.16,.2),.0036,slot=slot,kind=kind)
def coatw(L):
    w=Fit2(0,L); f=w.b.up(ease=.024,eshould=.014,hem=.47,flare=.050,flute=.013,sleeve=.056,cuff=.047,over=-.050,close=1); w.add(f,(1650,520,118),'coatw',(-.60,.43,-.26),slot='shirt',kind='wool')
    # the collar lies under the scarf: nothing of it would be seen
    for s in(1,-1): w.patch(f,[(s*.085,.900),(s*.145,.885),(s*.140,.862),(s*.080,.877)],'cwp%d'%s,.0030,.003,(44,10,0),slot='shirt',kind='wool')
    buttons_(w,f,[(-.012,y) for y in(1.19,1.06,.93,.80)],.0135,(.045,.032,.025),holes=True); scarf(w,f,1); trousers(w,top=.70,ease=.000,knee=-.006,ankle=.004,folds=.6,length=.17); shoes(w,(.060,.036,.024),.30,.060,.255,.96,.95); return w.done()
def lapels(w,f,slot='shirt',kind='wool',low=1.10,big=1.,inner='trim',ikind='knit',cross=0.,col=1,wide=.066):
    w.patch(f,[(-wide,1.375),(wide,1.375),(.034+cross,low+.10),(cross,low),(-.034+cross,low+.10)],'vee%s'%low,.0022,.0022,(80,30,12),slot=inner,kind=ikind)
    for s in(1,-1): w.patch(f,[(s*.038,1.385),(s*.066,1.385),(s*(.104*big),1.292),(s*(.082*big),1.276),(s*(.106*big),1.262),(s*.030+cross,low+.0),(cross-s*.002,low-.005),(s*.026+cross,low+.10),(s*.046,1.29)],'lap%d%s'%(s,low),.0034,.0072,(150,44,0),slot=slot,kind=kind)
    if col: w.add(collar(w.b,.050,.024,-.002,1.05,.0042,.010,.020),(170,40,0),'lc%s'%low,(-.2,w.y(1.28),-.2),(.2,w.y(1.28)+.18,.2),.003,slot=slot,kind=kind)
def coatm(L):
    w=Fit2(1,L); f=w.b.up(ease=.024,eshould=.018,hem=.63,flare=.026,flute=.007,sleeve=.064,cuff=.052,over=-.030,close=1); w.add(f,(1650,520,130),'coatm',(-.66,.58,-.28),slot='shirt',kind='wool'); lapels(w,f,low=1.13,col=0,wide=.046); 
    for s in(1,-1): w.patch(f,[(s*.075,.905),(s*.150,.905),(s*.150,.872),(s*.075,.872)],'cmp%d'%s,.0032,.0034,(80,14,0),slot='shirt',kind='wool')
    buttons_(w,f,[(-.008,y) for y in(1.10,.99,.88)],.0135,(.03,.026,.024),holes=True); scarf(w,f,2,lift=.031); trousers(w,top=.80,ease=.008,knee=.004,ankle=.018); shoes(w,(.040,.026,.018),.12,.050); return w.done()
def puffer(male):
    def go(L):
        w=Fit2(male,L); f=w.b.up(ease=.030,eshould=.022,hem=w.y(.80),puff=.0115,pitch=.052,sleeve=.064 if male else .058,cuff=.046,folds=.35,over=.004,close=1); w.add(f,(2000,560,128),'puff',(-.66,w.y(.76),-.30),(.66,1.58,.30),slot='shirt',kind='down')
        w.add(collar(w.b,.074,.058,.006 if not male else .000,.012,.0085,.004,.026),(300,70,0),'pc',(-.2,w.y(1.27),-.2),(.2,w.y(1.27)+.21,.2),.003,slot='shirt',kind='down')
        yb=w.y(1.36)
        def hood(V): x,y,z=(V-A(0,yb-.012,-.080)).T; a=np.arctan2(x,-z); q=np.sqrt((x/.118)**2+(z/.078)**2); rr=np.sqrt(x*x+z*z); R=rr-rr/np.maximum(q,1e-3); d=(np.sqrt((R/.030)**2+((y+.012*np.cos(a))/(.040+.010*np.cos(a)))**2)-1)*.030; return np.maximum(d+.0030*np.sin(a*9+y*50),z-.085)
        w.add(hood,(300,90,20),'hood',(-.19,yb-.12,-.24),(.19,yb+.08,.08),.0032,slot='shirt',kind='down')
        if L<2: strip(w,f,[(1.352,.001,.015),(.806,.001,.015)],.0035,(16,5)[L],C=(.16,.16,.17),S='none',K='zip')
        for s in(1,-1): w.patch(f,[(s*.100,.985),(s*.107,.985),(s*.135,.875),(s*.128,.875)],'pz%d'%s,.0040,.002,(40,0,0),C=(.07,.07,.075),slot='none',kind='cloth',h=.0018)
        trousers(w,top=w.y(.85),ease=.010,knee=.004,ankle=.016,kind='denim'); shoes(w,(.075,.055,.040),.16,.054,.270,1.08,1.08,(.55,.50,.42),.022); return w.done()
    return go
def knitw(L):
    w=Fit2(0,L); f=w.b.up(ease=.010,eshould=.006,hem=.985,sleeve=.049,cuff=.036,folds=1.15,sag=1.3,wrinkle=.0008); w.add(f,(1700,500,112),'knitw',slot='shirt',kind='knit')
    M=w.add(collar(w.b,.080,.066,.000,0,.0060,.003,.030),(260,80,0),'tn',(-.2,1.28,-.2),(.2,1.46,.2),.003,slot='shirt',kind='rib'); 
    if M is not None: M.U=np.stack([np.arctan2(M.V[:,0],M.V[:,2])*.085,M.V[:,1]],1)
    trousers(w,top=1.012,ease=.012,skirt=.30,ankle=-.004,folds=.6,length=.15,bud=(700,240,60)); shoes(w,(.055,.034,.024),.28,.060,.255,.96,.95); return w.done()
def knitm(L):
    w=Fit2(1,L); f=w.b.up(ease=.014,eshould=.010,hem=.865,rib=1,sleeve=.056,cuff=.040,folds=1.15,sag=1.2,wrinkle=.0008); w.add(f,(1700,500,112),'knitm',slot='shirt',kind='knit')
    w.add(collar(w.b,.048,.038,-.011,.20,.0030,.006,.026),(200,60,0),'sc',(-.2,w.y(1.28),-.2),(.2,w.y(1.28)+.18,.2),.0026,slot='trim',kind='cloth')
    for s in(1,-1): w.patch(f,[(s*.010,1.345),(s*.046,1.365),(s*.070,1.325),(s*.034,1.290)],'sl%d'%s,.0020,.0055,(70,20,0),slot='trim',kind='cloth')
    trousers(w,top=.915,ease=.004,knee=.004,ankle=.018); shoes(w,(.045,.030,.022),.10,.050); return w.done()
GOLD=(.72,.50,.18)
def rail(L): # the winter uniform: dark, two rows of buttons, white shirt and tie, a name plate without a name
    w=Fit2(1,L); f=w.b.up(ease=.018,eshould=.020,hem=.80,flare=.012,sleeve=.062,cuff=.049,folds=.95,over=-.052,close=1,wrinkle=.0008); w.add(f,(1750,540,118),'rail',slot='shirt',kind='serge'); lapels(w,f,kind='serge',low=1.17,inner='none',ikind='cloth',cross=-.012,big=1.06)
    w.add(collar(w.b,.046,.036,-.013,.16,.0026,.003,.026),(200,60,0),'shc',(-.2,w.y(1.28),-.2),(.2,w.y(1.28)+.18,.2),.0026,C=(.66,.66,.65),slot='none',kind='cloth')
    if L<2: strip(w,f,[(1.356,0,.026),(1.334,0,.019),(1.322,0,.018),(1.26,-.001,.030),(1.20,-.002,.036)],.0125,(9,3)[L],bow=.0035,S='accent',K='serge')
    else: strip(w,f,[(1.35,0,.020),(1.20,-.002,.036)],.0125,1,1,S='accent',K='serge')
    buttons_(w,f,[(x,y) for y in(1.10,1.00,.90) for x in(.036,-.072)],.0125,GOLD); w.patch(f,[(.072,1.205),(.128,1.205),(.128,1.190),(.072,1.190)],'plate',.0016,.0058,(40,14,0),C=GOLD,slot='none',kind='metal',h=.0016)
    for s in(1,-1): w.patch(f,[(s*.078,.945),(s*.150,.945),(s*.150,.915),(s*.078,.915)],'rp%d'%s,.0026,.0032,(70,14,0),slot='shirt',kind='serge')
    JA=w.b.JA
    for i,(a,b) in enumerate(((1.77,1.795),(1.70,1.712))): w.add((lambda a,b:lambda V:(lambda q:np.maximum(np.maximum(q-.0026,-.010-q),band(V,JA,a,b)))(f(V)))(a,b),(110,30 if not i else 0,0),'ring%d'%i,(-.66,.90,-.14),(.66,1.22,.14),.0026,C=GOLD,slot='none',kind='metal',ao=.3)
    trousers(w,top=.90,ease=.008,knee=.006,ankle=.022,folds=.8); shoes(w,(.018,.016,.016),0.,.05,.272); return w.done()
def band(V,JA,a,b):
    s=np.empty(len(V))
    for i in range(len(V)): dd,s[i],_=arm(abs(V[i,0]),V[i,1],V[i,2],JA); s[i]=s[i] if dd<.075 and abs(V[i,0])>.19 else 9.
    return np.maximum(a-s,s-b)*.25
def seller(L): # the lady of the shop: a fine jumper, an apron with a pocket
    w=Fit2(0,L); f=w.b.up(ease=.009,eshould=.006,hem=.80,rib=1,sleeve=.048,cuff=.035,folds=1.1,sag=1.3,wrinkle=.0008); w.add(f,(1700,500,130),'sellw',slot='shirt',kind='knit')
    M=w.add(collar(w.b,.040,.030,-.006,.22,.0028,.006,.030),(190,60,0),'bl',(-.2,1.28,-.2),(.2,1.46,.2),.0026,C=(.68,.67,.64),slot='none',kind='cloth')
    for s in(1,-1): w.patch(f,[(s*.008,1.322),(s*.040,1.350),(s*.068,1.312),(s*.030,1.272)],'bs%d'%s,.0020,.0050,(70,20,0),C=(.68,.67,.64),slot='none',kind='cloth')
    f0=f; f=w.b.up(ease=.010,eshould=.007,hem=.80,sleeve=.012,cuff=.012,folds=.5,wrinkle=.0008); g2=lambda V:smin(f(V),trunkskirt(V,w.b),.02)
    if L==2: strip(w,g2,[(1.215,0,.170),(1.09,0,.205),(.985,0,.320),(.56,0,.350)],.010,3,2,S='accent',K='serge')
    else: w.patch(g2,[(-.088,1.215),(.088,1.215),(.108,1.09),(.178,.985),(.190,.56),(-.190,.56),(-.178,.985),(-.108,1.09)],'apron',.0026,.0065,(380,120,34),h=.0032,back=-.055,slot='accent',kind='serge')
    for s in(1,-1):
        w.patch(f,[(s*.060,1.212),(s*.086,1.212),(s*.092,1.33),(s*.066,1.36)],'st%d'%s,.0022,.0062,(80,20,0),slot='accent',kind='serge'); w.patch(f,[(s*.066,1.36),(s*.092,1.33),(-s*.02,1.0),(-s*.05,1.0)],'sb%d'%s,.0022,.0040,(90,20,0),zs=-1,slot='accent',kind='serge')
    w.patch(g2,[(-.085,.940),(.085,.940),(.080,.800),(-.080,.800)],'apk',.0020,.0100,(110,30,0),slot='accent',kind='serge'); w.patch(f,[(-.055,1.165),(-.018,1.165),(-.018,1.143),(-.055,1.143)],'tag',.0014,.0105,(36,12,0),C=(.75,.72,.62),slot='none',kind='cloth',h=.0016)
    trousers(w,top=.85,ease=.004,knee=.004,ankle=.014,folds=.8); shoes(w,(.05,.04,.035),0.,.05,.250); return w.done()
def trunkskirt(V,b): 
    Y,W,Fr,K=b.T; hy=b.JL[0,1]; o=np.empty(len(V))
    for i in range(len(V)): x,y,z=V[i]; o[i]=trunk(x,max(y,hy),z,Y,W,Fr,K,.014+.030*max(0.,hy-y)/.3,0.)
    return np.maximum(o,(V[:,1]-1.0)*.35)
OUT=dict(coatw=(0,coatw),coatm=(1,coatm),puffw=(0,puffer(0)),puffm=(1,puffer(1)),knitw=(0,knitw),knitm=(1,knitm),rail=(1,rail),seller=(0,seller))
if __name__=='__main__':
    from see import *; import time; k=dict(W=330,H=620,h=1.62,c=(0,.76,0),tint=dict(shirt='#b79a74',pants='#39414f',accent='#8c3a3a',trim='#d8d2c4')); R=[]
    for n in sys.argv[2:]:
        t=time.time(); Ms=[OUT[n][1](L) for L in(0,1,2)]; print(n,[len(m.F) for m in Ms],round(time.time()-t)); kk=dict(k); 
        if n=='rail': kk['tint']=dict(shirt='#222a3e',pants='#1c2233',accent='#20283c')
        if n=='seller': kk['tint']=dict(shirt='#7a3a44',pants='#2b2f3a',accent='#262a33')
        R.append([see(Ms[0],yaw=y,**kk) for y in(0,-.8,2.7)]+[see(Ms[1],yaw=-.8,**kk),see(Ms[2],yaw=-.8,**kk)])
    rows(sys.argv[1],R)
