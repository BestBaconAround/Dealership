"""Render the site's footage: python3 render.py OUT_DIR stills|stock|film
stills  the three cars from one matching camera, plus the dark opening frame
stock   five photos of every car in js/data.js: front, side, rear, nose, lamp
film    the scroll sequences: a = drive up, o = walk round, l = line-up reveal"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cars import *
OUT,what=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True)
BAY=-3.5           # where the truck stops
def lerp(a,b,t): return a+(b-a)*t
def ease(t): return t*t*(3-2*t)
def out(name,w=1280,h=720,spp=20,exp=.25):
    f=f'{OUT}/{name}.png'
    if not os.path.exists(f): shot(f,w,h,spp,exp)
def advance(c,t):      # hero spot to nose-on
    e=ease(t); look(**HERO)
    place(c,lerp(.55,.02,e),lerp(-.5,BAY,e),lerp(-27,-2,ease(min(1,t*1.05))),22*math.sin(math.pi*min(1,t*1.15))*(1 if t<.87 else 0),lerp(0,420,e))
def orbit(c,t):        # camera walks round to the side
    advance(c,1); e=ease(t); a=R(lerp(-86.7,-6,e)); r=lerp(5.81,6.3,e); cx=.02
    look((cx+r*math.cos(a),BAY+r*math.sin(a),lerp(1.42,1.30,e)),(lerp(.35,.02,e),lerp(0,BAY+.10,min(1,e*1.6)),lerp(1.20,1.05,e)),lerp(42,29.5,e)); key.data.energy=260*e
def lineup(t):
    e=1-(1-t)**2.2; look((lerp(1.0,.5,e),lerp(-6.6,-12.2,e),lerp(1.2,1.75,e)),(lerp(.75,.45,e),0,lerp(1.1,1.1,e)),lerp(36,34,e))
def park(t,s,c): place(s,-3.5,.2,-27); place(t,.5,-.4,-27); place(c,4.0,-2.0,-27)
if what=='stills':
    for n in ('civic','sienna','f150'):
        c=make_car(n,n); place(c,.55,-.5,-27); look(**HERO); mood('day'); out('day-'+n,1920,1080,36)
        if n=='civic': mood('night'); out('night',1920,1080,36,.35)
        show(c,False)
if what=='stock':
    for n,zoom in (('civic',1.12),('f150',.94),('sienna',1)):
        c=make_car(n,n); mood('day'); L=LENGTH[n]; hx,hy,hz=HEADLIGHT[n]
        look((.35,-8.6,1.42),(.45,0,1.0),42*zoom); key.data.energy=120
        place(c,.5,-.5,-32); out(f'stock-{n}-1'); place(c,.2,-.6,-152); out(f'stock-{n}-3')
        place(c,.35,-1.6,0); look((.35,-8.6,1.25),(.35,0,.85),58); out(f'stock-{n}-4')
        place(c,.35,-1.6,-20); p=c[0].matrix_basis@Vector((hx,hy,hz)); look(p+Vector((.55,-1.35,.32)),p+Vector((-.12,.1,-.03)),44); out(f'stock-{n}-5')
        place(c,.02,-4.15,-2); key.data.energy=260; look((6.2,-4.8,1.24),(.02,-4.1,.92),32*4.9/max(L,4.9)); out(f'stock-{n}-2'); show(c,False)
if what=='film':
    c=make_car('hero','f150'); mood('day')
    for i in range(1,21): advance(c,i/20); out(f'a{i:02d}')
    for i in range(1,41): orbit(c,i/40); out(f'o{i:02d}')
    s=make_car('s','sienna'); v=make_car('v','civic'); mood('sunset'); park(c,s,v)
    for i in range(22): lineup(i/22); out(f'l{i:02d}')
    lineup(1); out('lineup',1920,1080,36)
