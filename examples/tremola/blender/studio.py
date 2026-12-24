import sys; from scene import *
import setup as look
load(); look.S=bpy.context.scene
# studio.py turn key w sp a0 a1 step | list w sp
if sys.argv[1]=='turn':
    _,_,key,w,sp,a0,a1,st=sys.argv; w,sp=int(w),int(sp)
    studio(True); setcol(key); view(exp=.35); c=cam((0,-9.4,1.30),(0,0,.50),62); cycles(sp,w,w//2)
    # Kamera, Licht und Boden kreisen gemeinsam um das stehende Auto: spart den Neuaufbau der Geometrie
    rig=bpy.data.objects.new('rig',None); bpy.context.collection.objects.link(rig)
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT','CAMERA'): o.parent=rig
    for a in range(int(a0),int(a1),int(st)):
        rig.rotation_euler=(0,0,-math.radians(a)); shot(f'{HERE}/turn/{key}_{a:03d}.png')
else:
    w,sp=int(sys.argv[2]),int(sys.argv[3]); studio(False); view('AgX - Medium High Contrast',.25); cycles(sp,w,w*2//3)
    os.makedirs(HERE+'/out',exist_ok=True)
    for i,(k,l,t,f) in enumerate((('grigio',(-6.6,-4.2,1.35),(-.05,0,.52),50),('nero',(6.6,-4.4,1.5),(.05,0,.52),50),('bianco',(0,-9.5,1.1),(0,0,.52),62),('rosso',(-7.6,-2.2,1.2),(-.1,0,.52),52))):
        if len(sys.argv)>4 and str(i) not in sys.argv[4]: continue
        setcol(k); cam(l,t,f); shot(f'{HERE}/out/l_{i}.png')
