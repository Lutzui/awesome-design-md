"""Alphamaske des Autos je Winkel (für alle Lacke gleich): deckendes Material, kein Boden, kein Licht
mask.py: Drehteller und freigestellte Autos | mask.py liste: nur die freigestellten"""
from scene import *
import setup as look
load(); s=look.S=bpy.context.scene
s.render.film_transparent=True; cam((0,-9.4,1.30),(0,0,.50),62); cycles(12,1280,640); s.cycles.use_denoising=False; s.cycles.max_bounces=0; world((0,0,0),0)
bpy.context.view_layer.material_override=simple('Deckend',(.5,.5,.5)); rig=bpy.data.objects.new('rig',None); bpy.context.collection.objects.link(rig); s.camera.parent=rig
for a in range(0,360,5) if 'liste' not in sys.argv else (): rig.rotation_euler=(0,0,-math.radians(a)); shot(f'{HERE}/turn/mask/{a:03d}.png')
s.render.resolution_y=1280*2//3
for i,(_,l,t,f) in enumerate(LISTE): cam(l,t,f); shot(f'{HERE}/out/m_{i}.png')
