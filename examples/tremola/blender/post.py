"""Renderings -> Web: Studio-Schwarz auf #181818, Schatten freistellen, WebP schreiben.
Je sechs Drehteller-Winkel liegen in einem Bild (2 Spalten x 3 Zeilen), das spart Anfragen."""
import sys, os
from PIL import Image
import numpy as np
SRC=os.path.dirname(os.path.abspath(__file__)); DST=sys.argv[1]; os.makedirs(DST+'/turn',exist_ok=True)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
rng=np.random.default_rng(1)
def photo(src,dst,q=84):
    im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32); h,w,_=im.shape
    x=np.linspace(-1,1,w)[None,:]; y=np.linspace(-1,1,h)[:,None]
    im*=(1-.16*np.clip(x*x+y*y-.55,0,1))[...,None]                       # leichte Vignette
    im+=rng.normal(0,1.5,(h,w,1))                                        # feines Filmkorn gegen Tonwertabrisse
    Image.fromarray(np.clip(im+.5,0,255).astype(np.uint8)).save(dst,quality=q,method=6)
for n,o in (('wide','hero'),('wide_nacht','hero-nacht'),('tall','hero-tall'),('tall_nacht','hero-tall-nacht'),('rear','rear'),('wheel','wheel'),('lamp','lamp'),('tail','tail')):
    p=f'{SRC}/out/h_{n}.png'
    if os.path.exists(p): photo(p,f'{DST}/{o}.webp',80)
C=24.; W,H=1280,640
x=np.linspace(0,1,W)[None,:]; y=np.linspace(0,1,H)[:,None]; floor=((1-ss(.35,1,np.hypot((x-.5)/.50,(y-.70)/.30)))*ss(.40,.62,y))[...,None]
def turn(k,a):
    im=np.asarray(Image.open(f'{SRC}/turn/{k}_{a:03d}.png').convert('RGB')).astype(np.float32)
    car=(np.asarray(Image.open(f'{SRC}/turn/mask/{a:03d}.png'))[...,3].astype(np.float32)/255)[...,None]
    bg=C+im*(1-C/255)*floor                                              # Boden läuft in die Seitenfarbe aus, Auto behält echtes Schwarz
    return np.clip(bg*(1-car)+im*car+.5,0,255).astype(np.uint8)
for k in ('rosso','grigio','bianco'):
    for s in range(12):
        if not all(os.path.exists(f'{SRC}/turn/{k}_{(s*6+i)*5:03d}.png') for i in range(6)): continue
        sheet=Image.new('RGB',(2*W,3*H))
        for i in range(6): sheet.paste(Image.fromarray(turn(k,(s*6+i)*5)),((i%2)*W,(i//2)*H))
        sheet.save(f'{DST}/turn/{k}-{s:02d}.webp',quality=80,method=6)
for i,o in enumerate(('granit','basalt','firn','passrot')):
    p=f'{SRC}/out/l_{i}.png'
    if not os.path.exists(p): continue
    im=np.asarray(Image.open(p)).astype(np.float32); h,w,_=im.shape; a=im[...,3]/255
    car=np.asarray(Image.open(f'{SRC}/out/m_{i}.png').resize((w,h),Image.LANCZOS))[...,3].astype(np.float32)/255
    x=np.linspace(0,1,w)[None,:]; schatten=np.maximum(a-car,0)*.55*ss(0,.16,x)*ss(0,.16,1-x)   # nur der Boden wird aufgehellt, Schwarz am Auto bleibt schwarz
    deck=(np.minimum(a,car)+schatten)[...,None]
    Image.fromarray((im[...,:3]*a[...,None]+247*(1-deck)+.5).clip(0,255).astype(np.uint8)).save(f'{DST}/car-{o}.webp',quality=86,method=6)
