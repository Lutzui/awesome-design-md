import sys; from scene import *
import setup as look
load(); s=look.S=bpy.context.scene
# Alphamaske des Autos je Winkel (für alle Lacke gleich): kein Boden, kein Licht
s.render.film_transparent=True; cam((0,-9.2,1.35),(0,0,.52),62); cycles(8,1200,600); s.cycles.use_denoising=False; s.cycles.max_bounces=0; world((0,0,0),0)
for a in range(0,360,10):
    bpy.data.objects['CAR'].rotation_euler=(0,0,math.radians(a)); shot(f'{HERE}/turn/mask/{a:03d}.png')
