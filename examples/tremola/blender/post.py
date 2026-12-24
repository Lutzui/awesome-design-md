"""Renderings -> Web: Studio-Schwarz auf #181818 heben, Schatten freistellen, WebP schreiben."""
import sys, os, glob
from PIL import Image, ImageFilter
import numpy as np
SRC=os.path.dirname(os.path.abspath(__file__)); DST=sys.argv[1]; os.makedirs(DST+'/turn',exist_ok=True)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for n,o in (('wide','hero'),('tall','hero-tall'),('rear','rear'),('wheel','wheel'),('lamp','lamp'),('tail','tail')):
    p=f'{SRC}/out/h_{n}.png'
    if os.path.exists(p): Image.open(p).convert('RGB').save(f'{DST}/{o}.webp',quality=84,method=6)
C=24
for p in sorted(glob.glob(SRC+'/turn/*_*.png')):
    k,a=os.path.basename(p)[:-4].split('_'); o=f'{DST}/turn/{k}-{a}.webp'
    if os.path.exists(o): continue
    im=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); h,w,_=im.shape
    im=C+im*(1-C/255)                                       # Schwarz = Canvas-Token #181818
    x=np.linspace(0,1,w)[None,:]; y=np.linspace(0,1,h)[:,None]
    # Boden läuft elliptisch in die Seitenfarbe aus, das Auto selbst bleibt über seine Maske unberührt
    floor=(1-ss(.35,1,np.hypot((x-.5)/.50,(y-.70)/.30)))*ss(.40,.62,y)
    car=np.asarray(Image.open(f'{SRC}/turn/mask/{a}.png'))[...,3].astype(np.float32)/255
    m=np.maximum(floor,car)
    im=C+(im-C)*m[...,None]
    Image.fromarray(np.clip(im+.5,0,255).astype(np.uint8)).save(o,quality=80,method=6)
for i,o in enumerate(('granit','basalt','firn','passrot')):
    p=f'{SRC}/out/l_{i}.png'
    if not os.path.exists(p): continue
    im=np.asarray(Image.open(p)).astype(np.float32); h,w,_=im.shape; a=im[...,3]/255
    x=np.linspace(0,1,w)[None,:]; sh=(im[...,:3].max(-1)<6); a=np.where(sh,a*.72*ss(0,.12,x)*ss(0,.12,1-x),a)[...,None]
    Image.fromarray((im[...,:3]*a+247*(1-a)+.5).clip(0,255).astype(np.uint8)).save(f'{DST}/car-{o}.webp',quality=86,method=6)
