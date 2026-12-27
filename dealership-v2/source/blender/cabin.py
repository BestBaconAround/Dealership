"""One car interior, seen from inside with the lot through the windows. Driver sits at +X, facing -Y."""
from lot import *
from lot import B, R
def cabin(name,paint,hide,trim,glow,at=(0,0),rot=0,captains=False):
    """hide = seat colour, trim = dash inlay colour, glow = ambient light colour, captains = two separate seats in the second row"""
    root=bpy.data.objects.new(name,None); COL.objects.link(root); root.location=(*at,0); root.rotation_euler=(0,0,R(rot)); P=PAINTS[paint]
    LE=mat(name+'-hide',hide,.40,0,.12); nt=LE.node_tree; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.004; tc=nt.nodes.new('ShaderNodeTexCoord'); link(nt,noise(nt,190,2,tc.outputs['Object']),bp.inputs['Height']); link(nt,bp.outputs[0],B(LE).inputs['Normal'])
    SOFT=mat(name+'-soft',(.016,.016,.018),.55); IN=mat(name+'-trim',trim,.30,0,.6); AL=mat('alu',(.55,.55,.57),.28,1); PIANO=mat('piano',(.004,.004,.005),.06,0,1); HEAD=mat('head',(.10,.095,.09),.9)
    AMB_=mat(name+'-amb',(0,0,0),.5,emit=glow,es=7); SCR=mat('screen',(0,0,0),.1,emit=(.02,.07,.15),es=.8); HI=mat('hi',(0,0,0),.4,emit=(.75,.88,1),es=3.2); RED=mat('red',(0,0,0),.4,emit=(1,.12,.04),es=5); STI=mat(name+'-stitch',tuple(min(1,x*3+.12) for x in hide),.7)
    def b(n,*a,**k): return box(n,*a,par=root,**k)
    def pr(n,pts,x0,x1,m,**k): return prism(n,pts,x0,x1,m,par=root,**k)
    # shell: floor, roof, pillars, lower doors
    b('floor',-.78,.78,-1.0,1.95,.50,.56,SOFT); b('roof',-.76,.76,-.20,1.95,1.865,1.93,HEAD,bev=.02); b('back',-.80,.80,1.86,1.95,.56,1.28,SOFT)
    b('hood',-.62,.62,-2.05,-.72,1.10,1.225,P,bev=.03); 
    for s in (-1,1): b('pod',s*.655,s*.80,-1.98,-1.72,1.12,1.20,AMB,bev=.02) if s>0 else b('pod',-.80,-.655,-1.98,-1.72,1.12,1.20,AMB,bev=.02)
    pr('header',[(-.27,1.84),(-.16,1.80),(-.10,1.88),(-.24,1.90)],-.74,.74,HEAD,bev=.01)
    for s in (-1,1):
        def q(n,pts,m,**k): return hexa(n,pts,m,par=root,**k)
        def pil(y0,y1,yt0,yt1,m=HEAD): q('pillar',[(s*.77,y0,1.18),(s*.85,y0,1.18),(s*.85,y1,1.18),(s*.77,y1,1.18),(s*.69,yt0,1.88),(s*.77,yt0,1.88),(s*.77,yt1,1.88),(s*.69,yt1,1.88)],m,bev=.018)
        pil(-.66,-.55,-.26,-.16); pil(.46,.58,.46,.58); pil(1.36,1.46,1.34,1.44); pil(1.84,1.95,1.80,1.92)
        xs=sorted((s*.74,s*.86)); b('door',*xs,-.70,1.95,.56,1.20,SOFT,bev=.02)
        for y0,y1 in ((-.52,.44),(.60,1.34)):
            xs=sorted((s*.715,s*.75)); b('card',*xs,y0,y1,.92,1.13,LE,bev=.016,seg=4); b('inlay',*sorted((s*.722,s*.75)),y0,y1,1.143,1.185,IN,bev=.006); b('line',*sorted((s*.728,s*.75)),y0,y1,1.133,1.139,AMB_)
            b('rest',*sorted((s*.60,s*.75)),y0+.16,y1-.08,.86,.92,LE,bev=.026,seg=4); b('pull',*sorted((s*.69,s*.72)),y0+.10,y0+.28,1.02,1.05,AL,bev=.010)
            lathe('spk',[(.0001,-.006),(.075,-.006),(.075,.006),(.0001,.006)],AL,par=root,n=40,loc=(s*.735,y0+.16,.72))
    # dashboard
    pr('dash',[(-.70,.86),(-.70,1.20),(-.50,1.225),(-.34,1.185),(-.30,1.12),(-.33,.98),(-.42,.86)],-.75,.75,SOFT,bev=.022,seg=4)
    pr('inlay',[(-.325,1.02),(-.292,1.10),(-.33,1.13),(-.35,1.02)],-.735,.735,IN,bev=.005); pr('line',[(-.312,1.112),(-.297,1.112),(-.297,1.118),(-.312,1.118)],-.735,.735,AMB_)
    pr('lower',[(-.40,.74),(-.345,.99),(-.45,.99),(-.50,.74)],-.74,.74,LE,bev=.02)
    for x in (-.62,-.20,.13,.66):
        lathe('vent',[(.052,-.30),(.052,-.285),(.043,-.281),(.041,-.30)],AL,axis='Y',par=root,n=48,loc=(x,.012,1.062)); lathe('ventb',[(.0001,-.30),(.042,-.30),(.042,-.292),(.0001,-.292)],PIANO,axis='Y',par=root,loc=(x,.012,1.062))
        for a in (-.018,0,.018): b('fin',x-.038,x+.038,-.284,-.276,1.062+a-.002,1.062+a+.002,AL)
        b('fv',x-.003,x+.003,-.282,-.272,1.026,1.098,AL)
    # centre screen with a simple map, climate knobs
    b('scr',-.215,.145,-.345,-.325,1.135,1.345,PIANO,bev=.012); b('scrf',-.203,.133,-.3252,-.3235,1.148,1.333,SCR,bev=.0004)
    q_=random.Random(3)
    for i in range(9): z=1.155+q_.random()*.165; b('road',-.20,.03,-.3234,-.3228,z,z+.0016,HI) if i<4 else None
    for x in (-.17,-.10,-.045,.0): b('road2',x,x+.0018,-.3234,-.3228,1.15,1.33,HI)
    b('route',-.10,-.095,-.3230,-.3222,1.15,1.262,AMB_); b('route',-.10,.0,-.3230,-.3222,1.258,1.263,AMB_)
    for i in range(4): b('tile',.05,.12,-.3234,-.3226,1.158+i*.043,1.158+i*.043+.032,mat('tile',(0,0,0),.4,emit=(.06,.18,.36),es=1),bev=.0002)
    b('climate',-.19,.12,-.33,-.285,.945,1.005,PIANO,bev=.008)
    for x in (-.14,.07): lathe('knob',[(.027,-.29),(.027,-.258),(.022,-.252),(.0001,-.252)],AL,axis='Y',par=root,n=48,loc=(x,0,.975))
    for i in range(4): b('btn',-.092+i*.034,-.066+i*.034,-.286,-.281,.965,.985,HI if i==1 else AL,bev=.002)
    # driver binnacle
    dx=.37; b('bin',dx-.19,dx+.19,-.44,-.335,1.13,1.30,PIANO,bev=.03,seg=4); b('hoodb',dx-.20,dx+.20,-.46,-.31,1.285,1.312,SOFT,bev=.012)
    for s in (-1,1):
        x=dx+s*.088; ring=lambda r0,r1,m,y: lathe('ring',[(r0,y),(r1,y),(r1,y+.002),(r0,y+.002)],m,axis='Y',par=root,n=64,loc=(x,0,1.213),cap=False)
        ring(.058,.061,HI,-.334); ring(.040,.0412,AMB_,-.334)
        for i in range(25):
            a=R(-220+i*260/24); r0=.046 if i%3==0 else .051; c_,s_=math.cos(a),math.sin(a); w=.0010
            q('tick',[(x+r*c_-t*w*s_,y,1.213-r*s_-t*w*c_) for y in (-.3335,-.3325) for r,t in ((r0,-1),(.057,-1),(.057,1),(r0,1))],RED if i>19 else HI,smooth=False)
        a=R(-160 if s<0 else -190); q('needle',[(x+r*math.cos(a)-t*.0016*math.sin(a),y,1.213-r*math.sin(a)-t*.0016*math.cos(a)) for y in (-.3325,-.3310) for r,t in ((.004,-1),(.050,-1),(.050,1),(.004,1))],RED,smooth=False)
    b('gear',dx-.012,dx+.012,-.334,-.3325,1.195,1.225,HI)
    # steering wheel
    e=bpy.data.objects.new('wheel',None); COL.objects.link(e); e.parent=root; e.location=(dx,-.135,1.135); e.rotation_euler=(R(-24),0,0)
    def torus(n,R0,r,m,par,sx=1,sz=1):
        bm=bmesh.new(); g=[[bm.verts.new(((R0+r*math.cos(v))*math.cos(u)*sx,r*math.sin(v),(R0+r*math.cos(v))*math.sin(u)*sz)) for v in [2*math.pi*j/16 for j in range(16)]] for u in [2*math.pi*i/96 for i in range(96)]]
        for i in range(96):
            for j in range(16): bm.faces.new([g[i][j],g[(i+1)%96][j],g[(i+1)%96][(j+1)%16],g[i][(j+1)%16]])
        return obj(n,bm,m,par=par)
    torus('rim',.180,.0165,LE,e); torus('stitch',.1645,.0017,STI,e)
    lathe('hub',[(.0001,.030),(.066,.028),(.074,.012),(.070,-.02),(.0001,-.02)],SOFT,axis='Y',par=e,n=64); lathe('badge',[(.0001,.036),(.024,.035),(.026,.029),(.0001,.029)],AL,axis='Y',par=e,n=48)
    box('mark',-.010,.010,.035,.0385,-.010,.010,PIANO,par=e,bev=.002)
    for s in (-1,1): hexa('spoke',[(s*.05,-.012,-.020),(s*.172,-.008,-.012),(s*.172,.008,-.012),(s*.05,.024,-.020),(s*.05,-.012,.026),(s*.172,-.008,.018),(s*.172,.008,.018),(s*.05,.024,.026)],PIANO,par=e,bev=.006); [box('sb',s*.09+k*.018-.006,s*.09+k*.018+.006,.018,.0245,-.004,.012,AL,par=e,bev=.002) for k in (-1,0,1)]
    for s in (-1,1): hexa('spokel',[(s*.012,-.008,-.172),(s*.030,-.008,-.170),(s*.030,.008,-.170),(s*.012,.008,-.172),(s*.012,-.010,-.05),(s*.045,-.010,-.05),(s*.045,.020,-.05),(s*.012,.020,-.05)],AL,par=e,bev=.004)
    lathe('col',[(.0001,-.22),(.045,-.22),(.045,-.01),(.0001,-.01)],SOFT,axis='Y',par=e,n=32)
    for s in (-1,1): hexa('stalk',[(s*.05,-.045,.006),(s*.155,-.04,.026),(s*.155,-.03,.026),(s*.05,-.03,.006),(s*.05,-.045,.020),(s*.155,-.04,.036),(s*.155,-.03,.036),(s*.05,-.03,.020)],SOFT,par=e,bev=.004)
    # console
    pr('tunnel',[(-.42,.56),(-.42,.90),(-.30,.90),(.02,.80),(.62,.80),(.66,.56)],-.135,.135,SOFT,bev=.02); pr('tuni',[(-.315,.902),(-.30,.912),(.02,.812),(.18,.812),(.18,.802),(.02,.802)],-.115,.115,IN,bev=.004)
    lathe('gs',[(.0001,.80),(.034,.80),(.026,.835),(.013,.85),(.013,.905),(.028,.918),(.031,.945),(.024,.968),(.0001,.972)],LE,axis='Z',par=root,n=40,loc=(.035,-.10,0)); lathe('gsr',[(.036,.835),(.040,.835),(.040,.845),(.036,.845)],AL,axis='Z',par=root,n=40,loc=(.035,-.10,0),cap=False)
    for y in (.06,.145): lathe('cup',[(.036,.814),(.042,.814),(.042,.820),(.036,.820),(.034,.75),(.0001,.75)],AL,axis='Z',par=root,n=40,loc=(-.05,y,0),cap=False)
    b('arm',-.115,.115,.22,.62,.80,.885,LE,bev=.032,seg=5)
    for s in (-1,1): lathe('hnd',[(.0001,-.10),(.013,-.10),(.013,.10),(.0001,.10)],AL,axis='X',par=root,n=20,loc=(-.45,-.27,1.155)) if s>0 else None
    # seats: base and back made of soft vertical channels
    def seat(x,y,w,lean,back=.62,n=6,head=True):
        e=bpy.data.objects.new('seat',None); COL.objects.link(e); e.parent=root; e.location=(x,y,.56)
        bk=bpy.data.objects.new('bk',None); COL.objects.link(bk); bk.parent=e; bk.location=(0,.24,.27); bk.rotation_euler=(R(-lean),0,0)
        box('base',-w/2,w/2,-.27,.27,.0,.20,SOFT,par=e,bev=.03); c=w-.14
        for i in range(n):
            a=-c/2+c*i/n; box('ch',a+.001,a+c/n-.001,-.29,.22,.16,.285,LE,par=e,bev=.026,seg=5); box('cb',a+.001,a+c/n-.001,-.085,.03,.04,back-.07,LE,par=bk,bev=.026,seg=5)
        for s in (-1,1):
            hexa('bol',[(s*(c/2),-.29,.14),(s*(w/2+.01),-.27,.14),(s*(w/2+.01),.24,.14),(s*(c/2),.24,.14),(s*(c/2+.012),-.28,.30),(s*(w/2-.012),-.26,.325),(s*(w/2-.012),.24,.325),(s*(c/2+.012),.24,.30)],LE,par=e,bev=.026,seg=5)
            hexa('bob',[(s*(c/2),-.10,.02),(s*(w/2+.01),-.14,.02),(s*(w/2+.01),.05,.02),(s*(c/2),.05,.02),(s*(c/2-.01),-.09,back-.05),(s*(w/2-.05),-.10,back-.05),(s*(w/2-.05),.04,back-.05),(s*(c/2-.01),.04,back-.05)],LE,par=bk,bev=.028,seg=5)
        box('top',-c/2-.02,c/2+.02,-.088,.045,back-.10,back,LE,par=bk,bev=.034,seg=5); box('shell',-w/2+.03,w/2-.03,.02,.075,.0,back-.02,SOFT,par=bk,bev=.03)
        if head:
            box('hr',-.125,.125,-.075,.045,back+.05,back+.225,LE,par=bk,bev=.045,seg=6)
            for s in (-1,1): lathe('hp',[(.0001,back-.02),(.006,back-.02),(.006,back+.07),(.0001,back+.07)],AL,axis='Z',par=bk,n=12,loc=(s*.05,-.01,0))
    for s in (-1,1): seat(s*.40,.50,.54,14); seat(s*.40,1.44,.60,16,.64)
    if captains: [b('rarm',*sorted((s*.10,s*.15)),1.16,1.56,.88,.95,LE,bev=.024,seg=5) for s in (-1,1)]
    else: seat(0,1.47,.24,14,.58,2,False); b('rarm',-.105,.105,1.12,1.50,.90,.965,LE,bev=.026,seg=5)
    b('mirror',-.11,.11,-.225,-.205,1.735,1.795,PIANO,bev=.016); b('ms',-.008,.008,-.22,-.21,1.79,1.86,SOFT)
    for nm,loc,to,e_,c_,sx,sy in (('dome',(0,.75,1.85),(0,0,-1),5,(1,.86,.70),.5,.9),('dashl',(0,.15,1.80),(0,-1,-1.1),4,(1,.88,.74),1.0,.2)):
        o=light('AREA',nm,loc,to,e_,c_,shape='RECTANGLE',size=sx,size_y=sy); o.parent=root; o.visible_glossy=False
    return root
