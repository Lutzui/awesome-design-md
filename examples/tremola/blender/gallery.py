"""python gallery.py wide|tall|rear|wheel|lamp|tail BREITE SAMPLES [nacht]"""
import sys; from scene import *
import setup as look
load(); look.S=bpy.context.scene
mode=sys.argv[1]; w=int(sys.argv[2]); sp=int(sys.argv[3]); night=len(sys.argv)>4
gallery(sky=.15 if night else .74, strip=34 if night else 15, night=night); world((.4,.55,.8) if night else (.5,.6,.7),.006 if night else .03); view(exp=.55 if night else .30)
if night: setlamps(1.5)
k=.62 if night else 1; warm=(1,.88,.74) if night else (1,.96,.92)
# Führungslicht: lange schmale Softbox zeichnet Schulter und Schweller, kurze Kante auf Nase bzw. Heck
if mode in ('wide','tall','lamp','wheel'):
    area((-1.2,3.9,2.7),(-.2,.6,.6),6.5,.45,230*k,warm); area((-6.6,1.2,2.6),(-2.1,0,.6),2.6,.40,95*k,(.95,.97,1)); area((-5.2,3.6,.40),(-2.0,.6,.35),2.6,.30,26*k,warm); area((-7.2,-.6,.55),(-2.2,0,.35),2.2,.35,24*k,(.95,.97,1))
else:
    area((1.6,3.9,2.7),(.4,.6,.6),6.5,.45,230*k,warm); area((6.4,.6,2.9),(2.2,0,.7),2.6,.40,80*k,(.95,.97,1)); area((5.6,2.6,.35),(2.0,.4,.35),2.4,.30,26*k,warm)
if mode=='wide': cam((-6.7,3.05,.72),(.02,-.40,.66),33,((-2.0,.7,.6),6.3)); h=w*9//16
if mode=='tall': cam((-7.6,3.2,.74),(-.55,-.12,1.04),40,((-2.0,.7,.6),6.3)).data.shift_y=-.17; h=w*4//3
if mode=='rear': cam((6.3,3.0,.85),(.2,-.15,.78),40,((2.1,.6,.7),6.3)); h=w*9//16
if mode=='wheel': cam((-2.60,3.0,.60),(-1.28,.9,.47),62,((-1.42,.98,.4),4)); h=w*5//4
if mode=='lamp': cam((-4.55,1.65,.66),(-2.10,.52,.46),62,((-2.2,.62,.55),4)); h=w*5//4
if mode=='tail': cam((4.5,1.70,1.02),(2.08,.44,.72),54,((2.2,.55,.80),4)); h=w*5//4
for s in (1,-1):                                                                 # Lichtkegel auf dem nassen Asphalt
    l=bpy.data.lights.new('kegel','SPOT'); l.energy=900 if night else 110; l.spot_size=math.radians(80); l.spot_blend=1; l.shadow_soft_size=.08; l.color=(.90,.95,1)
    o=bpy.data.objects.new('kegel',l); bpy.context.collection.objects.link(o); o.location=(-2.52,s*.70,.50); o.rotation_euler=(Vector((-9,s*1.3,-.2))-o.location).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False
cycles(sp,w,h); t=time.time(); ausschnitt();  shot(f'{HERE}/out/h_{mode}{"_nacht" if night else ""}.png'); print('render',time.time()-t)
