"""Turn Blender frames into the site's images: python3 build_images.py FRAMES_DIR
Stills and stock photos are converted to WebP. Film sequences get in-between frames first, so scrolling is smooth."""
import glob,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
SRC=sys.argv[1]; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','img'); os.makedirs(OUT,exist_ok=True)
def webp(j):
    p,n,q=j; Image.open(p).convert('RGB').save(f'{OUT}/{n}.webp',quality=q,method=4)
jobs=[(p,os.path.basename(p)[:-4],86) for n in ('night','day-*','lineup','stock-*') for p in glob.glob(f'{SRC}/{n}.png')]
T=tempfile.mkdtemp()
# sequence, first key frame, last key frame, frames per key (keep SEQ and STEP in js/film.js in step)
for k,pre,post,step in (('a','day-forest',None,3),('o','a20',None,2),('l',None,'lineup',3)):
    keys=([f'{SRC}/{pre}.png'] if pre else [])+sorted(glob.glob(f'{SRC}/{k}[0-9][0-9].png'))+([f'{SRC}/{post}.png'] if post else [])
    if len(keys)<4 or not all(map(os.path.exists,keys)): print('skipping',k); continue
    d=f'{T}/{k}'; os.makedirs(d); keys=[keys[0],*keys,keys[-1]]       # pad: interpolation drops the ends
    for i,p in enumerate(keys): Image.open(p).convert('RGB').resize((1280,720),Image.LANCZOS).save(f'{d}/k{i:03d}.png')
    subprocess.run(['ffmpeg','-v','error','-framerate','10','-i',f'{d}/k%03d.png','-vf',f'minterpolate=fps={10*step}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none',f'{d}/o%03d.png'],check=True)
    o=sorted(glob.glob(d+'/o*.png'))[step:step*(len(keys)-2)+1]; print(k,len(o),'frames')
    jobs+=[(p,f'{k}{i:02d}',78) for i,p in enumerate(o)]
with ThreadPoolExecutor(os.cpu_count()) as ex: list(ex.map(webp,jobs))
print(len(jobs),'images')
