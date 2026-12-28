from cast2 import *
import sys
KEY=(-.35,.65,.75)
def look(h,face='oval',L=0,S=(330,380),yaw=-.35,skin='#e0ae84',hair='#3a2218',blink=0,talk=0,**k): M=join([shade(Head(**FACES[face]).build(L),strength=.12),join(HAIRS[h](L))]); return shot(M,S,yaw,0,(0,.195,0),.34,tint=dict(skin=skin,hair=hair),face=drawn(**k),key=KEY,blink=blink,talk=talk)
if __name__=='__main__':
    n=sys.argv[1:] or list(HAIRS); sheet('/tmp/faces.png',[im for h in n for im in(look(h),look(h,yaw=2.6))],8)
