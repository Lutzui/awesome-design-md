import sys; from scene import *
import setup as look
load(); look.S=bpy.context.scene
mode=sys.argv[1]; w=int(sys.argv[2]); sp=int(sys.argv[3])
gallery(sky=1.15, strip=16); world((.5,.6,.7),.03); view(exp=.35)
# Führungslicht auf der Kameraseite: lange Softbox zeichnet Schulter- und Schwellerlinie
if mode in('wide','tall'):
    area((-1.2,3.9,2.7),(-.2,.6,.6),6.5,.55,230,(1,.96,.92)); area((-6.6,1.2,2.6),(-2.1,0,.6),2.6,.5,95,(.95,.97,1)); area((-4.2,3.6,.35),(-1.2,.8,.4),2.4,.35,16,(1,.95,.9))
else:
    area((1.6,3.9,2.7),(.4,.6,.6),6.5,.55,230,(1,.96,.92)); area((6.4,.6,2.9),(2.2,0,.7),2.6,.5,80,(.95,.97,1)); area((4.2,3.4,.35),(1.4,.8,.4),2.4,.35,14,(1,.95,.9))
if mode=='wide': cam((-6.7,3.05,.74),(.02,-.40,.70),33,((-2.0,.7,.6),6.3)); h=w*9//16
if mode=='tall': cam((-7.6,3.2,.76),(-.55,-.12,1.08),40,((-2.0,.7,.6),6.3)).data.shift_y=-.17; h=w*4//3
if mode=='rear': cam((6.3,3.0,.85),(.2,-.15,.80),40,((2.1,.6,.7),6.3)); h=w*9//16
if mode=='wheel': cam((-2.55,3.0,.62),(-1.30,.9,.50),62,((-1.42,.98,.4),4)); h=w*5//4
if mode=='lamp': cam((-4.1,1.95,.78),(-2.02,.62,.60),58,((-2.1,.62,.62),4)); h=w*5//4
if mode=='tail': cam((4.3,1.75,1.12),(2.05,.42,.80),50,((2.2,.55,.84),4)); h=w*5//4
cycles(sp,w,h); t=time.time(); shot(f'{HERE}/out/h_{mode}.png'); print('render',time.time()-t)
