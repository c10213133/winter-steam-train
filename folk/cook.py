from wear import *
import sys,time
def cook(L):
    b=Fit('solidw'); o=[]; E=.013
    cloth=A(.86,.79,.66)
    # sarong with a border, blouse with rolled sleeves
    o.append(b.skirt(L,y0=.20,slot='pants',kind='silk',shape=lambda k:.008*np.sin(k*pi)-.042*k,seed=1))
    o.append(b.top(L,hem=.875,neck='v',ease=E,loose=.010,seed=2,kind='floral'))
    if L<2: o.append(b.skchest(L,1.27,1.452))
    s=b.sleeve(L,t1=.34,ease=.017,roll=1,seed=1,kind='floral'); o.append(b.bothsides(s))
    if L==0: o.append(b.placket(L,.93,1.30,E+.004,kind='floral',nb=4,bc=A(.95,.90,.78)))
    # apron: bib, waist band, big pocket, stains
    def stain(M): 
        n=noise(M.V*17+3); m=noise(M.V*46+9); y=M.V[:,1]; return mix(A(1,1,1),A(.78,.55,.34),(np.clip(.62*ss(.60,.82,n)*ss(1.0,.72,y)+.30*ss(.70,.9,m)*ss(1.1,.7,y),0,.6)*(1-ss(.5,1,np.abs(M.x if hasattr(M,'x') else 0*y))))[:,None])*mix(A(1,1,1),A(.90,.86,.84),ss(.62,.38,y)[:,None])
    wd=lambda y:np.interp(y,[.36,.60,.95,1.03,1.10,1.31],[.92,1.02,1.16,1.12,.66,.46]); f=lambda x,y:.006*np.sin(x*8+y*5+1)*ss(1.02,.75,y)+.0045*np.sin(x*15+2)*ss(.92,1.0,y)*ss(1.06,1.0,y)
    o.append(b.panel(L,wd,.38,1.305,E+.026,C=cloth,kind='apron',nu=14,nv=14,fold=f,paint=stain,fl=.09,round_=.02))
    if L<2:
        o.append(b.ringband(L,1.030,.046,E+.030,.004,C=cloth*.93,kind='hem',n=T3(L,26,12,8)))
        o.append(b.panel(L,.58,.70,.90,E+.043,C=cloth*.98,kind='apron',nu=8,nv=5,fl=.09,uc=.0,paint=stain,fold=lambda x,y:.010*ss(.80,.9,y)*(1-x**4)+f(x*.58/wd(y),y),round_=.0))
        q=b.panel(L,.60,.884,.905,E+.051,C=A(.72,.24,.18),kind='apron',nu=8,nv=2,fl=.09,fold=lambda x,y:.010*(1-x**4)+f(x*.60/wd(y),y)); o.append(q)
        for x in(.072,): o+=[b.bothsides(b.over(L,x,1.278,1.045,.022,E+.036,.003,eb=E+.004,n=26,C=cloth*.92,kind='hem',x1=float(b.on(.36,1.28)[0])))]
        o.append(bow(b,L,1.025,pi,E+.040,C=cloth*.95,size=1.15,tail=.26))
        # towel on the left shoulder, coin pouch, spoon and pen in the pocket
        o.append(b.over(L,.118,1.13,1.19,.088,E+.026,.007,n=20,x1=.128,C=A(.97,.95,.90),kind='stripe'))
        pc=b.on(-1.05,.965,E+.034); R=rot(0,-1.05,0); m=blob((0,0,0),(.060,.052,.026),T3(L,12,8,5),T3(L,7,4,3),C=A(.50,.30,.18),K='leather'); m.V[:,1]=np.where(m.V[:,1]>.034,.034,m.V[:,1]); o.append(b.bindt(m.turn(R).move(*pc)))
        fl_=blob((0,.018,.010),(.063,.026,.024),T3(L,12,8,5),T3(L,6,4,3),C=A(.60,.38,.22),K='leather'); o.append(b.bindt(fl_.turn(R).move(*pc)))
        if L==0: o.append(b.bindt(button(pc+R@A(0,.006,.034),R@A(0,0,1),.0075,A(.95,.75,.35),K='metal')))
    a=b.skarm(L,.30); o.append(b.bothsides(a))
    if L==0: # a mended spot, an amulet on a cord, a bunch of keys
        o.append(b.panel(L,.115,.485,.575,E+.040,C=A(.36,.55,.58),kind='apron',nu=2,nv=2,uc=.52,fl=.09,fold=f)); 
        n=26; a=np.linspace(-pi,pi,n,endpoint=False); o.append(b.bindt(strip(b.out(a,1.424-.085*np.exp(-(a/.42)**2),E+.004),b.outn(a,1.38+0*a)+A(0,.4,0),.0042,.0026,L,closed=True,C=A(.42,.24,.14)))); p=b.on(0,1.322,E+.016); o+=[b.bindt(blob(p,(.0125,.0165,.0055),12,7,C=A(1.,.78,.34),K='gild')),b.bindt(blob(p+A(0,0,.0035),(.0080,.0115,.0045),10,6,C=A(.62,.40,.22),K='plain'))]
        k=b.on(.98,1.00,E+.040); o+=[hang(b.bindt(tube(np.array([k+R@A(math.cos(t)*.014,math.sin(t)*.014-.012,0) for t in np.linspace(0,2*pi,13)]),.0016,5,12,up=(0,0,1),caps=None,C=A(.80,.80,.82),K='metal')),1.0,.05,.5) for R in(rot(0,.98,0),)]+[hang(b.bindt(facing(box((0,-.030,0),(.0045,.018,.0014),C=c,K='metal')).turn(rot(0,.98,z)).move(*(k+A(0,-.018,.002)))),1.0,.06,.7) for z,c in((-.25,A(.95,.78,.40)),(.10,A(.78,.78,.80)),(.42,A(.86,.62,.36)))]
    if L<2: # bracelet of plaited gold, a cotton blessing string
        q=b.limb('arm',.925,.945,.0045,L,T3(L,12,7,4),2,C=A(1.0,.76,.32),K='gild'); o.append(q); 
        if L==0: q=b.limb('arm',.90,.908,.0030,L,10,1,C=A(.95,.93,.88)).mirror(); o.append(q)
    o.append(b.bothsides(b.skleg(L,.60,1.1))); o.append(b.bothsides(b.mfoot(L,'flip',c1=A(.80,.22,.20),sole=A(.28,.45,.55))))
    return b,o
def ladle(b,L):  # in the right hand
    c=b.wri*A(-1,1,1)+A(.004,-.105,.012)*b.hand; f=nrm(A(.0,.25,1.)); o=[tube([c-f*.10,c+f*.10,c+f*.30],lambda v:.0062-.0010*v,T3(L,6,4,3),3,up=(0,1,0),C=A(.66,.44,.26),K='leather'),tube([c+f*.28,c+f*.37+A(0,.004,0)],.0042,T3(L,6,4,3),1,up=(0,1,0),C=A(.75,.75,.76),K='metal')]
    q=lathe([(.002,-.026),(.030,-.018),(.043,.002),(.0445,.004),(.040,.002),(.027,-.013),(.0,-.020)],T3(L,14,8,5),C=A(.80,.80,.82),K='metal'); q.C=q.C*(1-.35*(q.v>.6))[:,None]; o.append(q.turn(rot(.25,0,0)).move(*(c+f*.40+A(0,.012,0)))); return join(o).bind('handR')
def headband(L):  # rolled cotton headband with a knot
    n=T3(L,44,14,8); a=np.arange(n)/n*2*pi-pi; el=.52-.56*(1-np.cos(a))/2-.10*np.sin(a)**2; p=on(a,el,.0145); N=nrm(p-C0); w=.034+.004*np.sin(a*9); M=strip(p,N,w,.0075,L,closed=True,S='accent',K='dots',edge=.62); M.bind('head'); k=len(M.V)//(n+1); M.C*=np.tile(1+.14*np.sin(np.append(a,pi)*13+1),k)[:,None]; o=[M]
    if L<2:
        c=on(A(.42),.60,.024)[0]; d=nrm(c-C0); o.append(blob(c,(.015,.013,.012),7,4,S='accent',K='dots',B=('head',)))
        for q in(1,-1): o.append(lock([c,c+A(.022*q,.014,.004),c+A(.040*q,.022+.006*q,.002)],.0125,.35,L,slot='accent',kind='dots',up=d,tip=.55,root=.4,light=.2))
    return join(o)
