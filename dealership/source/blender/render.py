"""Render the site's footage: python3 render.py OUT_DIR stills|stock|film
stills  matching hero frames, one per lighting mood and paint
stock   three photos of every car in js/data.js (keep STOCK in step with it)
film    the scroll sequences: a = drive up, o = walk round, l = line-up reveal"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scene import *
OUT,what=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True)
STOCK=[('f5-forest','suv','forest',0),('truck-sand','truck','sand',0),('f3-ember','short','ember',1),('f5-obsidian','suv','obsidian',0),('f3-chalk','short','chalk',0),
       ('truck-steel','truck','steel',1),('f5-oxide','suv','oxide',0),('f3-slate','short','slate',0),('f5-sand','suv','sand',1)]
def lerp(a,b,t): return a+(b-a)*t
def ease(t): return t*t*(3-2*t)
def out(name,w=1280,h=720,spp=20,exp=.25):
    f=f'{OUT}/{name}.png'
    if not os.path.exists(f): shot(f,w,h,spp,exp)
def advance(c,t):      # hero spot to nose-on
    e=ease(t); look(**HERO)
    place(c,lerp(.55,.02,e),lerp(-.5,-4.15,e),lerp(-27,-2,ease(min(1,t*1.05))),22*math.sin(math.pi*min(1,t*1.15))*(1 if t<.87 else 0),lerp(0,520,e))
def orbit(c,t):        # camera walks round to the side
    advance(c,1); e=ease(t); a=R(lerp(-86.3,-6,e)); r=lerp(5.16,5.9,e); cx,cy=.02,-4.15
    look((cx+r*math.cos(a),cy+r*math.sin(a),lerp(1.42,1.22,e)),(lerp(.35,.02,e),lerp(0,cy+.10,min(1,e*1.6)),lerp(1.20,.98,e)),lerp(42,32.5,e)); key.data.energy=260*e
def lineup(t):
    e=1-(1-t)**2.2; look((lerp(1.0,.6,e),lerp(-6.2,-11.8,e),lerp(1.15,1.75,e)),(lerp(.75,.55,e),0,lerp(1.1,1.15,e)),lerp(38,31,e))
if what=='stills':
    for paint in ('obsidian','chalk','forest'):
        c=make_car(paint,'suv',paint); place(c,.55,-.5,-27); look(**HERO); mood('day'); out('day-'+paint,1920,1080,36)
        if paint=='obsidian': mood('night'); out('night',1920,1080,36,.35)
        show(c,False)
if what=='stock':
    for n,body,paint,rack in STOCK:
        c=make_car(n,body,paint,bool(rack)); mood('day'); look((.35,-8.6,1.42),(.45,0,1.05),44)
        place(c,.5,-.5,-32); key.data.energy=120; out('stock-'+n+'-1')
        place(c,.2,-.6,-152); out('stock-'+n+'-3')
        orbit(c,1); place(c,.02,-4.15-{'suv':0,'short':-.26,'truck':.27}[body],-2); out('stock-'+n+'-2'); show(c,False)
if what=='film':
    c=make_car('hero','suv','forest'); mood('day')
    for i in range(1,21): advance(c,i/20); out(f'a{i:02d}')
    for i in range(1,41): orbit(c,i/40); out(f'o{i:02d}')
    t=make_car('t','truck','sand'); s=make_car('s','short','ember',True); mood('sunset')
    place(t,-3.1,.3,-27); place(c,.6,-.7,-27); place(s,3.9,-1.6,-27)
    for i in range(22): lineup(i/22); out(f'l{i:02d}')
    lineup(1); out('lineup',1920,1080,36)
