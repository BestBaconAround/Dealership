import sys;sys.path.insert(0,'.')
from poses import *
place(.55,-.5,-27); look(**HERO)
mood('day'); dirt(1); shot('f/dirty.png',1920,1080,40,.25); dirt(0); shot('f/clean.png',1920,1080,40,.25)
mood('night'); dirt(1); shot('f/night.png',1920,1080,40,.35)
dirt(0); mood('sunset'); shot('f/sunset.png',1920,1080,40,.25)
mood('day')
N=22
for i in range(1,N+1): advance(i/N); shot(f'f/a{i:02d}.png',1280,720,20,.25)
N=12
for i in range(1,N+1): dive(i/N); shot(f'f/d{i:02d}.png',1280,720,20,.25)
mood('sunset'); N=14
for i in range(N): pull(i/N); shot(f'f/p{i:02d}.png',1280,720,20,.25)
