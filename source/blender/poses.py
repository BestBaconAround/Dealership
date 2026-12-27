from scene import *
def lerp(a,b,t): return a+(b-a)*t
def ease(t): return t*t*(3-2*t)
def advance(t):   # hero -> nose to camera
    e=ease(t); look(**HERO); place(lerp(.55,.02,e),lerp(-.5,-4.15,e),lerp(-27,-2,ease(min(1,t*1.05))),22*math.sin(math.pi*min(1,t*1.15))*(1 if t<.87 else 0),lerp(0,520,e))
def dive(t):
    advance(1); e=ease(t)
    look((lerp(.35,.05,e),lerp(-9.3,-7.15,e),lerp(1.42,1.86,ease(min(1,t*1.4)))),(lerp(.35,.0,e),lerp(0,-5.0,e**.6),lerp(1.20,1.22,e)),lerp(42,38,e))
def pull(t):      # sunset reveal
    e=1-(1-t)**2.2; place(.55,-.5,-27)
    look((lerp(.55,.35,e),lerp(-6.0,-9.3,e),lerp(1.12,1.42,e)),(lerp(.62,.35,e),0,lerp(1.12,1.20,e)),lerp(38,42,e))
