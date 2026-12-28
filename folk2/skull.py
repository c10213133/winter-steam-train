# The head as one distance field: skull, muscles, lids, nose, lips, ears, neck. Metres; x to the left hand, y up, z forward; 0 is between the eyes.
# Every person is a row of numbers (see FACE). Written for numba, so that a head of a million places is there in seconds.
import math, numpy as np, numba as nb
from numba import njit, prange
K=['hw','hl','hh','jaww','jawy','chinw','chiny','chinz','zyg','zygy','cheek','fem','brow','browy','bridge','nasy','nl','nz','nw','nr','ala','ex','ey','ez','ew','eu','el','tilt','lid','hood','crease','bag','mw','my','mz','ul','ll','smile','naso','fold','sag','neck','nup','temple','eard','ears','phil','gap','fore','adam','jowl']
FACE=dict(hw=.0745,hl=.0920,hh=.082,jaww=.0475,jawy=-.064,chinw=.0135,chiny=-.0975,chinz=.0640,zyg=.0480,zygy=-.024,cheek=1.,fem=1.,brow=.0,browy=.0195,bridge=.0790,nasy=.004,nl=-.0335,nz=.0985,nw=.0072,nr=.0082,ala=.0120,ex=.0318,ey=0.,ez=.0665,ew=.0143,eu=.0052,el=.0044,tilt=.10,lid=1.,hood=.35,crease=1.,bag=.15,mw=.0235,my=-.0625,mz=.0880,ul=.0043,ll=.0056,smile=.0012,naso=.15,fold=0.,sag=0.,neck=.0465,nup=0.,temple=0.,eard=.072,ears=1.,phil=.55,gap=0.,fore=0.,adam=0.,jowl=0.)
def params(**k): d={**FACE,**k}; assert not set(k)-set(FACE),set(k)-set(FACE); return np.array([float(d[n]) for n in K])
IX={n:i for i,n in enumerate(K)}
@njit(cache=True,fastmath=True)
def smin(a,b,k):
    h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25
@njit(cache=True,fastmath=True)
def smax(a,b,k):
    h=max(k-abs(a-b),0.)/k; return max(a,b)+h*h*k*.25
@njit(cache=True,fastmath=True)
def ell(x,y,z,cx,cy,cz,rx,ry,rz):
    x-=cx;y-=cy;z-=cz; k0=math.sqrt((x/rx)**2+(y/ry)**2+(z/rz)**2); k1=math.sqrt((x/(rx*rx))**2+(y/(ry*ry))**2+(z/(rz*rz))**2)
    return k0*(k0-1.)/k1 if k1>1e-9 else -min(rx,ry,rz)
@njit(cache=True,fastmath=True)
def cap(x,y,z,ax,ay,az,bx,by,bz,ra,rb):
    dx=bx-ax;dy=by-ay;dz=bz-az; t=((x-ax)*dx+(y-ay)*dy+(z-az)*dz)/(dx*dx+dy*dy+dz*dz); t=min(1.,max(0.,t)); return math.sqrt((x-ax-t*dx)**2+(y-ay-t*dy)**2+(z-az-t*dz)**2)-(ra+(rb-ra)*t)
@njit(cache=True,fastmath=True)
def ss(a,b,x): t=min(1.,max(0.,(x-a)/(b-a))); return t*t*(3-2*t)
@njit(cache=True,fastmath=True)
def g1(x,s): return math.exp(-(x/s)**2)
@njit(cache=True,fastmath=True)
def ear(x,y,z,P): # the ear stands on its own; x outwards
    s=P[45]; d0=P[44]; cx=d0+.004; cy=-.014; cz=-.010
    # own space: a little turned back and outwards
    X=(x-cx)/s; Y=(y-cy)/s; Z=(z-cz)/s
    a=.18; Y,Z=Y*math.cos(a)-Z*math.sin(a),Y*math.sin(a)+Z*math.cos(a)   # leans back
    b=.45; Xn=X*math.cos(b)+Z*math.sin(b); Zn=-X*math.sin(b)+Z*math.cos(b); X=Xn; Z=Zn    # flares out at the back
    rx=.0155 if Y>-.004 else .0125
    r=math.sqrt((Z/(.0170-.10*max(0.,-Y)))**2+(Y/.0305)**2)
    disk=max(abs(X-.0010+.004*r*r*0)-.0022,(r-1.)*.0165)
    disk=smax(abs(X)-.0022,(r-1.)*.0165,.003)
    rim=math.sqrt(((r-.90)*.0165)**2+(X-.0030)**2)-.0027
    front=ss(.010,.016,Z)*ss(-.022,-.010,-abs(Y+.004))   # the rim is open in front
    rim+=.004*front
    lobe=ell(X,Y,Z,.0012,-.0255,.0055,.0040,.0085,.0075)
    r2=math.sqrt(((Z-.0005)/.0095)**2+((Y+.001)/.0165)**2); anti=math.sqrt(((r2-1.)*.0105)**2+(X-.0020)**2)-.0021; anti+=.004*ss(-.002,.008,Z)
    trag=ell(X,Y,Z,.0035,-.0060,.0120,.0035,.0055,.0032)
    d=smin(disk,rim,.0025); d=smin(d,lobe,.006); d=smin(d,anti,.0022); d=smin(d,trag,.003)
    bowl=ell(X,Y,Z,.0050,-.0045,.0050,.0058,.0100,.0068); d=smax(d,-bowl,.003)
    root=ell(X,Y,Z,-.0070,-.004,.0050,.0085,.0200,.0100); d=smin(d,root,.006)
    return d*s*.8
@njit(cache=True,fastmath=True)
def lidline(u,P,up): # height of the lid's edge above the axis of the eye at u = -1 (nose) .. 1 (temple)
    u=min(1.,max(-1.,u))
    if up: a=(1-u*u); return P[25]*a**.62*(1-.16*u)          # fullest a little towards the nose
    a=(1-u*u); return -P[26]*a**.80*(1+.22*u)
@njit(cache=True,fastmath=True)
def head(x,y,z,P):
    ax=abs(x); fem=P[11]; hw=P[0]; hl=P[1]; hh=P[2]
    # ---- masses
    d=ell(x,y,z,0.,.030,-.012,hw,hh,hl)
    d=smin(d,ell(x,y,z,0.,.034,.014,hw*.86,.060,.0725+P[48]),.030)                       # forehead
    d=smin(d,ell(x,y,z,0.,-.030,.018,.0600+(P[8]-.048)*.6,.060,.0610),.035)              # middle face
    d=smin(d,cap(ax,y,z,P[3],P[4],.004,P[5],P[6]+.012,P[7],.0165,.0135),.034)            # jaw bone
    d=smin(d,ell(x,y,z,0.,P[6]+.004,P[7]+.008,.0165+(P[5]-.0135),.0125,.0130),.020)      # chin
    d=smin(d,ell(ax,y,z,P[8],P[9],.0440,.0185,.0135,.0230),.026)                         # cheek bone
    d=smin(d,ell(ax,y,z,.0330,-.0440,.0480,.0235*P[10],.0260,.0225*P[10]),.026)          # cheek
    d=smin(d,ell(x,y,z,0.,P[33]+.001,P[34]-.0335,.0290,.0240,.0310),.022)                # round the teeth
    d=smin(d,cap(ax,y,z,.0060,P[13],.0790+P[12]*.6,.0400,P[13]+.0015,.0590+P[12]*.8,.0050+P[12],.0060+P[12]*.6),.016)   # brow
    if P[50]>0: d=smin(d,ell(ax,y,z,.0360,-.0800,.0330,.0150,.0140,.0200),.020)+0. if P[50]>.5 else d
    # neck
    nr=P[41]; nk=cap(x,y,z,0.,-.075,-.022,0.,-.215,-.046,nr,nr*1.04); nk=smin(nk,cap(ax,y,z,.052,-.045,-.018,.012,-.200,.004,.0095,.0085),.018)
    if P[49]>0: nk=smin(nk,ell(x,y,z,0.,-.142,.020,.0085,.0130,.0125*P[49]+.002),.012)
    d=smin(d,nk,.026)
    # ---- eye sockets
    ex=P[21]; ey=P[22]; ez=P[23]
    d=smax(d,-ell(ax,y,z,ex-.0010,ey+.0015,.0965,.0215,.0135,.0185),.018)
    d=smax(d,-ell(ax,y,z,.0165,ey+.002,.0945,.0080,.0130,.0130),.014)                    # beside the bridge
    # ---- nose
    n=cap(x,y,z,0.,P[15],P[14],0.,P[16]+.0050,P[17]-.0060,P[18]*.86,P[18])
    n=smin(n,ell(x,y,z,0.,P[16],P[17]-.0010,P[19]*1.05,P[19]*.92,P[19]),.008)
    n=smin(n,ell(ax,y,z,P[20],P[16]-.0040,P[17]-.0125,.0066,.0070,.0098),.0070)
    n=smin(n,cap(ax,y,z,.0010,P[16]-.0070,P[17]-.0060,.0010,P[16]-.0110,P[17]-.0170,.0032,.0040),.004)  # columella
    n=smax(n,-ell(ax,y,z,.0064,P[16]-.0108,P[17]-.0110,.0030,.0050,.0052),.0022)
    d=smin(d,n,.0100)
    # ---- lids over the ball of the eye
    ez2=ez; rb=.0121; r=math.sqrt((ax-ex)**2+(y-ey)**2+(z-ez2)**2); ew=P[24]
    lid=smax(r-(rb+.0016),-(z-ez2-.001),.004); 
    near=1.-ss(.0205,.0300,math.sqrt((ax-ex)**2+((y-ey)*1.15)**2)) if z>ez-.004 else 0.
    if near>0:
        # brow bone falls towards the lid; the fold above the eye
        u=(ax-ex)/ew; ct=P[27]; yy=y-ey-ct*(ax-ex); yu=lidline(u,P,True); yl=lidline(u,P,False)
        L=lid
        d2=smin(d,L,.0090)
        fullu=ell(ax,y,z,ex+.004,ey+.0125,ez+.0030,.0170,.0072,.0075+.0022*P[29]); d2=smin(d2,fullu,.0075)       # soft tissue under the brow
        cr=yy-(yu+(.0030+.0012*P[30]))*1.; w=.00085; d2+=.00085*P[30]*math.exp(-(cr/w)**2)*ss(1.12,.85,abs(u))
        if P[31]>0: # bags
            e=yy-(yl-.0052+.0012*u*u); d2-=.0011*P[31]*math.exp(-(e/.0026)**2)*ss(1.1,.6,abs(u)); d2+=.0009*P[31]*math.exp(-((e+.0052)/.0014)**2)*ss(1.1,.6,abs(u-.05))
        # the slit
        s=1./math.sqrt(1.+.35*abs(u)); a=max(yy-yu,yl-yy)*s; a=max(a,(abs(ax-ex)-ew)*.7)
        d2=smax(d2,-max(a,rb-.0030-r),.0011) if P[28]>.5 else d2
        d=d*(1-near)+d2*near
    # ---- mouth
    my=P[33]; mz=P[34]; mw=P[32]
    if y>my-.03 and y<my+.03 and z>.04:
        u=ax/mw; c=P[37]; ym=my+c*(u*u)*.9-.0008*math.exp(-(u/.22)**2)+.0004*math.exp(-((u-.45)/.25)**2); arc=.0165*(u*u)*(mw/.0235)**2; zl=mz-arc
        t=max(0.,1-u*u*.92); t=t**.55
        up=cap(ax,y,z,.0026,ym+P[35]*.92,zl+.0004,mw*.86,ym+.0006,mz-.0165*.74*(mw/.0235)**2-.0022,P[35],.0012)
        up=ell(x*0.,(y-(ym+P[35]*.80*t)),(z-zl),0.,0.,0.,1.,max(.0012,P[35]*1.05*t+.0004),.0046*(.35+.65*t))
        lo=ell(x*0.,(y-(ym-P[36]*.74*t)),(z-(zl-.0006)),0.,0.,0.,1.,max(.0012,P[36]*1.0*t+.0004),.0052*(.35+.65*t))
        side=max(0.,ax-mw*1.0)
        up=math.sqrt(max(up,0.)**2+side**2) if up>0 else max(up,side); lo=math.sqrt(max(lo,0.)**2+side**2) if lo>0 else max(lo,side)
        d=smin(d,lo,.0042); d=smin(d,up,.0032)
        # philtrum and the hollow under the lip
        if y>ym+P[35]: d+=.0011*P[46]*(math.exp(-(ax/.0026)**2)-.55*math.exp(-((ax-.0050)/.0020)**2))*ss(P[16]-.0115,P[16]-.0145,y)*ss(ym+P[35]*.9,ym+P[35]*1.5,y)*ss(.075,.082,z)
        d+=.0014*math.exp(-((y-(my-P[36]*2.3-.0025))/.0040)**2)*math.exp(-(ax/.015)**2)*ss(.06,.075,z)
        # the slit between the lips; made open by gap and shut again later
        gp=.00055+P[47]*.5*max(0.,1-u*u)**.6; g=max(abs(y-(ym-P[47]*.5*max(0.,1-u*u)))-gp,abs(ax)-mw*.985); g=max(g,mz-.0110-arc*1.05-z); d=smax(d,-g,.0014) if P[28]>.5 and P[47]==0. else d
        d+=.0009*math.exp(-((ax-mw*1.03)/.0032)**2-((y-(ym+c*.1))/.0036)**2)      # corners
    # ---- lines of age
    na=P[38]
    if na>0 and z>.02:  # from the wing of the nose past the mouth
        t=min(1.,max(0.,(P[16]+.001-y)/.034)); lx=.0165+.0155*t**.85; e=(ax-lx); fade=ss(-.02,.12,t)*ss(1.0,.75,t); d+=na*fade*(.0016*math.exp(-(e/.0022)**2)-.0015*math.exp(-((e-.0062)/.0045)**2))
    if P[40]>0 and z>.02:
        t=min(1.,max(0.,(my-.004-y)/.024)); e=ax-(mw*1.02+.0045*t); d+=P[40]*ss(0.,.15,t)*ss(1.,.7,t)*(.0011*math.exp(-(e/.0014)**2)-.0016*math.exp(-((e-.0070)/.0050)**2))
    return d
@njit(cache=True,fastmath=True)
def full(x,y,z,P):
    d=head(x,y,z,P); ax=abs(x)
    if ax>.05 and y>-.06 and y<.035: d=smin(d,ear(ax,y,z,P),.0035)
    return d
@njit(parallel=True,cache=True,fastmath=True)
def many(V,P):
    o=np.empty(len(V))
    for i in prange(len(V)): o[i]=full(V[i,0],V[i,1],V[i,2],P)
    return o
@njit(parallel=True,cache=True,fastmath=True)
def grads(V,P,e):
    o=np.empty((len(V),3))
    for i in prange(len(V)):
        x,y,z=V[i]; a=full(x+e,y,z,P)-full(x-e,y,z,P); b=full(x,y+e,z,P)-full(x,y-e,z,P); c=full(x,y,z+e,P)-full(x,y,z-e,P); l=1./(math.sqrt(a*a+b*b+c*c)+1e-12); o[i,0]=a*l;o[i,1]=b*l;o[i,2]=c*l
    return o
@njit(parallel=True,cache=True,fastmath=True)
def trace(O,D,P,far):
    n=len(O); T=np.full(n,-1.)
    for i in prange(n):
        t=0.
        for _ in range(160):
            d=full(O[i,0]+D[i,0]*t,O[i,1]+D[i,1]*t,O[i,2]+D[i,2]*t,P)
            if d<.00008: T[i]=t; break
            t+=max(d*.6,.00006)
            if t>far: break
    return T
@njit(parallel=True,cache=True,fastmath=True)
def shadow(O,L,P):
    n=len(O); T=np.ones(n)
    for i in prange(n):
        t=.0025; s=1.
        for _ in range(40):
            d=full(O[i,0]+L[0]*t,O[i,1]+L[1]*t,O[i,2]+L[2]*t,P); s=min(s,.5+.5*d/(.10*t)); 
            if s<0.02: break
            t+=max(.002,min(.012,d))
            if t>.16: break
        s=max(0.,min(1.,s)); T[i]=s*s*(3-2*s)
    return T
@njit(parallel=True,cache=True,fastmath=True)
def hollow(O,N,P,R): # how much of the sky is closed off near by, 0..1
    n=len(O); T=np.empty(n)
    for i in prange(n):
        a=0.; w=1.; q=0.
        for k in range(1,6):
            h=R*k/5; d=full(O[i,0]+N[i,0]*h,O[i,1]+N[i,1]*h,O[i,2]+N[i,2]*h,P); a+=max(0.,h-d)/h*w; q+=w; w*=.8
        T[i]=min(1.,a/q)
    return T

GAP=.0050
@njit(cache=True,fastmath=True)
def jaw(ax,y,P): # how far a place goes down when the mouth opens, 0..1
    u=min(1.,ax/(P[32]*.98)); my=P[33]; pr=max(0.,1-u*u)**.55; b=ss(0.,.014,my-y); wide=math.exp(-(ax/.052)**4); return (pr*(1-b)+wide*b)*ss(-.128,-.104,y) if y<my+P[37]*.9*u*u+.0006 else 0.
@njit(cache=True,fastmath=True)
def shut(ax,y,P): # place in the open head -> place in the shut head
    Y=y
    for _ in range(12): Y=y+GAP*jaw(ax,min(Y,P[33]+P[37]*.9*min(1.,ax/P[32])**2),P)
    return Y
@njit(cache=True,fastmath=True)
def wide(x,y,z,P): # the head with an open mouth, for meshing
    ax=abs(x); mw=P[32]*.985; my=P[33]; z0=P[34]-.0125-.0165*(ax/.0235)**2
    if z<.03 or y>my+.012 or y<-.14 or P[28]<.5: return full(x,y,z,P)
    u=min(1.,ax/mw); ym=my+P[37]*.9*u*u-.0008*math.exp(-(u/.22)**2)+.0004*math.exp(-((u-.45)/.25)**2); low=ym-GAP*max(0.,1-u*u)**.55
    if y>=ym:
        d=full(x,y,z,P)
        return max(d,-max(max(y-ym,ax-mw),z0-z)) if ax<mw+.002 else d
    if y>low and ax<mw: return min(min(y-low,ym-y),z-z0) if z>z0 else max(z-z0,-.002)
    Y=shut(ax,y,P) if ax<.10 else y; d=full(x,Y,z,P); return max(d,-max(max(low-y,ax-mw),z0-z)) if ax<mw+.002 else d
@njit(parallel=True,cache=True,fastmath=True)
def manyw(V,P):
    o=np.empty(len(V))
    for i in prange(len(V)): o[i]=wide(V[i,0],V[i,1],V[i,2],P)
    return o
@njit(parallel=True,cache=True,fastmath=True)
def shutall(V,P):
    o=V.copy(); w=np.zeros(len(V))
    for i in prange(len(V)):
        ax=abs(V[i,0])
        if V[i,2]>.0 and V[i,1]<P[33]+.004 and P[28]>.5:
            u=min(1.,ax/(P[32]*.985)); ym=P[33]+P[37]*.9*u*u-.0008*math.exp(-(u/.22)**2)+.0004*math.exp(-((u-.45)/.25)**2); low=ym-GAP*max(0.,1-u*u)**.55
            if V[i,1]<.5*(ym+low): Y=shut(ax,V[i,1],P); w[i]=(Y-V[i,1])/GAP; o[i,1]=Y+.0007*max(0.,1.-u*u)**.5*ss(ym-.010,ym-.001,Y) # the lips press on each other a little: no gap
    return o,w
