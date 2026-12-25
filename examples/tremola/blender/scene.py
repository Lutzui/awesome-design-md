import sys, os, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup import *
def load(): bpy.ops.wm.open_mainfile(filepath=HERE+'/car.blend')
def scene(): return bpy.context.scene
def node(N, typ, **kw):
    n=N.new(typ)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def tex(name, base, r0, r1, scale, bump, bscale, var=.3, stretch=(1,1,1), boards=0, sharp=(.38,.62)):
    """Rauer Baustoff: Rauheits- und Farbvariation, Feinbump, optional Schalungsbretter mit Höhe `boards`"""
    m,N,L=nt(name); b=N['Principled BSDF']; geo=N.new('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L.new(pos,mp.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; L.new(mp.outputs[0],n.inputs[0])
    def rng(src,a,b_,c,d): q=N.new('ShaderNodeMapRange'); [setattr(q.inputs[k+1],'default_value',v) for k,v in enumerate((a,b_,c,d))]; L.new(src,q.inputs[0]); return q.outputs[0]
    L.new(rng(n.outputs[0],*sharp,r0,r1),b.inputs['Roughness']); tone=rng(n.outputs[0],.3,.7,1-var,1+var)
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bscale; n2.inputs['Detail'].default_value=6; L.new(pos,n2.inputs[0]); height=math_(N,L,'MULTIPLY',n2.outputs[0],.35)
    if boards:
        s=N.new('ShaderNodeSeparateXYZ'); L.new(pos,s.inputs[0]); q=math_(N,L,'DIVIDE',s.outputs[2],boards); fr=math_(N,L,'FRACT',q,None); fl=math_(N,L,'FLOOR',q,None)
        w=N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='1D'; L.new(fl,w.inputs['W']); tone=math_(N,L,'MULTIPLY',tone,rng(w.outputs[0],0,1,.80,1.16))
        joint=rng(math_(N,L,'MINIMUM',fr,math_(N,L,'SUBTRACT',1,fr)),0,.045,0,1); tone=math_(N,L,'MULTIPLY',tone,rng(joint,0,1,.55,1))
        gr=N.new('ShaderNodeTexNoise'); gm=N.new('ShaderNodeMapping'); gm.inputs['Scale'].default_value=(1.2,1.2,46); L.new(pos,gm.inputs[0]); L.new(gm.outputs[0],gr.inputs[0]); gr.inputs['Detail'].default_value=5
        height=math_(N,L,'ADD',math_(N,L,'ADD',height,math_(N,L,'MULTIPLY',joint,.9)),math_(N,L,'MULTIPLY',gr.outputs[0],.5)); tone=math_(N,L,'MULTIPLY',tone,rng(gr.outputs[0],.3,.7,.90,1.08))
    v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=base; L.new(tone,v.inputs['Scale']); L.new(v.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.008; L.new(height,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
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
def terrain(sky, night):
    """Gebirge als echtes Höhenfeld mit Schnee, Seitenlicht und Dunst. Leuchtet selbst, beleuchtet die Szene nicht."""
    from mathutils import noise
    nx,ny=900,260; V=[]
    for j in range(ny):
        v=j/(ny-1); y=-70-1150*v**1.5
        for i in range(nx):
            x=-900+i/(nx-1)*1900; k=1+.0004*abs(y); p=Vector((x/230,y/230,4.7)); z=0; amp=1; w=1
            for o_ in range(9):
                r_=1-abs(noise.noise(p*(2**o_)+Vector((o_*3.1,o_*1.7,0)))*1.55); r_=max(0,r_)**1.6*w; w=min(1,r_*1.7); z+=amp*r_; amp*=.49
            rise=min(1,max(0,(-y-70)/620))**1.15
            V.append((x*k,y,-46+z*128*rise+18*noise.noise(Vector((x/90,y/90,1)))))
    F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    o=mesh_obj('Gebirge',V,F); recalc(o)
    if o.data.polygons[0].normal.z<0: o.data.flip_normals()
    m,N,L=nt('Fels'); geo=N.new('ShaderNodeNewGeometry'); nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=.075; nn.inputs['Detail'].default_value=11; nn.inputs['Roughness'].default_value=.60; gm=N.new('ShaderNodeMapping'); gm.inputs['Scale'].default_value=(1,1,.22); L.new(geo.outputs['Position'],gm.inputs[0]); L.new(gm.outputs[0],nn.inputs[0])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.85; bp.inputs['Distance'].default_value=7; L.new(nn.outputs[0],bp.inputs['Height'])
    def rng(src,a,b,c,d): q=N.new('ShaderNodeMapRange'); [setattr(q.inputs[k+1],'default_value',v) for k,v in enumerate((a,b,c,d))]; L.new(src,q.inputs[0]); return q.outputs[0]
    def dot(vec): d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(bp.outputs[0],d.inputs[0]); d.inputs[1].default_value=Vector(vec).normalized(); return d.outputs['Value']
    pz=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],pz.inputs[0])
    snow=rng(math_(N,L,'ADD',dot((0,0,1)),math_(N,L,'ADD',rng(pz.outputs[2],-30,130,-.26,.10),rng(nn.outputs[0],.32,.68,-.22,.22))),.56,.66,0,1)
    def rgb(f,a,b): q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.inputs[6].default_value=(*a,1); q.inputs[7].default_value=(*b,1); L.new(f,q.inputs[0]); return q
    alb=rgb(snow,(.030,.032,.038),(.80,.84,.90))
    lit=rgb(rng(dot((-.75,.45,.42)),.05,.85,0,1),(.20,.27,.42),(1.45,1.12,.88)); mul=N.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1; L.new(alb.outputs[2],mul.inputs[6]); L.new(lit.outputs[2],mul.inputs[7])
    cd=N.new('ShaderNodeCameraData'); far=math_(N,L,'SUBTRACT',1,math_(N,L,'EXPONENT',math_(N,L,'DIVIDE',cd.outputs['View Distance'],-2100.),None)); low=rng(pz.outputs[2],-46,10,.50,0)
    haze=math_(N,L,'MINIMUM',1,math_(N,L,'ADD',far,low)); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(haze,mx.inputs[0]); L.new(mul.outputs[2],mx.inputs[6]); mx.inputs[7].default_value=(.66,.69,.75,1)
    e=N.new('ShaderNodeEmission'); L.new(mx.outputs[2],e.inputs[0]); e.inputs[1].default_value=sky
    if night: tint=N.new('ShaderNodeMix'); tint.data_type='RGBA'; tint.blend_type='MULTIPLY'; tint.inputs[0].default_value=1; tint.inputs[7].default_value=(.42,.60,1,1); L.new(mx.outputs[2],tint.inputs[6]); L.new(tint.outputs[2],e.inputs[0])
    L.new(e.outputs[0],N['Material Output'].inputs[0]); m.cycles.emission_sampling='NONE'; o.data.materials.append(m)
def gallery(sky=1.1, strip=16, night=False, L0=-58, L1=70, step=4.2):
    con=tex('Beton',(.150,.146,.140),.55,.85,1.1,.55,70,.30,(1,1,.4),boards=.155); cei=tex('Decke',(.120,.117,.112),.6,.85,1.2,.3,60,.3)
    asp=tex('Asphalt',(.020,.020,.021),.035,.46,.42,.22,260,.35,(.40,1,1),sharp=(.42,.60))
    box(((L0+L1)/2,0,-.05),(L1-L0,40,.1),asp)
    box(((L0+L1)/2,5.4,2.6),(L1-L0,.5,5.6),con); box(((L0+L1)/2,.2,5.15),(L1-L0,11.4,.5),cei)
    box(((L0+L1)/2,-5.25,4.6),(L1-L0,.7,.8),con); box(((L0+L1)/2,-5.25,.28),(L1-L0,.45,.56),con)
    steel=simple('Stahl',(.10,.10,.105),.35,1)
    for z in (.82,1.02):                                                             # Geländer auf der Brüstung
        bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.024,depth=L1-L0,location=((L0+L1)/2,-5.22,z),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(steel); bpy.context.object.data.shade_smooth()
    x=L0
    while x<L1:
        box((x,-5.25,2.4),(.62,.62,4.8),con,.03); box((x,.2,4.8),(.42,11,.35),cei); x+=step
    wl=simple('Markierung',(.50,.50,.48),.5); box(((L0+L1)/2,-3.55,.002),(L1-L0,.12,.004),wl); box(((L0+L1)/2,4.05,.002),(L1-L0,.12,.004),wl)
    led=emit('Leuchte',(1,.90,.76) if night else (1,.93,.84),strip); x=L0
    while x<L1: box((x+step/2,2.6,4.86),(2.6,.09,.05),led); x+=step
    sk,N,L=nt('Himmel'); geo=N.new('ShaderNodeNewGeometry'); z=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],z.inputs[0]); f=N.new('ShaderNodeMapRange'); f.inputs[1].default_value,f.inputs[2].default_value=-140,1500; L.new(z.outputs[2],f.inputs[0])
    ramp=N.new('ShaderNodeValToRGB'); L.new(f.outputs[0],ramp.inputs[0]); c=ramp.color_ramp; c.elements[0].color=(.96,.84,.74,1); c.elements[1].color=(.30,.40,.55,1); q=c.elements.new(.30); q.color=(.78,.79,.83,1)
    e=N.new('ShaderNodeEmission'); L.new(ramp.outputs[0],e.inputs[0]); e.inputs[1].default_value=sky; L.new(e.outputs[0],N['Material Output'].inputs[0])
    if night: c.elements[0].color=(.20,.30,.55,1); c.elements[1].color=(.10,.18,.42,1); c.elements[2].color=(.05,.09,.22,1)
    n=48; R=3600; V=[(R*math.cos(math.pi+math.pi*k/n),R*math.sin(math.pi+math.pi*k/n)+200,z_) for k in range(n+1) for z_ in (-900,2600)]      # Halbrund, damit keine Lücke bleibt
    p=mesh_obj('Himmel',V,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)]); p.data.materials.append(sk)
    # Himmelslicht kommt als Flächenlicht durch die Öffnungen, das rauscht weniger als die ferne Fläche
    for x in range(-14,20,8): area((x,-7.4,3.4),(x,0,1.0),8,4.2,(1500 if not night else 26)*sky/(1.1 if not night else .1)*.32,(.86,.91,1) if not night else (.35,.52,1)).visible_glossy=False
    terrain(sky,night)
    for e_ in (L1+.3,L0-.3): box((e_,0,2),(.5,12,8),emit('Portal',(.8,.84,.9) if not night else (.10,.16,.34),sky*.55))
def setcol(key):
    col,met=PAINT[key]
    for n in ('Paint','PaintCabin','PaintShell'):
        N=bpy.data.materials[n].node_tree.nodes
        for x in N:
            if x.type=='MIX': x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*[c*.32 for c in col],1)
        N['Principled BSDF'].inputs['Metallic'].default_value=met
def view(look='AgX - Medium High Contrast', exp=0):
    s=bpy.context.scene; s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp

def studio(dark=True):
    if dark:
        fl=simple('Studio',(.012,.012,.0122),.22); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(fl); world((1,1,1),.006)
        # schmale Lichtbänder statt grosser Softboxen: zeichnen Kanten, lassen Flächen dunkel
        area((0,.3,3.7),(0,0,0),7.5,.28,210,(1,.97,.94)); area((0,4.8,3.9),(0,0,.7),8,.22,150,(.95,.97,1)); area((0,-5.0,2.5),(0,0,.5),7.5,.26,120,(1,.97,.94)); area((0,-6.0,.35),(0,0,.45),7,.16,26,(.95,.97,1))
        for x in (-6.5,6.5): area((x,0,1.7),(0,0,.6),.30,2.6,60)
    else:
        fl=simple('White',(.30,.30,.30),.6); bpy.ops.mesh.primitive_plane_add(size=300); o=bpy.context.object; o.data.materials.append(fl); o.is_shadow_catcher=True; bpy.context.scene.render.film_transparent=True
        world((1,1,1),1); w=bpy.context.scene.world.node_tree; lp=w.nodes.new('ShaderNodeLightPath'); mr=w.nodes.new('ShaderNodeMapRange')
        mr.inputs[3].default_value,mr.inputs[4].default_value=.13,1.02; w.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); w.links.new(mr.outputs[0],w.nodes['Background'].inputs[1])
        area((0,.6,5),(0,0,0),9,1.1,520); area((-2,-6.5,2.4),(0,0,.5),7,.35,90)   # schmal, damit der Lack Tiefe behält
def setlamps(k):
    for n in ('LED','Linse','Tail','Tail2'):
        i=bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value*=k
