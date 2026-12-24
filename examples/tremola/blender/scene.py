import sys, os, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup import *
def load(): bpy.ops.wm.open_mainfile(filepath=HERE+'/car.blend')
def scene(): return bpy.context.scene
def tex(name, base, r0, r1, scale, bump, bscale, var=.3, stretch=(1,1,1), metal=0):
    m,N,L=nt(name); b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L.new(tc.outputs['Object'],mp.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.6; L.new(mp.outputs[0],n.inputs[0])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value,mr.inputs[2].default_value,mr.inputs[3].default_value,mr.inputs[4].default_value=.38,.62,r0,r1; L.new(n.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    c=N.new('ShaderNodeMapRange'); c.inputs[1].default_value,c.inputs[2].default_value,c.inputs[3].default_value,c.inputs[4].default_value=.3,.7,1-var,1+var; L.new(n.outputs[0],c.inputs[0])
    v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=base; L.new(c.outputs[0],v.inputs['Scale']); L.new(v.outputs[0],b.inputs['Base Color'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bscale; n2.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],n2.inputs[0])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def box(loc,size,mat,bev=0):
    o=rounded_box('b',loc,size,bev,) if bev else None
    if not o:
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=size
    o.data.materials.append(mat); return o
def emit(name,col,s,grad=None):
    m,N,L=nt(name); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s; L.new(e.outputs[0],N['Material Output'].inputs[0])
    if grad:   # Helligkeitsverlauf über Höhe
        g=N.new('ShaderNodeNewGeometry'); x=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],x.inputs[0]); r=N.new('ShaderNodeMapRange')
        r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[3].default_value,r.inputs[4].default_value=grad; L.new(x.outputs[2],r.inputs[0]); L.new(r.outputs[0],e.inputs[1])
    return m
def gallery(sky=2.2, strip=9, L0=-58, L1=70, step=4.2, road_wet=(.05,.42)):
    con=tex('Concrete',(.16,.155,.15),.55,.85,1.3,.35,60,.35,(1,1,.35))
    asp=tex('Asphalt',(.018,.018,.019),road_wet[0],road_wet[1],.55,.25,180,.4,(.35,1,1))
    box(((L0+L1)/2,0,-.05),(L1-L0,40,.1),asp)
    box(((L0+L1)/2,5.4,2.6),(L1-L0,.5,5.6),con)                                   # Bergwand
    box(((L0+L1)/2,.2,5.15),(L1-L0,11.4,.5),con)                                  # Decke
    box(((L0+L1)/2,-5.25,4.6),(L1-L0,.7,.8),con)                                  # Unterzug
    box(((L0+L1)/2,-5.25,.28),(L1-L0,.45,.56),con)                                # Brüstung
    x=L0+.0
    while x<L1:
        box((x,-5.25,2.4),(.62,.62,4.8),con,.03); box((x,.2,4.8),(.42,11,.35),con); x+=step
    wl=simple('Marking',(.42,.42,.40),.5)
    box(((L0+L1)/2,-3.55,.002),(L1-L0,.12,.004),wl); box(((L0+L1)/2,4.05,.002),(L1-L0,.12,.004),wl)
    led=emit('StripLED',(1,.93,.84),strip); 
    x=L0
    while x<L1: box((x+step/2,2.6,4.86),(2.6,.09,.05),led); x+=step
    # Himmel/Nebel ausserhalb + Bergkämme
    sk=emit('Sky',(.80,.90,1.0),1,(-2,26,sky,sky*.35)); 
    bpy.ops.mesh.primitive_plane_add(size=1,location=(L1/2,-70,10)); p=bpy.context.object; p.scale=(1800,70,1); p.rotation_euler=(math.pi/2,0,0); p.data.materials.append(sk)
    from mathutils import noise
    for k,(yy,h,c,c2) in enumerate(((-66,25,.62,.98),(-56,15,.36,.80),(-44,7.5,.13,.50))):
        pts=[]; n=4200
        for i in range(n+1):
            xx=-620+i/n*1300; q=xx/46+k*13.7; z=0; amp=1; tot=0
            for o_ in range(8):                      # Ridged-Noise = schroffe Grate
                r_=1-min(1,abs(noise.noise(Vector((q*2**o_*.8,k*5.1+o_,.3)))*1.5)); z+=amp*(r_ if o_<2 else r_*r_); tot+=amp; amp*=.44
            pts.append((xx,yy,h*(z/tot*1.75-.62)))
        V=pts+[(x_,y_,-6) for x_,y_,_ in pts]; F=[(i,i+1,n+2+i,n+1+i) for i in range(n)]
        o=mesh_obj('ridge',V,F,False); o.data.materials.append(emit(f'R{k}',(.80,.90,1.0),sky*c,(-3,h*.85,sky*c2,sky*c)))
    for e_ in (L1+.3,L0-.3): box((e_,0,2),(.5,12,8),emit('End',(.8,.9,1),sky*.55))
def setcol(key):
    col,met=PAINT[key]
    for n in ('Paint','PaintCabin'):
        N=bpy.data.materials[n].node_tree.nodes
        for x in N:
            if x.type=='MIX': x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*[c*.32 for c in col],1)
        N['Principled BSDF'].inputs['Metallic'].default_value=met
def view(look='AgX - Medium High Contrast', exp=0):
    s=bpy.context.scene; s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp

def studio(dark=True):
    if dark:
        fl=tex('Studio',(.012,.012,.0122),.20,.25,.8,.04,120,.08); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(fl); world((1,1,1),.004)
        area((0,0,4.2),(0,0,0),7.5,.8,360,(1,.97,.94)); area((0,4.6,2.6),(0,0,.7),8,.35,260,(.95,.97,1)); area((0,-5.2,1.9),(0,0,.5),7.5,.5,120,(1,.97,.94)); area((-6.5,0,1.6),(0,0,.6),.5,2.4,60); area((6.5,0,1.6),(0,0,.6),.5,2.4,60)
    else:
        fl=simple('White',(.80,.80,.80),.5); bpy.ops.mesh.primitive_plane_add(size=300); o=bpy.context.object; o.data.materials.append(fl); o.is_shadow_catcher=True; bpy.context.scene.render.film_transparent=True
        world((1,1,1),1); w=bpy.context.scene.world.node_tree; lp=w.nodes.new('ShaderNodeLightPath'); mr=w.nodes.new('ShaderNodeMapRange')
        mr.inputs[3].default_value,mr.inputs[4].default_value=.30,1.02; w.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); w.links.new(mr.outputs[0],w.nodes['Background'].inputs[1])
        area((0,0,5),(0,0,0),9,3.2,760); area((-2,-6.5,2.4),(0,0,.5),7,.7,130)
