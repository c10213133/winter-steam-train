# Looks at a head without a browser: python3 peek.py out.jpg name[:yaw[:pitch]] ...
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from skull import *
def rot(a,b): ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b); return np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]])@np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]])
def nr(v): return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def view(P,yaw=0.,pitch=0.,W=440,H=560,h=.30,cy=-.012,paint=None,dist=1.2,skin=(.80,.60,.49)):
    R=rot(yaw,pitch); ys,xs=np.mgrid[0:H,0:W]; f=h/dist; d=np.stack([(xs+.5-W/2)/H*f,-(ys+.5-H/2)/H*f,-np.ones_like(xs,float)],-1).reshape(-1,3); d=nr(d)@R.T; o=np.array([0,cy,0])+R@np.array([0,0,dist]); O=np.tile(o+0.,(len(d),1))+d*(dist-.2)
    T=trace(O,d,P,.45); hit=T>=0; img=np.tile(np.array([.30,.31,.33]),(W*H,1)); p=O[hit]+d[hit]*T[hit][:,None]; 
    # eye balls
    ez=P[IX['ez']]; ex=P[IX['ex']]; TT=np.where(hit,T,9.); N=np.zeros((W*H,3)); C=np.tile(np.array(skin),(W*H,1)); S=np.zeros(W*H); N[hit]=grads(p,P,.0003)
    if paint is not None: C[hit]=paint(p,N[hit],P)
    for s in(-1,1):
        c=np.array([s*ex,P[IX['ey']],ez]); oc=O-c; b=(oc*d).sum(1); q=b*b-(oc*oc).sum(1)+.0119**2; k=q>0; t=np.where(k,-b-np.sqrt(np.maximum(q,0)),9.); k&=(t<TT)&(t>0); TT[k]=t[k]; pp=O[k]+d[k]*t[k][:,None]; n=nr(pp-c); N[k]=n; r=np.hypot(n[:,0]*.0119,n[:,1]*.0119); 
        col=np.where((r<.0021)[:,None],np.array([.01,.01,.01]),np.where((r<.0060)[:,None],np.array([.10,.05,.03])*(1-.7*(r>.0053))[:,None],np.array([.72,.69,.66]))); col=np.where((n[:,2]<.1)[:,None],.3,col); C[k]=col; S[k]=1; hit=hit|k
    p=O[hit]+d[hit]*TT[hit][:,None]; n=N[hit]; c=C[hit]; Ls=[(nr(np.array([-.55,.55,.75])@np.array([[1,0,0],[0,1,0],[0,0,1]])),np.array([1.9,1.75,1.55])),(nr(np.array([.8,.1,.5])),np.array([.30,.36,.45]))]
    ao=1-.75*hollow(p,n,P,.030); L=np.zeros_like(p); v=-d[hit]
    for i,(l,col) in enumerate(Ls):
        nl=(n@l); sh=shadow(p+n*.0008,l,P) if i==0 else 1.
        wrap=np.stack([np.clip((nl+w)/(1+w),0,1) for w in(.38,.18,.10)],-1) if 1 else 0
        L+=wrap*col*(np.asarray(sh)[...,None] if i==0 else 1.)*c; hv=nr(l+v); sp=np.clip((n*hv).sum(1),0,1); g=np.where(S[hit]>0,1.,0); L+=((sp**38*.10+sp**9*.035)*(1-g)+g*sp**400*2.)[:,None]*col*(np.asarray(sh)[...,None] if i==0 else 1.)
    L+=c*(np.array([.42,.46,.52])*(n[:,1:2]*.5+.5)+np.array([.30,.24,.20])*(.5-n[:,1:2]*.5))*ao[:,None]**np.array([1.,1.25,1.35])
    img[hit]=L; img=np.clip(img*.62,0,None); img=img/(1+img*.18); return (np.clip(img,0,1)**(1/2.2)*255).astype(np.uint8).reshape(H,W,3)
if __name__=='__main__':
    from PIL import Image
    try: from cast_faces import HEADS,LOOK,paint
    except ImportError: HEADS={'std':{}}; paint=None; LOOK={}
    ims=[]
    for a in sys.argv[2:]: n,*q=a.split(':'); n0=n; q=[float(x) for x in q]+[0,0]; k=HEADS[n]; ims.append(view(params(**k),q[0],q[1],W=330,H=400,h=.26,paint=lambda p,n,P:paint(p,n,P,LOOK[n0]) ))
    Image.fromarray(np.concatenate(ims,1)).save(sys.argv[1],quality=92)
