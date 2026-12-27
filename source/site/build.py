import base64,glob,json,os,re,subprocess,shutil
from PIL import Image
R='/root/hexa/';F=R+'blender/f/';out=R+'site/public/'
b=lambda p:base64.b64encode(open(p,'rb').read()).decode(); src={}
def grade(i,n):
    if n=='sunset' or n[0]=='p':
        r,g,b_=i.split(); i=Image.merge('RGB',(r.point(lambda v:min(255,int(v*1.07))),g.point(lambda v:int(v*(.90+.10*v/255))),b_.point(lambda v:int(v*.95+4))))
    return i
T=R+'tween/'; shutil.rmtree(T,ignore_errors=True); N={}; files=[F+n+'.png' for n in('night','dirty','clean','sunset','swirl','gloss','blue')]
for k,pre,post in (('a','clean',None),('d','a22',None),('w',None,None),('p',None,'sunset')):
    fs=([F+pre+'.png'] if pre else [])+sorted(glob.glob(F+k+'[0-9][0-9].png'))+([F+post+'.png'] if post else []); d=T+k; os.makedirs(d+'/i')
    if k=='w': fs=fs[3:]
    if len(fs)<4: continue
    fs=[fs[0]]+fs+[fs[-1]]                       # pad: interpolation drops the ends
    for i,q in enumerate(fs): Image.open(q).convert('RGB').resize((1280,720),3).save(f'{d}/i/{i:03d}.png')
    subprocess.run(['ffmpeg','-v','error','-framerate','10','-i',d+'/i/%03d.png','-vf','minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none',d+'/o%03d.png'],check=True)
    o=sorted(glob.glob(d+'/o*.png'))[3:3*(len(fs)-2)+1]
    if k=='w':
        for q in sorted(glob.glob(F+'x[0-9][0-9].png'))[::-1]: c=d+'/'+os.path.basename(q); shutil.copy(q,c); o.insert(0,c)
    N[k]=len(o)
    for i,q in enumerate(o): os.rename(q,f'{T}{k}{i:02d}.png'); files.append(f'{T}{k}{i:02d}.png')
for p in files:
    n=os.path.basename(p)[:-4]; big=n in('night','dirty','clean','sunset','swirl','gloss','blue'); q=out+n+'.jpg'
    grade(Image.open(p).convert('RGB'),n).save(q,quality=88 if big else 82,subsampling=0 if big else 2,progressive=True); src[n]='data:image/jpeg;base64,'+b(q)
f=lambda pk,file,name,w,st='':f"@font-face{{font-family:'{name}';font-weight:{w};{st}src:url(data:font/woff2;base64,{b(R+'site/node_modules/@fontsource-variable/'+pk+'/files/'+file)}) format('woff2')}}\n"
import sys
fonts=f('archivo','archivo-latin-wdth-normal.woff2','Archivo Variable','100 900','font-stretch:62% 125%;')+f('inter','inter-latin-wght-normal.woff2','Inter Variable','100 900')+f('jetbrains-mono','jetbrains-mono-latin-wght-normal.woff2','JetBrains Mono Variable','100 800')
h=open(R+'site/index.src.html').read().replace('/*FONTS*/',fonts).replace('/*SRC*/{}',json.dumps(src)); h=re.sub(r'/\*N\*/\{.*?\}',json.dumps(N),h)
if 'clean' in src: h=h.replace('url(clean.jpg)','url('+src['clean']+')')
open(R+'site/hexa.html','w').write(h); print(len(src),'images',round(len(h)/1e6,2),'MB')
# web version: index.html plus an img/ folder, so pictures load one by one instead of inside a single large file
w=h.replace(json.dumps(src),json.dumps({n:f'img/{n}.jpg' for n in src}))
if 'clean' in src: w=w.replace('url('+src['clean']+')','url(img/clean.jpg)')
W=R+'site/web/'; shutil.rmtree(W,ignore_errors=True); os.makedirs(W+'img')
for n in src: shutil.copy(out+n+'.jpg',W+'img/')
open(W+'index.html','w').write(w)
