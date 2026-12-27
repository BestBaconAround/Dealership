"""Render every picture on the site: python3 film.py OUT_DIR film|stock|race   (SIGN_FONT=bold.ttf for the building sign)
film   a = fly in, b = first car rolls past, c = second car walk-round, d = third car arrives, i/j/k = the three cabins
stock  three photos of every car in js/data.js (keep STOCK in step with it)
race   side-on cut-outs for the drag strip
Every still is a key frame; build_images.py adds the in-betweens."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lot import *
from cabin import cabin
OUT,what=sys.argv[1],sys.argv[2]; only=sys.argv[3].split(',') if len(sys.argv)>3 else None; os.makedirs(OUT,exist_ok=True)
STOCK=['civic','f150','sienna']
def lerp(a,b,t): return a+(b-a)*t
def mixv(a,b,t): return tuple(lerp(x,y,t) for x,y in zip(a,b))
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
# soft light that travels with the camera, so the paint always has something to reflect
kit=[light('AREA','kitA',(0,0,0),(0,0,-1),0,(1,.80,.58),shape='RECTANGLE',size=5,size_y=1.3),light('AREA','kitB',(0,0,0),(0,0,-1),0,(.55,.72,1),shape='RECTANGLE',size=7,size_y=2)]
for k in kit: k.visible_camera=k.visible_glossy=False
def rig(at,side=1,a=420,b=330):
    p=Vector((at[0],at[1],.8)); c=Vector(camo.location); f=(c-p); f.z=0; f.normalize(); r=Vector((-f.y,f.x,0))*side
    for k,pos,e in ((kit[0],p+f*3.6+r*4.2+Vector((0,0,2.9)),a),(kit[1],p+f*4.4-r*3.8+Vector((0,0,3.6)),b)):
        k.location=pos; k.rotation_euler=(p-pos).to_track_quat('-Z','Y').to_euler(); k.data.energy=e
def frames(name,n,pose,blur=0,spp=12,exp=.6,lo=0,hi=None,skip=0):
    """pose(t) sets the scene for t in 0..1; blur is the share of a key interval the shutter stays open"""
    for i in range(lo,(hi or n)+1):
        if skip and i%skip==0: continue
        f=f'{OUT}/{name}{i:02d}.png'; ex=exp(i/n) if callable(exp) else exp
        if os.path.exists(f) or (only and f'{name}{i:02d}' not in only and name not in only): continue
        t=i/n; S.render.use_motion_blur=bool(blur)
        if blur:
            movers=[camo,kit[0],kit[1]]+LIVE; d=blur/n/2
            for fr,tt in ((0,max(0,t-d)),(2,min(1,t+d))):
                pose(tt)
                for o in movers: o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=fr)
            S.render.motion_blur_shutter=2; S.render.motion_blur_position='CENTER'; S.frame_set(1); shot(f,PX,PX*9//16,spp,ex)
            for o in movers: o.animation_data_clear()
        else: pose(t); shot(f,PX,PX*9//16,spp,ex)
LIVE=[]; PX=int(os.environ.get('WIDTH',1280))
def star(c): global LIVE; LIVE=[c[0]]+[e for e,_ in c[1]]
def path(t,pts):
    """smooth curve through (t, x, y, z) points"""
    n=len(pts); i=max(0,min(n-2,sum(t>=p[0] for p in pts)-1)); g=lambda j: pts[max(0,min(n-1,j))]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); u=(t-b[0])/(c[0]-b[0])
    out=[]
    for k in range(1,len(b)):
        m0=(c[k]-a[k])/max(1e-6,c[0]-a[0])*(c[0]-b[0]); m1=(d[k]-b[k])/max(1e-6,d[0]-b[0])*(c[0]-b[0])
        out.append((2*u**3-3*u*u+1)*b[k]+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*c[k]+(u**3-u*u)*m1)
    return tuple(out)
if what=='film':
    # a: over the road, down through the entrance, up to the first car
    c1=make_car('one','civic'); beams(c1,'civic'); star(c1)
    CAM=[(0,-5,-63,20.5),(.30,-3,-47,14.5),(.62,.6,-26,5.6),(.84,.7,-13.2,1.9),(1,.2,-7.6,.95)]; TGT=[(0,.5,0,1.2),(.30,.3,1,1.0),(.62,.4,4,1.0),(.84,.2,2,1.35),(1,-.25,0,1.28)]
    def fly(t): u=lerp(t,ease(t),.55); place(c1,1.35,.2,-33); look(path(u,CAM),path(u,TGT),lerp(31,33,u)); rig((1.35,.2),1,300*ease((t-.35)/.6),240*ease((t-.35)/.6))
    frames('a',30,fly,.35,exp=lambda t: lerp(1.35,.6,ease(t*1.2)))
    # b: it rolls past the building, camera swings from its tail to its nose
    def roll(t):
        e=1-(1-t)**2.0; x=lerp(11,-2.4,e); place(c1,x,-2.2,-90+10*ease((t-.7)/.3),0,-(x-11)*141)
        a=R(lerp(-28,-122,ease(t))); r=lerp(6.1,6.5,ease(t)); look((x+r*math.cos(a),-2.2+r*math.sin(a),lerp(1.25,.92,e)),(x+lerp(0,.95,ease((t-.4)/.6)),-2.2,.84),lerp(31,33,e)); rig((x,-2.2),-1,280,240)
    near=[o for o in parked if o.location.x>16 and o.location.x<19 and o.location.y>-12]      # the camera starts where these stand
    for o in near: o.hide_render=True
    frames('b',16,roll,.6)
    for o in near: o.hide_render=False
    drop(c1)
    # c: parked by the left-hand row, walk round from the nose to the tail
    c2=make_car('two','sienna'); beams(c2,'sienna',160); star(c2)
    def walk(t):
        place(c2,-7.4,-3.0,-128); e=ease(t); a=R(lerp(-160,-2,e)); r=lerp(7.7,7.9,e); q=(-7.4+r*math.cos(a),-3.0+r*math.sin(a),lerp(1.05,1.35,e))
        look(q,(-7.4,-3.0+lerp(0,.42,e),.92),lerp(30,31,e)); rig((-7.4,-3.0),1,320,260)
    near=[o for o in parked if abs(o.location.x+16.5)<.5]                                      # the camera brushes past these early on
    for o in near: o.hide_render=True
    frames('c',5,lambda t: walk(t*5/16),.3)
    for o in near: o.hide_render=False
    frames('c',16,walk,.3,lo=6)
    drop(c2)
    # d: comes in from the road and turns to face you
    c3=make_car('three','f150'); beams(c3,'f150',420); star(c3)
    def come(t):
        e=1-(1-t)**2.2; p=path(e,[(0,4.2,-31,0),(.45,6.2,-15,2),(.78,5.9,-6.6,42),(1,3.1,-4.2,106)]); place(c3,p[0],p[1],180+p[2],lerp(0,20,math.sin(math.pi*e))*(t<.99),(p[1]+31)*141)
        look((lerp(-1.2,-1.4,e),lerp(-15.5,-12.2,e),lerp(.7,1.05,e)),(p[0]+.45*ease(e*2-1),p[1],1.10),lerp(44,32,e)); rig((p[0],p[1]),1,290*e,250*e)
    frames('d',16,come,.35)
    frames('dx',48,come,1.05,lo=1,hi=11,skip=3)       # it moves too fast here for made-up in-betweens
    drop(c3)
    for o in kit: o.data.energy=0
    # cabins: a slow push in
    r1=cabin('cabin1','white',(.045,.047,.052),(.16,.17,.18),(.35,.62,1),(1.4,-2),0)
    def push1(t): look((1.4-.10+.10*t,-2+.88-.16*t,1.46-.02*t),(1.4+.20+.03*t,-2-.9,1.10),19+2*t)
    frames('i',3,push1,0,20,.6); r1.location.z=-60
    r2=cabin('cabin2','silver',(.27,.245,.21),(.10,.050,.022),(1,.50,.18),(-7.4,-3.0),90,True)
    M2=Matrix.Translation((-7.4,-3.0,0))@Matrix.Rotation(R(90),4,'Z')
    def push2(t): look(M2@Vector((-.64+.05*t,1.06+.02*t,1.47)),M2@Vector((.42,1.44,1.05)),15+1.2*t)
    frames('j',3,push2,0,20,.9); r2.location.z=-60
    r3=cabin('cabin3','red',(.16,.062,.024),(.045,.020,.010),(1,.42,.14),(3.5,-4),180)
    M3=Matrix.Translation((3.5,-4,0))@Matrix.Rotation(R(180),4,'Z')
    def push3(t): look(M3@Vector((-.42+.06*t,.62-.12*t,1.52)),M3@Vector((.22,-.50,1.05)),19+2*t)
    frames('k',3,push3,0,20,.6)
if what=='stock':
    for n in STOCK:
        if only and n not in only: continue
        c=make_car(n,n); beams(c,n,120); f_=LENGTH[n]/4.75
        for k,(rot,loc,tgt,ln) in enumerate((((-34),(-.3,-8.4,1.25),(0,0,1.0),40),((-90),(-.1,-9.3,1.2),(0,0,1.0),40),((-146),(.3,-8.6,1.45),(0,0,1.0),40)),1):
            f=f'{OUT}/stock-{n}-{k}.png'
            if os.path.exists(f): continue
            place(c,.1,-1.0,rot); look((loc[0],loc[1]*f_-1,loc[2]),(tgt[0],-1,tgt[2]*(.72 if n=='civic' else .9)),ln); rig((0,-1),1 if k<3 else -1,320,260); shot(f,960,600,14,.6)
        drop(c)
if what=='race':
    S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'
    for o in COL.objects:
        if o.type in ('MESH','FONT') and o.name.split('.')[0]!='ground': o.hide_render=True
    bpy.data.objects['ground'].hide_render=True
    for n in STOCK:
        c=make_car(n,n); place(c,0,0,90); look((0,-20,1.1),(0,0,1.0),104); rig((0,0),1,700,520); shot(f'{OUT}/race-{n}.png',480,200,24,.7); drop(c)
