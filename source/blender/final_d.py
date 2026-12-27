import sys;sys.path.insert(0,'.')
from macro import *
mcam()
for i,(z,am,ph) in enumerate([(.44,0,0),(.38,0,0),(.32,0,0),(.26,0,0),(.20,0,0),(.145,0,0),(.095,.0004,0),(.06,.0014,.6)]): state(0,0,z,am,ph); shot(f'f/x{i:02d}.png',1280,720,20)
