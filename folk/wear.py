# People kit, part 5: clothes in layers. Every garment is cut from the build it is worn on, so it fits, and is painted fold by fold.
from body import *
from hair import *
def ring(L,a=34,b=16,c=9): return np.arange((a,b,c)[L])/(a,b,c)[L]
def b_h(s,u,y): # over the chest a cloth hangs from the highest point: it does not follow the dip in the middle
    y=np.broadcast_to(np.asarray(y,float),np.shape(u)); hi=s.tor(np.full(np.shape(u),.42),y)[...,2]; me=s.tor(np.clip(u,-.42,.42),y)[...,2]; return np.maximum(0,hi-me)*ss(1.02,1.12,y)
class Fit(Build):
    def out(s,u,y,e=0.,fl=.10):  # the outer line of the clothes: the body down to the hips, then hanging
        y=np.broadcast_to(np.asarray(y,float),np.shape(u)); e=e*(1,1.12,1.45)[CUR['L']]; p=s.tor(u,np.maximum(y,.90),e); k=np.maximum(0,.90-y); p[...,1]=y; r=nrm(p*A(1,0,1.)); p=p+r*(k*fl)[...,None]; return p
    def outn(s,u,y,e=0.,fl=.10): h=1e-3; u=np.asarray(u,float); y=np.broadcast_to(np.asarray(y,float),u.shape); return nrm(np.cross(s.out(u+h,y,e,fl)-s.out(u-h,y,e,fl),s.out(u,y+h,e,fl)-s.out(u,y-h,e,fl)))
    def neckline(s,kind):
        return {'round':lambda a:1.440-.030*np.exp(-(a/.75)**2)+.006*np.cos(a+pi),'wide':lambda a:1.425-.055*np.exp(-(a/.9)**2),'v':lambda a:1.446-np.clip(.135*(1-np.abs(a)/.62),0,1)-.004*np.exp(-(a/.8)**2),'deepv':lambda a:1.446-np.clip(.20*(1-np.abs(a)/.62),0,1),'high':lambda a:1.452+0*a,'tube':lambda a:1.300+.012*np.cos(a*2)}[kind]
    def top(s,L,hem=.86,neck='round',ease=.012,slot='shirt',kind='cloth',tuck=0,loose=0.,seed=0,C=1.,sway=5):
        CUR['hem']=min(hem,CUR['hem'] or 9) if hem<.96 else CUR['hem']; nl=s.neckline(neck); us=ring(L,34,14,9); vs=np.array([0,.11,.22,.33,.44,.56,.67,.77,.86,.93,1.]) if L==0 else np.array([0,.25,.50,.70,.86,1.]) if L==1 else np.array([0,.33,.68,.86,1.])
        def fold(a,y):
            f=.5*np.sin((y+.55*np.abs(np.sin(a))*.12)*62+np.sin(a*3+seed)*1.6)*ss(1.24,1.02,y)*ss(.86,.96,y)*(1-.5*tuck)+.55*np.sin(np.abs(a)*7-y*40+seed)*ss(1.10,1.20,y)*ss(1.40,1.30,y)*ss(.35,.8,np.abs(np.sin(a)))
            if tuck: f=f+.8*np.sin(a*17+np.sin(a*4+seed))*ss(1.10,1.01,y)
            else: f=f+.9*np.sin(a*sway+seed+np.sin(a*2))*ss(1.05,hem,y)
            return f
        def P(u,v): a=(u*2-1)*pi; y=hem+(nl(a)-hem)*v; e=ease*(1-.55*ss(1.34,1.44,y))+loose*ss(1.12,hem,y)+.0048*fold(a,y)*(1 if L<2 else .4); return s.out(a,y,e,.06)
        M=grid(P,us,vs,closed=True,out=lambda v:np.stack([0*v,hem+(1.42-hem)*v,0*v],-1),S=slot,K=kind); a=(M.u*2-1)*pi; y=M.V[:,1]; M.a=a; s.bindt(M); M.U=np.stack([a*.155,y],-1)
        M.C=C*np.ones_like(M.C)*(1+.13*np.clip(fold(a,y),-1.6,.9)-.10*ss(1.0,hem,y)*(1-tuck)-.16*ss(.55,1,np.abs(np.sin(a)))*ss(1.36,1.26,y)+.04*ss(1.3,1.42,y))[:,None]; o=[M]
        if not tuck and L<2: o.append(s.hemring(lambda a:hem+0*a,lambda a:ease+loose+.0048*fold(a,hem+0*a),L,slot,kind,C))
        if L<2 and neck!='tube':  # sewn band at the neck
            a=np.linspace(-pi,pi,T3(L,28,14,8),endpoint=False); y=nl(a)-.004; p=s.out(a,y,ease*.45+.0040); q=s.out(a,y+.02,ease*.45); n=s.outn(a,y-.02); w=strip(p,n,.014,.0026,L,closed=True,C=C*.90,S=slot,K='hem'); s.bindt(w); o.append(w)
        return join(o)
    def hemring(s,yf,ef,L,slot,kind,C=1.,fl=.06,dark=.40,inn=.012):
        n=T3(L,30,14,8); a=np.linspace(-pi,pi,n,endpoint=False); y=yf(a); e=ef(a); P0=s.out(a,y,e,fl); P1=s.out(a,y+.018,e-inn,fl); F=[t for i in range(n) for t in((i,(i+1)%n,n+(i+1)%n),(i,n+(i+1)%n,n+i))]; M=Mesh(np.vstack([P0,P1]),F,np.tile(A(0,-1,0),(2*n,1)),S=slot,K=kind); M.C=np.vstack([np.tile(A(1,1,1)*.75,(n,1)),np.tile(A(1,1,1)*dark,(n,1))])*C; facing(M); return s.bindt(M) if yf(A(0.))[0]>.80 else s.bindskirt(M)
    def armhole(s,L,ease,slot='accent',kind='cloth',C=.9): return s.bothsides(s.limb('arm',.004,.088,lambda t,a:ease+.0,L,T3(L,20,8,5),2,lip=.12 if L<2 else 0,ts=[0,.5,1],S=slot,K=kind,C=C)) # the bound edge of a vest
    def sleeve(s,L,t1=.36,ease=.014,slot='shirt',kind='cloth',flare=0.,cuff=0.,roll=0,puff=0.,C=1.,seed=0,cC=None,cslot=None,ckind=None):
        long=t1>.55; plain=puff==0 # only dresses have full sleeves: everything else falls straight from the shoulder
        def fold(a,t): 
            f=.0030*np.sin(t*62+2.0*np.sin(a+seed))*ss(.06,.14,t)*ss(t1+.01,t1-.05,t)*(1 if not long else .55)+.0052*np.sin((t-.5)*125+1.2*np.sin(a))*np.exp(-((t-.5)/.10)**2)*(.6+.4*np.cos(a))*(1 if long else 0)
            if long: f=f+.0045*np.sin((t-t1)*115)*ss(t1-.17,t1-.04,t)
            return f*(1 if L<2 else .4)*(.45 if plain and not long else 1)
        es=lambda t,a:-(.0085*np.exp(-((t-.115)/.085)**2)+.004*np.exp(-((t-.02)/.05)**2) if plain else 0)+ease*(1+(0 if plain else .25)*np.exp(-((t-.10)/.08)**2))*(1-(.62*ss(.66,t1,t) if long else 0))+flare*ss(.1,t1,t)+puff*np.sin(np.clip((t-.02)/(t1-.02),0,1)*pi)**.7
        m=T3(L,15 if long else 9,6 if long else 3,3 if long else 2); ts=np.linspace(0,1,m+1)**(1.25 if L==0 else 1); M=s.limb('arm',.0,t1,es,L,T3(L,22,8,5),m,fold=fold if L<2 else None,ts=ts,lip=.16 if L<2 and not cuff and not roll else 0,S=slot,K=kind); a,t=M.a,M.t; M.C=M.C*C*(1-.16*ss(.4,1,np.sin(-a))*ss(.05,.2,t)+.05*np.cos(a))[:,None]*(1-.22*np.exp(-((t-.115)/.012)**2)*(L==0))[:,None]; o=[M]
        if roll and L<2: # turned up in thick bands
            for i in range(2 if L==0 else 1): q=s.limb('arm',t1-.050+i*.022,t1+.004+i*.020,lambda t,a,i=i:ease+flare+.0070-.002*i+.0016*np.sin(a*3+i*2),L,T3(L,22,8,5),2,lip=.22,S=cslot or slot,K=ckind or kind,ts=[0,.5,1]); q.C*=(C if cC is None else cC)*(.93-.10*i); o.append(q)
        if cuff: q=s.limb('arm',t1-cuff,t1+.004,ease*(.45 if long else 1)+flare+.0035,L,T3(L,22,8,5),2,lip=.18 if L<2 else 0,S=cslot or slot,K=ckind or kind); q.C*=C if cC is None else cC; o.append(q)
        return join(o)
    # ---- below the waist
    def pants(s,L,y1=1.005,t1=.985,ease=.014,flare=0.,slot='pants',kind='cloth',C=1.,cuff=.03,stack=1.,taper=0.,lowc=0.,cC=1.):
        us=ring(L,30,14,8); vs=np.linspace(0,1,T3(L,7,3,2)+1); low=.800-lowc
        def P(u,v): a=(u*2-1)*pi; y=low+(y1-low)*v; e=ease*.8+.004*np.sin(a*13)*ss(.93,1.,y)+.003*np.sin(np.abs(a)*9+y*70)*ss(.93,.86,y); k=ss(-.02,.35,v)**.6; p=s.out(a,y,e-(ease*.8+.006)*ss(CUR['hem']-.01,CUR['hem']+.035,y)*(1 if CUR['hem'] else 0) if CUR['hem'] else e,-.1); p[:,0]*=.15+.85*k; p[:,2]*=.35+.65*k; return p
        M=grid(P,us,vs,closed=True,out=(0,.9,0),S=slot,K=kind); a=(M.u*2-1)*pi; y=M.V[:,1]; M.bind('hips'); M.U=np.stack([a*.155,y],-1); M.C*=C*(1-.20*ss(.90,.82,y)+.05*np.sin(np.abs(a)*9+y*70)*ss(.95,.86,y)-.18*np.exp(-(np.sin(a)/.04)**2)*(L==0))[:,None]; o=[M]
        def fold(a,t): return (.0050*np.sin((t-.5)*105+1.3*np.sin(a+.5))*np.exp(-((t-.5)/.075)**2)*(.55+.45*np.cos(a+pi))+stack*.0070*np.sin((t-t1)*88+1.5*np.sin(a))*ss(t1-.20,t1-.03,t)+.0035*np.sin(t*50-3*np.cos(a))*ss(.05,.10,t)*ss(.30,.18,t))*(1 if L==0 else .7)
        es=lambda t,a:ease+(flare-taper)*ss(.35,t1,t)-(.010+(.016 if CUR['hem'] else 0))*ss(.14 if CUR['hem'] else .10,.03 if CUR['hem'] else 0,t)
        q=s.limb('leg',.0,t1,es,L,T3(L,16,9,5),T3(L,15,6,3),fold=fold if L<2 else None,lip=.14 if L<2 and not cuff else 0,S=slot,K=kind); a,t=q.a,q.t; q.C=q.C*C*(1-.22*ss(.3,1,-np.sin(a))*ss(.7,.2,t)+.06*np.cos(a)-.08*ss(.7,1,t))[:,None]*(1+.10*np.exp(-((np.abs(a)-0)/.12)**2)*(L==0)*ss(.1,.3,t))[:,None]; o+=[q,q.mirror()]
        if cuff: q=s.limb('leg',t1-cuff,t1+.004,lambda t,a:es(t,a)+.0040,L,T3(L,16,9,5),1,lip=.14 if L<2 else 0,S=slot,K=kind); q.C*=C*cC; o+=[q,q.mirror()]
        return join(o)
    def bindskirt(s,M):
        x,y=M.V[:,0],M.V[:,1]; w=ss(-.085,.085,x); lo=y<.50; M.B[:,0]=np.where(lo,J['shinR'],J['legR']); M.B[:,1]=np.where(lo,J['shinL'],J['legL']); M.B[:,2]=w; hi=y>.80; M.B[hi,0]=J['hips']; M.B[hi,1]=np.where(x[hi]>0,J['legL'],J['legR']); M.B[hi,2]=ss(.94,.80,y[hi])*.75; return M
    def skirt(s,L,y1=1.03,y0=.10,e0=.012,slot='pants',kind='cloth',C=1.,shape=None,pleat=0.,npl=22,wrap=1,seed=0,lip=1):
        # shape(k): how much wider than the hip line, k 0 at the hips .. 1 at the hem
        shape=shape or (lambda k:.010*k); us=ring(L,34,14,9); ys=np.concatenate([[y1,.985],np.linspace(.92,y0+.02,T3(L,7,4,2)),[y0]]) if L<2 else np.array([y1,.90,.5,y0])
        def fold(a,y): 
            k=np.clip((.95-y)/(.95-y0),0,1); f=pleat*np.sin(a*npl)*ss(.0,.2,k)+(1-min(1,pleat*200))*(.0055*np.sin(a*4.0+seed+1.2*np.sin(a*3))*k+.0042*np.sin(np.abs(a+.3)*9+y*16)*ss(.0,.4,k)*(np.cos(a)>-.2))
            if wrap: f=f+.0075*ss(-.02,.02,np.sin(a-.62))*np.exp(-((a-.62-0)/.5)**2)*(a>.62)-.0055*np.exp(-((a-.60)/.045)**2)
            return f
        def P(u,v): a=(u*2-1)*pi; y=np.interp(v,np.linspace(0,1,len(ys)),ys); k=np.clip((.90-y)/(.90-y0),0,1); h=CUR['hem']; q=(1-1.35*ss(h-.01,h+.04,y)) if h else 1.; return s.out(a,y,(e0+shape(k)+fold(a,y))*q,0.)
        M=grid(P,us,np.linspace(0,1,len(ys)),closed=True,out=lambda v:np.stack([0*v,np.interp(v,np.linspace(0,1,len(ys)),ys),0*v],-1),S=slot,K=kind); a=(M.u*2-1)*pi; y=M.V[:,1]; s.bindskirt(M); M.U=np.stack([a*.165,y-y0],-1); f=fold(a,y); M.C=C*np.ones_like(M.C)*(1+np.clip(f*30,-.26,.12)-.13*ss(y0+.4,y0,y)-.14*ss(.6,1,np.abs(np.sin(a))))[:,None]; o=[M]
        if L<2 and lip: o.append(s.hemring(lambda a:y0+0*a,lambda a:e0+shape(1.)+fold(a,y0+0*a),L,slot,kind,C,fl=0.,inn=.02))
        return join(o)
    def ringband(s,L,y,w,e,th=.004,slot='none',kind='leather',C=None,n=None,tilt=None,fl=0.,edge=.6):  # belt, sash, hem trim
        C=(1. if slot!='none' else A(.3,.2,.14)) if C is None else C; n=n or T3(L,24,12,8); a=np.linspace(-pi,pi,n,endpoint=False); yy=y+(tilt(a) if tilt else 0*a); p=s.out(a,yy,e,fl); N=s.outn(a,np.maximum(yy,.90),e,fl)*A(1,.15,1); M=strip(p,N,w,th,L,closed=True,C=C,S=slot,K=kind,edge=edge); k=len(M.V)//(n+1); al=np.tile(np.append(a,pi)*.155,k); M.U=np.stack([M.U[:,0],al],-1) if kind in('hem','belt') else np.stack([al,M.U[:,0]],-1); return s.bindt(M) if y>.80 else s.bindskirt(M)
    def panel(s,L,uw,y0,y1,e,slot='none',kind='cloth',C=A(1,1,1),nu=14,nv=12,uc=0.,fold=None,fl=.05,th=.006,skirt=True,paint=None,round_=0.,edge=.72):  # a flat piece that lies on the clothes: apron, pocket, badge. uw: half width as an angle, may depend on y
        uf=uw if callable(uw) else (lambda y:uw+0*y); nu=max(2,(nu+1)//2*2 if L==0 and nu>5 else nu//(1,2,3)[L]); nv=max(2,nv//(1,2,4)[L]); f=fold or (lambda x,y:0*x)
        def P(u,v): x=u; y=y1+(y0-y1)*v+round_*(np.abs(x)**4)*v; return s.out(uc+x*uf(y),y,e+f(x,y)+(.006,.010,.012)[L]*np.exp(-((y-1.215)/.085)**2)+(b_h(s,uc+x*uf(y),y)+.004 if s.bust>0 and y1>1.2 else 0)*(s.bust>0),fl)
        e=e+(0,.007,.012)[L]; us=np.linspace(-1,1,nu+1); vs=np.linspace(0,1,nv+1); vb=(1.232-y1)/(y0-y1); vs=np.unique(np.append(np.delete(vs,1+np.argmin(np.abs(vs[1:-1]-vb))) if nv>1 else vs,vb)) if y1>1.25 and y0<1.2 and L else vs
        if y1>1.25 and y0<1.05 and not L: q=(y1-1.06)/(y1-y0); vs=np.concatenate([np.linspace(0,q,9),np.linspace(q,1,max(4,nv-4))[1:]])   # close rows over the chest
        M=grid(P,us,vs,out=(0,(y0+y1)/2,-.02),S=slot,K=kind); M.x=M.u; M.C=np.tile(np.asarray(C,float)*A(1,1,1),(len(M.V),1)); y=M.V[:,1]; h=f(M.x,y); M.C*=(1+np.clip(h*32,-.26,.12))[:,None]; M.U=np.stack([M.x*uf(y)*.16,y],-1)
        if kind in('apron','aprond'): M.U=np.stack([(1-np.abs(M.x))*uf(y)*.16,np.minimum(M.v,1-M.v)*(y1-y0)],-1)
        if paint is not None: M.C=M.C*paint(M)
        o=[M]
        if L<2: # turned edge that gives it a thickness
            b=[(u,0.) for u in us]+[(1.,v) for v in vs[1:]]+[(u,1.) for u in us[::-1][1:]]+[(-1.,v) for v in vs[::-1][1:-1]]; b=np.array(b); p=P(b[:,0],b[:,1]); y=p[:,1]; c=p.mean(0); n=s.outn(uc+b[:,0]*uf(y),np.maximum(y,.90),e,fl); k=len(p); p2=p-n*th; d=nrm(p-c); F=[t for i in range(k) for t in((i,(i+1)%k,k+(i+1)%k),(i,k+(i+1)%k,k+i))]; q=Mesh(np.vstack([p,p2]),F,np.vstack([nrm(n*.5+d)]*2),S=slot,K=kind); q.C=np.tile(np.asarray(C,float)*A(1,1,1)*edge,(2*k,1)); o.append(facing(q)) 
        M=join(o); return s.bindskirt(M) if skirt and y0<.80 else s.bindt(M)
    def on(s,u,y,e=0.,fl=.05): return s.out(np.atleast_1d(np.asarray(u,float)),y,e,fl)[0]
    def onn(s,u,y): return s.outn(np.atleast_1d(np.asarray(u,float)),max(y,.90))[0]
    def drape(s,L,pts,w,e,th=.005,n=16,slot='none',kind='cloth',C=1.,edge=.6,bind=None):  # band along (angle, height) points on the clothes: straps, sashes, towels
        q=spline(np.array(pts,float)); t=np.linspace(0,1,max(3,n//(1,2,3)[L])); g=q(t); p=s.out(g[:,0],g[:,1],e); N=s.outn(g[:,0],np.maximum(g[:,1],.90),e); M=strip(p,N,w,th,L,C=C,S=slot,K=kind,edge=edge); return s.bindt(M)
    def over(s,L,x,yf,yb,w,e,th=.006,n=18,x1=None,eb=None,**kw):  # over one shoulder: from the front (height yf) across the top at x to the back (height yb)
        x1=x if x1 is None else x1; U=lambda y,X,back:math.asin(np.clip(X/float(s.fw(max(y,.9))),-.97,.97)); P=[]; ysf=np.linspace(yf,1.36,6); sg=np.sign(x) or 1
        for y in ysf: X=mix(x1,x,ss(yf,1.36,y)); P.append(s.on(U(y,X,0),y,e))
        t=np.interp(abs(x),[.056,.075,.11,.15,.2],[1.462,1.437,1.412,1.392,1.352]); eo=e if eb is None else (e+eb)/2; P.append(A(x,t+eo*.55+.003,.018)); P.append(A(x,t+eo*.55+.003,-.022))
        for y in (np.linspace(1.36,yb,6) if yb<1.36 else ()): X=mix(x1,x,ss(yb,1.36,y)); P.append(s.on(pi-U(y,X,1),y,e if eb is None else eb))
        f=spline(P); p=f(np.linspace(0,1,max(6,n//(1,2,2)[L]))); c=np.stack([p[:,0]*.35,np.clip(p[:,1],0,1.31),0*p[:,0]],-1); M=strip(p,p-c,w,th,L,**{{'kind':'K','slot':'S'}.get(k,k):q for k,q in kw.items()}); M=s.bindt(M); M.L=.45*ss(1.30,1.12,M.V[:,1])*(1 if w>.05 else 0) if w>.02 else M.L; return M
    def collar(s,L,slot='shirt',kind='cloth',C=1.,h=.036,open_=.35,ease=.012,point=.05):  # shirt collar with two leaves
        n=T3(L,24,12,7); a=np.linspace(open_*.28,2*pi-open_*.28,n+1); k=np.abs((a+pi)%(2*pi)-pi); 
        def R(y,e,drop): p=s.out(a,y-drop,e); return p
        nl=1.436-.020*np.exp(-(k/.6)**2); p0=s.out(a,nl,ease*.4); up=s.out(a,nl,ease*.4)*A(.94,1,.94); up[:,1]+=h*(.8+.2*np.cos(k+pi)); fall=point*np.exp(-((k-open_*.28)/.42)**2)+.004; lo=s.out(a,nl-.002-fall*.75,ease+.010+.006*np.exp(-(k/.6)**2)); lo[:,0]+=np.sign(np.sin(a))*.012*np.exp(-((k-open_*.28)/.3)**2)
        V=np.vstack([p0,up,up*A(1.03,1,1.03)+A(0,.0015,0),lo]); m=n+1; F=[t for j in(0,1,2) for i in range(n) for t in((j*m+i,j*m+i+1,(j+1)*m+i+1),(j*m+i,(j+1)*m+i+1,(j+1)*m+i))]; D=nrm(V*A(1,0,1)+A(0,0,.004)); NN=D.copy(); NN[:m]*=-1; NN[m:2*m]=nrm(-D[m:2*m]+A(0,1,0)); NN[2*m:3*m]=nrm(D[2*m:3*m]+A(0,1.2,0)); M=Mesh(V,F,NN,S=slot,K=kind); M.C=np.vstack([np.full((m,3),.55),np.full((m,3),.80),np.full((m,3),1.06),np.full((m,3),.98)])*C; f3=np.cross(M.V[M.F[:,1]]-M.V[M.F[:,0]],M.V[M.F[:,2]]-M.V[M.F[:,0]]); facing(M); o=[M]
        if L==0: sh=lo*1.0; sh2=s.out(a,nl-.002-fall*.75-.010,ease+.0012); D=D[3*m:]; q=Mesh(np.vstack([sh-A(0,0,0),sh2]),[t for i in range(n) for t in((i,i+1,m+i+1),(i,m+i+1,m+i))],np.vstack([D,D]),S=slot,K=kind); q.C=np.vstack([np.full((m,3),.42),np.full((m,3),.80)])*C; o.append(facing(q))
        return s.bindt(join(o))
    def placket(s,L,y0,y1,e,C=1.,slot='shirt',kind='cloth',bc=A(.92,.88,.80),nb=5,w=.028,u=0.):
        ys=np.linspace(y0,y1,T3(L,10,4,2)); uu=np.full(len(ys),u); M=strip(s.out(uu,ys,e),s.outn(uu,ys),w,.0030,L,C=C,S=slot,K='hem' if kind in('cloth','knit','denim') else kind,edge=.55); s.bindt(M); o=[M]
        if L==0:
            for y in np.linspace(y0+.03,y1-.02,nb): b=button(s.on(u,y,e+.003),s.onn(u,y),.0062,bc); o.append(s.bindt(b))
        return join(o)
    def bothsides(s,M): return join([M,M.mirror()])
def band(b,L,pts,w,e,th=.006,slot='accent',kind='silk',C=1.,k=None,n=None,free=()):  # a broad cloth that follows the body: its edges lie on, they do not stand off
    n=n or T3(L,26,13,8); k=k or T3(L,5,3,2); t=np.linspace(0,1,n); f=spline(pts); p=f(t); T=nrm(np.gradient(p,axis=0)); N=nrm(p-np.stack([p[:,0]*.3,np.minimum(p[:,1],1.32),0*p[:,0]],-1)); N=nrm(N-T*(N*T).sum(1)[:,None]); D=np.cross(T,N); w=np.broadcast_to(np.asarray(w(t) if callable(w) else w,float),(n,)); ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); V=[];U=[]; xs=np.linspace(-1,1,k); xs=np.concatenate([[-1.0],xs,[1.0]]) if L<2 else xs; inn=[1,*[0]*k,1] if L<2 else [0]*k
    for x,i in zip(xs,inn):
        q=p+D*(x*w/2)[:,None]; y=q[:,1]; on=(y<1.375); yy=np.clip(y,.90,1.44); u=np.arctan2(q[:,0]/b.fw(yy),q[:,2]/np.where(q[:,2]>0,b.ff(yy),b.fb(yy))); ee=(0 if i else th)+e+.0035*np.sin(x*7+ln*9)*(L<2); g=b.out(u,y,ee,.03); r=np.hypot(q[:,0],q[:,2]); rt=np.hypot(g[:,0],g[:,2]); m=np.where(on,np.clip(r,rt,rt+.004),r); z=(m/np.maximum(r,1e-6)); q[:,0]*=z; q[:,2]*=z; q=np.where(on[:,None],q,q+N*(0 if i else th)); V.append(q); U.append(np.stack([ln,w/2-x*w/2],-1))
    K=len(xs); V=np.concatenate(V); F=[t for j in range(K-1) for i in range(n-1) for t in((j*n+i,j*n+i+1,(j+1)*n+i+1),(j*n+i,(j+1)*n+i+1,(j+1)*n+i))]; F=np.array(F); NN=np.tile(N,(K,1)); nn=normals(V,F); s=np.sign((nn*NN).sum(1)); nn=nn*np.where(s==0,1,s)[:,None]; nn=np.where(np.linalg.norm(nn,axis=1,keepdims=True)>.5,nn,NN); M=facing(Mesh(V,F,nn,S=slot,K=kind,U=np.concatenate(U))); xx=np.repeat(xs,n); M.C=np.tile(np.asarray(C,float)*A(1,1,1),(len(V),1))*(1+.12*np.sin(xx*7+np.tile(ln,K)*9))[:,None]
    if L<2: M.C[:n]*=.5; M.C[-n:]*=.5
    M=b.bindt(M); M.L=.55*ss(.98,.70,M.V[:,1]); return M
def box(c,h,R=None,**kw):  # box with softened look: c centre, h half sizes
    V=[];N=[];F=[]
    for ax in range(3):
        for sg in(1,-1):
            n=np.zeros(3); n[ax]=sg; a,b=(ax+1)%3,(ax+2)%3; o=len(V)
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): v=n*h[ax]; v=v.copy(); v[a]=i*h[a]; v[b]=j*h[b]; V.append(v); N.append(nrm(n+.35*nrm(v/np.array(h))))
            F+=[(o,o+1,o+2),(o,o+2,o+3)]
    M=Mesh(V,F,N,**kw); 
    if R is not None: M.turn(R)
    return facing(M.move(*c),True)
def bow(b,L,y=1.02,u=pi,e=.02,C=1.,slot='none',size=1.,tail=.20):
    if L==2: return None
    p=b.on(u,y,e); n=b.onn(u,y); sd=nrm(np.cross(A(0,1,0),n)); o=[blob(p+n*.006,(.013*size,.012*size,.010*size),6,4,S=slot,K='cloth',C=C)]
    for q in(1,-1):
        f=[p,p+sd*q*.030*size+A(0,.022,0)*size+n*.012,p+sd*q*.062*size+A(0,.008,0)*size+n*.014,p+sd*q*.040*size-A(0,.014,0)*size+n*.012,p]; k=strip(spline(f)(np.linspace(0,1,T3(L,10,6,4))),np.tile(n,(T3(L,10,6,4),1))+A(0,.6,0),.020*size,.003,L,C=C,S=slot); o.append(k)
        f=[p,p+sd*q*.020*size-A(0,.05,0)+n*.012,p+sd*q*.034*size-A(0,tail*.6,0)+n*.016,p+sd*q*(.028+.01*q)*size-A(0,tail+.02*q,0)+n*.010]; o.append(strip(spline(f)(np.linspace(0,1,T3(L,7,4,3))),n,.021*size,.003,L,C=C,S=slot))
    return hang(b.bindt(join(o)),y-.01,tail,.9)
def headset(b,M):  # from head space to the build
    M=M.copy(); M.scale(b.head); M.V=M.V+b.joint['head']; return M
