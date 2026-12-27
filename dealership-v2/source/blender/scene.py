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
