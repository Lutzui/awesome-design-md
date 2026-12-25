import bpy, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from mathutils import Vector
S = bpy.context.scene
# Lack, Kamera, Ziel, Brennweite der vier freigestellten Autos
LISTE=(('grigio',(-6.6,-4.2,1.35),(-.05,0,.52),50),('nero',(6.6,-4.4,1.5),(.05,0,.52),50),('bianco',(0,-9.5,1.1),(0,0,.52),62),('rosso',(-7.6,-2.2,1.2),(-.1,0,.52),52))
def reset():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def cycles(samples, w, h):
    S.render.engine='CYCLES'; c=S.cycles; c.samples=samples; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    c.max_bounces=8; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=100; S.render.use_persistent_data=True
def cam(loc, tgt, lens, dof=None, roll=0):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; c.lens=lens; c.clip_end=20000; c.sensor_width=36
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=(Vector(dof[0])-Vector(loc)).length; c.dof.aperture_fstop=dof[1]
    return o
def area(loc, tgt, sx, sy, p, col=(1,1,1), cam_vis=False):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=col
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam_vis; return o
def shot(path): S.render.filepath=path; bpy.ops.render.render(write_still=True)
def world(col, s):
    w=S.world or bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=s
def ausschnitt():
    """Schnelltest: AUSSCHNITT=x0,x1,y0,y1 (0..1, unten links) rendert nur diesen Teil"""
    if os.environ.get('AUSSCHNITT'):
        r=S.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['AUSSCHNITT'].split(','))
