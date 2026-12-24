"""Prozedurales Fahrzeugmodell 'Tremola' (fiktiv). Front zeigt nach -X, 1 BU = 1 m."""
import bpy, bmesh, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FX, RX = -1.42, 1.33          # Achsen
FR, RR = .352, .362           # Reifenradien

# ---------- helpers
def mesh_obj(name, verts, faces, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if smooth: me.shade_smooth()
    return o
def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
def subd(o, n=4, simple=False):
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n
    if simple: m.subdivision_type='SIMPLE'
def recalc(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def ring_loft(name, rings, crease=None, levels=4):
    """rings: Liste halber Querschnitte (gleich lang, y>=0, erste/letzte Linie y=0). Spiegelt und schliesst."""
    n = len(rings[0]); full = []
    for r in rings:
        full.append(list(r) + [(x, -y, z) for (x, y, z) in r[-2:0:-1]])
    m = len(full[0]); V = [v for r in full for v in r]; F = []
    for j in range(len(full)-1):
        for i in range(m):
            a, b = j*m+i, j*m+(i+1) % m
            F.append((a, b, b+m, a+m))
    for base, flip in ((0, True), ((len(full)-1)*m, False)):      # Kappen: Ober- mit Unterlinie verbinden
        h = n-1
        idx = lambda k: base + (k % m)
        for k in range(-(h//2), h//2):
            q = None
        half = h//2+1
        # Linien 0..5 oben, 11..6 unten
        top = [idx(-k) for k in range(n//2-1, 0, -1)] + [idx(k) for k in range(0, n//2)]
        bot = [idx(m//2+k) for k in range(n//2-1, 0, -1)] + [idx(m//2-k) for k in range(0, n//2)]
        for k in range(len(top)-1):
            q = (top[k], top[k+1], bot[k+1], bot[k]); F.append(q[::-1] if flip else q)
    o = mesh_obj(name, V, F)
    if crease:
        at = o.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
        for e in o.data.edges:
            a, b = e.vertices; ja, jb = a//m, b//m; ia, ib = a % m, b % m
            c = crease(ja, jb, min(ia, m-ia), min(ib, m-ib))
            if c: at.data[e.index].value = c
    recalc(o); subd(o, levels); apply_mods(o); o.data.shade_smooth()
    return o

# ---------- Karosserie: 15 Stationen x 14 Linien (Halbschnitt), Kanten über Crease-Werte
# Linien: 0 Mitte, 1 Haubenkante, 2 Mulde, 3 Kotflügel innen, 4 Kotflügelkamm, 5 Schulter, 6 Charakterlinie,
#         7 Einzug, 8 Schwellerlinie, 9 Schweller unten, 10-13 Unterboden
ST = [ # x oben, x unten, Pfeilung, y(0..9), z(0..9)
 (-2.420,-2.300,.44,[0,.20,.42,.58,.73,.86,.925,.905,.865,.80],[.560,.560,.556,.566,.596,.622,.590,.42,.28,.185]),
 (-2.360,-2.260,.43,[0,.21,.44,.60,.75,.875,.945,.925,.890,.83],[.592,.594,.580,.590,.628,.650,.606,.42,.27,.160]),
 (-2.060,-2.060,.29,[0,.24,.50,.64,.785,.910,.968,.945,.955,.90],[.660,.668,.636,.650,.722,.700,.622,.43,.28,.135]),
 (-1.730,-1.730,.12,[0,.27,.54,.67,.805,.935,.988,.962,.975,.93],[.714,.728,.700,.742,.812,.764,.640,.45,.29,.130]),
 (-1.390,-1.390,.03,[0,.29,.56,.68,.815,.948,.997,.966,.980,.94],[.762,.780,.752,.800,.858,.800,.654,.46,.30,.128]),
 (-1.000,-1.000,0,[0,.31,.58,.68,.805,.932,.976,.925,.965,.94],[.810,.828,.798,.806,.840,.794,.664,.47,.31,.128]),
 (-.550,-.550,0,[0,.33,.60,.69,.795,.905,.944,.872,.950,.94],[.852,.864,.832,.814,.818,.784,.680,.48,.32,.128]),
 (-.050,-.050,0,[0,.35,.60,.70,.790,.890,.924,.856,.944,.94],[.870,.870,.862,.845,.822,.790,.700,.50,.345,.128]),
 (.450,.450,0,[0,.35,.60,.70,.795,.902,.936,.872,.952,.945],[.880,.880,.872,.860,.848,.812,.726,.53,.38,.130]),
 (.900,.900,0,[0,.35,.60,.71,.825,.952,.988,.930,.974,.95],[.896,.896,.890,.884,.896,.852,.756,.57,.43,.138]),
 (1.330,1.330,0,[0,.35,.60,.72,.845,.985,1.020,.985,.990,.95],[.918,.918,.912,.908,.938,.888,.778,.58,.45,.150]),
 (1.720,1.720,-.04,[0,.35,.60,.72,.845,.978,1.012,.985,.980,.94],[.940,.940,.934,.930,.952,.898,.788,.59,.46,.200]),
 (2.080,2.060,-.12,[0,.34,.58,.70,.820,.945,.978,.960,.955,.91],[.962,.962,.958,.950,.958,.898,.792,.60,.47,.300]),
 (2.300,2.190,-.22,[0,.33,.57,.69,.805,.918,.952,.935,.925,.88],[.998,.998,.992,.980,.970,.900,.792,.61,.49,.385]),
 (2.325,2.205,-.23,[0,.32,.56,.68,.795,.905,.940,.925,.915,.87],[.988,.988,.982,.970,.960,.892,.786,.612,.495,.395]),
]
CREASE = {1:.55, 4:.72, 5:.35, 6:.62, 8:.66, 9:.85}
def body():
    rings = []
    for xo, xu, sw, y, z in ST:
        yy = y+[y[9]*.93, .55, .27, 0]; zz = z+[z[9]-.006]*4
        rings.append([((xo if i <= 6 else xu)+sw*(abs(v)/.93)**1.75, v, zz[i]) for i, v in enumerate(yy)])
    N = len(ST)
    def cr(ja, jb, ia, ib):
        if ja == jb == 0: return .80                            # Haifischnase
        if ja == jb == N-1: return .92                          # Abrisskante Heck
        if ja != jb and ia == ib and ia in CREASE: return CREASE[ia]*(.5 if ia == 1 and min(ja, jb) > 5 else 1)
        return 0
    o = ring_loft('Body', rings, cr, 5)
    for v in o.data.vertices:                                   # Radläufe knapp ausgestellt
        c = v.co
        if abs(c.y) > .6 and c.z > .12:
            for ax, R, amt in ((FX, .412, .020), (RX, .422, .026)):
                d = math.hypot(c.x-ax, c.z-.35)
                c.y += math.copysign(amt*math.exp(-((d-R)/.055)**2), c.y)
    o.data.update()
    return o

def cutter_cyl(x, z, r, y0, y1, seg=160):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=y1-y0)
    me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('cut', me); bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.pi/2, 0, 0); o.location = (x, (y0+y1)/2, z); return o
def rounded_box(name, loc, size, bev, rot=(0,0,0), taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if taper: 
        for v in bm.verts: taper(v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 6; b.limit_method='NONE'
    bpy.context.view_layer.update(); apply_mods(o); o.data.shade_smooth(); return o
def cut(o, cutters, mat_dark):
    if mat_dark.name not in o.data.materials: o.data.materials.append(mat_dark)
    for c in cutters:
        c.data.materials.clear(); c.data.materials.append(mat_dark)
        m = o.modifiers.new('bool', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
        m.material_mode = 'TRANSFER'
        bpy.context.view_layer.update(); apply_mods(o); bpy.data.objects.remove(c)
    o.data.set_sharp_from_angle(angle=math.radians(38))

# ---------- Kabine
CB = [ # x, sweep, ztop, wrail, wbelt
 (-1.00,.40,.79,.60,.72),(-.58,.40,.938,.640,.795),(-.12,.26,1.108,.605,.822),(.34,.08,1.194,.575,.832),
 (.80,0,1.186,.550,.834),(1.25,-.02,1.116,.505,.800),(1.65,-.04,1.034,.455,.700),(1.98,-.06,.968,.405,.590),(2.15,-.08,.915,.365,.500)]
def cabin():
    rings = []
    for x, sw, zt, wr, wb in CB:
        zb = min(.83+.035*x, zt-.045); r = []
        for y, z in [(0,zt),(wr*.5,zt-.004),(wr*.84,zt-.016),(wr*1.0,zt-.050),(wr*.45+wb*.55,(zt-.06)*.5+zb*.5),(wb,zb),
                     (wb,zb-.08),(wb*.98,zb-.16),(wb*.9,zb-.2),(wb*.6,zb-.2),(wb*.3,zb-.2),(0,zb-.2)]:
            r.append((x+sw*(y/.8)**2.2, y, z))
        rings.append(r)
    return ring_loft('Cabin', rings, lambda ja,jb,ia,ib: .62 if ja!=jb and ia==ib==3 else 0, 5)

# ---------- Masken (Seiten- und Draufprojektion), 1500 px/m
PX = 1500; X0, X1, Z1, Y1 = -2.6, 2.6, 1.40, 1.05
def P(x, z): return ((x-X0)*PX, (Z1-z)*PX)
def PT(x, y): return ((x-X0)*PX, (Y1-y)*PX)
def spline(pts, closed=False, n=24):
    out = []; L = len(pts); rng = range(L if closed else L-1)
    g = lambda i: pts[i % L] if closed else pts[max(0, min(L-1, i))]
    for i in rng:
        p0, p1, p2, p3 = g(i-1), g(i), g(i+1), g(i+2)
        for k in range(n):
            t = k/n
            out.append(tuple(.5*(2*p1[d]+(p2[d]-p0[d])*t+(2*p0[d]-5*p1[d]+4*p2[d]-p3[d])*t*t+(3*p1[d]-p0[d]-3*p2[d]+p3[d])*t**3) for d in (0,1)))
    if not closed: out.append(pts[-1])
    return out
def save(im, n):
    p = os.path.join(HERE, n); im.save(p); return p
def inner(g):
    """Scheibe ohne schwarzen Keramikrand (ca. 20 mm)"""
    k = 4; q = g.resize((g.width//k, g.height//k)).filter(ImageFilter.GaussianBlur(18*PX/1000/k))
    return q.point(lambda v: 255 if v > 214 else 0).resize(g.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
def soft_poly(pts, rad=.012, n=6, closed=True):
    """Polygon mit kleinen Eckradien: kantig, aber nicht messerscharf"""
    out = []; L = len(pts)
    for i in range(L):
        if not closed and i in (0, L-1): out.append(tuple(pts[i])); continue
        p, a, b = (Vector(pts[k % L]) for k in (i, i-1, i+1)); u, w = a-p, b-p
        q = min(rad, u.length*.45, w.length*.45); s_, e_ = p+u.normalized()*q, p+w.normalized()*q
        for k in range(n+1): t = k/n; out.append(tuple(s_*(1-t)**2+p*2*t*(1-t)+e_*t*t))
    return out
def masks():
    W, H = int((X1-X0)*PX), int(Z1*PX); HT = int(2*Y1*PX)
    # Seitenscheibe (DLO)
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    dlo = soft_poly([(-.47,.842),(-.10,1.010),(.16,1.082),(.44,1.112),(.80,1.098),(1.10,1.032),(1.40,.940),(1.27,.918),(1.16,.892),(.50,.866),(-.10,.848)], .05)
    d.polygon([P(*p) for p in dlo], fill=255)
    a = save(g.filter(ImageFilter.GaussianBlur(1)), 'm_dlo.png'); a2 = save(inner(g), 'm_dlo_in.png')
    # Front-/Heckscheibe von oben
    g = Image.new('L', (W, HT), 0); d = ImageDraw.Draw(g)
    ws = [(-1.16,0),(-1.10,.45),(-.92,.70),(-.68,.760),(-.44,.705),(-.12,.610),(.10,.535),(.165,.30),(.18,0)]
    rs = [(1.00,0),(1.02,.25),(1.08,.40),(1.40,.365),(1.74,.315),(1.80,.16),(1.81,0)]
    for sh in (ws, rs):
        s = spline(sh); d.polygon([PT(*p) for p in s]+[PT(x,-y) for x,y in s[::-1]], fill=255)
    b = save(g.filter(ImageFilter.GaussianBlur(1)), 'm_top_glass.png'); b2 = save(inner(g), 'm_top_in.png')
    # Fugen Seite
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g); w = 7
    door = soft_poly([(-.46,.90),(-.60,.70),(-.62,.40),(-.50,.225),(.40,.225),(.70,.40),(.84,.62),(.80,.92)], .09, closed=False)
    d.line([P(*p) for p in door], fill=255, width=w, joint='curve')
    d.line([P(*p) for p in soft_poly([(.34,.742),(.60,.764),(.62,.752),(.36,.730)], .006)+[(.34,.742)]], fill=255, width=4, joint='curve')
    c = save(g.filter(ImageFilter.GaussianBlur(1.6)), 'm_seam_side.png')
    # Fugen oben: Haube, Heckklappe, Haubenfalz
    g = Image.new('L', (W, HT), 0); d = ImageDraw.Draw(g)
    for s in (1,-1):
        d.line([PT(x,s*y) for x,y in soft_poly([(-2.27,0),(-2.18,.36),(-1.96,.60),(-1.60,.665),(-1.0,.675),(-.62,.82),(-.60,.84)], .10, closed=False)], fill=255, width=w, joint='curve')
        d.line([PT(x,s*y) for x,y in soft_poly([(1.02,.56),(1.55,.56),(2.06,.70),(2.20,.70)], .10, closed=False)], fill=255, width=w, joint='curve')
    e = save(g.filter(ImageFilter.GaussianBlur(1.6)), 'm_seam_top.png')
    # schwarze Unterkante (Schweller/Splitter)
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    lo = [(-2.6,.205),(-1.8,.205),(-1.0,.215),(-.4,.205),(.45,.235),(.95,.335),(1.75,.395),(2.05,.445),(2.6,.455)]
    d.polygon([P(*p) for p in lo]+[P(2.6,0),P(-2.6,0)], fill=255)
    f = save(g.filter(ImageFilter.GaussianBlur(1)), 'm_black_side.png')
    return dict(dlo=a, topglass=b, dlo_in=a2, top_in=b2, seam_s=c, seam_t=e, black_s=f)

# ---------- Materialien
def nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links
def simple(name, col, rough=.4, metal=0, emit=None, estr=0, coat=0):
    m, N, L = nt(name); b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m
def proj(N, L, img, plane):
    tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0])
    cx = N.new('ShaderNodeMapRange'); cx.clamp = False
    cx.inputs[1].default_value, cx.inputs[2].default_value = X0, X1; L.new(s.outputs[0], cx.inputs[0])
    cy = N.new('ShaderNodeMapRange'); cy.clamp = False
    if plane == 'side': cy.inputs[1].default_value, cy.inputs[2].default_value = 0, Z1; L.new(s.outputs[2], cy.inputs[0])
    else: cy.inputs[1].default_value, cy.inputs[2].default_value = -Y1, Y1; L.new(s.outputs[1], cy.inputs[0])
    c = N.new('ShaderNodeCombineXYZ'); L.new(cx.outputs[0], c.inputs[0]); L.new(cy.outputs[0], c.inputs[1])
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'CLIP'
    L.new(c.outputs[0], t.inputs[0]); return t.outputs[0]
def math_(N, L, op, a, b):
    m = N.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: L.new(v, m.inputs[i])
    return m.outputs[0]
def normal_axis(N, L, ax):
    tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Normal'], s.inputs[0])
    return math_(N, L, 'ABSOLUTE', s.outputs[ax], None)
def thin_glass(N, L, tint, k=1.35):
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    gs = N.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = .008
    fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.52
    m = N.new('ShaderNodeMixShader'); L.new(math_(N, L, 'MULTIPLY', fr.outputs[0], k), m.inputs[0]); L.new(tr.outputs[0], m.inputs[1]); L.new(gs.outputs[0], m.inputs[2]); return m.outputs[0]
def glass(name, tint):
    m, N, L = nt(name); L.new(thin_glass(N, L, tint, 1.0), N['Material Output'].inputs[0]); return m
PAINT = {'rosso': ((.42,.006,.004), .55), 'grigio': ((.16,.17,.18), .85), 'bianco': ((.72,.72,.70), .0), 'nero': ((.012,.012,.013), .3)}
def paint(name, key, black, seams, glass=None):
    m, N, L = nt(name); b = N['Principled BSDF']; col, met = PAINT[key]
    fres = N.new('ShaderNodeLayerWeight'); fres.inputs[0].default_value = .35
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (*[c*.32 for c in col], 1); L.new(fres.outputs[1], mix.inputs[0])
    b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = .30
    b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .015; b.inputs['Coat IOR'].default_value = 1.6
    L.new(mix.outputs[2], b.inputs['Base Color'])
    seam = None
    for img, plane, ax in seams:
        s = math_(N, L, 'MULTIPLY', proj(N, L, img, plane), math_(N, L, 'GREATER_THAN', normal_axis(N, L, ax), .45))
        seam = s if seam is None else math_(N, L, 'MAXIMUM', seam, s)
    dark = N.new('ShaderNodeBsdfPrincipled'); dark.inputs['Base Color'].default_value = (.002,.002,.002,1); dark.inputs['Roughness'].default_value = .9; dark.inputs['Specular IOR Level'].default_value = 0
    out = N['Material Output']; cur = b.outputs[0]
    if black:
        bl = N.new('ShaderNodeBsdfPrincipled'); bl.inputs['Base Color'].default_value = (.008,.008,.009,1); bl.inputs['Roughness'].default_value = .32
        ms = N.new('ShaderNodeMixShader'); L.new(proj(N, L, black, 'side'), ms.inputs[0]); L.new(cur, ms.inputs[1]); L.new(bl.outputs[0], ms.inputs[2]); cur = ms.outputs[0]
    if glass:
        dlo, top, dlo_in, top_in = glass
        def region(side, t): return math_(N, L, 'MAXIMUM', math_(N, L, 'MULTIPLY', proj(N, L, side, 'side'), math_(N, L, 'GREATER_THAN', normal_axis(N, L, 1), .30)), proj(N, L, t, 'top'))
        def mix(f, a, b): m_ = N.new('ShaderNodeMixShader'); L.new(f, m_.inputs[0]); L.new(a, m_.inputs[1]); L.new(b, m_.inputs[2]); return m_.outputs[0]
        geo = N.new('ShaderNodeNewGeometry')
        lin = N.new('ShaderNodeBsdfDiffuse'); lin.inputs[0].default_value = (.03,.029,.028,1)      # Dachhimmel innen
        frit = N.new('ShaderNodeBsdfPrincipled'); frit.inputs['Base Color'].default_value = (.004,.004,.005,1); frit.inputs['Roughness'].default_value = .02
        cur = mix(geo.outputs['Backfacing'], cur, lin.outputs[0])
        cur = mix(region(dlo, top), cur, frit.outputs[0])
        cur = mix(region(dlo_in, top_in), cur, thin_glass(N, L, (.46,.50,.50)))
    if seam is not None:
        ms = N.new('ShaderNodeMixShader'); L.new(seam, ms.inputs[0]); L.new(cur, ms.inputs[1]); L.new(dark.outputs[0], ms.inputs[2]); cur = ms.outputs[0]
    L.new(cur, out.inputs[0]); return m

# ---------- Räder
def text_mesh(txt, size, space=1.0):
    fc = bpy.data.curves.new('txt', 'FONT'); fc.body = txt; fc.size = size; fc.space_character = space; fc.align_x = 'CENTER'
    o = bpy.data.objects.new('txt', fc); bpy.context.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return me
def lathe(name, prof, mat, seg=128, crease=False):
    V, F = [], []; n = len(prof)
    for k in range(seg):
        a = 2*math.pi*k/seg
        for r, y in prof: V.append((r*math.cos(a), y, r*math.sin(a)))
    for k in range(seg):
        for i in range(n-1):
            a, b = k*n+i, ((k+1) % seg)*n+i; F.append((a, a+1, b+1, b))
    o = mesh_obj(name, V, F); recalc(o); o.data.set_sharp_from_angle(angle=math.radians(35)); o.data.materials.append(mat); return o
def wheel(M, R, w, name):
    """Aussenseite zeigt nach +Y"""
    rr = R*.795; h = w/2; parts = []
    tire = [(rr-.012,-h*.86),(rr+.01,-h*.98),(R*.90,-h*1.02),(R*.965,-h*.95),(R*.993,-h*.80)]
    for g in (-.45, -.15, .15, .45):
        tire += [(R,(g-.045)*w*.9),(R-.007,(g-.04)*w*.9),(R-.007,(g+.04)*w*.9),(R,(g+.045)*w*.9)]
    tire += [(R*.993,h*.80),(R*.965,h*.95),(R*.90,h*1.02),(rr+.01,h*.98),(rr-.012,h*.86)]
    parts.append(lathe(name+'_tire', tire, M['tire']))
    rim = [(rr-.01,-h*.9),(rr,-h*.86),(rr-.02,-h*.6),(rr-.035,h*.2),(rr-.028,h*.70),(rr-.014,h*.86),(rr+.002,h*.90),(rr+.004,h*.96),(rr-.010,h*.965),(rr-.016,h*.90)]
    parts.append(lathe(name+'_rim', rim, M['rim']))
    parts.append(lathe(name+'_disc', [(.05,h*.18),(.05,h*.30),(R*.56,h*.30),(R*.565,h*.27),(R*.565,h*.12),(R*.56,h*.10)], M['disc']))
    parts.append(lathe(name+'_back', [(0.0,-h*.15),(rr-.03,-h*.15)], M['black']))
    # Speichen: 5 breite, gegabelte Klingen
    V, F = [], []; ns = 5; yo = h*.90
    for s in range(ns):
        for side in (-1, 1):
            base = 2*math.pi*s/ns; sec = []
            for t, r in ((0,.030),(.16,.072),(.45,rr*.50),(.80,rr*.84),(1,rr-.008)):
                ang = base + side*(.10+.17*t**1.5); wd = (.019-.003*t) ; yy = yo - .040*(1-t)**1.6 - .004; dp = .030-.010*t
                cx, cz = r*math.cos(ang), r*math.sin(ang); tx, tz = -math.sin(ang), math.cos(ang)
                sec.append([(cx-tx*wd,yy-dp,cz-tz*wd),(cx-tx*wd*.72,yy,cz-tz*wd*.72),(cx+tx*wd*.72,yy,cz+tz*wd*.72),(cx+tx*wd,yy-dp,cz+tz*wd)])
            for j in range(len(sec)-1):
                b0 = len(V)+j*4
                for i in range(3): F.append((b0+i, b0+i+1, b0+i+5, b0+i+4))
            V += [p for q in sec for p in q]
    sp = mesh_obj(name+'_spokes', V, F, True); recalc(sp)
    b = sp.modifiers.new('b','BEVEL'); b.width=.0025; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=math.radians(25)
    sd = sp.modifiers.new('sub','SUBSURF'); sd.levels = sd.render_levels = 1
    apply_mods(sp); sp.data.set_sharp_from_angle(angle=math.radians(40)); sp.data.materials.append(M['rim']); parts.append(sp)
    yc = yo-.040
    parts.append(lathe(name+'_hub', [(0,yc+.012),(.026,yc+.012),(.030,yc+.008),(.032,yc-.004),(.052,yc-.006),(.056,yc-.014),(.056,yc-.05)], M['rim'], 64))
    V, F = [], []                                     # gelochte Bremsscheibe
    for ring, rad in enumerate((.36, .43, .50)):
        for k in range(24):
            a = 2*math.pi*(k+ring/3)/24; cx, cz = R*rad*math.cos(a), R*rad*math.sin(a); b0 = len(V)
            V += [(cx+.0042*math.cos(q*math.pi/5), h*.302, cz+.0042*math.sin(q*math.pi/5)) for q in range(10)]; F.append(tuple(range(b0, b0+10)))
    ho = mesh_obj(name+'_holes', V, F, False); ho.data.materials.append(M['black']); parts.append(ho)
    for k in range(5):
        a = 2*math.pi*k/5+.3; n_ = lathe(name+'_nut', [(0,.010),(.0065,.010),(.0078,.008),(.0078,-.01)], M['chrome'], 6); n_.location = (.043*math.cos(a), yc-.004, .043*math.sin(a)); parts.append(n_)
    for txt, a0 in (('ALBULA', 0), ('PASSO 21', math.pi)):
        me = text_mesh(txt, R*.060, 1.35); r0 = R*.872
        for v in me.vertices:
            a = math.pi/2+a0+v.co.x/r0; q = r0+v.co.y; v.co = Vector((q*math.cos(a), h*1.021+.0006, q*math.sin(a)))
        t = bpy.data.objects.new(name+'_txt', me); bpy.context.collection.objects.link(t); me.materials.append(M['mark']); parts.append(t)
    cal = rounded_box(name+'_cal', (R*.44*math.cos(2.7), h*.21, R*.44*math.sin(2.7)), (.075,.085,.20), .014, (0, -2.7, 0)); cal.data.materials.append(M['caliper']); parts.append(cal)
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for p in parts: p.parent = e
    return e

# ---------- Flächenprojektion für Lichtlinien
def strip(bvh, pts, dirv, depth, mat, name, lift=.0015, closed=False):
    out = []
    for p in pts:
        h = bvh.ray_cast(Vector(p), Vector(dirv))
        if h[0]: out.append(h[0]+h[1]*lift)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = depth; cu.bevel_resolution = 4; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(out)-1)
    for q, c in zip(s.points, out): q.co = (*c, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); return o

# ---------- Karosseriedetails
def link(name, data):
    o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o); return o
def hit(bvh, y, z, side):
    """x der Karosserie bei Blick von vorne (side=-1) oder hinten (side=1)"""
    h = bvh.ray_cast(Vector((4*side, y, z)), Vector((-side, 0, 0))); return h[0].x if h[0] else None
def relief(bvh, me, z, side, mat, objs, h_=.004):
    bm = bmesh.new(); bm.from_mesh(me)
    top = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]+bm.edges[:]+bm.verts[:]); up = {v for v in top['geom'] if isinstance(v, bmesh.types.BMVert)}
    for v in bm.verts:
        y, zz = v.co.x*side, z+v.co.y; v.co = Vector((hit(bvh, y, zz, side)+side*(h_ if v in up else -.002), y, zz))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('relief'); bm.to_mesh(me); bm.free(); me.materials.append(mat); objs.append(link('Relief', me))
def prism(name, poly, axis, a0, a1):
    """Polygon extrudieren: 'x' -> (y,z), 'y' -> (x,z), 'z' -> (x,y). a0/a1 sind Zahlen oder Listen je Punkt"""
    n = len(poly); A = [a if isinstance(a, list) else [a]*n for a in (a0, a1)]
    f = {'x': lambda p, t: (t, *p), 'y': lambda p, t: (p[0], t, p[1]), 'z': lambda p, t: (*p, t)}[axis]
    o = mesh_obj(name, [f(p, A[k][i]) for k in (0, 1) for i, p in enumerate(poly)], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], False)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def flip(poly, s): return [(s*y, z) for y, z in poly][::s]
def dense(pts, d=.012, closed=True):
    out = []; L = len(pts)
    for i in range(L if closed else L-1):
        a, b = Vector(pts[i]), Vector(pts[(i+1) % L]); n = max(1, int((b-a).length/d)); out += [tuple(a.lerp(b, k/n)) for k in range(n)]
    return out if closed else out+[pts[-1]]
def pocket(bvh, poly, side, depth):
    """Tasche, deren Boden der Karosseriefläche in festem Abstand folgt"""
    p = dense(poly); xs = [hit(bvh, y, z, side) for y, z in p]; ok = [x for x in xs if x is not None]
    xs = [x if x is not None else (max(ok) if side < 0 else min(ok)) for x in xs]
    return prism('pocket', p, 'x', side*3.0, [x-side*depth for x in xs])
def tube(pts, r, mat, name, objs, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u = closed
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    cu.materials.append(mat); objs.append(link(name, cu))
def on_face(bvh, pts, side, inset): return [(hit(bvh, y, z, side)-side*inset, y, z) for y, z in dense(pts, .01, False)]
def inside(p, poly):
    c = False; j = len(poly)-1
    for i in range(len(poly)):
        (a, b), (e, g) = poly[i], poly[j]
        if (b > p[1]) != (g > p[1]) and p[0] < (e-a)*(p[1]-b)/(g-b)+a: c = not c
        j = i
    return c
def honeycomb(bvh, poly, side, inset, size, mat, objs, wire=.0028):
    """Wabengitter hinter einer Öffnung"""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; bm = bmesh.new(); w = size*1.5; h = size*math.sqrt(3); vs = {}
    big = [(y+(y-sum(ys)/len(ys))*.06, z+(z-sum(zs)/len(zs))*.10) for y, z in poly]
    for i in range(int((min(ys)-.03)/w)-1, int((max(ys)+.03)/w)+2):
        for j in range(int(min(zs)/h)-1, int(max(zs)/h)+2):
            cy, cz = i*w, (j+(i % 2)*.5)*h
            if not inside((cy, cz), big): continue
            f = []
            for k in range(6):
                y, z = cy+size*math.cos(k*math.pi/3), cz+size*math.sin(k*math.pi/3); key = (round(y, 4), round(z, 4))
                if key not in vs: x = hit(bvh, y, z, side); vs[key] = bm.verts.new(((x if x is not None else side*2.1)-side*inset, y, z))
                f.append(vs[key])
            bm.faces.new(f)
    bmesh.ops.wireframe(bm, faces=bm.faces[:], thickness=wire, offset=0, use_replace=True, use_boundary=True, use_even_offset=True)
    me = bpy.data.meshes.new('wabe'); bm.to_mesh(me); bm.free(); me.materials.append(mat); objs.append(link('Wabe', me))
def lens_cover(body_src, cutter, mat, objs):
    """Bündiges Scheinwerferglas: exakt das Stück Karosserie, das die Tasche ausschneidet"""
    o = link('Glas', body_src.data.copy()); o.data.materials.clear(); o.data.materials.append(mat); dummy = bpy.data.materials.get('Cut') or bpy.data.materials.new('Cut')
    c = link('c', cutter.data.copy()); c.data.materials.clear(); c.data.materials.append(dummy); o.data.materials.append(dummy)
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = c; m.operation = 'INTERSECT'; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
    bpy.context.view_layer.update(); apply_mods(o); bpy.data.objects.remove(c)
    names = [q.name if q else '' for q in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index] == 'Cut'], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); objs.append(o)

# Zeichnung der Front (y, z), rechte Hälfte
LAMP = [(.435,.500),(.505,.532),(.700,.566),(.870,.602),(.905,.574),(.880,.532),(.690,.506),(.520,.488)]
MOUTH = [(-.500,.452),(.500,.452),(.405,.212),(-.405,.212)]
SIDE = [(.575,.452),(.690,.470),(.868,.494),(.880,.430),(.820,.232),(.500,.212),(.610,.330)]
# Zeichnung des Hecks
PANEL = [(-.90,.868),(-.80,.905),(-.50,.892),(.50,.892),(.80,.905),(.90,.868),(.905,.760),(.880,.655),(.822,.655),(.800,.752),(.74,.806),(.50,.822),(-.50,.822),(-.74,.806),(-.800,.752),(-.822,.655),(-.880,.655),(-.905,.760)]
DIFF = [(-.70,.565),(.70,.565),(.800,.500),(.760,.30),(-.760,.30),(-.800,.500)]
def interior(M, objs):
    def soft(n, loc, size, bev, rot, m, tp=None):
        o = rounded_box(n, loc, size, bev, rot, tp); o.data.materials.append(M[m]); o.data.shade_smooth(); objs.append(o)
    for y in (-.35, .35):
        soft('sitz', (.50,y,.40), (.54,.43,.15), .055, (0,.10,0), 'leather')
        soft('lehne', (.86,y,.67), (.12,.43,.56), .050, (0,.36,0), 'leather', lambda v: setattr(v.co, 'y', v.co.y*(.76 if v.co.z > 0 else 1)))
        soft('kopf', (.995,y,.965), (.08,.24,.15), .036, (0,.30,0), 'leather')
        for q in (-1, 1):
            soft('wange', (.80,y+q*.20,.61), (.18,.080,.42), .036, (0,.36,0), 'leather2'); soft('wange', (.48,y+q*.20,.445), (.46,.080,.13), .036, (0,.10,0), 'leather2')
    soft('cockpit', (-.22,0,.755), (.42,1.28,.16), .05, (0,-.10,0), 'leather2'); soft('hutze', (-.12,-.35,.845), (.24,.38,.06), .025, (0,-.08,0), 'leather2')
    soft('tunnel', (.35,0,.43), (1.25,.20,.24), .05, (0,.06,0), 'leather2'); soft('ablage', (1.15,0,.80), (.28,1.00,.05), .02, (0,-.06,0), 'leather2')
    for q in (-1, 1): soft('tuer', (.32,q*.64,.68), (1.10,.05,.26), .022, (0,0,0), 'leather')
    soft('screen', (-.002,-.35,.832), (.006,.24,.050), .002, (0,-.25,0), 'screen'); soft('leiste', (-.006,.22,.755), (.004,.70,.006), .001, (0,0,0), 'screen')
    V, F = [], []                                     # Lenkrad
    for i in range(64):
        a = 2*math.pi*i/64
        for j in range(14):
            b = 2*math.pi*j/14; q = .168+.0145*math.cos(b); V.append((.0145*math.sin(b), q*math.cos(a), q*math.sin(a)*.92))
    F = [(i*14+j, ((i+1) % 64)*14+j, ((i+1) % 64)*14+(j+1) % 14, i*14+(j+1) % 14) for i in range(64) for j in range(14)]
    w = mesh_obj('lenkrad', V, F); recalc(w); w.location = (.16,-.35,.785); w.rotation_euler = (0,.36,0); w.data.materials.append(M['leather2']); objs.append(w)
    soft('nabe', (.150,-.35,.78), (.035,.12,.085), .015, (0,.36,0), 'leather2')
    for y, z, sy, sz in ((-.45,.785,.12,.022),(-.25,.785,.12,.022),(-.35,.695,.028,.10)): soft('sp', (.155,y,z), (.010,sy,sz), .004, (0,.36,0), 'chrome')

def build(color='rosso'):
    mk = masks()
    M = dict(black=simple('Black', (.004,.004,.004), .7), tire=simple('Tire', (.010,.010,.010), .58), mark=simple('TireMark', (.060,.060,.058), .5), rim=simple('Rim', (.13,.13,.135), .24, 1, coat=.6),
             disc=simple('Disc', (.22,.21,.20), .32, 1), caliper=simple('Caliper', (.30,.012,.008), .30, 0, coat=1),
             led=simple('LED', (1,1,1), .3, emit=(.92,.96,1), estr=30), lens=simple('Linse', (.5,.55,.6), .05, emit=(.93,.96,1), estr=9, coat=1),
             tail=simple('Tail', (.3,0,0), .3, emit=(1,.010,.003), estr=20), tail2=simple('Tail2', (.3,0,0), .3, emit=(1,.008,.002), estr=5),
             gloss=simple('GlossBlack', (.006,.006,.007), .10, coat=1), satin=simple('Satin', (.018,.018,.019), .38), chrome=simple('Exhaust', (.42,.41,.40), .20, 1), grill=simple('Grill', (.20,.20,.21), .42, 1),
             leather=simple('Leder', (.30,.235,.18), .46), leather2=simple('LederDunkel', (.022,.021,.020), .50), screen=simple('Anzeige', (.01,.01,.01), .2, emit=(.80,.88,1), estr=1.6),
             mirror=simple('Spiegelglas', (.8,.8,.8), .01, 1), cover=glass('Scheinwerferglas', (.93,.95,.96)), smoke=glass('Rauchglas', (.50,.30,.30)))
    M['paint'] = paint('Paint', color, mk['black_s'], [(mk['seam_s'],'side',1),(mk['seam_t'],'top',2)])
    M['cabin'] = paint('PaintCabin', color, None, [], (mk['dlo'], mk['topglass'], mk['dlo_in'], mk['top_in']))
    M['shell'] = paint('PaintShell', color, None, [])
    b = body(); b.data.materials.append(M['paint']); bvh = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get()); objs = []; cuts = []
    # --- Front
    for s in (1, -1):
        c = pocket(bvh, flip(soft_poly(LAMP, .006), s), -1, .075); lens_cover(b, c, M['cover'], objs); cuts.append(c)
        brow = [(.470,.507),(.515,.525),(.700,.558),(.868,.5925),(.8915,.573),(.872,.541)]            # Lichtsignatur: Braue mit Haken
        tube(on_face(bvh, [(s*y, z) for y, z in brow], -1, .016), .0048, M['led'], 'DRL', objs)
        for y, z in ((.575,.519),(.655,.532),(.735,.545),(.812,.559)):                                 # vier Projektionsmodule
            x = hit(bvh, s*y, z, -1); h = rounded_box('modul', (x+.052,s*y,z), (.050,.058,.026), .005, (0,0,s*-.35)); h.data.materials.append(M['satin']); objs.append(h)
            for nm, prof, mt in (('ring', [(.0085,0),(.0108,0),(.0114,-.003),(.0114,-.02)], M['chrome']), ('lens', [(0,.0016),(.005,.0009),(.0086,-.002)], M['lens'])):
                q = lathe(nm, prof, mt, 40); q.location = (x+.0255,s*y,z); q.rotation_euler = (0,0,math.pi/2+s*-.0); objs.append(q)
        tube([(hit(bvh, y, z, -1)-.0005, y, z) for y, z in dense(flip(soft_poly(LAMP, .006), s))], .0022, M['gloss'], 'Fuge', objs, True)
        sd = flip(soft_poly(SIDE, .014), s); cuts.append(pocket(bvh, sd, -1, .20)); honeycomb(bvh, sd, -1, .075, .017, M['grill'], objs)
        for k in range(3):                                                                             # Leitbleche im Seiteneinlass
            y = .655+.075*k; x = hit(bvh, s*y, .35, -1); f = prism('leit', [(x+.012,.215),(x+.10,.215),(x+.10,.49),(x+.045,.49)], 'y', *sorted((s*(y-.003), s*(y+.003)))); f.data.materials.append(M['gloss']); objs.append(f)
    mouth = soft_poly(MOUTH, .016); cuts.append(pocket(bvh, mouth, -1, .22)); honeycomb(bvh, mouth, -1, .060, .019, M['grill'], objs)
    bar = [i/20*.445 for i in range(-20, 21)]; xb = [hit(bvh, y, .33, -1) for y in bar]                  # Querblatt folgt der Pfeilung
    q = prism('steg', [(x+.018, y) for x, y in zip(xb, bar)]+[(x+.075, y) for x, y in list(zip(xb, bar))[::-1]], 'z', .322, .334); q.data.materials.append(M['gloss']); objs.append(q)
    nose = [(-2.385+.46*(abs(y)/.93)**1.75, y) for y in [i/40*.925 for i in range(-40, 41)]]
    sl = prism('splitter', nose+[(-1.84,.915),(-1.84,-.915)], 'z', .118, .130); sl.data.materials.append(M['gloss']); objs.append(sl)
    k = .036; em = [(-13,-11),(0,11),(13,-11),(6.8,-11),(0,.6),(-6.8,-11)]
    e_ = bpy.data.meshes.new('em'); e_.from_pydata([(x/22*k, y/22*k, 0) for x, y in em], [], [(0,1,4,5),(1,2,3,4)]); relief(bvh, e_, .512, -1, M['chrome'], objs, .003)
    # --- Heck
    pn = soft_poly(PANEL, .010); c = pocket(bvh, pn, 1, .050); lens_cover(b, c, M['smoke'], objs); cuts.append(c)
    sig = [(-.848,.672),(-.872,.765),(-.866,.850),(-.79,.880),(-.50,.868),(.50,.868),(.79,.880),(.866,.850),(.872,.765),(.848,.672)]
    tube(on_face(bvh, sig, 1, .014), .0062, M['tail'], 'Schlusslicht', objs)
    tube(on_face(bvh, [(-.835,.690),(-.838,.765),(-.77,.826),(-.50,.842),(.50,.842),(.77,.826),(.838,.765),(.835,.690)], 1, .034), .0040, M['tail2'], 'Schlusslicht2', objs)
    relief(bvh, text_mesh('TREMOLA', .050, 2.2), .700, 1, M['chrome'], objs)
    df = soft_poly(DIFF, .016); cuts.append(pocket(bvh, df, 1, .26)); honeycomb(bvh, [(-.68,.555),(.68,.555),(.76,.50),(.74,.42),(-.74,.42),(-.76,.50)], 1, .16, .019, M['grill'], objs)
    for y in (-.60,-.36,-.12,.12,.36,.60):                                                              # Diffusorfinnen
        xe = 2.185-.23*(abs(y)/.93)**1.75; f = prism('finne', [(1.72,.135),(xe-.10,.165),(xe-.015,.300),(xe-.015,.420),(1.80,.420)], 'y', y-.0045, y+.0045); f.data.materials.append(M['gloss']); objs.append(f)
    for s in (1, -1):
        for dy in (.455, .575):
            e = lathe('exh', [(.036,-.12),(.047,-.12),(.049,.05),(.051,.066),(.048,.073),(.043,.066),(.041,-.10)], M['chrome'], 72); e.rotation_euler = (0,0,-math.pi/2); e.location = (hit(bvh, s*dy, .485, 1)-.055, s*dy, .478); objs.append(e)
            e2 = lathe('exhin', [(0,-.06),(.043,-.06)], M['black'], 40); e2.rotation_euler = e.rotation_euler; e2.location = e.location; objs.append(e2)
    # --- Seite: Auslass hinter dem Vorderrad, Einlass vor dem Hinterrad
    va = soft_poly([(-.965,.655),(-.560,.640),(-.700,.560),(-.840,.360),(-.915,.330),(-.925,.440)], .014); vi = soft_poly([(.560,.590),(.880,.700),(.880,.470),(.800,.400)], .014)
    for s in (1, -1):
        cuts += [prism('vent', va, 'y', *sorted((s*.83, s*1.3))), prism('einlass', vi, 'y', *sorted((s*.80, s*1.3)))]
        for i in range(3):
            q = prism('lamelle', [(-.900+.075*i,.63),(-.892+.075*i,.63),(-.872+.055*i,.38+.055*i),(-.880+.055*i,.38+.055*i)], 'y', *sorted((s*.83, s*(.945-.012*i)))); q.data.materials.append(M['gloss']); objs.append(q)
        sk = prism('schweller', [(-.90,s*.86),(-.84,s*.950),(.60,s*.955),(.84,s*.965),(.88,s*.86)][::s], 'z', .114, .134); sk.data.materials.append(M['gloss']); objs.append(sk)
    cuts += [cutter_cyl(ax, .35, R, .70 if s > 0 else -1.3, 1.3 if s > 0 else -.70) for ax, R in ((FX,.402),(RX,.412)) for s in (1, -1)]
    # Entlüftung in der Haube: flache Tasche, Lamellen liegen bündig in der Fläche
    hv = [(-1.50,.375),(-1.06,.315),(-1.00,.455),(-1.40,.545)]
    def top(x, y): return bvh.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0].z
    for s in (1, -1):
        p = dense([(x, s*y) for x, y in soft_poly(hv, .018)]); cuts.append(prism('haube', p, 'z', [top(x, y)-.055 for x, y in p], 1.2))
        for i in range(4):
            t0, t1 = .06+.245*i, .06+.245*i+.17; V = []
            for t, dz in ((t0,-.003),(t1,-.024)):
                a, e = Vector(hv[0]).lerp(Vector(hv[1]), t), Vector(hv[3]).lerp(Vector(hv[2]), t)
                for k in range(13): q = a.lerp(e, k/12); V.append((q.x, s*q.y, top(q.x, s*q.y)+dz))
            o = mesh_obj('hlam', V, [(k, k+1, k+14, k+13) for k in range(12)]); recalc(o); m = o.modifiers.new('d','SOLIDIFY'); m.thickness = .004; apply_mods(o); o.data.materials.append(M['gloss']); objs.append(o)
    fr = [(-.44+.42*(abs(y)/.8)**2.2, y) for y in [i/20*.655 for i in range(-20, 21)]]                  # Cockpitöffnung
    cuts.append(prism('cockpit', fr+[(1.02,.655),(1.27,.48),(1.27,-.48),(1.02,-.655)], 'z', .32, 1.4))
    cut(b, cuts, M['black'])
    # --- Kabine
    c = cabin(); c.data.materials.append(M['cabin'])
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .775], context='FACES'); bm.to_mesh(c.data); bm.free()
    interior(M, objs); cb = BVHTree.FromObject(c, bpy.context.evaluated_depsgraph_get())
    for y0, y1 in ((-.50,.10),(.02,.60)):                                                               # Scheibenwischer
        objs.append(strip(cb, [(-.70+.36*(abs(y0+(y1-y0)*i/30)/.8)**2.2+.10*i/30, y0+(y1-y0)*i/30, 3) for i in range(31)], (0,0,-1), .0050, M['leather2'], 'wischer', .006))
    for s in (1, -1):                                                                                   # Spiegel: schmale Klinge auf Fuss
        def tp(v): out = v.co.y*s > 0; v.co.x *= .50 if out else 1; v.co.z *= .62 if out else 1
        mr = rounded_box('mirror', (-.36,s*1.000,.925), (.120,.200,.070), .016, (s*.10,0,s*-.16), tp); mr.data.materials.append(M['shell']); objs.append(mr)
        mg = rounded_box('mglas', (-.300,s*.985,.923), (.008,.140,.044), .003, (s*.10,0,s*-.16)); mg.data.materials.append(M['mirror']); objs.append(mg)
        st = rounded_box('stalk', (-.345,s*.880,.866), (.085,.150,.020), .007, (s*.42,0,s*-.1)); st.data.materials.append(M['gloss']); objs.append(st)
    wheels = []
    for ax, R, w, yo in ((FX,FR,.265,.858),(RX,RR,.325,.848)):
        for s in (1, -1):
            e = wheel(M, R, w, 'W'); e.location = (ax, s*yo, R); e.rotation_euler = (0, .25*(ax > 0)+.1, 0 if s > 0 else math.pi); wheels.append(e)
    root = link('CAR', None)
    for o in [b, c]+objs+wheels: o.parent = root
    return root, M
