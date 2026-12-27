"""The dealership at dusk: sky, road, building, trees and rows of parked cars. Cars face -Y; the road runs along X at y = -32."""
import os
from cars import *
from cars import B, R
B(SILVER).inputs['Base Color'].default_value=(.21,.225,.245,1); B(SILVER).inputs['Metallic'].default_value=.7      # darker than daylight silver, so it stays apart from white under the lamps
PAINTS={'white':WHITE,'red':RED,'silver':SILVER,**{k:mat('p-'+k,c,r,m,1) for k,c,r,m in (('black',(.004,.004,.005),.14,0),('graphite',(.055,.060,.068),.24,.4),('blue',(.012,.045,.17),.20,.3),('sand',(.30,.25,.18),.28,.3))}}
FONT=os.environ.get('SIGN_FONT')          # any bold TTF for the sign on the building
def rb(name,*a,**k): return box(name,*a,par=None,**k)
def link(nt,a,b): nt.links.new(a,b)
def noise(nt,scale,detail=6,vec=None,stretch=None):
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    if vec is None: vec=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    if stretch: m=nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=stretch; link(nt,vec,m.inputs[0]); vec=m.outputs[0]
    link(nt,vec,n.inputs[0]); return n.outputs[0]
def ramp(nt,fac,stops):
    c=nt.nodes.new('ShaderNodeValToRGB'); e=c.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,col) in zip(e,stops): x.position=p; x.color=(*(col if isinstance(col,tuple) else (col,)*3),1)
    link(nt,fac,c.inputs[0]); return c.outputs[0]
# ---------- sky: deep blue overhead, a warm band low in the north-west ----------
W=bpy.data.worlds.new('dusk'); S.world=W; W.use_nodes=True; nt=W.node_tree; N=nt.nodes; bg=N['Background']
co=N.new('ShaderNodeTexCoord').outputs['Generated']; sep=N.new('ShaderNodeSeparateXYZ'); link(nt,co,sep.inputs[0])
cool=ramp(nt,sep.outputs['Z'],[(0,(.24,.25,.38)),(.08,(.10,.19,.43)),(.28,(.030,.090,.32)),(1,(.008,.030,.16))])
warm=ramp(nt,sep.outputs['Z'],[(0,(1.0,.25,.020)),(.05,(1.0,.27,.05)),(.13,(.50,.23,.24)),(.27,(.055,.12,.36)),(1,(.008,.030,.16))])
dot=N.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; link(nt,co,dot.inputs[0]); dot.inputs[1].default_value=Vector((-.62,.78,0)).normalized()
az=ramp(nt,dot.outputs['Value'],[(.05,0.),(.95,1.)])
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; link(nt,az,mx.inputs['Factor']); link(nt,cool,mx.inputs[6]); link(nt,warm,mx.inputs[7])
cl=ramp(nt,noise(nt,2.6,8,co,(1,1,5)),[(.45,0.),(.72,.55)])
cm=N.new('ShaderNodeMix'); cm.data_type='RGBA'; link(nt,cl,cm.inputs['Factor']); link(nt,mx.outputs[2],cm.inputs[6]); cm.inputs[7].default_value=(.34,.17,.17,1)
link(nt,cm.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.85
# ---------- ground ----------
ASPH=mat('asphalt',(.03,.03,.033),.6,0,0); nt=ASPH.node_tree
wet=ramp(nt,noise(nt,.16,5),[(.40,.10),(.56,.46),(.75,.62)]); link(nt,wet,B(ASPH).inputs['Roughness'])
link(nt,ramp(nt,noise(nt,1.7,9),[(.3,(.016,.016,.018)),(.75,(.052,.050,.050))]),B(ASPH).inputs['Base Color'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.02; link(nt,noise(nt,60,3),bp.inputs['Height']); link(nt,bp.outputs[0],B(ASPH).inputs['Normal'])
GRASS=mat('grass',(.03,.06,.012),.9); nt=GRASS.node_tree; link(nt,ramp(nt,noise(nt,3,9),[(.3,(.012,.028,.006)),(.8,(.055,.085,.018))]),B(GRASS).inputs['Base Color'])
PAINTW=mat('linepaint',(.55,.55,.52),.6); KERB=mat('kerb',(.32,.31,.29),.8); YEL=mat('yellow',(.6,.36,.03),.6)
rb('ground',-140,140,-140,160,-.2,0,ASPH)
rb('verge',-120,-6,-26,-22,0,.12,GRASS); rb('verge2',7,120,-26,-22,0,.12,GRASS); rb('back',-140,140,24,150,0,.25,GRASS); rb('over',-140,140,-90,-41,0,.10,GRASS)
for a,b in ((-120,-6),(7,120)): rb('kb',a,b,-22,-21.8,0,.16,KERB); rb('kb2',a,b,-26.2,-26,0,.16,KERB)
for i in range(-20,21): rb('dash',i*6-1.4,i*6+1.4,-33.6,-33.45,.0,.006,PAINTW)
rb('dbl',-140,140,-33.0,-32.9,0,.005,YEL); rb('edge',-140,140,-27.1,-27.0,0,.006,PAINTW); rb('edge2',-140,140,-40.1,-40.0,0,.006,PAINTW)
# traffic: long-exposure light trails
TR=mat('trailr',(0,0,0),.5,emit=(1,.05,.02),es=5); TW=mat('trailw',(0,0,0),.5,emit=(1,.82,.58),es=5); rnd=random.Random(4)
for i in range(16):
    r=i%2; y=(-29.4 if r else -36.6)+rnd.uniform(-1.2,1.2); x=rnd.uniform(-60,30); l=rnd.uniform(14,46); z=rnd.uniform(.55,.95)
    for d in (0,1.3): rb('tr',x,x+l,y+d,y+d+.035,z,z+.035,TR if r else TW)
# ---------- building ----------
WALL=mat('stucco',(.52,.50,.46),.85); CHAR=mat('charcoal',(.022,.024,.028),.55); METAL=mat('metal',(.05,.052,.056),.4,.6)
CLAD=mat('clad',(.2,.1,.05),.55); nt=CLAD.node_tree; link(nt,ramp(nt,noise(nt,2.2,8,None,(7,7,.5)),[(.3,(.10,.045,.018)),(.7,(.30,.15,.065))]),B(CLAD).inputs['Base Color'])
SW=mat('signw',(0,0,0),.5,emit=(1,.97,.92),es=5); SB=mat('signb',(0,0,0),.5,emit=(.10,.42,1),es=8); GLOW=mat('glow',(0,0,0),.5,emit=(1,.78,.50),es=7); INW=mat('inwall',(.55,.45,.34),.8)
CLEAR=mat('clear',(1,1,1),0); nt=CLEAR.node_tree
t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.86,.88,.88,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=0; f=nt.nodes.new('ShaderNodeFresnel'); m=nt.nodes.new('ShaderNodeMixShader')
link(nt,f.outputs[0],m.inputs[0]); link(nt,t.outputs[0],m.inputs[1]); link(nt,g.outputs[0],m.inputs[2]); link(nt,m.outputs[0],nt.nodes['Material Output'].inputs[0])
FY=13.0; X0,X1=-17,17; H=4.6
rb('bk',X0,X1,FY+9,FY+9.3,0,H,WALL); rb('sl',X0,X0+.3,FY,FY+9,0,H,WALL); rb('sr',X1-.3,X1,FY,FY+9,0,H,WALL); rb('rf',X0,X1,FY,FY+9.3,H-.2,H,CHAR); rb('ibk',X0+.3,X1-.3,FY+8.7,FY+8.9,0,H-.2,INW); rb('fl',X0+.3,X1-.3,FY+.1,FY+8.8,0,.03,INW)
rb('band',X0-.25,X1+.25,FY-.45,FY+.2,3.45,5.0,CHAR,bev=.03); rb('soff',X0,X1,FY-.38,FY-.30,3.425,3.448,GLOW)
rb('clad',-1.1,4.3,FY-.16,FY+.2,0,3.5,CLAD)                                          # timber bay between the two showrooms
for a,b in ((X0,X0+1.2),(X1-7.2,X1-6.6),(X1-.5,X1)): rb('pier',a,b,FY-.1,FY+.25,0,3.5,WALL)
for a,b,n in ((X0+1.2,-1.1,6),(4.3,X1-7.2,3)):                                       # glass fronts
    rb('gl',a,b,FY+.03,FY+.04,.12,3.4,CLEAR)
    for i in range(n+1): x=a+(b-a)*i/n; rb('mu',x-.04,x+.04,FY-.03,FY+.09,0,3.45,METAL)
    rb('mb',a,b,FY-.03,FY+.09,0,.14,METAL); rb('mm',a,b,FY-.02,FY+.08,2.55,2.61,METAL)
    for i in range(n): x=a+(b-a)*(i+.5)/n; rb('tube',x-.05,x+.05,FY+1,FY+8,3.9,3.95,GLOW)
for i in range(18): rb('roll',X1-6.6,X1-.5,FY+.0,FY+.10,.02+i*.19,.02+i*.19+.17,METAL,bev=.02)   # service door
def sign(txt,x,z,size,m,y,align='LEFT'):
    c=bpy.data.curves.new('sign','FONT'); c.body=txt; c.size=size; c.extrude=.05; c.align_x=align; c.space_character=1.06
    if FONT: c.font=bpy.data.fonts.load(FONT,check_existing=True)
    o=bpy.data.objects.new('sign',c); COL.objects.link(o); o.location=(x,y,z); o.rotation_euler=(R(90),0,0); c.materials.append(m); bpy.context.view_layer.update(); return x+o.dimensions.x
for x in (-15.2,5.6): sign('WELL',sign('BOX',x,3.76,1.25,SW,FY-.52)+.16,3.76,1.25,SB,FY-.52)
# pylon by the entrance
rb('py',-9.6,-9.2,-23.6,-23.2,0,6.2,METAL); rb('py2',-12.4,-9.0,-23.7,-23.1,4.2,6.4,CHAR,bev=.05); sign('WELL',sign('BOX',-12.2,4.95,.78,SW,-23.76)+.08,4.95,.78,SB,-23.76)
# ---------- trees ----------
LEAF=mat('leaf',(.03,.07,.015),.7); nt=LEAF.node_tree; oi=nt.nodes.new('ShaderNodeNewGeometry'); link(nt,ramp(nt,oi.outputs['Random Per Island'],[(0,(.012,.032,.007)),(1,(.055,.095,.020))]),B(LEAF).inputs['Base Color']); BARK=mat('bark',(.05,.035,.025),.9)
def tree_mesh(seed):
    q=random.Random(seed); bm=bmesh.new()
    blobs=[(Vector((q.uniform(-1.5,1.5),q.uniform(-1.5,1.5),q.uniform(3.0,7.2))),q.uniform(1.0,1.9)) for _ in range(11)]
    for c,r in blobs:
        for _ in range(620):
            d=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1))).normalized()*r*q.uniform(.72,1.08); p=c+d; s=q.uniform(.07,.17)
            u=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1))).normalized(); v=u.cross(d).normalized(); bm.faces.new([bm.verts.new(p+x) for x in (u*s,v*s*.6,-u*s,-v*s*.6)])
    o=obj('tree',bm,LEAF,par=None,smooth=False); tk=lathe('trunk',[(.0001,0),(.20,0),(.09,5),(.0001,5)],BARK,axis='Z',n=8,par=None); return o,tk
trees=[tree_mesh(i) for i in range(4)]
def tree(k,x,y,s,a):
    for o in trees[k]:
        c=bpy.data.objects.new('t',o.data); COL.objects.link(c); c.location=(x,y,0); c.scale=(s*1.05,s*1.05,s); c.rotation_euler=(0,0,a)
for i in range(95):
    x=-75+i*1.62+rnd.uniform(-.8,.8); y=rnd.uniform(27,42); low=.72 if x<-18 else 1
    tree(i%4,x,y,rnd.uniform(1.0,1.75)*low,rnd.uniform(0,6))
for i in range(80): tree(i%4,-78+i*1.95+rnd.uniform(-.9,.9),rnd.uniform(-80,-68),rnd.uniform(.9,1.5),rnd.uniform(0,6))
for i in range(44): tree(i%4,rnd.uniform(44,56)*(1 if i%2 else -1),-20+i*1.1,rnd.uniform(1,1.6),rnd.uniform(0,6))
for x,y,s in ((-31,14,1.0),(-34,4,.9),(-36,-8,1.0),(33,12,1.2),(35,2,1.1),(36,-9,1.0),(34,20,1.3),(-13,-24,.42),(16,-24,.45),(28,-24,.5),(-29,-24,.5)): tree(int(s*10)%4,x,y,s,x)
for o,tk in trees: o.hide_render=tk.hide_render=True
# ---------- lamps ----------
BULB=mat('bulb',(0,0,0),.5,emit=(1,.72,.38),es=60)
def light(kind,name,loc,to,e,c,**k):
    l=bpy.data.lights.new(name,kind); l.energy=e; l.color=c
    for a,v in k.items(): setattr(l,a,v)
    o=bpy.data.objects.new(name,l); COL.objects.link(o); o.location=loc; o.rotation_euler=Vector(to).to_track_quat('-Z','Y').to_euler(); return o
AMBER=(1,.60,.27)
for x,y in ((-14,2),(14,2),(-14,-14),(14,-14),(-24,9),(25,9),(30,-18),(-30,-18)):
    lathe('pole',[(.0001,0),(.09,0),(.06,7.4),(.0001,7.4)],METAL,axis='Z',n=16,loc=(x,y,0),par=None)
    for s in (-1,1): rb('arm',min(x,x+s*1.0),max(x,x+s*1.0),y-.03,y+.03,7.3,7.36,METAL); rb('head',x+s*1.0-.28,x+s*1.0+.28,y-.13,y+.13,7.22,7.34,METAL,bev=.02); rb('bulb',x+s*1.0-.22,x+s*1.0+.22,y-.10,y+.10,7.19,7.218,BULB)
    light('SPOT','lamp',(x,y,7.1),(0,0,-1),2600,AMBER,spot_size=R(150),spot_blend=.8,shadow_soft_size=.25)
light('AREA','shop',(-8,FY-.2,2.6),(0,-1,-.35),700,(1,.76,.48),shape='RECTANGLE',size=14,size_y=1.6)
light('AREA','shop2',(7,FY-.2,2.6),(0,-1,-.35),380,(1,.76,.48),shape='RECTANGLE',size=6,size_y=1.6)
for x in (-26,-15,-4,7,18,29): light('SPOT','uplight',(x,23,.6),(0,.62,.78),2600,(1,.74,.40),spot_size=R(110),spot_blend=1,shadow_soft_size=.4)   # washes the trees
# ---------- parked cars: one baked mesh per model and colour, instanced ----------
def bake(c,name):
    """flatten a built car into one mesh so copies cost nothing"""
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); mats=[]
    def walk(o):
        for k in o.children:
            if k.type=='MESH' and k.name.split('.')[0] not in ('c','ic'):
                me=bpy.data.meshes.new_from_object(k.evaluated_get(dg)); me.transform(k.matrix_world); i=len(mats); mats.append(k.data.materials[0])
                for p in me.polygons: p.material_index=i
                bm.from_mesh(me); bpy.data.meshes.remove(me)
            walk(k)
    bpy.context.view_layer.update(); walk(c[0]); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    return me
def drop(c):
    def walk(o):
        for k in list(o.children): walk(k)
        bpy.data.objects.remove(o)
    walk(c[0])
LEDOFF=mat('ledoff',(.5,.5,.5),.1,0,1); TAILOFF=mat('tailoff',(.10,.003,.003),.12,0,1)
FLEET={}
for body in CARS:
    c=make_car('b',body); base=bake(c,body); drop(c)
    for p in PAINTS:
        me=base.copy()
        for i,m in enumerate(me.materials):
            n=m.name
            if n in ('white','red','silver'): me.materials[i]=PAINTS[p]
            elif n=='led': me.materials[i]=LEDOFF
            elif n=='tail': me.materials[i]=TAILOFF
        FLEET[body,p]=me
KEYS=list(FLEET); parked=[]
def park(x,y,rot):
    b,p=KEYS[rnd.randrange(len(KEYS))]; o=bpy.data.objects.new('parked',FLEET[b,p]); COL.objects.link(o); o.location=(x+rnd.uniform(-.1,.1),y+rnd.uniform(-.2,.2),0); o.rotation_euler=(0,0,R(rot+rnd.uniform(-1.5,1.5))); parked.append(o)
def bay(x,y0,y1): rb('bay',x-.05,x+.05,y0,y1,0,.005,PAINTW)
for i in range(13):                       # along the building
    x=-18+i*3.0
    if not -2.2<x<4.6: park(x,8.9,0)
    bay(x-1.5,5.9,11.5)
for i in range(24):                       # facing the road
    x=-37.5+i*3.0
    if not -7<x<8: park(x,-18.6,0); bay(x-1.5,-21.4,-15.8)
for i in range(6):                        # both sides, nose in
    y=-11+i*3.0; park(-22.5,y,90); park(23.5,y,-90); bay_=rb('bay',-25.2,-19.8,y-1.55,y-1.45,0,.005,PAINTW); rb('bay',20.8,26.2,y-1.55,y-1.45,0,.005,PAINTW)
for i in range(5): park(-16.5,-10+i*3.0,-90); park(17.5,-10+i*3.0,90)
o=bpy.data.objects.new('indoor',FLEET['civic','blue']); COL.objects.link(o); o.location=(-8,FY+4,.03); o.rotation_euler=(0,0,R(-30))
o=bpy.data.objects.new('indoor',FLEET['sienna','white']); COL.objects.link(o); o.location=(-13,FY+4.4,.03); o.rotation_euler=(0,0,R(25))
# ---------- camera and render ----------
cam=bpy.data.cameras.new('cam'); camo=bpy.data.objects.new('cam',cam); COL.objects.link(camo); S.camera=camo; cam.clip_start=.02; cam.clip_end=500
def look(loc,tgt,lens,fstop=None,focus=None):
    camo.location=loc; camo.rotation_mode='QUATERNION'; camo.rotation_quaternion=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); cam.lens=lens
    cam.dof.use_dof=bool(fstop)
    if fstop: cam.dof.aperture_fstop=fstop; cam.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
def place(c,x=0,y=0,rot=0,steer=0,spin=0):
    root,wh=c; root.location=(x,y,0); root.rotation_euler=(0,0,R(rot))
    for e,f in wh: e.rotation_euler=Euler((R(spin),0,R(steer) if f else 0),'XYZ')
def beams(c,body,e=260):
    """headlights that light the ground"""
    x,y,z=HEADLIGHT[body]
    for s in (-1,1): o=light('SPOT','beam',(s*x,y-.12,z),(s*.05,-1,-.10),e,(1,.95,.88),spot_size=R(70),spot_blend=.7,shadow_soft_size=.06); o.parent=c[0]
S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.08
C.max_bounces=4; C.diffuse_bounces=2; C.glossy_bounces=3; C.transparent_max_bounces=6; C.transmission_bounces=2; C.caustics_reflective=C.caustics_refractive=False; C.sample_clamp_indirect=3; C.sample_clamp_direct=12; C.use_light_tree=True
S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'
def shot(out,w=1280,h=720,spp=20,exp=.6):
    S.render.resolution_x=w; S.render.resolution_y=h; C.samples=spp; S.view_settings.exposure=exp; S.render.filepath=os.path.abspath(out); t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',out,round(time.time()-t,1),flush=True)
