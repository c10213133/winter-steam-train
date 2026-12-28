# All people of the game: python3 build_people.py [b_cook f_mali h_bun p_tray ... only these again]   -> people.json (and people.glb with --glb)
# The parts: folk/core.py meshes and paint, head.py faces, hair.py, body.py builds hands feet, wear.py tailoring, cast.py the clothes of each job, hats.py headgear, faces, props.
import sys,os,time,pickle; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/folk')
from pack import *; from cast2 import *; from jobs import JOBS,FACESOF,HAIRSOF,PEOPLE,PALE,DEEP,WARM,MIX,DARK,SIZE
def joints(b): R=lambda v:[round(float(x),4) for x in v]; r=A(-1,1,1); m={n:squash(b,p) for n,p in b.joint.items()}; return [R(m['hips']),R(m['torso']),R(m['head']),R(m['armL']),R(m['foreL']),R(m['handL']),R(m['armL']*r),R(m['foreL']*r),R(m['handL']*r),R(m['legL']),R(m['shinL']),R(m['legL']*r),R(m['shinL']*r),R(m['footL']),R(m['footL']*r)]
def trim(M,n,e,K=(1,1.8,3,5)): # to the budget; a little more freedom each time it is not reached
    for k in K:
        q=simplify(M,n,e*k)
        if len(q.F)<=n*1.06: break
    return q
def main():
    only=[a for a in sys.argv[1:] if a[0]!='-']; KEEP=HERE+'/folk/.keep.pkl'; old=pickle.load(open(KEEP,'rb')) if only and os.path.exists(KEEP) else ({},{},{}); do=lambda n:not only or n in only or n not in old[0]
    t0=time.time(); P={}; builds=dict(old[1]); bodies=dict(old[2])
    HD=[Head().build(l) for l in(0,1,2)]
    for n in BODIES:
        if not do('b_'+n): P['b_'+n]=old[0]['b_'+n]; continue
        Ls=[]
        for L in(0,1,2):
            b,o=make(n,L); M=cull(join(o)); Ls.append(shade(M,[headset(b,HD[L].copy().move(*DROP))],strength=.58)); Ls[-1].V=squash(b,Ls[-1].V)
        P['b_'+n]=Ls; builds[b.name]=dict(k=b.k,fem=b.fem,head=b.head,hand=b.hand,joints=joints(b)); V=Ls[0].V; tr=~np.isin(Ls[0].B[:,0],[3,4,5,6,7,8]); y0,y1=squash(b,b.joint['legL'])[1],squash(b,b.joint['armL'])[1]; Hh=(V[:,1]-y0)/(y1-y0); mid=tr&(np.abs(V[:,0])<.12); bodies[n]=dict(b=b.name,fr=round(float(V[mid&(np.abs(Hh-.15)<.12),2].max()),3),ch=round(float(V[mid&(np.abs(Hh-.65)<.12),2].max()),3),sd=round(float(np.percentile(np.abs(V[tr&(np.abs(Hh+.08)<.12),0]),97)),3),sk=int(bool(((Ls[0].B[:,0]==J['shinR'])&(Ls[0].B[:,1]==J['shinL'])).any()))); print(n,[len(m.F) for m in Ls],round(time.time()-t0),flush=True)
    CUR.update(hem=None)
    for n,f in FACES.items(): CUR['L']=0; P['f_'+n]=old[0]['f_'+n] if not do('f_'+n) else [shade(Head(**f).build(L),strength=.10).move(*DROP) for L in(0,1,2)]
    print('faces',[len(m.F) for m in P['f_oval']],round(time.time()-t0),flush=True)
    for n,f in HAIRS.items(): P['h_'+n]=old[0]['h_'+n] if not do('h_'+n) else [shade(join(f(L)),[HD[L]],strength=.38).move(*DROP) for L in(0,1,2)]; print(n,[len(m.F) for m in P['h_'+n]],end=' ')
    for p in POSE:
        for s in 'LR': q=[handpiece(L,p,1.02) for L in(0,1,2)]; q=[shade(m,strength=.5,reach=.05) for m in q]; P['g_'+p+s]=[m if s=='L' else m.mirror() for m in q]
    for n,f in PROPS.items(): P['p_'+n]=old[0]['p_'+n] if not do('p_'+n) else [(lambda m:m.mirror() if n in RIGHT else m)(shade(f(L),strength=.4)) for L in(0,1,2)]
    pickle.dump((P,builds,bodies),open(KEEP,'wb'))
    BUD=dict(b=((4850,.0022),(1500,.007),(262,.05)),f=((2100,.0010),(400,.006),(72,.03)),h=((2200,.0011),(420,.007),(58,.05)),g=((400,.0015),(95,.006),(18,.05)),p=((900,.0015),(220,.006),(30,.05))); Q={n:[trim(M,*BUD[n[0]][l],*([(1,1.8,3,5,9,15)] if n[0]=='p' or l==2 else [])) for l,M in enumerate(Ls)] for n,Ls in P.items()}; print({k:[max((len(Ls[l].F),n) for n,Ls in Q.items() if n[0]==k) for l in(0,1,2)] for k in BUD}); write(HERE+'/people.json',Q,dict(builds=builds,bodies=bodies,people={k:dict(shape=v[0],f=drawn(**v[1]),size=SIZE.get(k,(1.,1.)),**({'wears':v[2]} if len(v)>2 and v[2] else {}),**({'skin':dict(pale=PALE,deep=DEEP,warm=WARM)[v[3]],'hair':dict(pale=MIX[1:4],deep=DARK,warm=DARK)[v[3]]} if len(v)>3 else {}),fit=[round(FACES[v[0]].get('wide',1.),3),1.]) for k,v in PEOPLE.items()},faces=FACESOF,hairs=HAIRSOF,jobs=JOBS)); print(round(time.time()-t0),'s')
    if '--glb' in sys.argv: glb(P)
def glb(P): # the same models for any 3D program
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); x=0
    for n,Ls in P.items():
        for L,M in enumerate(Ls):
            me=bpy.data.meshes.new(f'{n}_{L}'); me.from_pydata((M.V*A(1,1,-1))[:,[0,2,1]].tolist(),[],M.F.tolist()); c=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.concatenate([np.clip(M.C,0,1.6)**2.2,np.ones((len(M.V),1))],1).ravel().astype('f4')); me.shade_smooth(); o=bpy.data.objects.new(me.name,me); o.location=(x,L*2.,0); bpy.context.collection.objects.link(o)
        x+=1.
    bpy.ops.export_scene.gltf(filepath=HERE+'/people.glb',export_vertex_color='ACTIVE',export_all_vertex_colors=True)
if __name__=='__main__': main()
