import sys;sys.path.insert(0,'.')
from macro import *
mcam(); state(.16); shot('f/swirl.png',1600,900,40); state(0); shot('f/gloss.png',1600,900,28); state(0,1.6); shot('f/blue.png',1600,900,28)
seq=[(.42,0,0),(.24,0,0),(.09,.0008,0),(.046,.0030,1.5),(.048,.0028,3.6),(.048,.0022,5.6),(.048,.0017,7.6)]
i=0
for z,am,ph in seq: state(0,0,z,am,ph); shot(f'f/w{i:02d}.png',1280,720,24); i+=1
for k in range(1,6): mcam(1+k*.13); state(0,0,.048,.0017*(1-k*.17),7.6+2*k); shot(f'f/w{i:02d}.png',1280,720,24); i+=1
