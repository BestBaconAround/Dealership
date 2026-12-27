import bpy, bmesh, math, random, sys, json, os, time
from mathutils import Vector, Matrix, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection
R=math.radians
# ---------- materials ----------
def mat(name,base=(0,0,0),rough=.5,metal=0,coat=0,emit=None,es=0,spec=.5,trans=0,ior=1.45):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=.02; b.inputs['Specular IOR Level'].default_value=spec
    b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=ior
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def B(m): return m.node_tree.nodes['Principled BSDF']
car=None   # the car being built; helpers attach to it unless told otherwise
OWN='own'
WHITE=mat('white',(.72,.72,.71),.22,0,1); RED=mat('red',(.27,.008,.010),.22,.25,1); SILVER=mat('silver',(.42,.44,.46),.26,.55,1)
ALLOY=mat('alloy',(.45,.46,.48),.22,.85,.6); HOUSING=mat('housing',(.30,.31,.33),.14,.6,1); SLATE=mat('oval',(.01,.03,.12),.2,0,1)
GLASS=mat('glass',(.004,.005,.006),.015,0,1,spec=.8)
TRIM=mat('trim',(.012,.012,.013),.42)
BLACK=mat('black',(.002,.002,.002),.8)
RUB=mat('rubber',(.012,.012,.012),.72)
RIM=mat('rim',(.035,.035,.038),.2,.75,.8)
STEEL=mat('steel',(.2,.2,.2),.35,1)
CHR=mat('chr',(.5,.5,.52),.12,1)
LED=mat('led',(1,1,1),.4,emit=(1,.97,.93),es=14)
LENS=mat('lens',(.02,.02,.025),.06,0,1)
TAIL=mat('tail',(.32,.004,.004),.12,0,1,emit=(1,.004,.002),es=.35); BRIGHT=mat('bright',(.62,.63,.65),.24,.55,.8); AMBER=mat('amber',(.55,.15,.01),.15,0,1)
AMB=mat('amb',(.12,.11,.1),.1,.3,1)
# ---------- mesh helpers ----------
def obj(name,bm,m,par=OWN,bev=0,seg=3,smooth=True,ang=35):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m)
    if par==OWN: par=car
    if par: o.parent=par
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=R(28); b.harden_normals=True; b.use_clamp_overlap=True
    elif smooth:
        me.set_sharp_from_angle(angle=R(ang))
    return o
def hexa(name,v8,m,**k):
    bm=bmesh.new(); vs=[bm.verts.new(v) for v in v8]
    for f in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([vs[i] for i in f])
    return obj(name,bm,m,**k)
def box(name,x0,x1,y0,y1,z0,z1,m,**k):
    return hexa(name,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],m,**k)
def prism(name,pts,x0,x1,m,**k):
    """polygon in (y,z) extruded in x"""
    bm=bmesh.new(); a=[bm.verts.new((x0,*p)) for p in pts]; b=[bm.verts.new((x1,*p)) for p in pts]; n=len(pts)
    bm.faces.new(a); bm.faces.new(b)
    for i in range(n): bm.faces.new([a[i],a[(i+1)%n],b[(i+1)%n],b[i]])
    return obj(name,bm,m,**k)
def lathe(name,prof,m,axis='X',n=72,loc=(0,0,0),par=OWN,ang=35,cap=True):
    """prof: list of (r, along)"""
    bm=bmesh.new(); rings=[]
    for r,a in prof:
        ring=[]
        for i in range(n):
            t=2*math.pi*i/n; c,s=r*math.cos(t),r*math.sin(t)
            ring.append(bm.verts.new((a,c,s) if axis=='X' else (c,a,s) if axis=='Y' else (c,s,a)))
        rings.append(ring)
    for p,q in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new([p[i],p[(i+1)%n],q[(i+1)%n],q[i]])
    for g,(r,a) in ((rings[0],prof[0]),(rings[-1],prof[-1])):
        if cap and r>1e-4 and prof[0]!=prof[-1]: bm.faces.new(g)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    o=obj(name,bm,m,par=par,ang=ang); o.location=loc; return o
def cut(o,c):
    md=o.modifiers.new('cut','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'
    c.hide_render=True; c.hide_viewport=True
    # booleans before bevel
    i=o.modifiers.find('b')
    #bevel stays first so clamped overlaps do not flatten it
# ---------- room ----------
FLOOR=mat('floor',(.50,.49,.48),.10,0,.3)
def floor_nodes():
    nt=FLOOR.node_tree; N=nt.nodes; L=nt.links; b=B(FLOOR)
    g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.7; n.inputs['Detail'].default_value=8
    L.new(g.outputs['Position'],n.inputs[0]); r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=.05; r.inputs[4].default_value=.17; L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
floor_nodes()
WOOD=mat('wood',(.1,.04,.02),.36)
def wood_nodes(m,vertical=True):
    nt=m.node_tree; N=nt.nodes; L=nt.links; g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,.35) if vertical else (.35,9,9)
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=.7
    L.new(g.outputs['Position'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs[0]); c=N.new('ShaderNodeValToRGB'); e=c.color_ramp.elements
    e[0].position=.32; e[0].color=(.013,.0055,.004,1); e[1].position=.70; e[1].color=(.115,.046,.025,1); L.new(n.outputs[0],c.inputs[0]); L.new(c.outputs[0],B(m).inputs['Base Color'])
wood_nodes(WOOD); WOODH=mat('woodh',(.1,.04,.02),.36); wood_nodes(WOODH,False)
DARK=mat('dark',(.012,.012,.014),.6); FRAME=mat('frame',(.008,.008,.009),.35,.5); CEIL=mat('ceil',(.010,.010,.012),.7)
HEX=mat('hex',(1,1,1),.5,emit=(1,.985,.96),es=9); LINE=mat('line',(1,1,1),.5,emit=(1,.86,.66),es=9)
WARM=mat('warm',(1,.6,.3),.5,emit=(1,.55,.22),es=7); LEATH=mat('leather',(.30,.085,.028),.42); PLANT=mat('plant',(.10,.20,.035),.5); RUG=mat('rug',(.10,.085,.07),.95)
def rb(name,*a,**k): return box(name,*a,par=None,**k)
rb('floor',-16,16,-14,16,-.1,0,FLOOR); CZ=3.75
rb('ceil',-16,16,-14,16,CZ,CZ+.1,CEIL); BY=4.6
rb('behind',-16,16,-14.2,-14,0,4,DARK); rb('lw',-9.2,-9,-14,16,0,4,DARK); rb('rw',11,11.2,-14,16,0,4,DARK)
# left wood block (panels)
for i in range(4): rb('wp',-9.0+i*1.13,-9.0+(i+1)*1.13-.012,BY-.55,BY+.4,0,2.24,WOOD,bev=.004); rb('wp2',-9.0+i*1.13,-9.0+(i+1)*1.13-.012,BY-.55,BY+.4,2.252,CZ,WOOD,bev=.004)
DX0,DX1,DZ=-4.35,1.25,2.92
rb('lint',-4.5,2.4,BY,BY+.3,DZ+.03,CZ,WOODH); rb('pier',DX1+.05,2.4,BY,BY+.3,0,DZ+.03,WOOD)
PANE=mat('pane',(.004,.005,.007),.04,0,1)
nx,nz=4,5
rb('dfb',DX0-.12,DX1+.05,BY+.1,BY+.16,0,DZ+.03,FRAME)
def pane_nodes():
    nt=PANE.node_tree;N=nt.nodes;L=nt.links;b=B(PANE); g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
    r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=DZ; L.new(s.outputs['Z'],r.inputs[0]); c=N.new('ShaderNodeValToRGB'); e=c.color_ramp.elements
    e[0].position=.0; e[0].color=(.10,.012,.004,1); e[1].position=1; e[1].color=(1,.40,.11,1)
    for p,col in ((.22,(.18,.024,.006,1)),(.34,(1,.20,.015,1)),(.60,(1,.27,.035,1))): x=e.new(p); x.color=col
    L.new(r.outputs[0],c.inputs[0])
    # tree line
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; n.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n.inputs[0])
    def M(op,a,b_):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    t=M('SUBTRACT',M('ADD',M('MULTIPLY',n.outputs[0],1.1),.58),s.outputs['Z']); tr=N.new('ShaderNodeMapRange'); tr.inputs[1].default_value=-.05; tr.inputs[2].default_value=.05; L.new(t,tr.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(tr.outputs[0],mx.inputs['Factor']); L.new(c.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.05,.007,.004,1)
    # sun disc
    dx=M('SUBTRACT',s.outputs['X'],-3.55); dz=M('SUBTRACT',s.outputs['Z'],1.42); d=M('SQRT',M('ADD',M('MULTIPLY',dx,dx),M('MULTIPLY',dz,dz)),0)
    gl=M('ADD',M('MULTIPLY',M('EXPONENT',M('MULTIPLY',d,-7),0),9),M('MULTIPLY',M('EXPONENT',M('MULTIPLY',d,-1.3),0),.9))
    ad=N.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs['Factor'].default_value=1; L.new(mx.outputs[2],ad.inputs[6])
    sc=N.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs[0].default_value=(1,.50,.10); L.new(gl,sc.inputs['Scale']); L.new(sc.outputs[0],ad.inputs[7])
    L.new(ad.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=0
pane_nodes()
pw=(DX1-DX0)/nx; ph=DZ/nz
for i in range(nx):
    for j in range(nz): rb('pn',DX0+i*pw+.045,DX0+(i+1)*pw-.045,BY+.07,BY+.095,j*ph+.035,(j+1)*ph-.035,PANE)
for i in range(nx+1): rb('mv',DX0+i*pw-.045,DX0+i*pw+.045,BY+.02,BY+.11,0,DZ,FRAME,bev=.006)
for j in range(nz+1): rb('mh',DX0,DX1,BY+.03,BY+.11,max(0,j*ph-.035),j*ph+.035,FRAME,bev=.006)
# lounge behind glass, partition runs toward camera-right
P0,P1=Vector((2.55,BY+.1,0)),Vector((6.9,.2,0)); dv=(P1-P0); Ln=dv.length; ANG=math.atan2(dv.y,dv.x)
part=bpy.data.objects.new('part',None); COL.objects.link(part); part.location=P0; part.rotation_euler=(0,0,ANG)
GP=mat('gp',(1,1,1),0)
def gp():
    nt=GP.node_tree;N=nt.nodes;L=nt.links; t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.80,.83,.84,1); gls=N.new('ShaderNodeBsdfGlossy'); gls.inputs['Roughness'].default_value=.0; f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.5; m=N.new('ShaderNodeMixShader'); L.new(f.outputs[0],m.inputs[0]); L.new(t.outputs[0],m.inputs[1]); L.new(gls.outputs[0],m.inputs[2]); L.new(m.outputs[0],N['Material Output'].inputs[0])
gp()
bm=bmesh.new(); q=[bm.verts.new(v) for v in ((0,0,0),(Ln,0,0),(Ln,0,3.1),(0,0,3.1))]; bm.faces.new(q); obj('gl',bm,GP,par=part)
for i in range(6): x=Ln*i/5; box('gm',x-.03,x+.03,-.04,.04,0,3.1,FRAME,par=part)
box('gt',0,Ln,-.05,.05,3.1,CZ,DARK,par=part); box('gb',0,Ln,-.04,.04,0,.07,FRAME,par=part)
rb('lb',2.4,11,8.2,8.4,0,CZ,WOOD); rb('lside',2.4,2.6,BY,8.2,0,CZ,DARK)
rb('shelf',3.3,5.3,7.95,8.2,1.95,2.0,WOODH); rb('shl',3.35,5.25,7.98,8.15,1.90,1.945,WARM); rb('counter',3.1,5.6,7.4,8.1,0,1.0,DARK,bev=.02); rb('ctl',3.1,5.6,7.38,7.40,.90,.94,WARM)
rb('rug',4.0,9.2,3.0,7.2,0,.015,RUG); 
rb('sh2',7.2,10.4,7.9,8.2,.5,3.0,DARK)
for k in range(4): rb('shw',7.3,10.3,7.95,8.15,.6+k*.6,.63+k*.6,WARM)
def chair(x,y,a):
    e=bpy.data.objects.new('ch',None); COL.objects.link(e); e.location=(x,y,0); e.rotation_euler=(0,0,a)
    box('s',-.36,.36,-.36,.32,.28,.46,LEATH,par=e,bev=.05,seg=4); hexa('b',[(-.40,.24,.3),(.40,.24,.3),(.40,.40,.3),(-.40,.40,.3),(-.40,.38,.90),(.40,.38,.90),(.40,.52,.90),(-.40,.52,.90)],LEATH,par=e,bev=.05,seg=4)
    for s in (-1,1): box('a',s*.36,s*.48,-.36,.40,.18,.62,LEATH,par=e,bev=.04,seg=4)
    for sx in (-.36,.36):
        for sy in (-.3,.34): box('l',sx-.015,sx+.015,sy-.015,sy+.015,0,.25,FRAME,par=e)
chair(4.55,4.9,R(25)); chair(5.9,5.2,R(-20)); chair(6.4,3.6,R(-55)); chair(8.0,4.2,R(-70))
lathe('tbl',[(.0001,.44),(.42,.44),(.42,.48),(.0001,.48)],WOOD,axis='Z',loc=(5.25,4.35,0),par=None); lathe('tbl2',[(.0001,0),(.04,0),(.04,.44),(.0001,.44)],FRAME,axis='Z',loc=(5.25,4.35,0),par=None)
def plant(x,y,z,s,n=46,seed=1):
    rnd=random.Random(seed); bm=bmesh.new()
    for i in range(n):
        a=rnd.uniform(0,6.283); el=rnd.uniform(.25,1.45); l=s*rnd.uniform(.5,1); w=l*.13
        d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); sd=Vector((-math.sin(a),math.cos(a),0))*w
        p0=Vector((0,0,0)); p1=d*l*.55; p2=d*l+Vector((0,0,-l*.18)); bm.faces.new([bm.verts.new(v) for v in (p0,p1+sd,p2,p1-sd)])
    o=obj('pl',bm,PLANT,par=None); o.location=(x,y,z); lathe('pot',[(.0001,-s*.45),(s*.16,-s*.45),(s*.22,.02),(.0001,.02)],DARK,axis='Z',loc=(x,y,z),par=None)
plant(5.25,4.35,.62,.42); plant(7.4,5.6,.45,1.0,60,3); plant(4.2,7.6,1.12,.5,40,5)
rb('ltube',3.2,10.4,6.0,6.05,3.35,3.4,LINE); rb('ltube2',4.4,10.4,3.6,3.65,3.35,3.4,LINE)
# hexagon ceiling
HX=bmesh.new(); a=.74; HZ=3.56; seen=set()
def tube(bm,p,q,r=.023):
    d=(q-p); L_=d.length; M=Matrix.Translation((p+q)/2)@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z')@Matrix.Diagonal((L_+r,2*r,2*r,1)); c=bmesh.ops.create_cube(bm,size=1); bmesh.ops.transform(bm,matrix=M,verts=c['verts'])
for i in range(-8,9):
    for j in range(-6,7):
        cx=a*1.7320508*(i+.5*(j&1)); cy=a*1.5*j+.6
        if abs(cx+.6)>6.6 or cy<-5.2 or cy>4.0: continue
        v=[Vector((cx+a*math.cos(R(60*k+30)),cy+a*math.sin(R(60*k+30)),HZ)) for k in range(6)]
        for k in range(6):
            p,q=v[k],v[(k+1)%6]; m=(p+q)/2; key=(round(m.x,2),round(m.y,2))
            if key in seen: continue
            seen.add(key); tube(HX,p,q)
obj('hexes',HX,HEX,par=None,smooth=False)
# ---------- lights ----------
def area(name,loc,rot,sx,sy,e,c):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=bpy.data.objects.new(name,l); COL.objects.link(o); o.location=loc; o.rotation_euler=rot; o.visible_glossy=False; return o
fill=area('fill',(-1,-7,3.4),(R(55),0,0),8,3,90,(1,.98,.96))
lounge=area('lounge',(6.6,5.4,3.3),(0,0,0),4,3,130,(1,.72,.46))
wash=area('wash',(-5.6,1.6,3.5),(R(38),0,0),5,1,70,(1,.9,.8))
sun=bpy.data.lights.new('sun','SUN'); sun.energy=0; sun.angle=R(1.5); sun.color=(1,.46,.14); suno=bpy.data.objects.new('sun',sun); COL.objects.link(suno); suno.rotation_euler=Vector((.42,-1,-.30)).to_track_quat('-Z','Y').to_euler()
dorl=area('dorl',(-1.6,BY-.1,1.6),(R(90),0,R(180)),5,2.4,0,(1,.45,.16)); dorl.rotation_euler=Vector((0,-1,-.12)).to_track_quat('-Z','Y').to_euler()
key=area('key',(6.5,-6.5,3.3),(0,0,0),4,2.2,0,(1,.98,.95)); key.rotation_euler=Vector((-1,.35,-.42)).to_track_quat('-Z','Y').to_euler()
rim=area('rim',(1.2,2.5,3.5),(R(-35),0,0),5,.6,0,(.75,.82,1))
W_=bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; BG=W_.node_tree.nodes['Background']; BG.inputs[0].default_value=(.5,.55,.7,1); BG.inputs[1].default_value=.02
cam=bpy.data.cameras.new('cam'); camo=bpy.data.objects.new('cam',cam); COL.objects.link(camo); S.camera=camo; cam.clip_start=.01
def look(loc,tgt,lens,fstop=None,focus=None):
    camo.location=loc; camo.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    cam.dof.use_dof=bool(fstop)
    if fstop: cam.dof.aperture_fstop=fstop; cam.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
def mood(m):
    key.data.energy=0; e=lambda M_,v: setattr(B(M_).inputs['Emission Strength'],'default_value',v)
    B(FLOOR).inputs['Base Color'].default_value=(.50,.49,.48,1)
    if m=='day':   e(HEX,6);e(PANE,0);e(WARM,7);e(LINE,9);fill.data.energy=90;lounge.data.energy=130;wash.data.energy=70;sun.energy=0;dorl.data.energy=0;rim.data.energy=0;BG.inputs[1].default_value=.03;e(LED,14); HEXC=(1,.985,.96)
    if m=='night': e(HEX,0);e(PANE,.0);e(WARM,.0);e(LINE,0);fill.data.energy=150;lounge.data.energy=0;wash.data.energy=14;sun.energy=0;dorl.data.energy=22;dorl.data.color=(.6,.7,1);rim.data.energy=420;BG.inputs[1].default_value=.02;e(LED,9); HEXC=(1,1,1)
    if m=='sunset':e(HEX,3.2);e(PANE,.75);e(WARM,8);e(LINE,7);fill.data.energy=26;lounge.data.energy=170;wash.data.energy=36;sun.energy=9;dorl.data.energy=420;dorl.data.color=(1,.42,.13);rim.data.energy=0;BG.inputs[1].default_value=.02;e(LED,14); HEXC=(1,.76,.56)
    B(HEX).inputs['Emission Color'].default_value=(*HEXC,1)
def place(c,x=0,y=0,rot=-24,steer=0,spin=0):
    root,wh=c; root.location=(x,y,0); root.rotation_euler=(0,0,R(rot))
    for e,f in wh: e.rotation_euler=Euler((R(spin),0,R(steer) if f else 0),'XYZ')
def show(c,on=True):
    def walk(o):
        for k in o.children:
            if k.name.split('.')[0] not in ('c','ic'): k.hide_render=not on     # 'c' and 'ic' are boolean cutters
            walk(k)
    walk(c[0])
S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.08
C.max_bounces=5; C.diffuse_bounces=2; C.glossy_bounces=4; C.transparent_max_bounces=8; C.transmission_bounces=4; C.caustics_reflective=False; C.caustics_refractive=False; C.sample_clamp_indirect=4; C.use_light_tree=False
S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='PNG'
HERO=dict(loc=(.35,-9.3,1.42),tgt=(.35,0,1.20),lens=42)
def shot(out,w=1920,h=1080,spp=64,exp=0):
    S.render.resolution_x=w; S.render.resolution_y=h; C.samples=spp; S.view_settings.exposure=exp; S.render.filepath=os.path.abspath(out); t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',out,round(time.time()-t,1),flush=True)
