# All people of the game: python3 folk2/build.py [f_mei b_coatw h_bob ... only these again]  -> people.json (usual, far, skins) and people_near.json (near)
import pickle,base64,io,json,gzip,time
from mesh import *
import heads,hairs,outfits,bits,garb,cast_faces as cf, hats as H0
from skull import params,IX
from who import *
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); KEEP=HERE+'/.keep.pkl'
def text(v): o=np.asarray(v,np.int64).ravel()+35; o[o>=92]+=1; assert o.min(initial=35)>=35 and o.max(initial=0)<0xD800; return o.astype('<u2').tobytes().decode('utf-16-le')
def zig(d,m): d=(d+m//2)%m-m//2; return np.where(d>=0,2*d,-2*d-1)
def octa(n): n=n/np.maximum(1e-9,np.abs(n).sum(1,keepdims=True)); x,y=n[:,0],n[:,1]; sx=np.where(x>=0,1,-1); sy=np.where(y>=0,1,-1); q=n[:,2]<0; return np.stack([np.where(q,(1-np.abs(y))*sx,x),np.where(q,(1-np.abs(x))*sy,y)],1)
CH=[16384]*3+[256]*2+[256]*3+[16,64]+[4096]*2+[256]+[64]*2+[4096]*2 # place .2 mm, normal, paint (root of light), slot, kind, cloth mm, joints, weight, swing, place in the skin picture
def channels(M,T):
    p=np.rint((M.V+A(1.4,1.25,1.4))/2e-4).astype(int); assert p.min()>=0 and p.max()<16384,(M.V.min(0),M.V.max(0)); n=np.clip(np.rint(octa(np.nan_to_num(M.N))*127)+127,0,254).astype(int); c=np.clip(np.rint(np.sqrt(np.clip(M.C,0,1.5)/1.5)*63),0,63).astype(int); u=np.rint(M.U*1000).astype(int)%4096
    a=M.B[:,0].astype(int); b=M.B[:,1].astype(int); w=np.rint(M.B[:,2]*63).astype(int); a,b,w=np.where(w==63,b,a),np.where(w==63,a,b),np.where(w==63,0,w); b=np.where(w==0,a,b); return np.concatenate([p,n,c,M.S[:,None],M.K[:,None],u,(a*16+b)[:,None],w[:,None],np.rint(np.clip(M.L,0,1)*63).astype(int)[:,None],np.clip(np.rint(T*4095),0,4095).astype(int)],1)
def pack(M):
    T=getattr(M,'T',None); T=np.zeros((len(M.V),2)) if T is None or len(T)!=len(M.V) else T; V,inv=np.unique(channels(M,T),axis=0,return_inverse=True); t=inv.ravel()[M.F]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; ix=t.ravel().astype(np.uint32); d=np.zeros_like(ix); MO.meshopt_optimizeVertexCache(d.ctypes.data_as(ctypes.c_void_p),ix.ctypes.data_as(ctypes.c_void_p),ctypes.c_size_t(len(ix)),ctypes.c_size_t(len(V))); ix=d
    u,first=np.unique(ix,return_index=True); order=u[np.argsort(first)]; new=np.zeros(len(V),np.int64); new[order]=np.arange(len(order)); ix=new[ix]; V=V[order]; high=np.maximum.accumulate(np.concatenate([[-1],ix[:-1]]))+1
    return [len(V),len(ix)],text(high-ix)+''.join(text(zig(np.diff(V[:,k],prepend=0),CH[k])) for k in range(V.shape[1]))
def tidy(M): # props of the older kit: their paint was written as the eye sees it
    M=M.copy(); M.C=np.clip(M.C,0,1.4)**2.2; M.K=np.where(M.K==16,17,np.where(np.isin(M.K,[0,3,4,5,17]),M.K,3)); return M
def body_facts(n,Ls):
    b=garb.Body(outfits.OUT[n][0]); J_=b.J; r=A(-1,1,1); R=lambda v:[round(float(x),4) for x in v]; M=Ls[0]; V=M.V; tr=~np.isin(M.B[:,0],[3,4,5,6,7,8]); y0,y1=J_['legL'][1],J_['armL'][1]; H=(V[:,1]-y0)/(y1-y0); mid=tr&(np.abs(V[:,0])<.10)
    return dict(b='m' if b.male else 'w',fr=round(float(np.percentile(V[mid&(np.abs(H-.15)<.10),2],97)),3),ch=round(float(np.percentile(V[mid&(np.abs(H-.65)<.10),2],97)),3),sd=round(float(np.percentile(np.abs(V[tr&(np.abs(H+.08)<.10),0]),97)),3),sk=int(n in('coatw','coatm','knitw')))
def joints(b): r=A(-1,1,1); m=b.J; R=lambda v:[round(float(x),4) for x in v]; return [R(m['hips']),R(m['torso']),R(m['head']),R(m['armL']),R(m['foreL']),R(m['handL']),R(m['armL']*r),R(m['foreL']*r),R(m['handL']*r),R(m['legL']),R(m['shinL']),R(m['legL']*r),R(m['shinL']*r),R(m['footL']),R(m['footL']*r)]
def main():
    only=[a for a in sys.argv[1:] if a[0]!='-']; old=pickle.load(open(KEEP,'rb')) if os.path.exists(KEEP) else {}; P={}; t0=time.time()
    def do(n,f): P[n]=old[n] if n in old and only and not any(n.startswith(a) for a in only) else f(); (n not in old or any(n.startswith(a) for a in only)) and print(n,[len(m.F) for m in P[n]] if n[1]=='_' else '',round(time.time()-t0),flush=True)
    for n in outfits.OUT: do('b_'+n,lambda:[outfits.OUT[n][1](L) for L in(0,1,2)])
    for n in cf.LOOK:
        if n=='std': continue
        do('f_'+n,lambda:[heads.head_mesh(n,L) for L in(0,1,2)]); do('t:'+n,lambda:heads.tile(params(**cf.HEADS[n]),cf.LOOK[n]))
    for n in HAIR: do('h_'+n,lambda:[hairs.STYLES[n](L) for L in(0,1,2)])
    for p in HANDS: 
        do('g_'+p+'L',lambda:[bits.hand(p,L) for L in(0,1,2)]); P['g_'+p+'R']=[m.mirror() for m in P['g_'+p+'L']]
    PR=dict(phone=H0.P_phone,camera=H0.P_camera,clip=H0.P_clip,pen=H0.P_pen); NEW=dict(cup=bits.cup,sticks=bits.sticks,bento=bits.bento,book=bits.book,glasses=bits.glasses,beanie=bits.beanie(1),beanie2=bits.beanie(2),beret=bits.beanie(0),railcap=bits.railcap(0))
    for n in PR: do('p_'+n,lambda:[(lambda m:m.mirror() if n in('phone','pen') else m)(tidy(PR[n](L))) for L in(0,1,2)])
    for n in NEW: do('p_'+n,lambda:[(lambda m:m.mirror() if n in('cup','sticks') else m)(NEW[n](L)) for L in(0,1,2)])
    pickle.dump(P,open(KEEP,'wb'))
    names=[n for n in cf.LOOK if n!='std']; W=Image.new('RGB',(2048,2048)); hx=lambda c:'#%02x%02x%02x'%tuple(int(round(x*255)) for x in np.clip(c,0,1)**(1/2.2))
    for i,n in enumerate(names): W.paste(Image.fromarray((np.clip(P['t:'+n],0,1)**(1/2.2)*255+.5).astype(np.uint8)),(i%4*512,i//4*512))
    q=io.BytesIO(); W.save(q,'WEBP',quality=80,method=6); print('skins',len(q.getvalue()))
    people={}
    for i,n in enumerate(names): p=params(**cf.HEADS[n]); q_=cf.LOOK[n]; people[n]=dict(tile=i,skin=q_['skin'],iris=[round(float(x),4) for x in cf.hx(q_.get('iris','#2a1810'))],eye=[round(float(p[IX[k]]),5) for k in('ex','ey','ez','ew','eu','el','tilt')],mouth=round(float(p[IX['my']]),4),fit=[round(float(p[IX['hw']]/.0745),3),round(float(p[IX['hl']]/.092),3)],**FACE_MORE.get(n,{}))
    builds={k:dict(joints=joints(garb.Body(m)),eye=[float(x) for x in garb.Body(m).eye],**v) for k,(m,v) in dict(w=(0,dict(fem=1,k=.985,head=1.,hand=.95)),m=(1,dict(fem=0,k=1.,head=1.,hand=1.05)),c=(0,dict(fem=1,k=.70,head=1.33,hand=.98))).items()}
    bodies={n:body_facts(n,P['b_'+n]) for n in outfits.OUT}; bodies['kid']={**bodies['puffw'],'b':'c','is':'puffw'}
    meta=dict(builds=builds,bodies=bodies,people=people,alias=ALIAS,faces=FACES_,hairs=HAIRS_,jobs=JOBS_,fronts=hairs.FRONT,skins=base64.b64encode(q.getvalue()).decode())
    for f,a,b,m in(('people.json',1,3,meta),('people_near.json',0,1,{})):
        idx={};data=[]
        for n,Ls in P.items():
            if n[1]!='_': continue
            idx[n]=[]
            for M in Ls[a:b]:
                if a==1: M=M.copy() if 1 else M; M.K=np.where(M.K==20,21,M.K)
                h,t=pack(M); idx[n].append(h); data.append(t)
        s=json.dumps({**m,'first':a,'pieces':idx,'data':''.join(data)},ensure_ascii=False,separators=(',',':')).encode(); open(ROOT+'/'+f,'wb').write(s); print(f,len(s),'bytes,',len(gzip.compress(s,9)),'on the wire,',len(idx),'pieces')
if __name__=='__main__': main()
