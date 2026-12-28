# front, side and back of the bodies, to look for cloth that comes through: python3 check.py L name ...
from cast2 import *
import sys
L=int(sys.argv[1]); T=dict(shirt='#7fb0a8',pants='#5a4a3a',accent='#c9402f',trim='#e0b25a'); ims=[]
for n in sys.argv[2:] or BODIES: b,o=make(n,L); M=join(o); M.V=squash(b,M.V); ims+=[shot(M,(260,400),y,0,(0,.74,0),1.5,tint=T,q=2) for y in(-.25,1.2,2.8)]
sheet('/tmp/check.png',ims,12)
