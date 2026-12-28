# Winter clothes as distance fields: a body in tables, cloth that stands off it, folds that come from bending, pulling and gravity,
# collars, lapels, pockets and buttons laid on it. Rest pose: arms hanging a little away. Metres, y up, z forward, x to the left hand.
from mesh import *
from numba import njit, prange
import math
# two bodies; heights of joints and half widths, depth to the front and to the back (skin)
JW=dict(hips=A(0,.86,0),torso=A(0,1.00,-.01),head=A(0,1.385,-.022),armL=A(.152,1.290,-.015),foreL=A(.192,1.030,-.028),handL=A(.216,.800,.010),legL=A(.085,.845,0),shinL=A(.088,.450,.010),footL=A(.090,.078,-.018)); EYEW=A(0,1.488,.022)
JM=dict(hips=A(0,.92,0),torso=A(0,1.075,-.01),head=A(0,1.500,-.022),armL=A(.170,1.395,-.012),foreL=A(.216,1.112,-.026),handL=A(.244,.860,.012),legL=A(.088,.905,0),shinL=A(.094,.480,.010),footL=A(.096,.082,-.018)); EYEM=A(0,1.605,.022)
YW=np.array([.74,.80,.845,.92,1.02,1.12,1.19,1.25,1.295,1.33,1.36,1.42]); WW=np.array([.150,.164,.166,.150,.126,.130,.140,.146,.136,.104,.068,.054]); FW=np.array([.085,.090,.092,.092,.083,.092,.116,.094,.068,.050,.044,.044]); KW=np.array([.098,.112,.112,.094,.078,.088,.098,.100,.088,.070,.060,.056])
YM=np.array([.79,.85,.905,.985,1.09,1.20,1.28,1.345,1.40,1.44,1.475,1.54]); WM=np.array([.148,.160,.162,.156,.146,.158,.166,.168,.156,.120,.078,.062]); FM=np.array([.088,.094,.096,.098,.100,.106,.114,.102,.074,.056,.050,.050]); KM=np.array([.096,.108,.108,.096,.090,.100,.110,.112,.098,.078,.066,.062])
GK=['male','ease','eshould','hem','flare','puff','pitch','folds','sleeve','cuff','slen','wb','close','over','flute','rib','th','pull','sag','belt','bust','wrinkle','open','vneck']
GD=dict(male=0,ease=.012,eshould=.010,hem=.78,flare=0,puff=0,pitch=.055,folds=1.,sleeve=.050,cuff=.036,slen=1.,wb=0,close=0,over=0,flute=0,rib=0,th=.004,pull=1.,sag=1.,belt=0,bust=1.,wrinkle=.0015,open=0,vneck=0)
GI={n:i for i,n in enumerate(GK)}
def gpar(**k): assert not set(k)-set(GD),set(k)-set(GD); return np.array([float({**GD,**k}[n]) for n in GK])
@njit(cache=True,fastmath=True)
def h3(i,j,k): n=(i*374761393+j*668265263+k*1274126177)&0x7fffffff; n=((n^(n>>13))*1274126177)&0x7fffffff; return ((n^(n>>16))&0xffff)/65535.
@njit(cache=True,fastmath=True)
def n3(x,y,z):
    i=math.floor(x);j=math.floor(y);k=math.floor(z); x-=i;y-=j;z-=k; x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z); i=int(i);j=int(j);k=int(k)
    a=h3(i,j,k)*(1-x)+h3(i+1,j,k)*x; b=h3(i,j+1,k)*(1-x)+h3(i+1,j+1,k)*x; c=h3(i,j,k+1)*(1-x)+h3(i+1,j,k+1)*x; d=h3(i,j+1,k+1)*(1-x)+h3(i+1,j+1,k+1)*x; return ((a*(1-y)+b*y)*(1-z)+(c*(1-y)+d*y)*z)*2-1
@njit(cache=True,fastmath=True)
def smn(a,b,k): h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25
@njit(cache=True,fastmath=True)
def smx(a,b,k): h=max(k-abs(a-b),0.)/k; return max(a,b)+h*h*k*.25
@njit(cache=True,fastmath=True)
def st(a,b,x): t=min(1.,max(0.,(x-a)/(b-a))); return t*t*(3-2*t)
@njit(cache=True,fastmath=True)
def fold(s): s=s-math.floor(s); return (1-abs(2*s-1))**1.6 if True else 0. # a soft valley with a rounder ridge
@njit(cache=True,fastmath=True)
def trunk(x,y,z,Y,W,Fr,K,e,bust): # the body's trunk, e off the skin
    w=np.interp(y,Y,W); f=np.interp(y,Y,Fr); b=np.interp(y,Y,K); d=f if z>0 else b; w+=e; d+=e
    if bust>0 and z>0: d+=0.
    p=2.5; k=(abs(x/w)**p+abs(z/d)**p)**(1/p); r=math.sqrt(x*x+z*z); return r-r/max(k,1e-4) if k>1e-4 else -min(w,d)
@njit(cache=True,fastmath=True)
def arm(x,y,z,J): # nearest place on the arm: s along (0 shoulder, 1 elbow, 2 wrist, on past it), distance, angle
    best=9.;bs=0.;ox=0.;oz=0.;oy=0.
    for i in range(2):
        ax,ay,az=J[i];bx,by,bz=J[i+1]; dx=bx-ax;dy=by-ay;dz=bz-az; t=((x-ax)*dx+(y-ay)*dy+(z-az)*dz)/(dx*dx+dy*dy+dz*dz); t=max(0.,t) if i==1 else min(1.,t); t=max(-.0 if i==0 else 0.,min(1.35 if i==1 else 1.,t)); qx=x-ax-t*dx;qy=y-ay-t*dy;qz=z-az-t*dz; d=math.sqrt(qx*qx+qy*qy+qz*qz)
        if d<best: best=d;bs=i+t;ox=qx;oy=qy;oz=qz
    return best,bs,math.atan2(ox,oz)
@njit(cache=True,fastmath=True)
def upper(x,y,z,G,Y,W,Fr,K,JA,JL): # coat, jacket, jumper
    ax=abs(x); male=G[0]>0; sg=1. if x>=0 else -1.; yb=Y[4]; ys=JA[0,1]; yh=JL[0,1]
    hem=G[3]; e=G[1]+(G[2]-G[1])*st(ys-.10,ys,y)+G[4]*st(yb,hem,y)**1.2 if y<yb else G[1]+(G[2]-G[1])*st(ys-.10,ys,y)
    yy=max(y,yh); d=trunk(x,yy,z,Y,W,Fr,K,e,G[20]); a=math.atan2(x,z)
    # arms
    da,s,aa=arm(ax,y,z,JA); r=np.interp(s,np.array([0.,.45,.95,1.4,1.85,2.0]),np.array([-.026,-.008,.0,.0,.0,0.]))+G[8]*(1-.10*min(1.,s))+(G[9]-G[8]*.90)*st(1.0,1.95,s); fa=0.
    F=G[7]
    if F>0:
        q=n3(ax*9+3,y*9,z*9)*.5; fr=math.cos(aa+.35)   # the inside of the elbow is in front
        el=math.exp(-((s-1.02)/.26)**2); fa+=F*el*(.0060*fold(s*7.6+.55*math.cos(aa)+q)*(.45+.55*fr)-.0010)
        fa+=F*math.exp(-((s-1.80)/.22)**2)*.0050*G[18]*fold(s*8.5+.5*math.sin(aa*1.+1)+q*1.3)
        fa+=F*.0040*math.exp(-((s-.38)/.26)**2)*fold(s*3.5+aa*.32+q*1.2)
    tube=da-r+fa*1.0
    if G[5]>0: # quilting round the sleeve
        t=s*.262/G[6]; c=abs(t-math.floor(t+.5))*2; tube+=-G[5]*(1-(1-c)**3.2 if c<1 else 0.)*.75+G[5]*.55; tube+=.0022*n3(aa*3.2*2,s*22,7.)*(1-c)
    slen=G[10]; tube=max(tube,(s-(1.0+.97*slen))*.24)
    # folds of the trunk
    fd=0.
    if F>0:
        px=ax-(JA[0,0]-.018); py=y-(ys-.115); dd=math.sqrt(px*px+py*py)+1e-6; th=math.atan2(py,-px); front=.6+.4*(z>0); fd+=F*G[17]*front*.0050*math.exp(-(dd/.095)**2)*fold(th*1.55+.25*n3(x*8,y*8,z*8))*st(.025,.070,dd)
        q=n3(x*7+9,y*7,z*7+2); fd+=F*.0034*fold(y*13.+.9*math.sin(a+.5*sg)+q*.8+x*3.)*math.exp(-((y-(yb+.02))/.075)**2)*G[18]
        fd+=F*.0030*(n3(x*11+q*.5,y*4.5,z*11)*.5+.5)
    if G[14]>0: ramp=st(yh+.02,hem,y); fd+=G[14]*ramp*(.5-.5*math.cos(a*7+1.3*n3(x*4,y*2,z*4)+.4))
    d+=fd
    if G[5]>0: t=y/G[6]; c=abs(t-math.floor(t+.5))*2; d+=-G[5]*(1-(1-c)**3.2)+G[5]*.6; d+=.0032*n3(a*7,y*30,3.)*(1-c)*(1-c)+.0016*n3(a*5,y*14,9.)
    if G[19]>0: d+=.012*G[19]*math.exp(-((y-yb)/.022)**2)-.006*G[19]*math.exp(-((y-(yb+.06))/.035)**2)
    # neck opening
    d=smn(d,tube,.024+.040*st(.40,.10,s))
    d+=G[21]*n3(x*26,y*20,z*26)
    top=Y[9]+.020-(.040 if z>0 else 0.)*st(0.,.05,z)-G[23]*st(.075,.0,ax)*(1. if z>0 else 0.); d=smx(d,(y-top)*.8,.006)
    # rib at the hem and at the cuffs
    if G[15]>0:
        w=st(hem+.062,hem+.050,y)*(1. if s<.8 or da>G[8]*1.6 else 0.); d+=w*(.006+.0008*math.cos(a*70)); 
    # the front edge that lies over
    if G[12]>0 and z>0 and s<.5+9*(da>r+.02): 
        xo=G[13]; d+=-.0028*st(xo-.0015,xo+.0015,x)+.0026*math.exp(-((x-xo)/.0022)**2)
    lo=hem-y
    if y<hem+.10: d=max(d,-(max(d+G[16]+.010,0.-1.))) if False else d
    d=smx(d,lo,.004) if da-r>.012 or s<.2 else d
    return d
@njit(parallel=True,cache=True,fastmath=True)
def upperm(V,G,Y,W,Fr,K,JA,JL):
    o=np.empty(len(V))
    for i in prange(len(V)): o[i]=upper(V[i,0],V[i,1],V[i,2],G,Y,W,Fr,K,JA,JL)
    return o
@njit(cache=True,fastmath=True)
def lower(x,y,z,P,Y,W,Fr,K,JL): # trousers. P: ease, knee, ankle radius, folds, jeans, male, length, skirt hem
    ax=abs(x); hip=JL[0];kn=JL[1];an=JL[2]; L=hip[1]-an[1]; t=(hip[1]-y)/L
    cx=np.interp(-y,-np.array([hip[1],kn[1],an[1]]),np.array([hip[0]*.98,kn[0],an[0]])); cz=np.interp(-y,-np.array([hip[1],kn[1],an[1]]),np.array([-.004,kn[2]-.004,an[2]+.006])); r=np.interp(t,np.array([-.1,.05,.25,.46,.56,.72,.95]),np.array([.066,.072,.070,.057,.055,.056,.040]))*(1.04 if P[5]>0 else 1.)+P[0]; r=r+(P[1])*st(.35,.55,t)+(P[2])*st(.60,.95,t)
    qx=ax-cx;qz=z-cz; a=math.atan2(qx,qz); d=math.sqrt(qx*qx+qz*qz)-r*(1.+.06*math.cos(a+math.pi)*math.exp(-((t-.70)/.12)**2)); q=n3(ax*8,y*8,z*8+5)
    F=P[3]; d+=F*.0055*math.exp(-((t-.50)/.10)**2)*fold(t*13+.45*math.cos(a)+q*.6)*(.6-.4*math.cos(a)); d+=F*.0065*st(.72,.98,t)*fold(t*15+.6*math.sin(a+.7)+q*.9); d+=F*.0045*math.exp(-((t-.05)/.12)**2)*fold(a*1.1+t*4+q*.5)
    b=trunk(x,max(y,hip[1]-.03),z,Y,W,Fr,K,P[0]*.8,0.); b=max(b,hip[1]-.085-y); d=smn(d,b,.022) if y>hip[1]-.12 else d
    if P[7]>0: # a skirt
        e=.012+.055*st(hip[1],P[7],y); s=trunk(x,max(y,hip[1]),z,Y,W,Fr,K,e,0.)+.012*st(hip[1]-.05,P[7],y)*(.5-.5*math.cos(math.atan2(x,z)*8+q)); s=max(s,P[7]-y); d=min(d,s) if y<P[7]-.01 else s
    d=max(d,y-P[8]); d=max(d,(an[1]+P[6]-y)); return d+.0011*n3(x*24,y*17,z*24)
@njit(parallel=True,cache=True,fastmath=True)
def lowerm(V,P,Y,W,Fr,K,JL):
    o=np.empty(len(V))
    for i in prange(len(V)): o[i]=lower(V[i,0],V[i,1],V[i,2],P,Y,W,Fr,K,JL)
    return o
@njit(cache=True,fastmath=True)
def shoe(x,y,z,A_,S_): # S_: length, width, shaft height, shaft radius, toe height, sole, kind
    ax=abs(x); ln,wd,sh,sr,th,so,kd=S_; cx=A_[0]+.003; X=ax-cx; Z=z-(A_[2]-.055); t=Z/ln; w=np.interp(t,np.array([-.02,.04,.18,.40,.64,.80,.93,1.0,1.02]),np.array([.0,.026,.031,.032,.0415,.0420,.030,.012,.0]))*wd; h=np.interp(t,np.array([-.02,.02,.10,.25,.42,.60,.80,.94,1.0,1.02]),np.array([.02,.050,.085,.098,.088,.066,.050,.042,.028,.0]))*th
    X-=.006*math.sin(t*3.0)-.002; y0=y-so; k=math.sqrt((X/max(w,.004))**2+(max(y0,0.)/max(h,.004))**2); r=math.sqrt(X*X+max(y0,0.)**2+1e-9); d=r-r/max(k,1e-3); d=max(d,-y0); d=max(d,-Z-.002) if t<0 else d; d=max(d,(t-1.0)*ln)
    # shaft
    if sh>0: q=math.sqrt((X)**2+((z-A_[2]-.004*0)*.93)**2); s=q-(sr+.10*max(0.,y-.12)*.35); s+=.0030*fold(y*22+.4*math.cos(math.atan2(X,z)))*math.exp(-((y-.115)/.035)**2); s=max(s,max(y-sh,so+.01-y)); s2=max(q-(sr-.006),(sh-.012)-y); s=max(s,-s2) if y>sh-.03 else s; d=smn(d,s,.022)
    sole=max(max(abs(X)-(w+.0035),y-so),-y); sole=max(sole,max(-Z-.004,(t-1.012)*ln)); 
    return d,sole
@njit(parallel=True,cache=True,fastmath=True)
def shoem(V,A_,S_,which):
    o=np.empty(len(V))
    for i in prange(len(V)): d,s=shoe(V[i,0],V[i,1],V[i,2],A_,S_); o[i]=d if which==0 else s
    return o
OUTW=.72 # sewn with the arms held away, so that sleeve and trunk never grow together
def lower_arms(M): # back to arms that hang
    b=M.J_; m=pose(M,b,dict(armL=(0,0,-OUTW),armR=(0,0,OUTW))); M.V,M.N=m.V,m.N; return M
class Body:
    def __init__(s,male): s.male=male; s.J=JM if male else JW; s.eye=EYEM if male else EYEW; s.T=(YM,WM,FM,KM) if male else (YW,WW,FW,KW); S0=s.J['armL']; Rz=rot(0,0,OUTW); s.JA=np.array([S0+Rz@(s.J[k]-S0) for k in('armL','foreL','handL')]); s.JL=np.array([s.J[k] for k in('legL','shinL','footL')])
    def up(s,**k): G=gpar(male=s.male,**k); return lambda V:upperm(np.ascontiguousarray(V,float),G,*s.T,s.JA,s.JL)
    def low(s,ease=.010,knee=.004,ankle=.018,folds=1.,length=-.01,skirt=0.,top=0.): P=np.array([ease,knee,ankle,folds,0,s.male,length,skirt,top or s.T[0][4]-.01],float); return lambda V:lowerm(np.ascontiguousarray(V,float),P,*s.T,s.JL)
    def shoe(s,which,ln=.262,wd=1.,sh=.0,sr=.048,th=1.,so=.016): S_=np.array([ln*(1.07 if s.male else .97),wd*(1.07 if s.male else 1.),sh,sr*(1.08 if s.male else 1.),th,so,0.]); a=s.JL[2].copy(); return lambda V:shoem(np.ascontiguousarray(V,float),a,S_,which)
    # ---- which joint carries a place
    def bind(s,M,leg=True):
        V=M.V; x,y,z=V.T; ax=np.abs(x); L=x>=0; JA,JL=s.JA,s.JL; n=len(V); da=np.empty(n); sa=np.empty(n)
        for i in range(n): da[i],sa[i],_=arm(ax[i],y[i],z[i],JA)
        T=s.T; ysh=JA[0,1]; hy=JL[0,1]; dt=np.array([trunk(x[i],max(y[i],hy),z[i],*T,0.,0.) for i in range(n)]); e=.020+.05*ss(hy+.05,hy-.35,y); sc=(da-.050)-(dt-e) # nearer to the sleeve or to the trunk?
        up_=ss(JA[0,0]-.062,JA[0,0]+.018,ax)*ss(ysh-.17,ysh-.10,y); low_=ss(.016,-.010,sc)*(da<.095); k_=ss(ysh-.13,ysh-.02,y); arb=up_*k_+low_*(1-k_); arb=np.where(ax<JA[0,0]-.055,np.minimum(arb,up_),arb)
        B=np.zeros((n,3)); hy=JL[0,1]; ty=s.J['torso'][1]; B[:,0]=J['hips']; B[:,1]=J['torso']; B[:,2]=ss(ty-.075,ty+.085,y)
        k=arb>.02; aj=np.where(L,J['armL'],J['armR']); fj=np.where(L,J['foreL'],J['foreR']); B[k,0]=J['torso']; B[k,1]=aj[k]; B[k,2]=arb[k]; k=(arb>.98)&(sa>.72); B[k,0]=aj[k]; B[k,1]=fj[k]; B[k,2]=ss(.80,1.22,sa[k])
        if leg:
            lj=np.where(L,J['legL'],J['legR']); sj=np.where(L,J['shinL'],J['shinR']); k=(arb<=.02)&(y<hy+.045); side=ss(-.0,.055,ax)*.5+.5; w=ss(hy+.045,hy-.075,y); B[k,0]=J['hips']; B[k,1]=lj[k]; B[k,2]=(w*np.where(y<hy-.02,1.,1.))[k]
            k2=k&(w>.995)&(side<.995); B[k2,0]=lj[k2]; B[k2,1]=np.where(L,J['legR'],J['legL'])[k2]; B[k2,2]=(1-side[k2]); ky=JL[1,1]; k3=(arb<=.02)&(y<ky+.07); B[k3,0]=lj[k3]; B[k3,1]=sj[k3]; B[k3,2]=ss(ky+.07,ky-.07,y[k3])
        M.B=B; M.sa=np.where(arb>.5,sa,-1); return M
    def cloth(s,M): # place on the cloth: round the limb and along it; triangles across a border get corners of their own
        c=M.V[M.F].mean(1); x,y,z=c.T; sa=np.empty(len(c)); da=np.empty(len(c))
        for i in range(len(c)): da[i],sa[i],_=arm(abs(x[i]),y[i],z[i],s.JA)
        hy=s.JL[0,1]; M_arm=(M.sa[M.F]>0).sum(1)>=2; leg=(~M_arm)&(y<hy-.09)&bool(getattr(M,'trousers',0)); lab=np.where(M_arm,np.where(x>0,1,2),np.where(leg,np.where(x>0,3,4),0)); 
        P={0:(A(0,1,0),A(0,0,0))}; key=lab*2; O=[]; Uo=[]; F=[]; o=0; keep=[]
        for l in range(5):
            T=M.F[lab==l]
            if not len(T): continue
            V=M.V; 
            if l==0: a=np.arctan2(V[:,0],V[:,2]); U=np.stack([a*.135,V[:,1]],1); per=2*pi*.135
            elif l<3:
                sg=1 if l==1 else -1; q=V*A(sg,1,1); t=nrm(s.JA[2]-s.JA[0]); r=q-s.JA[0]; h=r@t; f=nrm(A(0,0,1)-t*t[2]); e=np.cross(t,f); a=np.arctan2(r@e,r@f); U=np.stack([a*.048,-h+3.],1); per=2*pi*.048
            else: cx=(s.JL[0,0]+s.JL[1,0])/2*(1 if l==3 else -1); a=np.arctan2(V[:,0]-cx,V[:,2]); U=np.stack([a*.070,V[:,1]+.0],1); per=2*pi*.070
            u=U[T,0]; b=(u.max(1)-u.min(1))>per/2; T2=T.copy(); ids,inv=np.unique(T,return_inverse=True); T2=inv.reshape(-1,3); U_=U[ids]; ex=[]; mp={}
            for i in np.nonzero(b)[0]:
                for j in range(3):
                    v=T2[i,j]
                    if U_[v,0]<0:
                        if v not in mp: mp[v]=len(ids)+len(ex); ex.append(v)
                        T2[i,j]=mp[v]
            if ex: U_=np.vstack([U_,U_[ex]+A(per,0)]); ids=np.concatenate([ids,ids[ex]])
            keep.append(ids); Uo.append(U_); F.append(T2+o); o+=len(ids)
        k=np.concatenate(keep); 
        for q in 'VNCSKBL': setattr(M,q,getattr(M,q)[k])
        M.sa=M.sa[k]; M.U=np.concatenate(Uo); M.F=np.concatenate(F); return M
def hol(f,V,N,R=.05): # corners that see little sky
    a=0;q=0;w=1.
    for k in range(1,6): h=R*k/5; a=a+np.maximum(0,h-f(V+N*h))/h*w; q+=w; w*=.8
    return np.clip(a/q,0,1)
_g={}
def make(f,lo,hi,h,tris,L,key=None,wn=.010,slot='shirt',kind='cloth',C=(1,1,1),ao=.55,err=.004,others=None,imp=None,soft=.011,on=None):
    k_=key and (key,h)
    if k_ and k_ in _g: V,F,N,a=_g[k_]
    else:
        V,F=polygon(f,lo,hi,h); e=.0012; g=np.stack([f(V+A(*d))-f(V-A(*d)) for d in((e,0,0),(0,e,0),(0,0,e))],-1); N=nrm(g); al=f if others is None else (lambda V:np.minimum(f(V),others(V))); a=hol(al,V+N*.002,N)
        if len(V)>30000: # big pieces: the light follows the soft shape, not each little wrinkle, so that few corners carry it
            from scipy.spatial import cKDTree
            T=cKDTree(V); q=np.arange(0,len(V)); I=T.query(V,k=1)[1]; S_=T.query_ball_point(V[::6],soft); M_=np.array([nrm((N[i]*np.clip(N[i]@N[j*6],0,1)[:,None]).sum(0)) for j,i in enumerate(S_)]); a_=np.array([a[i].mean() for i in S_]); T2=cKDTree(V[::6]); d,i=T2.query(V,k=4); w=1/(d+1e-3); al_=np.clip((M_[i]*N[:,None]).sum(-1),.02,1); N=nrm((M_[i]*(w*al_)[...,None]).sum(1)); a=(a_[i]*w).sum(1)/w.sum(1)
        if on is not None: q=(N*grad(on,V,.003)).sum(1); F=F[q[F].max(1)>-.25]; u_,i_=np.unique(F,return_inverse=True); V,N,a=V[u_],N[u_],a[u_]; F=i_.reshape(-1,3) # a flat piece needs no back: nobody sees it, and a sheet does not tear when it gets fewer triangles
        if k_: _g[k_]=(V,F,N,a)
    if not len(F): return None
    i=imp(V) if imp else 1.; u,T=light(V,F,N*(np.asarray(i)[...,None] if imp else 1.),tris,wn,np.stack([a*.012],1),err); M=Mesh(V[u],T,N[u],C=np.asarray(C,float)*(1-ao*a[u][:,None]*A(.92,1.,1.06)),S=slot,K=kind,B=('torso',)); M.occ=a[u]
    if L: M.N=nrm(M.N*(3.,0.)[L-1]+normals(M.V,M.F))
    return M
def laid(f,poly,th,off,zs=1,back=0): # a flat piece laid on the cloth f: poly(x,y)<0 inside
    return lambda V:(lambda q:np.maximum(np.maximum(np.maximum(q-th,-.012-q),poly(V[:,0],V[:,1])),(back-V[:,2])*zs))(f(V)-off) # thicker than two cells of the grid, else it gets holes
def shape(P): # signed distance to a closed outline
    P=np.asarray(P,float)
    def f(x,y):
        q=np.stack([x,y],1); d=np.full(len(q),1e9); s=np.ones(len(q)); n=len(P)
        for i in range(n):
            a=P[i]; b=P[i-1]; e=b-a; w=q-a; t=np.clip((w@e)/(e@e),0,1); r=w-t[:,None]*e; d=np.minimum(d,(r*r).sum(1)); c1=q[:,1]>=a[1]; c2=q[:,1]<b[1]; c3=e[0]*w[:,1]>e[1]*w[:,0]; k=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(k,-s,s)
        return s*np.sqrt(d)
    return f
def box(x0,x1,y0,y1): return shape([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def collar(b,h0,h1,r,open_=.25,th=.0035,lean=.010,drop=.022,yo=0.,flat=1.0): # a standing collar round the neck
    y0=b.T[0][9]+.004+yo; c=A(0,0,-.012); R=(b.T[1][10]+r,(b.T[2][10]+b.T[3][10])/2+r)
    def f(V):
        x,y,z=V[:,0],V[:,1],V[:,2]-c[2]+.004; a=np.arctan2(x,z); yb=y0-drop*np.clip(np.cos(a),0,1)**1.5+.006*np.clip(-np.cos(a),0,1); t=(y-yb)/h0; k=1+lean*np.clip(t,-.2,1.3)/R[0]; q=np.sqrt((x/(R[0]*k))**2+(z/(R[1]*k))**2); rr=np.sqrt(x*x+z*z); d=np.abs(rr-rr/np.maximum(q,1e-3)+.0)-th; hh=h0+(h1-h0)*np.clip(np.cos(a),0,1); d=np.maximum(d,np.maximum(yb-y,y-yb-hh)); g=(open_-np.abs(a))*R[0]*(1+.8*np.clip(t,0,1)); return np.maximum(d,g) if open_>0 else d
    return f
def buttons(f,P,r,C,L,slot='none',kind='metal',holes=False): # round buttons set on the cloth
    out=[]
    if L: return out
    for x,y in P:
        z=np.linspace(.30,0,240); d=f(np.stack([0*z+x,0*z+y,z],1)); i=int(np.argmax(d<.0005)); p=A(x,y,z[i]); e=1e-3; n=nrm(A(f(A(x+e,y,z[i])[None])[0]-f(A(x-e,y,z[i])[None])[0],f(A(x,y+e,z[i])[None])[0]-f(A(x,y-e,z[i])[None])[0],f(A(x,y,z[i]+e)[None])[0]-f(A(x,y,z[i]-e)[None])[0])); s1=nrm(np.cross(A(0,1,0),n)); s2=np.cross(n,s1); k=10; V=[];N=[];U=[]
        for rr,hh,nn in((1.02,-.002,.2),(1.0,.0022,.5),(.70,.0040,1.)):
            for j in range(k): a=j/k*2*pi; q=s1*math.cos(a)+s2*math.sin(a); V.append(p+q*r*rr+n*hh); N.append(nrm(q*(1-nn)+n*nn)); U.append((math.cos(a)*rr,math.sin(a)*rr))
        V.append(p+n*.0036); N.append(n); U.append((0,0)); F=[t for m in range(2) for j in range(k) for t in((m*k+j,m*k+(j+1)%k,(m+1)*k+(j+1)%k),(m*k+j,(m+1)*k+(j+1)%k,(m+1)*k+j))]+[(2*k+j,2*k+(j+1)%k,3*k) for j in range(k)]; M=facing(Mesh(V,F,np.array(N),C=C,S=slot,K='button' if holes else kind,U=np.array(U)*1.,B=('torso',)),True); out.append(M)
    return out
