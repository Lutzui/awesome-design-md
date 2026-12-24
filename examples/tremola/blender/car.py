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

# ---------- Karosserie
YF = [0, .40, .64, .82, .945, 1, 1, .995, .955, .75, .40, 0]
ST = [ # x, sweep, W, z(0..8), scallop auf Linie 6
 (-2.345,.52,.86,[.555,.555,.550,.545,.535,.515,.44,.37,.31],1),
 (-2.300,.52,.92,[.630,.630,.628,.622,.605,.555,.44,.32,.20],1),
 (-2.040,.38,.97,[.715,.715,.715,.735,.695,.600,.46,.30,.155],1),
 (-1.740,.17,.985,[.775,.772,.775,.822,.775,.640,.47,.30,.145],1),
 (-1.400,.05,.995,[.822,.817,.808,.880,.822,.665,.47,.30,.145],1),
 (-1.020,0,.985,[.865,.856,.830,.868,.818,.672,.47,.30,.145],.985),
 (-.560,0,.955,[.912,.902,.868,.842,.800,.680,.48,.30,.145],.945),
 (-.080,0,.935,[.93,.93,.895,.838,.795,.688,.48,.30,.145],.930),
 (.420,0,.945,[.93,.93,.900,.850,.806,.700,.49,.31,.150],.940),
 (.880,0,.985,[.95,.95,.930,.900,.848,.715,.50,.32,.155],.975),
 (1.320,0,1.01,[.965,.965,.955,.948,.880,.725,.50,.33,.165],1),
 (1.720,-.06,1.00,[.975,.975,.968,.950,.880,.728,.50,.34,.200],1),
 (2.060,-.18,.965,[.985,.985,.978,.945,.875,.735,.52,.38,.270],1),
 (2.270,-.32,.925,[1.005,1.005,.995,.950,.875,.745,.56,.43,.340],1),
 (2.290,-.34,.900,[.930,.930,.925,.895,.835,.745,.58,.46,.380],1),
]
def body():
    rings = []
    for x, sw, W, z, sc in ST:
        zz = z + [z[8]-.008]*3; r = []
        for i, f in enumerate(YF):
            y = f*W*(sc if i in (6,) else 1)
            r.append((x + sw*(abs(y)/.95)**2.4, y, zz[i]))
        rings.append(r)
    N = len(ST)
    def cr(ja, jb, ia, ib):
        if ja == jb == N-2 and max(ia, ib) <= 4: return .75     # Abrisskante Heck
        if ja != jb and ia == ib == 8: return .55               # Schwellerkante
        if ja != jb and ia == ib == 4 and 4 <= min(ja, jb) <= 11: return .30  # Schulterlinie
        return 0
    o = ring_loft('Body', rings, cr, 5)
    # ausgestellte Radläufe
    for v in o.data.vertices:
        c = v.co
        if abs(c.y) > .6 and c.z > .12:
            for ax, R, amt in ((FX, .415, .030), (RX, .425, .038)):
                d = math.hypot(c.x-ax, c.z-.35)
                c.y += math.copysign(amt*math.exp(-((d-R)/.10)**2), c.y)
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
 (-.92,.42,.83,.62,.76),(-.50,.40,1.025,.655,.815),(-.06,.26,1.222,.615,.845),(.40,.08,1.292,.580,.855),
 (.85,0,1.272,.560,.850),(1.25,-.02,1.200,.525,.800),(1.62,-.04,1.100,.480,.700),(1.95,-.06,1.005,.430,.590),(2.16,-.08,.930,.380,.500)]
def cabin():
    rings = []
    for x, sw, zt, wr, wb in CB:
        zb = min(.86, zt-.05); r = []
        for y, z in [(0,zt),(wr*.5,zt-.004),(wr*.84,zt-.020),(wr*1.0,zt-.062),(wr*.45+wb*.55,(zt-.06)*.5+zb*.5),(wb,zb),
                     (wb,zb-.08),(wb*.98,zb-.16),(wb*.9,zb-.2),(wb*.6,zb-.2),(wb*.3,zb-.2),(0,zb-.2)]:
            r.append((x+sw*(y/.8)**2.2, y, z))
        rings.append(r)
    return ring_loft('Cabin', rings, lambda ja,jb,ia,ib: .35 if ja!=jb and ia==ib==3 else 0, 5)

# ---------- Masken (Seiten- und Draufprojektion), 1500 px/m
PX = 1500; X0, X1, Z1, Y1 = -2.45, 2.45, 1.40, 1.05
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
def masks():
    W, H = int((X1-X0)*PX), int(Z1*PX); HT = int(2*Y1*PX)
    # Seitenscheibe (DLO)
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    dlo = spline([(-.40,.885),(-.14,1.045),(.12,1.150),(.42,1.198),(.78,1.180),(1.10,1.108),(1.42,.990),(1.36,.945),(.95,.915),(.40,.895),(0,.885)], True)
    d.polygon([P(*p) for p in dlo], fill=255)
    a = save(g.filter(ImageFilter.GaussianBlur(1)), 'm_dlo.png')
    # Front-/Heckscheibe von oben
    g = Image.new('L', (W, HT), 0); d = ImageDraw.Draw(g)
    ws = [(-1.10,0),(-1.05,.45),(-.86,.72),(-.62,.775),(-.40,.715),(-.12,.625),(.10,.545),(.17,.30),(.19,0)]
    rs = [(1.02,0),(1.03,.25),(1.10,.415),(1.40,.385),(1.72,.330),(1.79,.18),(1.80,0)]
    for sh in (ws, rs):
        s = spline(sh); d.polygon([PT(*p) for p in s]+[PT(x,-y) for x,y in s[::-1]], fill=255)
    b = save(g.filter(ImageFilter.GaussianBlur(1)), 'm_top_glass.png')
    # Fugen Seite
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g); w = 7
    door = spline([(-.40,.86),(-.52,.74),(-.60,.56),(-.60,.36),(-.55,.262),(-.42,.235)])+[(.42,.235)]+spline([(.42,.235),(.62,.262),(.74,.36),(.84,.54),(.86,.70),(.80,.90)])
    d.line([P(*p) for p in door], fill=255, width=w, joint='curve')
    d.line([P(*p) for p in spline([(-1.95,.64),(-1.83,.50),(-1.80,.40)])], fill=255, width=w, joint='curve')
    d.line([P(*p) for p in spline([(1.78,.42),(1.83,.60),(2.00,.735),(2.2,.79)])], fill=255, width=w, joint='curve')
    d.line([P(*p) for p in spline([(.36,.722),(.40,.732),(.56,.738),(.60,.730),(.56,.716),(.40,.710)], True)], fill=255, width=4, joint='curve')
    c = save(g.filter(ImageFilter.GaussianBlur(1.6)), 'm_seam_side.png')
    # Fugen oben: Haube, Heckklappe, Haubenfalz
    g = Image.new('L', (W, HT), 0); d = ImageDraw.Draw(g)
    for s in (1,-1):
        d.line([PT(x,s*y) for x,y in spline([(-2.12,0),(-2.10,.40),(-1.98,.62),(-1.70,.685),(-1.2,.70),(-.82,.745),(-.62,.83)])], fill=255, width=w, joint='curve')
        d.line([PT(x,s*y) for x,y in spline([(1.00,.50),(1.5,.52),(1.95,.60),(2.12,.70)])], fill=255, width=w, joint='curve')
    e = save(g.filter(ImageFilter.GaussianBlur(1.6)), 'm_seam_top.png')
    # schwarze Unterkante (Schweller/Splitter)
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    lo = [(-2.45,.235),(-1.8,.225),(-1.0,.225),(-.5,.215),(.5,.225),(.9,.26),(1.75,.34),(2.05,.455),(2.45,.475)]
    d.polygon([P(*p) for p in spline(lo)]+[P(2.45,0),P(-2.45,0)], fill=255)
    # Entlüftung hinter dem Vorderrad
    d.polygon([P(*p) for p in spline([(-.93,.60),(-.80,.625),(-.66,.60),(-.70,.52),(-.80,.38),(-.88,.33),(-.90,.44)], True)], fill=255)
    f = save(g.filter(ImageFilter.GaussianBlur(1)), 'm_black_side.png')
    return dict(dlo=a, topglass=b, seam_s=c, seam_t=e, black_s=f)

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
        dlo, top = glass
        gl = N.new('ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value = (.004,.005,.006,1); gl.inputs['Roughness'].default_value = .012; gl.inputs['IOR'].default_value = 1.55
        f = math_(N, L, 'MAXIMUM', math_(N, L, 'MULTIPLY', proj(N, L, dlo, 'side'), math_(N, L, 'GREATER_THAN', normal_axis(N, L, 1), .30)), proj(N, L, top, 'top'))
        ms = N.new('ShaderNodeMixShader'); L.new(f, ms.inputs[0]); L.new(cur, ms.inputs[1]); L.new(gl.outputs[0], ms.inputs[2]); cur = ms.outputs[0]
    if seam is not None:
        ms = N.new('ShaderNodeMixShader'); L.new(seam, ms.inputs[0]); L.new(cur, ms.inputs[1]); L.new(dark.outputs[0], ms.inputs[2]); cur = ms.outputs[0]
    L.new(cur, out.inputs[0]); return m

# ---------- Räder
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
    # Speichen: 7 Doppelspeichen
    V, F = [], []; ns = 7; yo = h*.90
    for s in range(ns):
        for side in (-1, 1):
            base = 2*math.pi*s/ns; sec = []
            for t, r in ((0,.030),(.18,.070),(.55,rr*.62),(.85,rr*.88),(1,rr-.008)):
                ang = base + side*(.10+.155*t**1.2); wd = (.017-.004*t) ; yy = yo - .040*(1-t)**1.6 - .004; dp = .030-.010*t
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

def lettering(bvh, txt, size, z, mat, objs):
    fc = bpy.data.curves.new('txt', 'FONT'); fc.body = txt; fc.size = size; fc.space_character = 2.1; fc.align_x = 'CENTER'
    o = bpy.data.objects.new('txt', fc); bpy.context.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me)
    top = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]+bm.edges[:]+bm.verts[:])
    up = {v for v in top['geom'] if isinstance(v, bmesh.types.BMVert)}
    for v in bm.verts:
        y, zz = v.co.x, z+v.co.y; h = bvh.ray_cast(Vector((4,y,zz)), Vector((-1,0,0)))
        v.co = Vector((h[0].x+(.004 if v in up else -.002), y, zz))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    t = bpy.data.objects.new('Lettering', me); bpy.context.collection.objects.link(t); objs.append(t)

def build(color='rosso'):
    mk = masks()
    M = dict(black=simple('Black', (.004,.004,.004), .7), tire=simple('Tire', (.012,.012,.012), .62), rim=simple('Rim', (.10,.10,.105), .26, 1, coat=.6),
             disc=simple('Disc', (.22,.21,.20), .32, 1), caliper=simple('Caliper', (.45,.45,.46), .35, .9),
             led=simple('LED', (1,1,1), .3, emit=(.92,.96,1), estr=26), tail=simple('Tail', (.3,0,0), .3, emit=(1,.012,.004), estr=16),
             gloss=simple('GlossBlack', (.006,.006,.007), .10, coat=1), chrome=simple('Exhaust', (.35,.34,.33), .22, 1))
    M['paint'] = paint('Paint', color, mk['black_s'], [(mk['seam_s'],'side',1),(mk['seam_t'],'top',2)])
    M['cabin'] = paint('PaintCabin', color, None, [], (mk['dlo'], mk['topglass']))
    b = body(); b.data.materials.append(M['paint'])
    bvh = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get())
    # Lichtleisten vor dem Boolean projizieren
    objs = []
    f = [(-4, y, .628-.030*abs(y/.85)**2) for y in [i/60*.86 for i in range(28, 61)]]
    for s in (1,-1): objs.append(strip(bvh, [(x, s*y, z) for x,y,z in f], (1,0,0), .0065, M['led'], 'DRL'))
    f2 = [(-4, y, .628-.030*abs(y/.85)**2) for y in [i/60*.86 for i in range(27, 62)]]
    for s in (1,-1): objs.append(strip(bvh, [(x, s*y, z) for x,y,z in f2], (1,0,0), .017, M['gloss'], 'DRLbase', lift=-.0105))
    lettering(bvh, 'TREMOLA', .052, .640, M['chrome'], objs)
    t = [(4, y, .845-.03*abs(y/.9)**3) for y in [i/80*.90 for i in range(-80, 81)]]
    objs.append(strip(bvh, t, (-1,0,0), .0085, M['tail'], 'TailBar'))
    cuts = [cutter_cyl(ax, .35, R, s*.62 if s>0 else -1.3, 1.3 if s>0 else -.62) for ax, R in ((FX,.402),(RX,.412)) for s in (1,-1)]
    # Lufteinlass Front, Diffusor
    def tp(v): v.co.y *= (1.0 if v.co.z > 0 else .86)
    cuts.append(rounded_box('mouth', (-2.30,0,.385), (.56,1.18,.150), .045, (0,0,0), tp))
    for s in (1,-1): cuts.append(rounded_box('duct', (-2.02,s*.80,.375), (.55,.115,.20), .035, (0,0,s*-.55)))
    cuts.append(rounded_box('diff', (2.30,0,.395), (.50,1.22,.15), .03))
    cut(b, cuts, M['black'])
    c = cabin(); c.data.materials.append(M['cabin'])
    # Grill-Lamellen
    for k in range(5):
        r = rounded_box('slat', (-2.10+.012*k,0,.335+.026*k), (.05,.98+.012*k,.004), .0015); r.data.materials.append(M['gloss']); objs.append(r)
    # Splitter & Diffusorfinnen
    for y in (-.42,-.21,0,.21,.42):
        r = rounded_box('fin', (1.96,y,.315), (.40,.010,.13), .004); r.data.materials.append(M['gloss']); objs.append(r)
    for s in (1,-1):
        for dy in (0,.115):
            e = lathe('exh', [(.030,-.10),(.040,-.10),(.044,.10),(.046,.112),(.043,.118),(.039,.112),(.036,-.08)], M['chrome'], 64)
            e.rotation_euler = (0,0,-math.pi/2); e.location = (2.02, s*(.60-dy), .405); objs.append(e)
        # Spiegel
        mr = rounded_box('mirror', (-.36,s*.965,.940), (.115,.185,.095), .040, (0,.10,s*.10)); subd(mr,2); apply_mods(mr); mr.data.shade_smooth(); mr.data.materials.append(M['gloss']); objs.append(mr)
        st = rounded_box('stalk', (-.355,s*.865,.905), (.05,.13,.014), .006, (s*.30,0,0)); st.data.materials.append(M['gloss']); objs.append(st)
    wheels = []
    for ax, R, w, yo in ((FX,FR,.265,.852),(RX,RR,.315,.842)):
        for s in (1,-1):
            e = wheel(M, R, w, 'W'); e.location = (ax, s*yo, R); e.rotation_euler = (0, .25*(ax>0)+.1, 0 if s>0 else math.pi); wheels.append(e)
    root = bpy.data.objects.new('CAR', None); bpy.context.collection.objects.link(root)
    for o in [b, c]+objs+wheels: o.parent = root
    return root, M
