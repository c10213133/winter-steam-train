# Finds the turns of arm, lower arm and hand that bring a wrist to a place (metres, rest build slimm) with the fingers and the palm facing as wished.
from hats import *
from scipy.optimize import minimize
b=Fit('slimm'); S,E,Wr=b.joint['armL'],b.joint['foreL'],b.joint['handL']
def eu(v): return rot(v[0],0,0)@rot(0,v[1],0)@rot(0,0,v[2])
def ang(R): # matrix -> XYZ turns
    y=math.asin(max(-1,min(1,R[0,2]))); return (math.atan2(-R[1,2],R[2,2]),y,math.atan2(-R[0,1],R[0,0]))
def solve(wrist,fingers,palm,elbow=(.3,1.1,-.05),tor=(0,0,0)): # left arm
    T=b.joint['torso']; Rt=eu(tor); ws=Rt.T@(A(*wrist)-T)+T; q=nrm(A(*fingers)); n=A(*palm); n=nrm(n-q*(n@q)); el=A(*elbow)
    def pos(v): Ra=eu((v[0],v[1],v[2])); Rf=Ra@eu((v[3],0,v[4])); e=S+Ra@(E-S); return e,e+Rf@(Wr-E),Rf
    f=lambda v:(lambda e,w,R:200*((w-ws)**2).sum()+1.0*((e-el)**2).sum()+.004*(v**2).sum()+ (5*max(0,v[3])**2))(*pos(v)); best=min((minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=4000,xatol=1e-4,fatol=1e-8)) for x0 in([-.6,0,0,-1.2,0],[-.3,0,.3,-1.8,-.4],[-1.,0,-.2,-.6,0])),key=lambda r:r.fun); e,w,Rf=pos(best.x)
    # the hand at rest: fingers -y, palm -x
    X=-n; Y=-q; Z=np.cross(X,Y); G=np.stack([X,Y,Z],1); H=ang(Rf.T@Rt.T@G); r=lambda v:'('+', '.join('%.2f'%x for x in v)+')'; print('arm',r(best.x[:3]),'fore',r((best.x[3],0,best.x[4])),'hand',r(H),'miss %.3f'%np.linalg.norm(w-ws)); return best.x,H
if __name__=='__main__':
    for n,k in dict(photo=((.070,1.440,.200),(-.45,.55,.65),(-.9,.1,-.4),(.27,1.17,.10)),low=((.075,1.155,.230),(-.55,.35,.75),(-.9,.2,-.2),(.27,1.08,-.02)),wai=((.024,1.205,.200),(-.03,1,.22),(-1,0,0),(.27,1.10,.02)),bow=((.022,1.30,.185),(-.03,1,.30),(-1,0,0),(.27,1.17,.05)),serve=((.31,1.235,.13),(0,1,.05),(-.2,0,-1),(.27,1.02,-.05)),neck=((.33,1.195,.135),(-.25,.55,.8),(-.6,.6,-.5),(.33,1.04,-.02)),strum=((.10,1.085,.245),(-.75,-.35,.1),(0,.1,-1),(.33,1.10,.02)),clipL=((.13,1.135,.215),(-.75,.25,.6),(-.2,1,-.1),(.28,1.07,-.03)),write=((.10,1.215,.270),(-.55,-.45,.6),(-.3,-.8,-.2),(.30,1.08,0)),phone=((.115,1.215,.235),(-.25,.85,.35),(-.45,.1,-.9),(.27,1.08,-.02)),crossU=((-.035,1.165,.185),(-1,.05,-.10),(-.1,-.2,-1),(.265,1.09,.06)),bless=((.05,1.17,.205),(-.55,.45,.1),(-.2,.1,-1),(.27,1.08,0)),chin=((.10,1.36,.16),(-.4,.9,.1),(-.6,0,-.8),(.2,1.15,.12)),back=((.050,.98,-.150),(-.9,-.35,-.05),(0,.2,-1),(.30,1.10,-.12)),carry=((.13,1.08,.26),(-.5,.1,.8),(-.2,1,-.2),(.27,1.07,0)),strap=((.115,1.215,.150),(-.35,.85,-.05),(-.3,0,-1),(.30,1.09,.0)),desk=((.12,1.055,.280),(-.35,-.05,.9),(0,-1,0),(.28,1.07,.03)),eatup=((.085,1.40,.215),(-.75,.45,.1),(-.3,.2,-1),(.27,1.18,.12))).items(): print(n,end=': '); solve(*k)
