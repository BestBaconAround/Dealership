"""Turn Blender frames into the site's images: python3 build_images.py FRAMES_DIR
Adds in-between frames to the film, then a soft glow and a colour grade to everything but the race cut-outs."""
import glob,os,subprocess,sys,tempfile
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageChops,ImageEnhance,ImageFilter
SRC=sys.argv[1] if len(sys.argv)>1 else "."; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','img')
SHOTS={'a':2,'b':3,'i':4,'c':3,'j':4,'d':3,'k':4}      # frames per key; the totals are SEQ in js/film.js
boxes=[Image.open(p).getbbox() for p in glob.glob(f'{SRC}/race-*.png')]; ROWS=(min(q[1] for q in boxes),max(q[3] for q in boxes)) if boxes else None   # same rows for all, so sizes stay true to each other
def grade(im):
    w,h=im.size; s=im.resize((w//4,h//4),Image.BILINEAR); hot=s.point([0 if v<176 else min(255,int((v-176)*2.4)) for v in range(256)]*3)
    glow=ImageChops.add(hot.filter(ImageFilter.GaussianBlur(w/420)),hot.filter(ImageFilter.GaussianBlur(w/90)),2.1); im=ImageChops.screen(im,glow.resize((w,h),Image.BICUBIC))
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.14)).enhance(1.04)
def save(j):
    p,n,q=j; im=Image.open(p)
    if n.startswith('race'): x0,_,x1,_=im.getbbox(); im=im.crop((x0,ROWS[0],x1,ROWS[1]))
    else: im=grade(im.convert('RGB'))
    im.save(f'{OUT}/{n}.webp',quality=q,method=4)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); jobs=[(p,os.path.basename(p)[:-4],82) for k in ('stock','race') for p in glob.glob(f'{SRC}/{k}-*.png')]; T=tempfile.mkdtemp()
    for k,step in SHOTS.items():
        keys=sorted(glob.glob(f'{SRC}/{k}[0-9][0-9].png'))
        if len(keys)<4: print('skipping',k); continue
        d=f'{T}/{k}'; os.makedirs(d); n=len(keys)
        for i,p in enumerate([keys[0],*keys,keys[-1]]): Image.open(p).convert('RGB').save(f'{d}/k{i:03d}.png')       # pad: interpolation drops the ends
        subprocess.run(['ffmpeg','-v','error','-framerate','10','-i',f'{d}/k%03d.png','-vf',f'minterpolate=fps={10*step}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none',f'{d}/o%03d.png'],check=True)
        o=sorted(glob.glob(d+'/o*.png'))[step:step*n+1]; print(k,len(o),'frames'); true=lambda i,p: f'{SRC}/{k}x{i:02d}.png' if os.path.exists(f'{SRC}/{k}x{i:02d}.png') else p      # a rendered in-between beats a made-up one
        jobs+=[(true(i,p),f'{k}{i:02d}',76) for i,p in enumerate(o)]
    with ProcessPoolExecutor() as ex: list(ex.map(save,jobs))
    print(len(jobs),'images')
