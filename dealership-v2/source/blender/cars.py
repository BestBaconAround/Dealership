"""The three cars for sale, modelled from their real proportions. Front faces -Y.
Each body is a rounded box bent by a few curves; glass, lamps and trim are cut from a slightly inflated copy, so they follow the bodywork exactly."""
import scene
from scene import *
def curve(*pts):
    """smooth interpolation through (position, value) points"""
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; n=len(xs)
    d=[(ys[i+1]-ys[i])/(xs[i+1]-xs[i]) for i in range(n-1)]
    m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    def f(x):
        if x<=xs[0]: return ys[0]
        if x>=xs[-1]: return ys[-1]
        i=next(k for k in range(n-1) if x<=xs[k+1]); h=xs[i+1]-xs[i]; t=(x-xs[i])/h
        return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h*m[i]+(3*t*t-2*t**3)*ys[i+1]+(t**3-t*t)*h*m[i+1]
    return f
clamp01=lambda v:max(0,min(1,v))
def shell(name,half,r,bend,m,n=(28,64,18)):
    """rounded box of half-size `half`, corner radius r, then bend(a,b,c): a across -1..1, b front to back 0..1, c bottom to top 0..1"""
    def ticks(h,k):
        e=[r*(1-math.cos(math.pi/2*i/6)) for i in range(6)]; mid=[r+(2*h-2*r)*i/k for i in range(k+1)]
        return [v-h for v in e+mid+[2*h-q for q in reversed(e)]]
    T=[ticks(h,k) for h,k in zip(half,n)]; bm=bmesh.new()
    for ax in range(3):
        u,v=[i for i in range(3) if i!=ax]
        for s in (-1,1):
            g=[]
            for p in T[u]:
                row=[]
                for q in T[v]:
                    P=[0,0,0]; P[ax]=s*half[ax]; P[u]=p; P[v]=q
                    I=[max(-(h-r),min(h-r,w)) for w,h in zip(P,half)]; d=Vector([x-y for x,y in zip(P,I)]); d=d.normalized()*r if d.length>1e-9 else d
                    w=[i+j for i,j in zip(I,d)]; row.append(bm.verts.new(bend(w[0]/half[0],clamp01((w[1]/half[1]+1)/2),clamp01((w[2]/half[2]+1)/2))))
                g.append(row)
            for i in range(len(g)-1):
                for j in range(len(g[0])-1): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    return obj(name,bm,m,ang=180)
def rounded(pts,r=.03,k=4):
    out=[]; n=len(pts)
    for i in range(n):
        a,b,c=[Vector(pts[(i+j)%n]) for j in (-1,0,1)]; ra=min(r,(a-b).length*.45); rc=min(r,(c-b).length*.45); p=b+(a-b).normalized()*ra; q=b+(c-b).normalized()*rc
        out+=[tuple((1-t)**2*p+2*t*(1-t)*b+t*t*q) for t in (j/k for j in range(k+1))]
    return out
def stroke(pts,w):
    """a thin ribbon along a polyline"""
    P=[Vector(p) for p in pts]; L,R_=[],[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); nrm=Vector((-d.y,d.x))*w/2; L.append(tuple(p+nrm)); R_.append(tuple(p-nrm))
    return L+R_[::-1]
def solid(pts,axis,lo,hi):
    """polygon extruded along x ('x': points are y,z), y ('y': x,z) or z ('z': x,y)"""
    put={'x':lambda p,t:(t,*p),'y':lambda p,t:(p[0],t,p[1]),'z':lambda p,t:(*p,t)}[axis]
    bm=bmesh.new(); a=[bm.verts.new(put(p,lo)) for p in pts]; b=[bm.verts.new(put(p,hi)) for p in pts]; n=len(pts)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    return obj('c',bm,BLACK,smooth=False)
def boolean(o,cutter,op):
    md=o.modifiers.new('x','BOOLEAN'); md.object=cutter; md.operation=op; md.solver='EXACT'
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; bpy.data.objects.remove(cutter)
class Skin:
    """a body shell plus the means to lay panels on it and cut holes in it"""
    def __init__(s,o): s.o=o; s.raw=o.data.copy(); s.raw.update()
    def lay(s,name,pts,axis,lo,hi,m,off=.003,r=.03,mirror=False):
        for k in ((1,-1) if mirror else (1,)):
            me=s.raw.copy()
            nrm=[v.normal.copy() for v in s.raw.vertices]
            for v,q in zip(me.vertices,nrm): v.co=v.co+q*off
            o=bpy.data.objects.new(name,me); COL.objects.link(o); o.parent=scene.car
            q=rounded(pts,r) if r else pts
            if k<0: q=[(-p[0],p[1]) for p in q] if axis!='x' else q
            boolean(o,solid(q,axis,*((-hi,-lo) if k<0 and axis=='x' else (lo,hi))),'INTERSECT')
            o.data.materials.clear(); o.data.materials.append(m)
            for p in o.data.polygons: p.use_smooth=True; p.material_index=0
            o.data.set_sharp_from_angle(angle=R(40))
    def cut(s,pts,axis,lo,hi,r=.03): boolean(s.o,solid(rounded(pts,r) if r else pts,axis,lo,hi),'DIFFERENCE'); s.o.data.set_sharp_from_angle(angle=R(40))
def wheel(wh,s,y,front,r,rim,x,w=.105,spokes=5,pair=True,m=None):
    e=bpy.data.objects.new('wh',None); COL.objects.link(e); e.parent=scene.car; e.location=(s*x,y,r); wh.append((e,front)); m=m or ALLOY; f=s*w
    lathe('tire',[(rim,-w+.008),(rim+.02,-w),(r-.045,-w-.004),(r-.014,-w+.012),(r-.002,-w+.035),(r,-.03),(r-.007,-.027),(r-.007,-.019),(r,-.016),(r,.016),(r-.007,.019),(r-.007,.027),(r,.03),(r-.002,w-.035),(r-.014,w-.012),(r-.045,w+.004),(rim+.02,w),(rim,w-.008)],RUB,par=e,n=96,cap=False)
    lathe('barrel',[(rim+.002,-f*.95),(rim-.008,-f*.5),(rim-.014,f*.2),(rim-.008,f*.8),(rim+.004,f*.95),(rim+.012,f*.99),(rim+.010,f*1.04),(rim-.002,f*1.03),(rim-.014,f*.88)],m,par=e,n=96,cap=False)
    lathe('disc',[(.0001,-f*.1),(rim*.72,-f*.1),(rim*.72,f*.05),(.0001,f*.05)],STEEL,par=e); lathe('back',[(.0001,-f*.3),(rim-.01,-f*.3),(rim-.01,-f*.32),(.0001,-f*.33)],BLACK,par=e)
    bm=bmesh.new()
    for i in range(spokes):
        for k in ((-1,1) if pair else (0,)):
            t=2*math.pi*i/spokes+.3; a0,a1=t+k*.20,t+k*.17; w0,w1=(.016,.017) if pair else (.034,.050)
            P=lambda rr,a,q,h:Vector((h,rr*math.cos(a)-q*math.sin(a),rr*math.sin(a)+q*math.cos(a)))
            v=[P(.03,a0,-w0,f*.5),P(.03,a0,w0,f*.5),P(rim-.004,a1,w1,f*.6),P(rim-.004,a1,-w1,f*.6),P(.03,a0,-w0*.7,f*.90),P(.03,a0,w0*.7,f*.90),P(rim-.004,a1,w1*.7,f*.99),P(rim-.004,a1,-w1*.7,f*.99)]
            v=[bm.verts.new(q) for q in v]
            for q in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([v[j] for j in q])
    obj('spk',bm,m,par=e,bev=.004,seg=2)
    lathe('hub',[(.0001,f*.5),(.068,f*.5),(.066,f*.86),(.05,f*.93),(.032,f*.95),(.0001,f*.96)],m,par=e)
def arches(k,axles,r,shape=0,wide=.045):
    """wheel openings: round, or squared off when shape>0"""
    for y,z in axles:
        p=[]
        for i in range(48):
            t=2*math.pi*i/48; c,s=math.cos(t),math.sin(t); q=1/max(abs(c)**5+abs(s)**5,1e-6)**.2; p.append((y+(r+wide)*c*(1+(q-1)*shape),z+(r+wide)*s*(1+(q-1)*shape)))
        for s in (-1,1): k.cut(p,'x',*sorted((s*.50,s*1.4)),r=0)
        lathe('well',[(.0001,-.99),(r+wide-.004,-.99),(r+wide-.004,.99),(.0001,.99)][1:3],BLACK,loc=(0,y,z),cap=False).scale=(.84,1,1)
def mirrors(x,y,z,w,h,m,stalk=.10):
    for s in (-1,1):
        X=lambda v:s*(x+v)
        hexa('mir',[(X(stalk),y-.07,z),(X(stalk+w),y-.02,z+.012),(X(stalk+w),y+.08,z+.012),(X(stalk),y+.07,z),(X(stalk),y-.05,z+h),(X(stalk+w-.03),y-.01,z+h-.015),(X(stalk+w-.03),y+.07,z+h-.015),(X(stalk),y+.07,z+h)],m,bev=.03,seg=5)
        hexa('mirg',[(X(stalk+.012),y+.078,z+.02),(X(stalk+w-.02),y+.084,z+.028),(X(stalk+w-.02),y+.088,z+.028),(X(stalk+.012),y+.082,z+.02),(X(stalk+.012),y+.078,z+h-.02),(X(stalk+w-.04),y+.080,z+h-.03),(X(stalk+w-.04),y+.084,z+h-.03),(X(stalk+.012),y+.082,z+h-.02)],GLASS,bev=.004)
        box('mira',*sorted((X(-.16),X(stalk+.03))),y+.0,y+.05,z+.005,z+.045,BLACK,bev=.01)
def begin(name):
    root=scene.car=bpy.data.objects.new(name,None); COL.objects.link(root); return root,[]

def civic(name='civic'):
    """2020 Honda Civic sedan: 4.64 m long, 1.80 wide, 1.41 high, 2.70 wheelbase"""
    root,wh=begin(name); P=WHITE; YF,YR=-2.27,2.36; r=.325; AX=[(-1.35,r),(1.35,r)]
    top=curve((-2.27,.735),(-2.05,.80),(-1.6,.872),(-1.0,.925),(-.6,.938),(1.2,.975),(1.8,1.045),(2.2,1.085),(2.36,1.07)); bot=curve((-2.27,.21),(-1.8,.19),(1.8,.20),(2.36,.30))
    wid=curve((-2.27,.84),(-1.9,.882),(-1.3,.895),(0,.885),(1.3,.90),(1.9,.885),(2.36,.83)); side=curve((0,.94),(.18,.975),(.45,1),(.70,.985),(.86,.985),(1,.93))
    nose=curve((0,.05),(.25,0),(.5,.0),(.72,.03),(1,.17)); tail=curve((0,.12),(.35,.0),(.7,.03),(1,.10))
    def bend(a,b,c):
        y=YF+(YR-YF)*b; f=max(0,1-b/.22)**1.6; g=max(0,(b-.80)/.20)**1.6
        y+=f*(nose(c)+.36*abs(a)**2.6)-g*(tail(c)+.26*abs(a)**2.8); zt=top(y)-(.075 if y<0 else .045)*abs(a)**2.4
        return (a*wid(y)*side(c),y,bot(y)+(zt-bot(y))*c)
    B_=Skin(shell('body',(.88,2.3,.40),.075,bend,P)); arches(B_,AX,r)
    roof=curve((0,1.40),(.25,1.432),(.5,1.432),(.8,1.39),(1,1.315))
    def cab(a,b,c):
        yf=-1.02+(.02+.98)*c-.03*c*c; yr=2.06-(2.06-1.30)*c; y=yf+(yr-yf)*b+(.16*a*a*max(0,1-b/.3)-.12*a*a*max(0,(b-.7)/.3))
        zt=roof(b)-.055*abs(a)**2.5; z=.86+(zt-.86)*c; w=.815-(.815-.60)*c**1.15; w*=1-.10*max(0,(b-.55)/.45)**1.5-.05*max(0,1-b/.25)
        return (a*w,y,z)
    G=Skin(shell('cab',(.78,1.4,.26),.07,cab,P))
    # glass
    G.lay('ws',[(-.72,.95),(.72,.95),(.56,1.335),(-.56,1.335)],'y',-1.3,.3,GLASS,.004,.05); G.lay('rw',[(-.60,1.085),(.60,1.085),(.47,1.315),(-.47,1.315)],'y',1.0,2.2,GLASS,.004,.05)
    dlo=[(-.66,.950),(-.08,1.235),(.30,1.300),(.80,1.292),(1.26,1.195),(1.62,1.065),(1.48,1.020),(.4,.975)]; dlo_in=[(-.56,.970),(-.07,1.210),(.30,1.275),(.79,1.268),(1.22,1.180),(1.50,1.080),(1.44,1.045),(.4,.997)]
    G.lay('dlo',dlo,'x',.3,1.2,BLACK,.003,.03,True); G.lay('sw',dlo_in,'x',.3,1.2,GLASS,.006,.03,True); G.lay('sill',stroke([(-.64,.954),(.4,.979),(1.48,1.025),(1.63,1.068)],.012),'x',.3,1.2,CHR,.008,0,True)
    for y0,y1 in ((.36,.42),(1.17,1.20)): G.lay('bp',[(y0,.95),(y1,.95),(y1-.02,1.4),(y0-.02,1.4)],'x',.3,1.2,BLACK,.0075,0,True)
    # nose: the dark wing that joins the lamps, thin chrome above it, wide lower mouth
    F=lambda n,p,m,off=.004,r_=.02,mi=False:B_.lay(n,p,'y',-2.6,-1.80,m,off,r_,mi)
    F('lampb',[(.40,.625),(.62,.640),(.90,.700),(.90,.785),(.66,.765),(.40,.715)],BLACK,.004,.02,True); F('lens',[(.43,.640),(.62,.652),(.90,.710),(.90,.775),(.66,.753),(.43,.703)],LENS,.007,.015,True)
    F('drl',stroke([(.45,.697),(.66,.746),(.90,.770)],.016),LED,.010,0,True); F('drl2',stroke([(.55,.660),(.70,.683)],.030),LED,.010,0,True); F('drl3',stroke([(.75,.692),(.84,.712)],.028),LED,.010,0,True)
    F('wing',[(-.44,.628),(.44,.628),(.44,.700),(0,.715),(-.44,.700)],BLACK,.012,.015); F('wchr',stroke([(-.44,.706),(0,.721),(.44,.706)],.013),CHR,.018,0)
    F('gr',[(-.50,.545),(.50,.545),(.42,.615),(-.42,.615)],BLACK,.003,.015); F('mouth',[(-.60,.255),(.60,.255),(.47,.455),(-.47,.455)],BLACK,.004,.03)
    for i in range(3): F('mbar',stroke([(-.55+.03*i,.30+i*.05),(.55-.03*i,.30+i*.05)],.010),TRIM,.010,0)
    F('fog',[(.64,.285),(.87,.34),(.87,.52),(.74,.47),(.60,.395)],BLACK,.004,.02,True); F('fogc',stroke([(.62,.41),(.74,.488),(.87,.540)],.014),CHR,.008,0,True); F('emb',[(-.052,.632),(.052,.632),(.045,.708),(-.045,.708)],CHR,.022,.02)
    # tail: C-shaped lamps
    Q=lambda n,p,m,off=.004,r_=.015,mi=False:B_.lay(n,p,'y',2.02,2.7,m,off,r_,mi)
    Q('tl',[(.36,.925),(.70,.935),(.90,.965),(.90,.72),(.80,.70),(.80,.86),(.70,.875),(.36,.875)],TAIL,.008,.015,True); Q('tli',[(.80,.80),(.90,.81),(.90,.85),(.80,.845)],LENS,.012,.01,True)
    Q('trunk',stroke([(-.60,1.05),(-.60,.74),(-.50,.70),(.50,.70),(.60,.74),(.60,1.05)],.006),BLACK,.002,0); Q('pl',[(-.26,.73),(.26,.73),(.26,.85),(-.26,.85)],TRIM,.004,.01); Q('val',[(-.62,.28),(.62,.28),(.56,.42),(-.56,.42)],BLACK,.004,.03); Q('rv',[(.68,.40),(.86,.43),(.86,.52),(.72,.50)],BLACK,.004,.015,True); Q('emb2',[(-.045,.90),(.045,.90),(.04,.965),(-.04,.965)],CHR,.008,.02)
    # doors
    S_=lambda n,p,m,off=.0015:B_.lay(n,p,'x',.4,1.2,m,off,0,True)
    for q in ([(-.86,.92),(-.83,.72),(-.80,.36)],[(.40,.97),(.40,.60),(.40,.36)],[(1.36,1.0),(1.16,.82),(.98,.66),(.90,.36)],[(-.80,.36),(.0,.35),(.90,.36)]): S_('gap',stroke(q,.006),BLACK)
    for y in (.20,1.05): S_('hdl',rounded([(y-.10,.800),(y+.09,.808),(y+.09,.836),(y-.10,.828)],.012),P,.028)
    B_.lay('skirt',[(-.98,.20),(.98,.20),(.98,.25),(-.98,.245)],'x',.4,1.2,TRIM,.004,.01,True); S_('mk',rounded([(-1.80,.62),(-1.70,.63),(-1.70,.65),(-1.80,.645)],.006),AMB,.003)
    mirrors(.80,-.58,.955,.18,.125,P,.09)
    for s in (-1,1):
        for (y,_),f in zip(AX,(True,False)): wheel(wh,s,y,f,r,.215,.79,.105,5,True)
    box('under',-.60,.60,-1.8,1.95,.19,.30,BLACK); return root,wh

def f150(name='f150'):
    """2012 Ford F-150 SuperCrew, 5.5 ft bed: 5.89 m long, 2.01 wide, 1.94 high, 3.67 wheelbase"""
    root,wh=begin(name); P=RED; YF,YR=-2.76,3.05; r=.405; AX=[(-1.835,r),(1.835,r)]
    top=curve((-2.76,1.19),(-2.5,1.235),(-1.3,1.275),(-1.0,1.285),(3.05,1.30)); wid=curve((-2.76,.945),(-2.3,.985),(-1,1.0),(2.4,1.0),(3.05,.985)); side=curve((0,.955),(.25,.985),(.5,1),(.80,.985),(1,.965))
    def bend(a,b,c):
        y=YF+(YR-YF)*b; f=max(0,1-b/.10)**1.4; y+=f*(.16*abs(a)**4+.05*c*c); hood=.045*(1-min(1,abs(abs(a)-.62)/.10))*(1 if -2.6<y<-1.05 else 0) if c>.98 else 0
        zt=top(y)-(.075*abs(a)**3 if y<-.95 else .0)-hood*.5; return (a*wid(y)*side(c),y,.50+(zt-.50)*c)
    B_=Skin(shell('body',(1.0,2.9,.39),.055,bend,P,(40,90,18))); arches(B_,AX,r,.55,.062)
    B_.cut([(-.80,1.62),(.80,1.62),(.80,2.96),(-.80,2.96)],'z',.86,1.6,.03)          # open bed
    def cab(a,b,c):
        yf=-1.18+.66*c; yr=1.50-.10*c; y=yf+(yr-yf)*b+.10*a*a*max(0,1-b/.3); zt=curve((0,1.865),(.3,1.925),(.7,1.93),(1,1.89))(b)-.045*abs(a)**3
        return (a*(.955-(.955-.735)*c**1.1),y,1.22+(zt-1.22)*c)
    G=Skin(shell('cab',(.95,1.33,.36),.075,cab,P))
    G.lay('ws',[(-.83,1.325),(.83,1.325),(.70,1.835),(-.70,1.835)],'y',-1.4,-.2,GLASS,.004,.05); G.lay('rw',[(-.68,1.42),(.68,1.42),(.62,1.78),(-.62,1.78)],'y',1.1,1.8,GLASS,.004,.05)
    # the F-150's stepped front window
    G.lay('dl1',[(-.80,1.265),(-.36,1.265),(-.22,1.335),(1.33,1.345),(1.30,1.815),(-.20,1.825),(-.44,1.70)],'x',.4,1.3,BLACK,.003,.035,True)
    G.lay('w1',[(-.74,1.29),(-.38,1.29),(-.24,1.36),(.36,1.362),(.34,1.795),(-.19,1.795),(-.41,1.685)],'x',.4,1.3,GLASS,.007,.03,True); G.lay('w2',[(.47,1.363),(1.29,1.370),(1.26,1.785),(.45,1.795)],'x',.4,1.3,GLASS,.007,.04,True)
    F=lambda n,p,m,off=.004,r_=.02,mi=False:B_.lay(n,p,'y',-3.1,-2.50,m,off,r_,mi)
    # grille: chrome frame, three heavy bars
    F('gf',[(-.575,.80),(.575,.80),(.615,1.165),(-.615,1.165)],BRIGHT,.014,.04); F('gi',[(-.515,.845),(.515,.845),(.55,1.125),(-.55,1.125)],BLACK,.018,.03)
    for z in (.915,.985,1.055): F('gb',stroke([(-.55,z),(.55,z)],.034),BRIGHT,.034,0)
    F('oval',[(.115*math.cos(t*math.pi/12),.985+.048*math.sin(t*math.pi/12)) for t in range(24)],SLATE,.044,0); 
    F('hlb',[(.635,.825),(.99,.845),(.99,1.165),(.80,1.165),(.79,1.13),(.66,1.12)],BLACK,.006,.02,True); F('hl',[(.655,.845),(.99,.860),(.99,1.15),(.815,1.15),(.805,1.11),(.675,1.10)],HOUSING,.010,.02,True)
    disc=lambda k:[(.745+.066*k*math.cos(t*math.pi/12),.995+.078*k*math.sin(t*math.pi/12)) for t in range(24)]; F('hl0',disc(1.1),LENS,.014,0,True); F('hl1',disc(.68),LED,.018,0,True); F('sig',[(.87,.875),(.99,.88),(.99,.965),(.87,.96)],AMBER,.015,.015,True)
    def bumper(n,y0,y1,z0,z1): 
        bm=bmesh.new()
        q=[[bm.verts.new((x,y+(.20 if y0<0 else -.10)*abs(x/.99)**4,z)) for z,y in ((z0,y0+.05),(z0+.05,y0),(z1-.05,y0),(z1,y0+.04),(z1,y1),(z0,y1))] for x in [(-.99+1.98*i/40) for i in range(41)]]
        for a,b in zip(q,q[1:]):
            for i in range(6): bm.faces.new((a[i],a[(i+1)%6],b[(i+1)%6],b[i]))
        bm.faces.new(q[0]); bm.faces.new(q[-1]); return obj(n,bm,BRIGHT,bev=.012,seg=3)
    bumper('fb',-2.93,-2.55,.52,.775); box('fbi',-.34,.34,-2.945,-2.9,.565,.68,BLACK,bev=.01); hexa('air',[(-.88,-2.72,.38),(.88,-2.72,.38),(.88,-2.4,.38),(-.88,-2.4,.38),(-.90,-2.78,.53),(.90,-2.78,.53),(.90,-2.4,.53),(-.90,-2.4,.53)],TRIM,bev=.02)
    for s in (-1,1): lathe('fog',[(.0001,-.02),(.05,-.02),(.055,0),(.055,.05)],LENS,axis='Y',loc=(s*.62,-2.905,.645)); box('tow',s*.46-.02,s*.46+.02,-2.96,-2.9,.55,.60,BLACK,bev=.008)
    box('rb',-.98,.98,3.02,3.20,.56,.74,CHR,bev=.03,seg=4); box('rbs',-.40,.40,3.03,3.205,.735,.748,TRIM,bev=.004); box('rpl',-.16,.16,3.195,3.208,.60,.70,BLACK)
    Q=lambda n,p,m,off=.004,r_=.015,mi=False:B_.lay(n,p,'y',2.88,3.4,m,off,r_,mi)
    Q('tl',[(.80,.80),(1.02,.80),(1.02,1.225),(.80,1.225)],TAIL,.010,.02,True); Q('tlw',[(.82,.93),(1.02,.93),(1.02,.985),(.82,.985)],HOUSING,.014,.01,True); Q('gate',stroke([(-.775,1.29),(-.775,.76),(.775,.76),(.775,1.29)],.007),BLACK,.002,0); Q('gh',[(-.13,1.06),(.13,1.06),(.13,1.15),(-.13,1.15)],BLACK,.006,.02)
    S_=lambda n,p,m,off=.0015,r_=0:B_.lay(n,p,'x',.5,1.3,m,off,r_,True)
    for q in ([(-1.02,1.28),(-1.02,.62)],[(.42,1.29),(.42,.62)],[(1.40,1.29),(1.40,1.0),(1.24,.80),(1.22,.62)],[(-1.02,.62),(1.22,.62)],[(1.545,1.3),(1.545,.52)]): S_('gap',stroke(q,.007 if q[0][0]<1.5 else .022),BLACK)
    for y in (.27,1.20): S_('hdl',[(y-.12,1.10),(y+.10,1.10),(y+.10,1.145),(y-.12,1.145)],P,.030,.018)
    S_('crease',stroke([(-1.3,.80),(1.2,.80)],.012),P,.006); S_('badge',[(-1.33,1.10),(-1.12,1.10),(-1.12,1.135),(-1.33,1.135)],CHR,.005,.01)
    for s in (-1,1): lathe('bar',[(.0001,-1.05),(.045,-1.05),(.045,1.10),(.0001,1.10)],CHR,axis='Y',loc=(s*.99,.10,.42)); [box('brk',*sorted((s*.75,s*.99)),y-.03,y+.03,.41,.50,BLACK) for y in (-.7,.9)]
    box('floor',-.80,.80,1.62,2.96,.84,.87,TRIM); box('frame',-.62,.62,-2.2,2.6,.44,.55,BLACK); mirrors(.93,-.72,1.30,.20,.24,TRIM,.08)
    for s in (-1,1):
        for (y,_),f in zip(AX,(True,False)): wheel(wh,s,y,f,r,.245,.865,.13,5,False)
    return root,wh

def sienna(name='sienna'):
    """2021 Toyota Sienna: 5.17 m long, 1.99 wide, 1.74 high, 3.06 wheelbase"""
    root,wh=begin(name); P=SILVER; YF,YR=-2.50,2.66; r=.345; AX=[(-1.53,r),(1.53,r)]
    top=curve((-2.5,.86),(-2.2,.945),(-1.7,1.03),(-1.2,1.09),(0,1.09),(1.4,1.13),(2.66,1.14)); bot=curve((-2.5,.23),(-2,.20),(2.1,.21),(2.66,.30)); wid=curve((-2.5,.90),(-2.1,.965),(-1.4,.985),(0,.965),(1.0,.968),(1.6,.995),(2.2,.97),(2.66,.90)); side=curve((0,.94),(.2,.97),(.42,.985),(.62,1),(.80,.985),(1,.945))
    nose=curve((0,.09),(.25,.0),(.5,.02),(.75,.05),(1,.20))
    def bend(a,b,c):
        y=YF+(YR-YF)*b; f=max(0,1-b/.20)**1.6; g=max(0,(b-.86)/.14)**1.6; y+=f*(nose(c)+.40*abs(a)**2.6)-g*(.05*(1-c)+.20*abs(a)**3)
        zt=top(y)-(.085 if y<-1 else .02)*abs(a)**2.4; return (a*wid(y)*side(c),y,bot(y)+(zt-bot(y))*c)
    B_=Skin(shell('body',(.98,2.58,.45),.08,bend,P)); arches(B_,AX,r)
    roof=curve((0,1.665),(.2,1.725),(.5,1.74),(.85,1.715),(1,1.68))
    def cab(a,b,c):
        yf=-1.62+(1.62-.46)*c-.04*c*c; yr=2.60-.16*c-.12*c**4; y=yf+(yr-yf)*b+.24*a*a*max(0,1-b/.3)-.13*abs(a)**3*max(0,(b-.8)/.2)
        zt=roof(b)-.06*abs(a)**2.6; return (a*(.915-(.915-.70)*c**1.25)*(1-.07*max(0,1-b/.25)-.04*max(0,(b-.7)/.3)),y,1.0+(zt-1.0)*c)
    G=Skin(shell('cab',(.90,2.0,.36),.08,cab,P))
    G.lay('ws',[(-.80,1.10),(.80,1.10),(.655,1.625),(-.655,1.625)],'y',-1.8,-.1,GLASS,.004,.06); G.lay('rw',[(-.68,1.20),(.68,1.20),(.58,1.60),(-.58,1.60)],'y',2.0,2.9,GLASS,.004,.06)
    G.lay('dlo',[(-1.12,1.105),(-.36,1.565),(.2,1.645),(1.6,1.640),(2.30,1.575),(2.42,1.25),(2.1,1.185),(.9,1.135)],'x',.3,1.3,BLACK,.003,.04,True)
    for n,p in (('q',[(-.96,1.125),(-.70,1.130),(-.70,1.335)]),('w1',[(-.64,1.13),(.30,1.142),(.27,1.615),(.18,1.612),(-.33,1.54),(-.64,1.365)]),('w2',[(.40,1.144),(1.36,1.172),(1.36,1.612),(.37,1.617)]),('w3',[(1.47,1.177),(2.08,1.205),(2.36,1.27),(2.25,1.55),(1.60,1.612),(1.47,1.612)])): G.lay(n,p,'x',.3,1.3,GLASS,.007,.03,True)
    F=lambda n,p,m,off=.004,r_=.02,mi=False:B_.lay(n,p,'y',-2.9,-1.85,m,off,r_,mi)
    # slim lamps joined by a chrome bar over a wide, low mouth
    F('hlb',[(.30,.735),(.62,.750),(.97,.850),(.97,.935),(.70,.865),(.30,.790)],BLACK,.004,.02,True); F('hl',[(.42,.748),(.62,.762),(.97,.862),(.97,.925),(.70,.854),(.42,.795)],HOUSING,.008,.015,True)
    F('drl',stroke([(.44,.788),(.70,.843),(.97,.915)],.016),LED,.012,0,True); F('p1',stroke([(.52,.765),(.63,.782)],.026),LED,.012,0,True); F('p2',stroke([(.69,.797),(.80,.828)],.026),LED,.012,0,True)
    F('gt',[(-.32,.735),(.32,.735),(.30,.785),(-.30,.785)],BLACK,.006,.01); F('gch',stroke([(-.34,.792),(0,.800),(.34,.792)],.012),CHR,.012,0); F('emb',[(.075*math.cos(t*math.pi/12),.762+.05*math.sin(t*math.pi/12)) for t in range(24)],CHR,.016,0); F('embi',[(.058*math.cos(t*math.pi/12),.762+.036*math.sin(t*math.pi/12)) for t in range(24)],BLACK,.019,0)
    F('mch',[(-.80,.265),(.80,.265),(.76,.40),(.60,.660),(-.60,.660),(-.76,.40)],BRIGHT,.005,.05); F('mouth',[(-.775,.285),(.775,.285),(.735,.40),(.585,.642),(-.585,.642),(-.735,.40)],BLACK,.009,.045)
    for i in range(6): z=.33+i*.052; w=.74-.03*i*(1 if i<2 else 1.05); F('mb',stroke([(-w,z),(w,z)],.014),TRIM,.016,0)
    F('corner',[(.83,.36),(.95,.42),(.95,.62),(.80,.53)],BLACK,.004,.02,True); F('fl',stroke([(.84,.45),(.94,.52)],.022),LED,.009,0,True)
    Q=lambda n,p,m,off=.004,r_=.015,mi=False:B_.lay(n,p,'y',2.38,3.0,m,off,r_,mi)
    Q('tl',[(.42,.985),(.75,1.0),(1.0,1.07),(1.0,.90),(.80,.90),(.42,.945)],TAIL,.010,.015,True); Q('tb',stroke([(-.42,.968),(.42,.968)],.030),BRIGHT,.010,0); Q('tli',[(.62,.945),(.80,.925),(.80,.955),(.62,.968)],HOUSING,.014,.006,True)
    Q('gate',stroke([(-.74,1.12),(-.76,.66),(-.66,.58),(.66,.58),(.76,.66),(.74,1.12)],.007),BLACK,.002,0); Q('pl',[(-.26,.74),(.26,.74),(.26,.87),(-.26,.87)],TRIM,.004,.015); Q('val',[(-.72,.30),(.72,.30),(.66,.42),(-.66,.42)],BLACK,.004,.03); Q('rr',[(.74,.44),(.92,.46),(.92,.50),(.74,.48)],TAIL,.005,.01,True)
    S_=lambda n,p,m,off=.0015,r_=0:B_.lay(n,p,'x',.5,1.3,m,off,r_,True)
    for q in ([(-1.02,1.08),(-1.0,.80),(-.97,.34)],[(.34,1.10),(.34,.34)],[(1.41,1.12),(1.41,.98),(1.16,.72),(1.08,.34)],[(-.97,.34),(1.08,.34)]): S_('gap',stroke(q,.007),BLACK)
    S_('rail',stroke([(1.42,1.02),(2.35,1.045)],.014),BLACK,.003)
    for y0,y1 in ((.08,.27),(.42,.61)): S_('hdl',[(y0,.905),(y1,.910),(y1,.945),(y0,.940)],P,.030,.015)
    S_('mould',stroke([(-.98,.44),(1.05,.47)],.016),CHR,.006); B_.lay('skirt',[(-1.12,.20),(1.12,.20),(1.12,.27),(-1.12,.265)],'x',.5,1.3,TRIM,.004,.01,True)
    for s in (-1,1): box('rrail',s*.60-.015,s*.60+.015,-.05,2.0,1.705,1.735,BLACK,bev=.01)
    hexa('spoil',[(-.62,2.2,1.62),(.62,2.2,1.62),(.58,2.41,1.62),(-.58,2.41,1.62),(-.62,2.2,1.672),(.62,2.2,1.672),(.58,2.43,1.645),(-.58,2.43,1.645)],P,bev=.012); mirrors(.89,-.84,1.10,.20,.16,P,.08)
    for s in (-1,1):
        for (y,_),f in zip(AX,(True,False)): wheel(wh,s,y,f,r,.225,.875,.11,5,True)
    box('under',-.62,.62,-2.0,2.2,.19,.32,BLACK); return root,wh

# body name: builder, factory paint. Headlight spots are (x, y, z), mirrored left and right
CARS={'civic':(civic,'white'),'f150':(f150,'red'),'sienna':(sienna,'silver')}
LENGTH={'civic':4.64,'f150':5.89,'sienna':5.17}; HEADLIGHT={'civic':(.68,-2.10,.72),'f150':(.75,-2.74,.985),'sienna':(.68,-2.28,.82)}
def make_car(name,body,paint=None): return CARS[body][0](name)
