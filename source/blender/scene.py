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
car=bpy.data.objects.new('car',None); COL.objects.link(car)
DIRT=[]   # (mix nodes) value nodes controlling dirt amount
def dirtify(m,amount=1.0,streak=True):
    """blend mud over a principled material; controlled by a Value node"""
    nt=m.node_tree; N=nt.nodes; L=nt.links; b=B(m); out=N['Material Output']
    tc=N.new('ShaderNodeTexCoord'); tc.object=car
    n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=3.2; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.68
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(14,14,1.6)
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.6; n2.inputs['Detail'].default_value=6
    n3=N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=60; n3.inputs['Detail'].default_value=4
    for n in (n1,n3,mp): L.new(tc.outputs['Object'],n.inputs[0])
    L.new(mp.outputs[0],n2.inputs[0])
    sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0])
    hr=N.new('ShaderNodeMapRange'); hr.inputs[1].default_value=.3; hr.inputs[2].default_value=1.5; hr.inputs[3].default_value=.62; hr.inputs[4].default_value=.0
    L.new(sep.outputs['Z'],hr.inputs[0])
    def math_(op,a,b_):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    f=math_('ADD',math_('MULTIPLY',n1.outputs[0],.75),math_('MULTIPLY',n2.outputs[0],.55))
    f=math_('ADD',f,hr.outputs[0]); f=math_('ADD',f,math_('MULTIPLY',n3.outputs[0],.3))
    r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.78; r.inputs[2].default_value=1.50; r.inputs[3].default_value=.20; r.inputs[4].default_value=.92
    L.new(f,r.inputs[0])
    v=N.new('ShaderNodeValue'); v.outputs[0].default_value=0; DIRT.append((v,amount))
    fac=math_('MULTIPLY',r.outputs[0],v.outputs[0])
    mud=N.new('ShaderNodeBsdfPrincipled'); mud.inputs['Roughness'].default_value=.93
    cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.075,.058,.043,1); cr.color_ramp.elements[1].color=(.30,.245,.185,1)
    cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.7
    L.new(n1.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],mud.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.01; L.new(n3.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],mud.inputs['Normal'])
    mx=N.new('ShaderNodeMixShader'); L.new(fac,mx.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(mud.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    return m
PAINT=dirtify(mat('paint',(.0025,.0025,.003),.10,0,1))
GLASS=dirtify(mat('glass',(.004,.005,.006),.015,0,1,spec=.8),.55)
TRIM=dirtify(mat('trim',(.012,.012,.013),.42))
BLACK=mat('black',(.002,.002,.002),.8)
RUB=dirtify(mat('rubber',(.012,.012,.012),.72),1.05)
RIM=dirtify(mat('rim',(.035,.035,.038),.2,.75,.8),.8)
STEEL=mat('steel',(.2,.2,.2),.35,1)
CHR=mat('chr',(.5,.5,.52),.12,1)
LED=mat('led',(1,1,1),.4,emit=(1,.97,.93),es=14)
LENS=mat('lens',(.02,.02,.025),.06,0,1)
AMB=mat('amb',(.12,.11,.1),.1,.3,1)
# ---------- mesh helpers ----------
def obj(name,bm,m,par=car,bev=0,seg=3,smooth=True,ang=35):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m)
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
def lathe(name,prof,m,axis='X',n=72,loc=(0,0,0),par=car,ang=35,cap=True):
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
# ---------- car (front = -Y, visible side = +X) ----------
AX=(-1.42,1.43); WR=.405
def cyl(y,r,x0,x1): return lathe('c',[(r,x0),(r,x1)],BLACK,loc=(0,y,.0+WR),n=64)
def mk_cut(o,r):
    for y in AX: cut(o,cyl(y,r,-1.2,1.2))
W=.87
tub=prism('tub',[(-2.08,.56),(-2.10,1.10),(-2.04,1.155),(-.70,1.205),(2.16,1.205),(2.20,.58)],-W,W,PAINT,bev=.022,seg=4); mk_cut(tub,.50)
box('under',-.80,.80,-2.0,2.1,.36,.60,BLACK); 
# wheel-well liners dark
# hood: raised centre with creases
hexa('hood',[(-.60,-2.09,1.10),(.60,-2.09,1.10),(.66,-.66,1.16),(-.66,-.66,1.16),(-.56,-2.07,1.195),(.56,-2.07,1.195),(.61,-.68,1.262),(-.61,-.68,1.262)],PAINT,bev=.026,seg=5)
hexa('hoodc',[(-.30,-1.98,1.18),(.30,-1.98,1.18),(.40,-.70,1.24),(-.40,-.70,1.24),(-.27,-1.95,1.212),(.27,-1.95,1.212),(.36,-.72,1.280),(-.36,-.72,1.280)],PAINT,bev=.012,seg=4)
box('cowl',-.70,.70,-.72,-.60,1.2,1.262,TRIM,bev=.01)
# greenhouse
zb,zt=1.20,1.90
def gx(z): return .845-(z-zb)/(zt-zb)*.095
def yf(z): return -.64+(z-zb)/(zt-zb)*.40
def yr(z): return 2.17-(z-zb)/(zt-zb)*.06
hexa('cab',[(-gx(zb),yf(zb),zb),(gx(zb),yf(zb),zb),(gx(zb),yr(zb),zb),(-gx(zb),yr(zb),zb),(-gx(zt),yf(zt),zt),(gx(zt),yf(zt),zt),(gx(zt),yr(zt),zt),(-gx(zt),yr(zt),zt)],PAINT,bev=.03,seg=4)
hexa('roof',[(-.775,-.275,1.885),(.775,-.275,1.885),(.775,2.13,1.885),(-.775,2.13,1.885),(-.72,-.20,1.955),(.72,-.20,1.955),(.72,2.08,1.965),(-.72,2.08,1.965)],PAINT,bev=.024,seg=4)
for s in (-1,1):
    box('gut',s*.765-.018,s*.765+.018,-.27,2.13,1.872,1.893,PAINT,bev=.006)
def panel(name,c4,n,off,th,m,bev=.02):
    n=Vector(n).normalized(); a=[Vector(p)+n*off for p in c4]; b=[p+n*th for p in a]
    # rounded corners through bevelled vertical edges
    return hexa(name,[*a,*b],m,bev=bev,seg=5)
def ws(x,z): return (x*(gx(z)-.0),yf(z),z)
nws=(0,-(zt-zb),.40)
panel('wsr',[ws(-.95,1.262),ws(.95,1.262),ws(.93,1.872),ws(-.93,1.872)],nws,-.012,.016,BLACK)
panel('ws',[ws(-.90,1.29),ws(.90,1.29),ws(.885,1.845),ws(-.885,1.845)],nws,.0,.009,GLASS,bev=.004)
def side(s,y,z): return (s*gx(z),y,z)
nsd=lambda s:(s*(zt-zb),0,.095)
for s in (-1,1):
    fr=[(-.36,-.10,.44),( .52,.52,1.27),(1.37,1.37,2.02)]
    for i,(yb,yt,ye) in enumerate(fr):
        z0,z1=1.255,1.80
        panel(f'swr{i}',[side(s,yb-.02,z0-.02),side(s,ye+.02,z0-.02),side(s,ye+.02,z1+.02),side(s,yt-.02,z1+.02)],nsd(s),-.012,.017,BLACK,bev=.012)
        panel(f'sw{i}',[side(s,yb+.012,z0+.012),side(s,ye-.012,z0+.012),side(s,ye-.012,z1-.012),side(s,yt+.012,z1-.012)],nsd(s),0,.010,GLASS,bev=.004)
    # door gaps
    for y in (-.62,.48,1.32):
        z0=.62 if y<1 else .93
        box('gap',s*W-.004,s*W+.0015,y-.004,y+.004,z0,1.185,BLACK)
        hexa('gapu',[(s*(gx(1.21)-.01),y-.004,1.21),(s*(gx(1.21)+.0015),y-.004,1.21),(s*(gx(1.21)+.0015),y+.004,1.21),(s*(gx(1.21)-.01),y+.004,1.21),(s*(gx(1.87)-.01),y-.004,1.87),(s*(gx(1.87)+.0015),y-.004,1.87),(s*(gx(1.87)+.0015),y+.004,1.87),(s*(gx(1.87)-.01),y+.004,1.87)],BLACK) if y>0 else None
    # belt crease, moulding strip
    box('belt',s*W-.01,s*W+.010,-2.03,2.15,1.118,1.132,PAINT,bev=.005)
    box('strip',s*W-.01,s*W+.022,-.88,.90,.885,.945,TRIM,bev=.008); box('strip3',s*W+.02,s*W+.026,-.87,.89,.908,.922,CHR,bev=.002)
    box('strip2',s*W-.01,s*W+.022,1.98,2.16,.885,.945,TRIM,bev=.008)
    for y in (.33,1.17):
        box('hdl',s*W+.012,s*W+.04,y-.10,y+.09,1.055,1.085,PAINT,bev=.010); box('hdlb',s*W-.002,s*W+.004,y-.09,y+.05,1.035,1.10,BLACK,bev=.002)
    for y in (-.60,.50):
        for z in (.72,1.09): lathe('hng',[(.0001,-.045),(.013,-.045),(.013,.045),(.0001,.045)],PAINT,axis='Z',n=20,loc=(s*(W+.012),y,z))
    # sill / running board
    box('sill',s*.80,s*.885,-.95,.95,.50,.60,PAINT,bev=.012)
    box('step',s*.80,s*1.0,-.86,.90,.395,.445,TRIM,bev=.016); box('stept',s*.90,s*.985,-.80,.84,.443,.449,STEEL,bev=.002)
    # mirror
    box('mirA',s*.83,s*1.0,-.52,-.46,1.255,1.30,PAINT,bev=.012)
    hexa('mir',[(s*.95,-.60,1.25),(s*1.16,-.555,1.255),(s*1.16,-.45,1.255),(s*.95,-.45,1.25),(s*.95,-.60,1.43),(s*1.14,-.555,1.42),(s*1.14,-.45,1.42),(s*.95,-.45,1.43)],PAINT,bev=.032,seg=5)
    # indicator pods on wings
    hexa('pod',[(s*.655,-1.98,1.13),(s*.815,-1.98,1.13),(s*.815,-1.70,1.14),(s*.655,-1.70,1.14),(s*.685,-1.92,1.215),(s*.79,-1.92,1.215),(s*.77,-1.76,1.205),(s*.70,-1.76,1.205)],AMB,bev=.016,seg=4)
    # flares
    for y in AX:
        def arc(r,flat,n=28,ext=0):
            p=[]
            for i in range(n+1):
                t=math.pi*(-.03+1.06*i/n); c,q=math.cos(t),math.sin(t)
                k=1/max(abs(c)**5+abs(q)**5,1e-6)**(1/5) if flat else 1   # squircle for boxy arch
                k=1+(k-1)*.62 if flat else 1
                p.append((y+r*c*k,WR+r*q*k))
            return p
        out_=arc(.575,True); in_=arc(.485,False)
        bm=bmesh.new(); x0,x1,xl=s*.70,s*.985,s*.955
        n=len(out_); g=[[bm.verts.new((x,*p)) for p in q] for x,q in ((x0,out_),(xl,out_),(x1,[(a[0]*.62+b[0]*.38,a[1]*.62+b[1]*.38) for a,b in zip(out_,in_)]),(x1,in_),(x0,in_))]
        for a,b in zip(g,g[1:]+g[:1]):
            for i in range(n-1): bm.faces.new([a[i],a[i+1],b[i+1],b[i]])
        for i in (0,n-1): bm.faces.new([q[i] for q in g])
        obj('flare',bm,PAINT,bev=.012,seg=3)
# front face ------------------------------------------------
YF=-2.10
box('gfr',-.585,.585,YF-.035,YF+.04,.735,1.115,PAINT,bev=.02,seg=4)
box('gin',-.545,.545,YF-.040,YF-.02,.765,1.085,BLACK)
for i in range(4):
    z=.80+i*.081
    hexa('slat',[(-.54,YF-.075,z-.012),(.54,YF-.075,z-.012),(.54,YF-.03,z-.022),(-.54,YF-.03,z-.022),(-.54,YF-.068,z+.022),(.54,YF-.068,z+.022),(.54,YF-.03,z+.03),(-.54,YF-.03,z+.03)],PAINT,bev=.006)
for s in (-1,1):
    lx=s*.725; lz=.945
    lathe('hlb',[(.158,YF+.05),(.158,YF-.035),(.150,YF-.05),(.138,YF-.05),(.134,YF-.03),(.0001,YF-.03)],PAINT,axis='Y',loc=(lx,0,lz))
    lathe('led',[(.130,YF-.030),(.130,YF-.050),(.110,YF-.050),(.110,YF-.030)],LED,axis='Y',loc=(lx,0,lz))
    lathe('hli',[(.104,YF-.032),(.08,YF-.036),(.075,YF-.034),(.062,YF-.034),(.058,YF-.055),(.03,YF-.068),(.0001,YF-.072)],LENS,axis='Y',loc=(lx,0,lz),ang=60)
    box('ledgap',lx-.14,lx+.14,YF-.056,YF-.028,lz-.007,lz+.007,BLACK)
    # bumper side intakes
bump=prism('bump',[(-2.17,.36),(-2.27,.44),(-2.29,.66),(-2.24,.735),(-1.90,.735),(-1.90,.40)],-.965,.965,PAINT,bev=.062,seg=7)
for y in AX[:1]: cut(bump,cyl(y,.50,-1.2,1.2))
for x0,x1 in ((-.86,-.50),(.50,.86),(-.40,.40)):
    h0,h1=(.455,.635) if abs(x0+x1)>.1 else (.44,.58)
    cut(bump,box('ic',x0,x1,-2.5,-2.16,h0,h1,BLACK)); box('ib',x0-.01,x1+.01,-2.18,-2.15,h0-.01,h1+.01,BLACK)
    for i in range(1,3): 
        z=h0+(h1-h0)*i/3; box('is',x0,x1,-2.255,-2.19,z-.008,z+.008,PAINT,bev=.004)
box('blip',-.86,.86,-2.305,-2.25,.675,.715,PAINT,bev=.016,seg=4)
box('skid',-.55,.55,-2.20,-2.06,.325,.385,TRIM,bev=.014)
box('plate',-.26,.26,-2.315,-2.27,.565,.675,TRIM,bev=.006)
box('rbump',-.95,.95,2.10,2.34,.46,.72,PAINT,bev=.03)
for s in (-1,1):   # wipers
    a=Vector(ws(s*.12-.15,1.30)); b=Vector(ws(s*.12+.42,1.40)); d=(b-a); 
    hexa('wip',[a+Vector(v) for v in ((0,-.03,0),(d.x,d.y-.03,d.z),(d.x,d.y-.012,d.z),(0,-.012,0))]+[a+Vector(v)+Vector((0,-.004,.018)) for v in ((0,-.03,0),(d.x,d.y-.03,d.z),(d.x,d.y-.012,d.z),(0,-.012,0))],BLACK)
# wheels
WH=[]
def wheel(s,y,front):
    e=bpy.data.objects.new('wh',None); COL.objects.link(e); e.parent=car; e.location=(s*.80,y,WR); WH.append((e,front)); 
    r=WR; h=.145
    tp=[(.275,-h+.01),(.30,-h),(.36,-h-.004),(.388,-h+.012),(.402,-h+.04),(.405,-.03),(.397,-.028),(.397,-.020),(.405,-.018),(.405,.018),(.397,.020),(.397,.028),(.405,.03),(.402,h-.04),(.388,h-.012),(.36,h+.004),(.30,h),(.275,h-.01)]
    lathe('tire',tp,RUB,par=e,n=96,cap=False)
    # sidewall tread blocks
    bm=bmesh.new()
    for i in range(64):
        t=2*math.pi*i/64
        for sx in (-1,1):
            q=bmesh.ops.create_cube(bm,size=1); M=Matrix.Rotation(t,4,'X')@Matrix.Translation((sx*.108,0,.3995))@Matrix.Diagonal((.066,.026,.014,1)); bmesh.ops.transform(bm,matrix=M,verts=q['verts'])
    obj('tread',bm,RUB,par=e,smooth=False)
    f=s*h
    lathe('barrel',[(.278,-f*.95),(.27,-f*.6),(.262,f*.2),(.268,f*.8),(.283,f*.93),(.292,f*.97),(.292,f*1.02),(.280,f*1.03),(.268,f*.86)],RIM,par=e,n=96,cap=False)
    lathe('disc',[(.0001,-f*.1),(.19,-f*.1),(.19,f*.05),(.0001,f*.05)],STEEL,par=e); lathe('back',[(.0001,-f*.3),(.265,-f*.3),(.265,-f*.32),(.0001,-f*.33)],BLACK,par=e)
    bm=bmesh.new()
    for i in range(10):
        for k in (-1,1):
            t=2*math.pi*i/10
            a0,a1=t+k*.055,t+k*.115; 
            def P(rr,a,w,x): return Vector((x,rr*math.cos(a)-w*math.sin(a),rr*math.sin(a)+w*math.cos(a)))
            w0,w1=.0085,.0065
            v=[P(.055,a0,-w0,f*.55),P(.055,a0,w0,f*.55),P(.275,a1,w1,f*.62),P(.275,a1,-w1,f*.62),P(.055,a0,-w0*.6,f*.80),P(.055,a0,w0*.6,f*.80),P(.275,a1,w1*.6,f*.96),P(.275,a1,-w1*.6,f*.96)]
            vs=[bm.verts.new(q) for q in v]
            for q in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([vs[j] for j in q])
    obj('spk',bm,RIM,par=e,bev=.003,seg=2)
    lathe('hub',[(.0001,f*.5),(.078,f*.5),(.074,f*.76),(.045,f*.82),(.040,f*.86),(.0001,f*.87)],RIM,par=e)
for s in (-1,1):
    for i,y in enumerate(AX): wheel(s,y,i==0)
# ---------- mud on floor ----------
# ---------- room ----------
FLOOR=mat('floor',(.50,.49,.48),.10,0,.3)
def floor_nodes():
    nt=FLOOR.node_tree; N=nt.nodes; L=nt.links; b=B(FLOOR)
    g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.7; n.inputs['Detail'].default_value=8
    L.new(g.outputs['Position'],n.inputs[0]); r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=.05; r.inputs[4].default_value=.17; L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
    # mud splatter around the car
    tc=N.new('ShaderNodeTexCoord'); tc.object=car; sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0])
    def M(op,a,b_=0,c=None):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    d=M('SQRT',M('ADD',M('POWER',M('ABSOLUTE',M('DIVIDE',sep.outputs['X'],1.45)),4),M('POWER',M('ABSOLUTE',M('DIVIDE',sep.outputs['Y'],2.75)),4)))
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=7; n2.inputs['Detail'].default_value=10; n2.inputs['Roughness'].default_value=.72; L.new(tc.outputs['Object'],n2.inputs[0])
    f=M('SUBTRACT',M('MULTIPLY',n2.outputs[0],1.75),M('MULTIPLY',d,.42)); rr=N.new('ShaderNodeMapRange'); rr.interpolation_type='SMOOTHSTEP'; rr.inputs[1].default_value=.58; rr.inputs[2].default_value=.80; L.new(f,rr.inputs[0])
    v=N.new('ShaderNodeValue'); v.outputs[0].default_value=0; DIRT.append((v,.95)); fac=M('MULTIPLY',rr.outputs[0],v.outputs[0])
    mud=N.new('ShaderNodeBsdfPrincipled'); mud.inputs['Base Color'].default_value=(.035,.026,.019,1); mud.inputs['Roughness'].default_value=.35
    mx=N.new('ShaderNodeMixShader'); L.new(fac,mx.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(mud.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0])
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
rim=area('rim',(1.2,2.5,3.5),(R(-35),0,0),5,.6,0,(.75,.82,1))
W_=bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; BG=W_.node_tree.nodes['Background']; BG.inputs[0].default_value=(.5,.55,.7,1); BG.inputs[1].default_value=.02
cam=bpy.data.cameras.new('cam'); camo=bpy.data.objects.new('cam',cam); COL.objects.link(camo); S.camera=camo; cam.clip_start=.01
def look(loc,tgt,lens,fstop=None,focus=None):
    camo.location=loc; camo.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    cam.dof.use_dof=bool(fstop)
    if fstop: cam.dof.aperture_fstop=fstop; cam.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
def dirt(v):
    for n,k in DIRT: n.outputs[0].default_value=v*k
def mood(m):
    e=lambda M_,v: setattr(B(M_).inputs['Emission Strength'],'default_value',v)
    B(FLOOR).inputs['Base Color'].default_value=(.50,.49,.48,1)
    if m=='day':   e(HEX,6);e(PANE,0);e(WARM,7);e(LINE,9);fill.data.energy=90;lounge.data.energy=130;wash.data.energy=70;sun.energy=0;dorl.data.energy=0;rim.data.energy=0;BG.inputs[1].default_value=.03;e(LED,14); HEXC=(1,.985,.96)
    if m=='night': e(HEX,0);e(PANE,.0);e(WARM,.0);e(LINE,0);fill.data.energy=150;lounge.data.energy=0;wash.data.energy=14;sun.energy=0;dorl.data.energy=22;dorl.data.color=(.6,.7,1);rim.data.energy=420;BG.inputs[1].default_value=.02;e(LED,9); HEXC=(1,1,1)
    if m=='sunset':e(HEX,3.2);e(PANE,.75);e(WARM,8);e(LINE,7);fill.data.energy=26;lounge.data.energy=170;wash.data.energy=36;sun.energy=9;dorl.data.energy=420;dorl.data.color=(1,.42,.13);rim.data.energy=0;BG.inputs[1].default_value=.02;e(LED,14); HEXC=(1,.76,.56)
    B(HEX).inputs['Emission Color'].default_value=(*HEXC,1)
def place(x=0,y=0,rot=-24,steer=0,spin=0):
    car.location=(x,y,0); car.rotation_euler=(0,0,R(rot))
    for e,f in WH: e.rotation_euler=Euler((R(spin),0,R(steer) if f else 0),'XYZ')
S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.08
C.max_bounces=5; C.diffuse_bounces=2; C.glossy_bounces=4; C.transparent_max_bounces=8; C.transmission_bounces=4; C.caustics_reflective=False; C.caustics_refractive=False; C.sample_clamp_indirect=4; C.use_light_tree=False
S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='PNG'
HERO=dict(loc=(.35,-9.3,1.42),tgt=(.35,0,1.20),lens=42)
def shot(out,w=1920,h=1080,spp=64,exp=0):
    S.render.resolution_x=w; S.render.resolution_y=h; C.samples=spp; S.view_settings.exposure=exp; S.render.filepath=os.path.abspath(out); t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',out,round(time.time()-t,1),flush=True)
