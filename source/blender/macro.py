import bpy,sys,math; sys.path.insert(0,'.')
from scene import *
# separate paint panel far from the room
for o in list(COL.objects):
    if o is not camo: o.hide_render=True
OX=60
def pobj(bm,m): o=obj('m',bm,m,par=None); o.location=(OX,0,0); return o
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=120,y_segments=120,size=1.6)
for v in bm.verts: v.co.z=-.035*v.co.y**2-.02*v.co.x**2
MP=mat('mp',(.0015,.0015,.002),.055,0,0,spec=.9); panel_=pobj(bm,MP); 
nt=MP.node_tree;N=nt.nodes;L=nt.links;b=B(MP)
tc=N.new('ShaderNodeTexCoord')
def M(op,a,b_=0):
    q=N.new('ShaderNodeMath'); q.operation=op
    for i,v in enumerate((a,b_)):
        if isinstance(v,(int,float)): q.inputs[i].default_value=v
        else: L.new(v,q.inputs[i])
    return q.outputs[0]
h=None
for cx,cy,fr,sd in ((-.30,-.05,150,1),(.12,.10,190,2),(.42,-.02,170,3),(-.05,-.35,210,4)):
    mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-cx,-cy,0); L.new(tc.outputs['Object'],mp.inputs[0])
    s=N.new('ShaderNodeVectorMath'); s.operation='LENGTH'; L.new(mp.outputs[0],s.inputs[0])
    gr=N.new('ShaderNodeTexGradient'); gr.gradient_type='RADIAL'; L.new(mp.outputs[0],gr.inputs[0])
    cmb=N.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY',s.outputs['Value'],fr),cmb.inputs[0]); L.new(M('MULTIPLY',gr.outputs[0],9),cmb.inputs[1]); cmb.inputs[2].default_value=sd*7.3
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=3; L.new(cmb.outputs[0],n.inputs[0])
    k=M('POWER',n.outputs[0],5); h=k if h is None else M('ADD',h,k)
bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0016; bp.inputs['Strength'].default_value=0; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
# hexagon softbox
HM=mat('hm',(0,0,0),1,emit=(1,.96,.90),es=5.5); bm=bmesh.new(); a=.36; seen=set()
cells=[(0,0),(1,0),(2,0),(0,1),(1,1),(2,1),(0,2),(1,2),(2,-1),(3,-1)]
for i,j in cells:
    cx=a*1.732*(i+.5*(j&1)); cy=a*1.5*j; v=[Vector((cx+a*math.cos(R(60*k+30)),cy+a*math.sin(R(60*k+30)),0)) for k in range(6)]
    for k in range(6):
        p,q=v[k],v[(k+1)%6]; m=(p+q)/2; key=(round(m.x,2),round(m.y,2))
        if key not in seen: seen.add(key); tube(bm,p,q,.022)
hx=pobj(bm,HM); hx.location=(OX-.72,.95,.78); hx.visible_camera=False; hx.rotation_euler=(0,0,R(-7))
hx2=pobj(bmesh.new(),HM)
def strip(x,y,z,sx,sy,c,e,rot=(0,0,0)):
    m=mat('st',(0,0,0),1,emit=c,es=e,spec=0); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=.5); o=pobj(bm,m); o.scale=(sx,sy,1); o.location=(OX+x,y,z); o.rotation_euler=rot; o.visible_camera=False; return o,m
s1,_=strip(.2,4.6,.62,7,.05,(.9,.95,1),3,(R(90),0,0)); s2,_=strip(.9,4.7,.46,4,.03,(.7,.85,1),2,(R(90),0,R(5)))
blue,BM=strip(1.2,5.6,2.3,17,9.5,(.10,.42,.78),.0,(R(62),0,R(-18)))
def soft(m):
    nt=m.node_tree;N=nt.nodes;L=nt.links;t=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(2,2,2);g=N.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';L.new(t.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],g.inputs[0]);c=N.new('ShaderNodeValToRGB');e=c.color_ramp.elements;e[0].color=(0,0,0,1);e[1].color=(.42,.78,.95,1);x=e.new(.45);x.color=(.05,.22,.48,1);c.color_ramp.interpolation='EASE';L.new(g.outputs[0],c.inputs[0]);L.new(c.outputs[0],B(m).inputs['Emission Color'])
soft(BM)
BG.inputs[0].default_value=(.4,.5,.7,1); BG.inputs[1].default_value=.004
# droplet
DM=mat('dm',(.002,.002,.003),.01,0,1,spec=1); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=40,radius=.082); drop=pobj(bm,DM); drop.hide_render=True
rip=bmesh.new(); bmesh.ops.create_grid(rip,x_segments=220,y_segments=220,size=.34)
RP=pobj(rip,MP); RP.hide_render=True
base=[v.co.copy() for v in RP.data.vertices]
DP=(-.02,.02)
def ripple(amp,ph):
    for v,c in zip(RP.data.vertices,base):
        d=math.hypot(c.x,c.y); w=max(0,1-d/.33); x,y=c.x+DP[0],c.y+DP[1]
        v.co.z=-.035*y*y-.02*x*x+.0006*min(1,w*6)+amp*w*w*math.cos(d*95-ph)
    RP.data.update(); RP.location=(OX+DP[0],DP[1],0)
def state(swirl=0,bluee=0,dr=None,amp=.004,ph=0):
    bp.inputs['Strength'].default_value=swirl; BM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=bluee
    drop.hide_render=RP.hide_render=dr is None
    if dr is not None: drop.location=(OX+DP[0],DP[1],dr); ripple(amp,ph)
def mcam(z=1.0): look((OX+.05*z,-1.05*z,.62*z),(OX+.03,.10,0),30,2.8 if z<1.2 else None,1.25*z)
