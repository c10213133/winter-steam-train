# A quick look at the light meshes, lit about as in the game, without a browser.
from mesh import *
from numba import njit
@njit(cache=True,fastmath=True)
def raster(X,Y,Z,F,W,H):
    zb=np.full((H,W),-1e9); T=np.full((H,W),-1); B=np.zeros((H,W,3))
    for f in range(len(F)):
        a,b,c=F[f]; ar=(X[b]-X[a])*(Y[c]-Y[a])-(X[c]-X[a])*(Y[b]-Y[a])
        if abs(ar)<1e-9: continue
        x0=max(0,int(min(X[a],X[b],X[c]))); x1=min(W-1,int(max(X[a],X[b],X[c]))+1); y0=max(0,int(min(Y[a],Y[b],Y[c]))); y1=min(H-1,int(max(Y[a],Y[b],Y[c]))+1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                u=((X[b]-x-.5)*(Y[c]-y-.5)-(X[c]-x-.5)*(Y[b]-y-.5))/ar; v=((X[c]-x-.5)*(Y[a]-y-.5)-(X[a]-x-.5)*(Y[c]-y-.5))/ar; w=1-u-v
                if u<-1e-6 or v<-1e-6 or w<-1e-6: continue
                z=u*Z[a]+v*Z[b]+w*Z[c]
                if z>zb[y,x]: zb[y,x]=z; T[y,x]=f; B[y,x,0]=u; B[y,x,1]=v; B[y,x,2]=w
    return T,B,zb
def see(M,W=440,H=560,yaw=0.,pitch=0.,c=(0,0,0),h=.30,tint={},tiles={},q=2,cloth=None,fl=False):
    R=rot(pitch,0,0)@rot(0,yaw,0); p=(M.V-A(*c))@R.T; n=M.N@R.T; k=1.2*max(1,h/.3); s=H*q/h; pz=k/(k-p[:,2]); X=p[:,0]*s*pz+W*q/2; Y=H*q/2-p[:,1]*s*pz; T,B,zb=raster(X,Y,p[:,2],M.F,W*q,H*q); hit=T>=0; f=M.F[T[hit]]; b=B[hit][...,None]; I=lambda a:(a[f]*b).sum(1)
    N=nrm(I(n)); 
    if fl: N=nrm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])); N=N*np.sign(N[:,2:3])
    N=np.where(N[:,2:3]<-.15,-N,N); C=I(M.C); K=M.K[f[:,0]]; S=M.S[f[:,0]]; tl=np.ones((10,3)); 
    for a,v in tint.items(): tl[SLOT[a]]=hexc(v)**2.2
    C=np.where((K==20)[:,None],C,np.clip(C,0,2)**(1. if 0 else 1.))*tl[S]; Q=I(M.T) if hasattr(M,'T') else None
    if tiles and Q is not None:
        m=K==20; t=next(iter(tiles.values())); nn=t.shape[0]; C[m]*=t[np.clip((Q[m,1]*nn).astype(int),0,nn-1),np.clip((Q[m,0]*nn).astype(int),0,nn-1)]
    U=I(M.U); m=K==16; r=np.hypot(U[m,0],U[m,1])*1000; C[m]=np.where((r<.0024*1e3)[:,None],.01,np.where((r<6.1)[:,None],A(.10,.05,.03),A(.6,.56,.53)))
    m=K==2; q_=np.stack([U[m,0]*1500,U[m,1]*4,0*U[m,0]],1); C[m]*=(.55+.9*(noise(q_)*.6+noise(q_*A(.3,1.5,1)+7)*.4))[:,None]
    if cloth: C=cloth(C,U,K,S)
    L=np.zeros_like(C); v=A(0,0,1)
    for l,col in((nrm(A(-.55,.55,.75)),A(1.9,1.75,1.55)),(nrm(A(.8,.1,.5)),A(.35,.40,.48))): nl=N@l; sk=((K==20)|(K==1))[:,None]; wr=np.stack([np.clip((nl+w)/(1+w),0,1) for w in(.38,.18,.10)],-1); L+=np.where(sk,wr,np.clip(nl,0,1)[:,None])*col*C; hv=nrm(l+v); sp=np.clip(N@hv,0,1); L+=((sp**38*.08+sp**9*.03)*np.where(K==16,0,np.where(sk[:,0],1,.35))+np.where(K==16,sp**400*2,0))[:,None]*col
    L+=C*(A(.42,.46,.52)*(N[:,1:2]*.5+.5)+A(.30,.24,.20)*(.5-N[:,1:2]*.5)); img=np.full((H*q,W*q,3),.17); img[hit]=L*.62; img=img/(1+img*.18); img=img.reshape(H,q,W,q,3).mean((1,3)); return (np.clip(img,0,1)**(1/2.2)*255).astype(np.uint8)
def rows(path,L):
    from PIL import Image
    Image.fromarray(np.concatenate([np.concatenate(r,1) for r in L],0)).save(path,quality=92)
