"""Explain3D render engine. Runs inside Blender (or the bpy module):  python engine.py job.json
job.json = {story, out, quality, only?}.  Every spoken line is a real moving shot as long as the speech ("sec"); its last picture is held for the pause after it.
Scenes with "anim" are the moving explainers in motion.py; the others are real places with objects on a table."""
import bpy, json, math, os, random, sys, tempfile, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
R = math.radians
QUALITY = {   # w, h, fps, samples: EEVEE (graphics card), Cycles on GPU, Cycles on CPU
    "preview": (854, 480, 12, 12, 24, 8),
    "hd": (1920, 1080, 24, 16, 32, 16),
    "4k": (3840, 2160, 24, 8, 24, 12),
}
FONT = None


# ------------------------------------------------------------------ materials
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]


_M = {}
def mat(key, col="#cccccc", rough=.5, metal=0, bump=0, scale=60, emit=0, trans=0, coat=0, ior=1.45, sss=0):
    k = (key, col, rough, metal, bump, scale, emit, trans, coat)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(key); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(col); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .08
    if sss: b.inputs["Subsurface Weight"].default_value = sss
    if emit: b.inputs["Emission Color"].default_value = srgb(col); b.inputs["Emission Strength"].default_value = emit
    if bump or rough > .15:
        co = n.nodes.new("ShaderNodeTexCoord"); t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6
        n.links.new(co.outputs["Object"], t.inputs["Vector"])
        r = n.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = max(.02, rough * .8); r.inputs["To Max"].default_value = min(1, rough * 1.2)
        n.links.new(t.outputs["Fac"], r.inputs["Value"]); n.links.new(r.outputs["Result"], b.inputs["Roughness"])
        if bump:
            u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .004
            n.links.new(t.outputs["Fac"], u.inputs["Height"]); n.links.new(u.outputs["Normal"], b.inputs["Normal"])
    _M[k] = m; return m


def wood(key="wood", dark="#3a2213", light="#8a5a34", rough=.38, stretch=(1.2, 14, 14), coat=.25):
    k = ("wood", key, dark, light)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(key); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]; L = n.links.new
    co = n.nodes.new("ShaderNodeTexCoord"); mp = n.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    a = n.nodes.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 2.2; a.inputs["Detail"].default_value = 9; a.inputs["Distortion"].default_value = 1.1
    f = n.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 26; f.inputs["Detail"].default_value = 4
    r = n.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = srgb(dark)
    r.color_ramp.elements[1].position = .68; r.color_ramp.elements[1].color = srgb(light)
    u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .18; u.inputs["Distance"].default_value = .002
    L(co.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], a.inputs["Vector"]); L(mp.outputs["Vector"], f.inputs["Vector"])
    L(a.outputs["Fac"], r.inputs["Fac"]); L(r.outputs["Color"], b.inputs["Base Color"]); L(f.outputs["Fac"], u.inputs["Height"]); L(u.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .15
    _M[k] = m; return m


# ------------------------------------------------------------------ mesh helpers
def put(ob, m=None, parent=None, bevel=0, smooth=False, seg=3):
    if m: ob.data.materials.clear(); ob.data.materials.append(m)
    if parent: ob.parent = parent
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
    if bevel:
        b = ob.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
        ob.modifiers.new("n", "WEIGHTED_NORMAL")
        for p in ob.data.polygons: p.use_smooth = True
    return ob


def box(size, loc=(0, 0, 0), m=None, parent=None, bevel=.004, rot=(0, 0, 0)):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new("box"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("box", me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; return put(o, m, parent, bevel)


def cyl(r, h, loc=(0, 0, 0), m=None, parent=None, bevel=.003, rot=(0, 0, 0), r2=None, v=64):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, rotation=rot)
    return put(bpy.context.object, m, parent, bevel, True) if bevel else _flat(put(bpy.context.object, m, parent))


def _flat(o):
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o


def ball(r, loc, m, parent=None, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc); o = bpy.context.object; o.scale = sc
    return put(o, m, parent, 0, True)


def torus(R1, r, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=r, major_segments=64, minor_segments=18, location=loc, rotation=rot)
    return put(bpy.context.object, m, parent, 0, True)


def rod(a, b, r, m, parent=None):
    a, b = Vector(a), Vector(b); d = b - a; o = cyl(r, d.length, (a + b) / 2, m, parent, 0, v=24); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o


def poly(pts, depth, loc, m, parent=None, rot=(R(90), 0, 0), bevel=.004):
    cu = bpy.data.curves.new("poly", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (q[0], q[1], 0, 1)
    s.use_cyclic_u = True; o = bpy.data.objects.new("poly", cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(m)
    if parent: o.parent = parent
    return o


def text(s, size, loc, m, parent=None, rot=(R(90), 0, 0), maxw=None, maxh=None, align="CENTER", ext=.0006, line=1.05):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = ext; cu.font = FONT; cu.space_line = line
    cu.materials.append(m); o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    k = 1
    if maxw and o.dimensions.x > maxw: k = maxw / o.dimensions.x
    if maxh and o.dimensions.y * k > maxh: k = maxh / o.dimensions.y
    o.scale = (k, k, k); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o


def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o


def wrap(s, n):
    out, cur = [], ""
    for w in str(s).split():
        if cur and len(cur) + len(w) + 1 > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return "\n".join(out + [cur])


def fill(s, w, h, cap, *a, **k):
    """biggest text that fits a w x h area, with the best line breaks"""
    s = " ".join(str(s or "").split()); best = (0, s)
    if not s: return None
    for n in range(4, 30):
        t = wrap(s, n); L = t.split("\n"); z = min(cap, w / (max(map(len, L)) * .56), h / (len(L) * 1.22))
        if z > best[0] * 1.02: best = (z, t)
    return text(best[1], best[0], *a, maxw=w, maxh=h, line=1.1, **k) if s else None


INK = lambda: mat("ink", "#16181c", .5)
STEEL = lambda: mat("steel", "#b9bdc2", .28, 1, .05, 200)
BRASS = lambda: mat("brass", "#c59a4a", .25, 1, .05, 120)
DARK = lambda: mat("darkmetal", "#1b1d21", .42, .6, .12, 260)
PAPER = lambda: mat("paper", "#f2ede1", .85, 0, .12, 180)
GLASS = lambda: mat("glass", "#ffffff", .02, 0, trans=1, ior=1.5)


# ------------------------------------------------------------------ props: every one stands on z=0, about 0.35 m tall, facing -Y
def p_document(e, c, t):
    b = empty((0, .03, .0), e); b.rotation_euler = (R(-14), 0, 0)
    box((.27, .012, .37), (0, .008, .19), wood("clip", "#4a2f1b", "#9a6b41"), b, .006)
    for i in range(4): box((.235, .0012, .325), (random.uniform(-.003, .003), -.0006 - i * .0014, .182), PAPER(), b, 0, (0, random.uniform(-.012, .012), 0))
    box((.1, .02, .03), (0, -.006, .365), STEEL(), b, .006)
    fill(t, .2, .27, .06, (0, -.0075, .185), INK(), b)

def p_book(e, c, t):
    cover = mat("cover" + c, c, .55, 0, .35, 220)
    b = empty((0, .05, 0), e); b.rotation_euler = (R(-10), 0, 0)
    box((.27, .062, .35), (.006, 0, .185), PAPER(), b, .002)
    for y in (-.036, .036): box((.285, .007, .37), (0, y, .185), cover, b, .003)
    o = cyl(.0395, .37, (-.142, 0, .185), cover, b, .002); o.scale = (.45, 1, 1)
    fill(t, .21, .2, .062, (0, -.0405, .2), mat("foil", "#ffe2a0", .35, .3), b)
    box((.2, .001, .004), (0, -.0402, .335), BRASS(), b, 0); box((.2, .001, .004), (0, -.0402, .04), BRASS(), b, 0)

def p_books(e, c, t):
    z = 0
    for i, col in enumerate(["#23405e", c, "#6d2a2a", "#2f4d38"]):
        b = empty((random.uniform(-.015, .015), 0, z), e); b.rotation_euler = (0, 0, random.uniform(-.18, .18)); h = [.055, .045, .06, .04][i]
        box((.3, .21, h - .01), (.004, .004, h / 2), PAPER(), b, .002); cv = mat("cover" + col, col, .55, 0, .35, 220)
        for q in (.003, h - .003): box((.31, .22, .006), (0, 0, q), cv, b, .002)
        box((.31, .006, h), (0, -.11, h / 2), cv, b, .003)
        if i == 1: text(wrap(t, 30), .026, (0, -.1142, h / 2), BRASS(), b, maxw=.27, maxh=.036)
        z += h

def p_laptop(e, c, t):
    al = mat("alu", "#8f949b", .32, 1, .06, 300)
    box((.4, .27, .014), (0, -.02, .009), al, e, .005)
    for r in range(4):
        for k in range(12): box((.0255, .02, .004), (-.165 + k * .03, .035 - r * .025, .0175), DARK(), e, .002)
    box((.12, .07, .001), (0, -.1, .0165), mat("pad", "#7f848b", .25, 1), e, 0)
    b = empty((0, .112, .014), e); b.rotation_euler = (R(-16), 0, 0)
    box((.4, .008, .262), (0, 0, .134), al, b, .005); box((.385, .001, .246), (0, -.0046, .135), mat("bez", "#050506", .1), b, 0)
    box((.37, .001, .228), (0, -.0054, .136), mat("scr", "#dfe9f7", .3, emit=.75), b, 0)
    box((.37, .001, .022), (0, -.0062, .239), mat("scrbar", c, .4, emit=.5), b, 0)
    fill(t, .33, .165, .062, (0, -.0068, .122), mat("scrink", "#0c1524", .6), b, ext=0)

def p_phone(e, c, t):
    b = empty((0, .02, 0), e); b.rotation_euler = (R(-13), 0, 0)
    box((.175, .014, .35), (0, 0, .185), DARK(), b, .02); box((.162, .001, .335), (0, -.0076, .185), mat("scr", "#dfe9f7", .3, emit=.75), b, 0)
    box((.13, .001, .1), (0, -.0084, .275), mat("bub" + c, c, .4, emit=.35), b, 0)
    fill(t, .115, .085, .034, (0, -.0096, .275), mat("white", "#ffffff", .5, emit=.4), b, ext=0)
    for i in range(3): box((.09 - i * .015, .001, .012), (-.02 + i * .006, -.0084, .17 - i * .03), mat("gl", "#a9b4c4", .5), b, 0)
    box((.1, .09, .012), (0, .03, .006), STEEL(), e, .004)

def p_server(e, c, t):
    led = [mat("ledg", "#3dff8b", .3, emit=9), mat("ledb", "#46b4ff", .3, emit=9), mat("leda", "#ffb03a", .3, emit=9)]
    box((.36, .26, .36), (0, .02, .18), DARK(), e, .008)
    for i in range(5):
        z = .042 + i * .069; box((.335, .012, .058), (0, -.114, z), mat("unit", "#2b2f35", .35, .8, .08, 200), e, .003)
        for k in range(12): cyl(.0055, .004, (-.06 + k * .017, -.1205, z), mat("hole", "#050506", .8), e, 0, (R(90), 0, 0), v=6)
        for k in range(3): ball(.0045, (-.145 + k * .017, -.121, z + .01), led[(i + k) % 3 if random.random() > .3 else 0], e)
        box((.045, .004, .006), (-.128, -.121, z - .013), STEEL(), e, .001)

def p_database(e, c, t):
    a = mat("dbm" + c, c, .3, .75, .05, 160, coat=.4)
    for i in range(3): cyl(.15, .098, (0, .02, .055 + i * .112), a, e, .012); (cyl(.143, .016, (0, .02, .111 + i * .112), mat("dbg", "#7fd8ff", .3, emit=2.2), e, 0) if i < 2 else None)

def p_robot(e, c, t):
    w = mat("shell", "#eef0f2", .22, 0, coat=.6); k = mat("visor", "#07090c", .06, 0, coat=1)
    o = ball(.105, (0, .02, .125), w, e, (1, .85, 1.02)); ball(.035, (0, -.062, .15), mat("chest" + c, c, .3, emit=1.6), e, (1, .4, 1))
    cyl(.03, .04, (0, .02, .235), DARK(), e); o = box((.2, .15, .135), (0, .015, .3), w, e, .045); o.modifiers["b"].segments = 8
    o = box((.165, .02, .085), (0, -.056, .3), k, e, .009)
    for x in (-.036, .036): cyl(.0135, .004, (x, -.068, .303), mat("eye", "#6fe3ff", .3, emit=7), e, 0, (R(90), 0, 0)); 
    for s in (-1, 1): ball(.032, (s * .118, .02, .17), DARK(), e); rod((s * .12, .02, .165), (s * .135, -.03, .085), .017, w, e); ball(.024, (s * .136, -.034, .078), DARK(), e)
    cyl(.004, .05, (0, .02, .39), STEEL(), e, 0); ball(.011, (0, .02, .418), mat("chest" + c, c, .3, emit=1.6), e); cyl(.085, .025, (0, .02, .0125), DARK(), e, .006)

def p_person(e, c, t):
    w = wood("mann", "#a9743f", "#dcae74", .35, (3, 3, 12), .4); j = wood("mannj", "#7a4c26", "#a9743f", .4, (6, 6, 6))
    cyl(.075, .018, (0, .02, .009), j, e, .005); rod((0, .035, .01), (0, .035, .2), .004, STEEL(), e)
    for s in (-1, 1):
        rod((s * .026, .02, .195), (s * .032, .005, .11), .0165, w, e); ball(.0165, (s * .032, .005, .107), j, e); rod((s * .032, .005, .104), (s * .034, .015, .035), .0135, w, e); ball(.019, (s * .034, .003, .029), w, e, (.8, 1.6, .6))
        rod((s * .062, .02, .29), (s * .088, 0, .225), .0125, w, e); ball(.0125, (s * .088, 0, .223), j, e); rod((s * .088, 0, .22), (s * .06, -.055, .24), .0105, w, e); ball(.013, (s * .055, -.063, .244), w, e, (.9, 1.3, 1)); ball(.017, (s * .06, .02, .292), j, e)
    ball(.04, (0, .02, .203), w, e, (1, .75, .75)); ball(.05, (0, .02, .268), w, e, (1.05, .72, 1.05)); ball(.022, (0, .02, .233), j, e); cyl(.012, .03, (0, .02, .325), j, e); ball(.038, (0, .016, .362), w, e, (.84, .95, 1.15))

def p_magnifier(e, c, t):
    b = empty((0, .02, 0), e); b.rotation_euler = (R(-8), R(24), 0)
    torus(.1, .011, (0, 0, .27), BRASS(), b, (R(90), 0, 0)); o = ball(.098, (0, 0, .27), GLASS(), b, (1, .09, 1)); cyl(.013, .035, (0, 0, .15), BRASS(), b, .003); cyl(.017, .13, (0, 0, .072), wood("hand", "#2a150b", "#5b3018"), b, .008)

def p_lock(e, c, t):
    b = BRASS(); box((.21, .075, .17), (0, .01, .09), b, e, .02)
    for s in (-1, 1): rod((s * .066, .01, .16), (s * .066, .01, .245), .014, STEEL(), e)
    bpy.ops.mesh.primitive_torus_add(major_radius=.066, minor_radius=.014, major_segments=64, minor_segments=18, location=(0, .01, .245), rotation=(R(90), 0, 0)); put(bpy.context.object, STEEL(), e, 0, True)
    cyl(.018, .006, (0, -.029, .1), INK(), e, 0, (R(90), 0, 0)); box((.013, .006, .045), (0, -.029, .075), INK(), e, .002)

def p_shield(e, c, t):
    P = []; n = 24
    for i in range(n + 1): a = i / n; P.append((-.12 + .24 * a, .33 + .02 * math.sin(math.pi * a)))
    for i in range(1, n): a = i / n; P.append((.12 * (1 - a ** 2.2), .33 - .31 * a))
    P.append((0, .015)); P += [(-x, y) for x, y in reversed(P[n + 1:-1])]
    poly(P, .03, (0, .03, 0), STEEL(), e, bevel=.008); q = [(x * .82, .19 + (y - .19) * .84) for x, y in P]; poly(q, .042, (0, .028, 0), mat("sh" + c, c, .3, .4, coat=.8), e)
    poly([(-.055, .19), (-.038, .207), (-.012, .18), (.045, .247), (.062, .23), (-.012, .146)], .052, (0, .026, 0), mat("wh", "#f7f7f5", .35), e, bevel=.002); box((.14, .09, .018), (0, .03, .009), DARK(), e, .005)

def p_scale(e, c, t):
    b = BRASS(); cyl(.085, .02, (0, .02, .01), wood("base"), e, .006); cyl(.009, .33, (0, .02, .18), b, e, 0); ball(.016, (0, .02, .35), b, e)
    a = R(7); L = (-.145 * math.cos(a), .02, .325 + .145 * math.sin(a)); Q = (.145 * math.cos(a), .02, .325 - .145 * math.sin(a)); rod(L, Q, .006, b, e)
    for p in (L, Q):
        for k in range(3): th = k * 2.09; rod(p, (p[0] + .055 * math.cos(th), .02 + .055 * math.sin(th), p[2] - .15), .0012, b, e)
        cyl(.045, .016, (p[0], .02, p[2] - .155), b, e, .003, r2=.062)
    ball(.026, (Q[0], .02, Q[2] - .125), mat("wt" + c, c, .3, .2, coat=.5), e)

def p_bulb(e, c, t):
    cyl(.07, .02, (0, .02, .01), wood("base"), e, .006); cyl(.032, .075, (0, .02, .055), BRASS(), e, .004)
    for i in range(4): torus(.032, .004, (0, .02, .035 + i * .015), BRASS(), e)
    ball(.095, (0, .02, .2), GLASS(), e, (1, 1, 1.08)); f = mat("fil", "#ffb765", .4, emit=38)
    for s in (-1, 1): rod((s * .014, .02, .1), (s * .022, .02, .185), .0016, STEEL(), e)
    for i in range(6): rod((-.022 + i * .0074, .02, .185 + .016 * (i % 2)), (-.0146 + i * .0074, .02, .185 + .016 * ((i + 1) % 2)), .0022, f, e)

def p_gear(e, c, t):
    def g(r, n, loc, m, d):
        P = []
        for i in range(n):
            for da, q in ((-.3, r), (-.16, r * 1.17), (.16, r * 1.17), (.3, r)): a = (i + da) * 2 * math.pi / n; P.append((q * math.cos(a), q * math.sin(a)))
        poly(P, d, loc, m, e, bevel=.003); cyl(r * .3, d * 1.6, loc, DARK(), e, .003, (R(90), 0, 0)); torus(r * .68, .006, (loc[0], loc[1] - d / 2, loc[2]), m, e, (R(90), 0, 0))
    g(.105, 14, (-.045, .03, .14), STEEL(), .035); g(.066, 9, (.118, .03, .245), BRASS(), .035); box((.26, .09, .016), (0, .03, .008), DARK(), e, .004); box((.02, .02, .24), (.118, .06, .12), DARK(), e, .003)

def p_chip(e, c, t):
    b = empty((0, .05, .0), e); b.rotation_euler = (R(-18), 0, 0); pcb = mat("pcb", "#0f4a33", .35, 0, .15, 90, coat=.5); au = mat("gold", "#e0b04b", .2, 1)
    box((.33, .008, .33), (0, 0, .17), pcb, b, .004); box((.17, .02, .17), (0, -.012, .17), mat("epoxy", "#17181a", .5, 0, .1, 300), b, .004)
    for i in range(12):
        q = -.077 + i * .014
        for x, z, s in ((q, .264, (.006, .004, .022)), (q, .076, (.006, .004, .022)), (.094, .17 + q, (.022, .004, .006)), (-.094, .17 + q, (.022, .004, .006))): box(s, (x, -.007, z), au, b, .001)
    for i in range(14): box((random.choice([.012, .02]), .008, .009), (random.choice([-.145, -.125, .125, .145]), -.008, .03 + i * .021), random.choice([STEEL(), INK(), au]), b, .001)
    fill(t, .145, .12, .06, (0, -.0228, .17), mat("silk", "#d9dde2", .5), b, ext=0)

def p_box(e, c, t):
    k = mat("card", "#a9793f", .85, 0, .3, 70); box((.32, .24, .24), (0, .02, .12), k, e, .004); box((.055, .242, .001), (0, .02, .2408), mat("tape", "#d8bd8c", .3, coat=.4), e, 0); box((.055, .001, .06), (0, -.1006, .21), mat("tape", "#d8bd8c", .3, coat=.4), e, 0)
    box((.18, .001, .1), (0, -.1008, .11), PAPER(), e, 0); fill(t, .16, .085, .045, (0, -.1016, .11), INK(), e, ext=0)

def p_blocks(e, c, t):
    for i in range(4):
        x, z = [(-.1, .055), (.022, .055), (-.045, .167), (.14, .055)][i]; o = box((.108, .108, .108), (x, .02, z), wood("blk%d" % i, "#b98a55", "#e0bb86", .45, (3, 9, 9)), e, .008, (0, 0, random.uniform(-.14, .14)))
        text(str(i + 1), .075, (0, -.0546, 0), mat("blkc" + c, c, .5), o)

def p_network(e, c, t):
    P = [(0, .02, .2), (-.12, 0, .29), (.125, .05, .3), (-.13, .04, .11), (.12, -.01, .12), (.005, .06, .345), (.02, -.03, .06)]
    for i in range(1, 7): rod(P[0], P[i], .005, STEEL(), e)
    for a, b in ((1, 5), (5, 2), (3, 6), (6, 4)): rod(P[a], P[b], .004, STEEL(), e)
    for i, p in enumerate(P): ball(.036 if i == 0 else .024, p, mat("nd" + (c if i % 2 == 0 else "w"), c if i % 2 == 0 else "#e8e6e0", .2, 0, coat=.8), e)
    cyl(.06, .016, (.02, .02, .008), DARK(), e, .004); rod((.02, .02, .01), P[6], .005, STEEL(), e)

def p_board(e, c, t):
    b = empty((0, .06, 0), e); b.rotation_euler = (R(-11), 0, 0); w = wood("easel", "#7a5230", "#b98a5a")
    box((.44, .014, .3), (0, 0, .22), w, b, .004); box((.415, .004, .275), (0, -.0075, .22), mat("wb", "#f6f7f5", .16, coat=.7), b, .001)
    for s in (-1, 1): box((.018, .014, .4), (s * .16, .014, .2), w, b, .003)
    rod((0, .012, .36), (0, .16, .02), .007, w, b); fill(t, .37, .22, .085, (0, -.0104, .22), mat("marker" + c, c, .5), b, ext=0)

def p_globe(e, c, t):
    cyl(.07, .018, (0, .02, .009), wood("base"), e, .006); cyl(.009, .05, (0, .02, .04), BRASS(), e, 0); torus(.137, .005, (0, .02, .2), BRASS(), e, (R(90), 0, 0))
    m = bpy.data.materials.get("earth")
    if not m:
        m = bpy.data.materials.new("earth"); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]; q = n.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 11; q.inputs["Detail"].default_value = 8
        r = n.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .5; r.color_ramp.elements[0].color = srgb("#1d4e74"); r.color_ramp.elements[1].position = .53; r.color_ramp.elements[1].color = srgb("#8a8a4e")
        co = n.nodes.new("ShaderNodeTexCoord"); n.links.new(co.outputs["Object"], q.inputs["Vector"]); n.links.new(q.outputs["Fac"], r.inputs["Fac"]); n.links.new(r.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .3; b.inputs["Coat Weight"].default_value = .5
    ball(.125, (0, .02, .2), m, e)

def p_envelope(e, c, t):
    b = empty((0, .03, 0), e); b.rotation_euler = (R(-12), 0, 0); k = mat("env", "#e9dcc0", .8, 0, .2, 160)
    box((.36, .012, .24), (0, 0, .125), k, b, .003); poly([(-.178, .12), (.178, .12), (0, -.015)], .002, (0, -.0075, .125), mat("env2", "#dccba6", .8, 0, .2, 160), b, bevel=.001)
    cyl(.026, .008, (0, -.012, .12), mat("wax", "#8e1d1d", .35, coat=.6), b, .003, (R(90), 0, 0))

def p_clock(e, c, t):
    cyl(.15, .045, (0, .03, .18), DARK(), e, .01, (R(90), 0, 0)); cyl(.136, .004, (0, .005, .18), mat("face", "#f7f5ef", .4), e, 0, (R(90), 0, 0)); torus(.142, .008, (0, .004, .18), STEEL(), e, (R(90), 0, 0))
    for i in range(12): a = i * math.pi / 6; box((.006, .002, .02), (.115 * math.sin(a), .002, .18 + .115 * math.cos(a)), INK(), e, 0, (0, a, 0))
    rod((0, -.001, .18), (-.045, -.001, .225), .005, INK(), e); rod((0, -.002, .18), (.06, -.002, .255), .0035, INK(), e); ball(.008, (0, -.002, .18), mat("cc" + c, c, .4), e)
    for s in (-1, 1): rod((s * .07, .03, .06), (s * .1, .02, .005), .008, STEEL(), e)

def p_coins(e, c, t):
    g = mat("coin", "#d9a93a", .24, 1, .1, 200)
    for x, n in ((-.1, 6), (0, 11), (.1, 16)):
        for i in range(n): cyl(.043, .0125, (x + random.uniform(-.003, .003), .02 + random.uniform(-.003, .003), .0065 + i * .013), g, e, .002)


PROPS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("p_")}
COLORS = ["#2f6fb0", "#b5542c", "#2f8a63", "#7a4fa3", "#b8892b"]


def load_custom(name, e):
    """a .glb the user dropped in models/ : scaled to prop size and stood on the table"""
    f = os.path.join(HERE, "models", name + ".glb")
    if not os.path.isfile(f): return False
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update(); pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if not pts: return False
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); k = min(.4 / max(hi.z - lo.z, 1e-6), .42 / max(hi.x - lo.x, hi.y - lo.y, 1e-6))
    h = empty((-(lo.x + hi.x) / 2 * k, -(lo.y + hi.y) / 2 * k + .02, -lo.z * k), e); h.scale = (k, k, k)
    for o in new:
        if o.parent is None: o.parent = h
    return True


# ------------------------------------------------------------------ places
def area(loc, target, size, power, col="#ffffff", sy=None):
    d = bpy.data.lights.new("a", "AREA"); d.energy = power; d.size = size; d.color = srgb(col)[:3]
    if sy: d.shape = "RECTANGLE"; d.size_y = sy
    o = bpy.data.objects.new("a", d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def bookshelf(x, y, w, z0=-.75, h=2.9, seed=1):
    rnd = random.Random(seed); wd = wood("shelf", "#2c180c", "#6a4123", .4, (10, 10, 1.4)); n = 6; sh = h / n
    for s in (-1, 1): box((.05, .34, h), (x + s * w / 2, y, z0 + h / 2), wd)
    box((w, .03, h), (x, y + .16, z0 + h / 2), wd)
    pal = ["#5b1f1c", "#1e3a52", "#2f4633", "#7d5a2b", "#33272f", "#8c8371", "#40331f", "#6e3420"]
    for i in range(n + 1): box((w, .34, .035), (x, y, z0 + i * sh), wood("shelfh", "#2c180c", "#6a4123", .4, (1.4, 10, 10)))
    for i in range(n):
        q = x - w / 2 + .05
        while q < x + w / 2 - .07:
            t = rnd.uniform(.025, .06); hh = rnd.uniform(.26, sh - .07); c = rnd.choice(pal); lean = rnd.uniform(.06, .12) if rnd.random() < .06 else 0
            box((t - .003, .22, hh), (q + t / 2, y - .03 + rnd.uniform(-.012, .012), z0 + i * sh + .018 + hh / 2), mat("bk" + c, c, .6, 0, .3, 200), None, .003, (0, lean, 0))
            if rnd.random() < .6: box((t - .002, .001, .012), (q + t / 2, y - .1435, z0 + i * sh + hh * .82), BRASS(), None, 0)
            q += t + (.03 if lean else 0) + (rnd.uniform(.05, .2) if rnd.random() < .05 else 0)


def place(kind):
    W = lambda m, y=2.6: box((9, .1, 4.2), (0, y, 1.35), m, None, 0)
    planks = kind in ("library", "office", "classroom")
    fl = wood("floor", "#57412e", "#8d7053", .35, (1.6, 14, 14), .3) if planks else mat("concrete", "#6f7174", .45, 0, .5, 9) if kind == "warehouse" else mat("tile", "#c9ccd0" if kind == "lab" else "#33373d", .18, 0, .05, 30, coat=.4)
    if planks:
        for i in range(26): o = box((9, .3, .03), (random.uniform(-.5, .5), -4.2 + i * .303, -.765), fl, None, .002); o.data.transform(Matrix.Translation((0, 0, 0)))
    else: box((9, 9, .03), (0, -1, -.765), fl, None, 0)
    key, fill, rim, warm = 150, 34, 70, "#fff1dc"
    if kind == "library":
        W(mat("wall", "#5d5347", .9, 0, .2, 40)); [bookshelf(x, 2.35, 1.9, seed=i + 3) for i, x in enumerate((-2.95, -.98, .98, 2.95))]
        for x in (-1.97, 1.97): cyl(.05, .02, (x, 2.12, 1.32), BRASS()); ball(.075, (x, 2.0, 1.36), mat("lamp", "#ffd9a0", .4, emit=9), None)
        key, fill, warm = 170, 26, "#ffe3bd"
    elif kind == "server_room":
        W(mat("wall", "#22262c", .7, 0, .1, 40)); led = [mat("ledg", "#3dff8b", .3, emit=9), mat("ledb", "#46b4ff", .3, emit=9)]; rk = random.Random(5)
        for i in range(7):
            x = -3.3 + i * 1.1; box((.98, .8, 2.7), (x, 2.2, .6), DARK(), None, .01)
            for k in range(20):
                z = -.62 + k * .125; box((.86, .02, .108), (x, 1.79, z), mat("unit", "#2b2f35", .35, .8, .08, 200), None, .003)
                for q in range(6):
                    if rk.random() < .55: box((.012, .004, .006), (x - .38 + q * .03, 1.778, z + .02), rk.choice(led), None, 0)
        for x in (-2, 0, 2): box((1.3, .1, .03), (x, .9, 2.55), mat("tube", "#cfe6ff", .4, emit=5), None, 0)
        key, fill, rim, warm = 190, 60, 130, "#dcebff"
    elif kind == "classroom":
        W(mat("wall", "#c9c3b2", .9, 0, .15, 40)); box((4.2, .05, 1.7), (0, 2.52, 1.05), mat("chalk", "#1f3b30", .8, 0, .25, 14)); w = wood("frame", "#5a3a20", "#9a6b41")
        for z in (.18, 1.92): box((4.34, .07, .07), (0, 2.5, z), w)
        for x in (-2.14, 2.14): box((.07, .07, 1.8), (x, 2.5, 1.05), w)
        for i in range(4): box((.08, .02, .012), (-.6 + i * .3, 2.45, .222), mat("chk", "#f4f2ea", .9), None, .003)
        bookshelf(3.35, 2.35, 1.3, h=1.5, seed=9)
    elif kind == "lab":
        W(mat("wall", "#dfe3e6", .7, 0, .08, 40)); 
        for i in range(3):
            z = .55 + i * .55; box((6.6, .3, .03), (0, 2.38, z), GLASS() if i else mat("sh", "#f4f6f8", .25), None, .004); rk = random.Random(i)
            for k in range(13): x = -3 + k * .5 + rk.uniform(-.1, .1); r = rk.uniform(.035, .07); h = rk.uniform(.12, .3); cyl(r, h, (x, 2.36, z + .016 + h / 2), GLASS(), None, .006); cyl(r * .86, h * .5, (x, 2.36, z + .022 + h * .25), mat("liq%d" % (k % 4), ["#3b8fd1", "#d98a2b", "#3fa66b", "#b54a6a"][k % 4], .1, trans=.6), None, 0)
        key, warm = 170, "#ffffff"
    elif kind == "warehouse":
        W(mat("wall", "#7d8084", .8, 0, .4, 20)); rk = random.Random(4); o = mat("orange", "#c4571b", .4, .3, .1, 90)
        for x in (-3.3, -1.1, 1.1, 3.3): box((.08, .08, 3.2), (x, 2.0, .85), mat("blue", "#234a78", .4, .3, .1, 90)); box((.08, .08, 3.2), (x, 2.5, .85), mat("blue", "#234a78", .4, .3, .1, 90))
        for z in (-.35, .55, 1.45):
            for y in (2.0, 2.5): box((6.8, .05, .1), (0, y, z), o)
            q = -3.15
            while q < 3.0: w = rk.uniform(.35, .6); h = rk.uniform(.3, .62); box((w - .03, .5, h), (q + w / 2, 2.25, z + .06 + h / 2), mat("card" + str(rk.randint(0, 2)), rk.choice(["#a9793f", "#9a6c38", "#b88a50"]), .85, 0, .3, 40), None, .008, (0, 0, rk.uniform(-.05, .05))); q += w
    else:  # office
        W(mat("wall", "#b9bdc0", .9, 0, .12, 40)); fr = mat("wframe", "#2a2c30", .4, .5)
        for x in (-1.9, 0, 1.9):
            box((1.7, .02, 1.9), (x, 2.53, 1.15), mat("sky", "#bcd7f2", .5, emit=1.6), None, 0)
            for s in (-1, 1): box((.05, .06, 1.98), (x + s * .86, 2.51, 1.15), fr)
            for z in (.18, 1.15, 2.12): box((1.75, .06, .045), (x, 2.51, z), fr)
            for i in range(27): box((1.66, .05, .004), (x, 2.44, 2.06 - i * .07), mat("blind", "#eceae4", .5), None, 0, (R(28), 0, 0))
        cyl(.17, .34, (2.75, 1.7, -.58), mat("pot", "#d9d4ca", .5, 0, .2, 50), None, .01, r2=.21); rk = random.Random(2)
        for i in range(34):
            a = rk.uniform(0, 6.28); r = rk.uniform(.12, .5); z = rk.uniform(.1, 1.15); rod((2.75, 1.7, -.42), (2.75 + r * math.cos(a) * .7, 1.7 + r * math.sin(a) * .7, z - .12), .005, mat("stem", "#4b5a2c", .6)); o = ball(.1, (2.75 + r * math.cos(a), 1.7 + r * math.sin(a), z), mat("leaf", "#2f5a2e", .35, 0, .2, 60, coat=.3), None, (1.25, .5, .07)); o.rotation_euler = (rk.uniform(-.6, .6), rk.uniform(-.7, .7), a)
        bookshelf(-3.4, 2.3, 1.3, h=1.9, seed=6)
    # table
    tw = wood("table", "#4a3323", "#7d5b41", .36, (2.2, 26, 26), .35) if kind not in ("server_room", "lab") else mat("ttop", "#d5d8db" if kind == "lab" else "#3a3e45", .25, 0 if kind == "lab" else .4, .05, 80, coat=.5)
    box((4.8, 2.5, .05), (0, -.35, -.025), tw, None, .01)
    for x in (-2.1, 2.1):
        for y in (-1.4, .75): box((.08, .08, .7), (x, y, -.4), tw if kind not in ("server_room", "lab") else STEEL(), None, .006)
    area((-3.4, -2.2, 2.9), (0, .1, .1), 1.5, key, warm, 1.1); area((3.2, -2.8, 1.7), (0, .1, .1), 2.4, fill, "#dfeaff"); area((1.6, 1.9, 2.5), (0, 0, .1), .9, rim, warm)
    area((0, .9, 2.65), (0, 2.4, .6), 3.2, 75, warm, .5)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = srgb("#9fb2c9"); w.node_tree.nodes["Background"].inputs[1].default_value = .22


# ------------------------------------------------------------------ scene state and moves
RING = {"off": ("#30343a", 0), "on": ("#ffcf7a", 5), "right": ("#35e07d", 7), "wrong": ("#ff3b30", 7)}
ez = lambda k: k * k * (3 - 2 * k)


class Prop:
    def __init__(s, d, i, n):
        s.d = d; s.x = (i - (n - 1) / 2) * (.74 if n < 5 else .66); s.y = .12 + .05 * abs(i - (n - 1) / 2); s.pos = Vector((s.x, s.y, 0)); s.shown = True; s.ring = "off"
        s.root = empty(s.pos); s.body = empty((0, 0, .013), s.root); s.body.rotation_euler = (0, 0, -s.x * .16); kind = d.get("kind", "document"); col = d.get("color") or COLORS[i % 5]
        if not (isinstance(col, str) and len(col) == 7 and col[0] == "#"): col = COLORS[i % 5]
        txt = d.get("text") or d.get("label") or ""
        if not load_custom(str(kind), s.body): PROPS.get(kind, p_document)(s.body, col, txt)
        bpy.context.view_layer.update(); s.h = max([(o.matrix_world @ Vector(c)).z for o in s.body.children_recursive if o.type in ("MESH", "FONT", "CURVE") for c in o.bound_box] or [.25])
        cyl(.215, .012, (0, .02, .006), mat("coaster", "#23262a", .35, .7, .05, 200), s.root, .003, v=96)
        s.rm = mat("ring%d" % i, "#30343a", .4).copy(); torus(.216, .0035, (0, .02, .0085), s.rm, s.root)
        lab = str(d.get("label") or "")
        if lab:   # a printed card in a brass holder
            p = empty((0, -.26, 0), s.root); p.rotation_euler = (R(-24), 0, 0); w = min(.6, max(.2, .034 * len(lab) + .06)); w = min(w, .62 if n < 5 else .56)
            box((w, .006, .105), (0, 0, .058), PAPER(), p, .003); box((w + .012, .02, .012), (0, .004, .006), BRASS(), p, .003); text(lab, .056, (0, -.0036, .06), INK(), p, maxw=w - .035, maxh=.075, ext=.0004)

    def set_ring(s, k0, k1, k):
        a, b = RING[k0], RING[k1]; e = a[1] + (b[1] - a[1]) * k; c = srgb((b if k > .3 else a)[0]); n = s.rm.node_tree.nodes["Principled BSDF"]; n.inputs["Base Color"].default_value = c; n.inputs["Emission Color"].default_value = c; n.inputs["Emission Strength"].default_value = e

    def vis(s, v):
        for o in [s.root] + list(s.root.children_recursive): o.hide_render = not v


def cam_pose(props, focus):
    vis = [p for p in props.values()]
    f = props.get(focus)
    if not f:
        n = max(1, len(vis)); half = max(.75, max([abs(p.pos.x) for p in vis] or [0]) + .42); d = max(2.1, half * 2 / .8 * 1.02); return Vector((.32, -d * .97, .3 + d * .22)), Vector((0, .1, .2)), 45, 5.6
    x, y = f.pos.x, f.pos.y; d = max(1.42, (f.h + .06) / .27); z = max(.13, f.h - .33 * .365 * d)       # tall things: further away, so the head stays below the title
    return Vector((x * .72 + (.26 if x <= 0 else -.26) * d / 1.42, y - d, .5 + (d - 1.42) * .25)), Vector((x, y - .02, z)), 50, 3.2


def gpu(sc):
    if os.environ.get("E3D_CPU") or os.environ.get("E3D_ENGINE") == "cpu": sc.cycles.device = "CPU"; return "CPU"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try: pr.compute_device_type = t
            except TypeError: continue
            pr.get_devices(); d = [x for x in pr.devices if x.type == t]
            if d:
                for x in pr.devices: x.use = x.type == t
                sc.cycles.device = "GPU"; return "%s %s" % (t, d[0].name)
    except Exception as e: print("LOG gpu check:", e)
    sc.cycles.device = "CPU"; return "CPU"


def fast_ok():
    """Is there a graphics card that can draw a small EEVEE picture quickly? Software drawing is far slower than Cycles, so it does not count."""
    f = os.environ.get("E3D_ENGINE")
    if f or os.environ.get("E3D_CPU"): return f == "eevee"
    if sys.platform.startswith("linux") and not os.path.exists("/dev/dri"): return False
    sc = bpy.context.scene; p = os.path.join(tempfile.gettempdir(), "e3d_probe_%d.png" % os.getpid())
    try:
        sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 320, 180; sc.eevee.taa_render_samples = 4; sc.render.filepath = p
        c = bpy.data.objects.new("pc", bpy.data.cameras.new("pc")); sc.collection.objects.link(c); sc.camera = c; c.location = (0, -4, 0); c.rotation_euler = (R(90), 0, 0); bpy.ops.mesh.primitive_uv_sphere_add(radius=1); l = bpy.data.objects.new("pl", bpy.data.lights.new("pl", "POINT")); l.data.energy = 500; l.location = (2, -3, 2); sc.collection.objects.link(l)
        bpy.ops.render.render(write_still=True); t = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t; im = bpy.data.images.load(p); px = im.pixels[:]; lit = max(px[0::4]) > .1; print("LOG fast 3D check: %.2f s, picture %s" % (t, "ok" if lit else "black"), flush=True); return lit and t < 2.5
    except Exception as e: print("LOG fast 3D not possible:", e, flush=True); return False
    finally:
        try: os.remove(p)
        except OSError: pass


def setup(sc, fast):
    """-> name of the device. Picks the renderer for this scene"""
    r = sc.render; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95; r.use_persistent_data = True; r.resolution_percentage = 100
    if fast:
        r.engine = "BLENDER_EEVEE"; e = sc.eevee
        for k, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 6)):
            try: setattr(e, k, v)
            except Exception as x: print("LOG eevee", k, x)
        try: e.ray_tracing_options.resolution_scale = "2"; e.shadow_resolution_scale = .75        # reflections at half size: faster, no visible difference
        except Exception as x: print("LOG eevee reflections", x)
        dev = "fast 3D on the graphics card"
    else:
        r.engine = "CYCLES"; dev = gpu(sc); c = sc.cycles; c.use_denoising = True
        try: c.denoiser = "OPENIMAGEDENOISE"
        except Exception as x: print("LOG denoiser:", x)
        c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 5; c.transmission_bounces = 5; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.blur_glossy = .5
    try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception as x: print("LOG view:", x)
    sc.view_settings.exposure = .1; return dev


def render(sc, path, w, h, samples):
    r = sc.render; r.resolution_x = w; r.resolution_y = h
    if r.engine == "CYCLES": sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    tmp = path.replace(".jpg", ".part.jpg"); r.filepath = tmp
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError as e:
        if r.engine != "CYCLES" or sc.cycles.device != "GPU": raise
        print("LOG GPU render fail, using CPU:", e, flush=True); sc.cycles.device = "CPU"; bpy.ops.render.render(write_still=True)
    os.replace(tmp, path)


def play_table(sn, sc, cam):
    """a real place with objects on a table: -> one pose(k) per line"""
    cd = cam.data; place(sn.get("place", "office")); ps = (sn.get("props") or [])[:5]; props = {str(p.get("id") or i): Prop(p, i, len(ps)) for i, p in enumerate(ps)}
    for l in sn["lines"]:
        if l.get("act") == "show" and l.get("focus") in props: props[l["focus"]].shown = False
    slots = [p.pos.copy() for p in props.values()]; order = list(props.values()); hud = motion.hud(cam, sn.get("part"), sn.get("title") or "", plate=True)
    for p in props.values(): p.vis(p.shown)
    cd.dof.use_dof = True; cd.sensor_width = 36; cd.clip_start = .05
    sd = bpy.data.lights.new("spot", "SPOT"); sd.energy = 0; sd.spot_size = R(26); sd.spot_blend = .7; sd.shadow_soft_size = .12; sd.color = srgb("#fff0d8")[:3]; spot = bpy.data.objects.new("spot", sd); sc.collection.objects.link(spot)
    cur = cam_pose(props, None); cur = (cur[0] + Vector((-.5, -.35, .18)), cur[1], cur[2], cur[3]); prev = None
    for n, l in enumerate(sn["lines"]):
        fo = str(l.get("focus") or "all"); p = props.get(fo); act = l.get("act") or "none"; r0 = p.ring if p else "off"; r1 = {"right": "right", "wrong": "wrong"}.get(act, "on") if p else "off"; start = p.pos.copy() if p else None; end = start; appear = False
        if p and act == "show" and not p.shown: p.shown = True; p.vis(True); appear = True
        q = props.get(str(l.get("to") or "")); slide = []
        if p and act == "move_to" and q and q is not p:      # p takes the place beside q, everything between them shifts along
            right = order.index(p) > order.index(q); order.remove(p); order.insert(order.index(q) + (1 if right else 0), p)
            for o, sl in zip(order, slots):
                if o is not p and (o.pos - sl).length > 1e-4: slide.append((o, o.pos.copy(), sl.copy())); o.pos = sl.copy()
            end = slots[order.index(p)].copy(); p.pos = end.copy()
        nxt = cam_pose(props, fo); others = [(o, o.ring) for o in props.values() if o is not p and o.ring == "on"]; sg = 1 if n % 2 else -1; last = {}
        def pose(k, p=p, act=act, r0=r0, r1=r1, start=start, end=end, appear=appear, slide=slide, nxt=nxt, others=others, cur=cur, prev=prev, sg=sg, last=last):
            j = min(1, k / .42); e = ez(j); b = cur[0].lerp(nxt[0], e); tg = cur[1].lerp(nxt[1], e); v = b - tg; v.rotate(Matrix.Rotation(R(9) * sg * k, 3, "Z")); b = tg + v * (1 - .1 * k); cam.location = b; cam.rotation_euler = (tg - b).to_track_quat("-Z", "Y").to_euler()
            cd.lens = cur[2] + (nxt[2] - cur[2]) * e; cd.dof.aperture_fstop = cur[3] + (nxt[3] - cur[3]) * e; fd = (tg - b).length - .06 * e; cd.dof.focus_distance = fd; hud.scale = (42 / cd.lens * fd * 2, 42 / cd.lens * fd * 2, fd * 2); last["c"] = (b.copy(), tg.copy(), cd.lens, cd.dof.aperture_fstop)
            if p:
                p.root.location = start.lerp(end, e) - Vector((0, math.sin(math.pi * e) * .5 if (end - start).length > .01 else 0, 0)); p.body.location.z = .013 + ((1 - e) * .5 if appear else math.sin(math.pi * j) * .05 if act == "move_to" else math.sin(math.pi * j) * .035 if act != "none" else 0); p.set_ring(r0, r1, e)
                p.body.rotation_euler.z = -p.x * .16 + (math.sin(math.tau * k) * .3 if act in ("glow", "show") else math.sin(math.tau * k) * .12)
                s = p.root.location; spot.location = (s.x - .5, s.y - 1.1, 1.75); spot.rotation_euler = (Vector((s.x, s.y, .12)) - spot.location).to_track_quat("-Z", "Y").to_euler(); sd.energy = 75 * (1 if prev else e)
            else: sd.energy = 75 * (1 - e) if prev else 0
            for o, r in others: o.set_ring(r, "off", e)
            for o, a, z in slide: o.root.location = a.lerp(z, e)
        yield pose
        pose(1); cur = last["c"]; prev = p
        if p: p.ring = r1
        for o, r in others: o.ring = "off"


def pick_font(sn):
    """Plus Jakarta Sans for a premium look; Inter when a letter is missing there"""
    f = lambda v: v if isinstance(v, str) else "".join(map(f, v.values() if isinstance(v, dict) else v if isinstance(v, list) else []))
    odd = [c for c in f(sn.get("data") or {}) + f(sn.get("props") or []) + str(sn.get("title") or "") if ord(c) > 255 and c not in "\u2013\u2014\u2018\u2019\u201c\u201d\u2022\u2026"]
    return bpy.data.fonts.load(os.path.join(HERE, "fonts", "Inter-SemiBold.otf" if odd else "PlusJakartaSans-Bold.ttf"))


def boxes(sc, cam):
    """what is where in this picture: [name, left, top, right, bottom] in 0..1. The player uses it when the viewer draws a rectangle"""
    from bpy_extras.object_utils import world_to_camera_view as pr
    bpy.context.view_layer.update(); hud = set(cam.children_recursive); out = []; dg = bpy.context.evaluated_depsgraph_get()
    def add(name, objs):
        P = [pr(sc, cam, o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]; P = [p for p in P if p.z > 0]
        if not P: return
        x0, x1, y0, y1 = max(0, min(p.x for p in P)), min(1, max(p.x for p in P)), max(0, 1 - max(p.y for p in P)), min(1, 1 - min(p.y for p in P))
        if x1 - x0 > .008 and y1 - y0 > .008: out.append([" ".join(name.split())[:160], round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3)])
    for o in list(bpy.data.objects):
        if o in hud and not o.get("read") or o.hide_render: continue
        if o.type == "FONT" and len(o.data.body.strip()) > 1 and (o.get("read") or o.matrix_world.to_scale().x > .05): add(o.data.body, [o.evaluated_get(dg)])
        elif o.type == "EMPTY" and o.get("name"):
            c = [x for x in o.children_recursive if x.type == "MESH" and not x.hide_render]
            if c: add(str(o["name"]), c)
    return out


FAST = 26 / 3840      # a point that moves further than this between two pictures (part of the picture width) is fast: then the picture between is drawn, too
def where(sc, cam):
    """screen position of every visible thing: {name: (corner points, look)}"""
    bpy.context.view_layer.update(); m = cam.matrix_world.inverted(); cd = cam.data; f = cd.lens / cd.sensor_width; out = {}
    for o in sc.objects:
        if o.hide_render or o.type not in ("MESH", "FONT", "CURVE"): continue
        q = m @ o.matrix_world; P = [q @ Vector(c) for c in o.bound_box]
        if all(p.z > -.05 for p in P): continue
        P = [(p.x * f / max(.05, -p.z), p.y * f / max(.05, -p.z)) for p in P]
        if all(abs(x) > .62 or abs(y) > .38 for x, y in P) and not (min(p[0] for p in P) < 0 < max(p[0] for p in P)): continue
        out[o.name] = (P, o.data.body if o.type == "FONT" else None)
    return out

def moves(a, b):
    if a.keys() != b.keys(): return True          # something appears or disappears
    big = 0
    for k, (P, t) in a.items():
        Q, u = b[k]
        if t != u: return True
        w = max(max(x for x, _ in P) - min(x for x, _ in P), max(y for _, y in P) - min(y for _, y in P))
        if w < .004 or w > 2.5: continue          # tiny things, and walls and floors that reach far outside the picture
        D = [((x - c) ** 2 + (y - e) ** 2) ** .5 for (x, y), (c, e) in zip(P, Q)]
        if min(D) > FAST or max(D) > FAST * 1.3: return True
    return False


def frames(l, fps): return max(2, int(os.environ.get("MFT") or round(max(1.0, min(14.0, float(l.get("sec") or 4))) * fps)))


def main(job):
    global FONT
    st = job["story"]; out = job["out"]; os.makedirs(out, exist_ok=True); W, H, FPS, SE, SG, SC = QUALITY[job["quality"]]; only = job.get("only"); at = job.get("at")
    total = sum(1 if at is not None else frames(l, FPS) + 1 for i, l in enumerate([l for sn in st["scenes"] for l in sn["lines"]]) if not only or i in only); done = 0; t0 = time.time(); gi = 0; fast = None; told = None; calc = 0
    if job["quality"] == "4k" and at is None: import smooth; work = smooth.Worker()
    else: work = None
    print("TOTAL", total, flush=True)
    for si, sn in enumerate(st["scenes"]):
        g0 = gi; gi += len(sn["lines"]); d = os.path.join(out, sn.get("dir") or "s%02d" % si); os.makedirs(d, exist_ok=True)
        L = [(li, l) for li, l in enumerate(sn["lines"]) if not only or g0 + li in only]; fs = lambda l: [None] if at is not None else list(range(frames(l, FPS))) + [None]
        mv = lambda li, d=d, ls=sn["lines"]: os.path.join(d, "L%03d_%02d_move.mp4" % (li, int(ls[li].get("sec") or 0))); save = job["quality"] == "4k" and at is None
        fn = lambda li, f, d=d, ls=sn["lines"]: os.path.join(d, "L%03d_%02d_%s.jpg" % (li, int(ls[li].get("sec") or 0), "hold" if f is None else "%03d" % f)); have = lambda li, f: f is not None and os.path.isfile(mv(li)) and os.path.getsize(mv(li)) > 1000 or os.path.isfile(fn(li, f)) and os.path.getsize(fn(li, f)) > 500
        if all(have(li, f) for li, l in L for f in fs(l)): done += sum(len(fs(l)) for _, l in L); print("PROG", done, total, 0, flush=True); continue
        if fast is None: bpy.ops.wm.read_factory_settings(use_empty=True); fast = fast_ok()
        bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear(); random.seed(si + 11); FONT = pick_font(sn); sc = bpy.context.scene; dev = setup(sc, fast)
        if dev != told: told = dev; print("DEVICE", dev, flush=True)
        n = SE if fast else SG if sc.cycles.device == "GPU" else SC; n = int(os.environ.get("E3D_SAMPLES") or n)
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
        for li, pose in enumerate(motion.play(sn, cam) if sn.get("anim") in motion.TYPES else play_table(sn, sc, cam)):
            l = sn["lines"][li]
            if only and g0 + li not in only: continue
            bf = os.path.join(d, "L%03d_%02d.json" % (li, int(l.get("sec") or 0)))
            try: bx = json.load(open(bf, encoding="utf-8"))
            except (OSError, ValueError): bx = {}
            N = frames(l, FPS); K = lambda f: (f + 1) / (N + 1)
            for f in fs(l):
                skip = False
                if save and f is not None and f % 2 and f < N - 1 and not have(li, f):
                    pose(K(f - 1)); A = where(sc, cam); pose(K(f + 1)); skip = not moves(A, where(sc, cam))
                if skip: calc += 1
                elif not have(li, f):
                    pose((1 if at is None else at) if f is None else (f + 1) / (frames(l, FPS) + 1)); render(sc, fn(li, f), W, H, n * (2 if f is None else 1))
                    if f is None or f % (FPS // 2) == 0:
                        try: bx["hold" if f is None else str(f)] = boxes(sc, cam)
                        except Exception as x: print("LOG boxes:", x)
                done += 1; print("PROG", done, total, round(time.time() - t0), flush=True)
            with open(bf, "w", encoding="utf-8") as g: json.dump(bx, g, ensure_ascii=False)
            if save and not os.path.isfile(mv(li)): work.q.put((fn(li, 0)[:-7], N, FPS))
    if work: print("LOG pictures drawn in 3D: %d, calculated between two slow ones: %d" % (done - calc, calc), flush=True); work.end()
    print("DONE", round(time.time() - t0), flush=True)


sys.modules.setdefault("engine", sys.modules[__name__])      # motion.py uses the helpers in this file
sys.path.insert(0, HERE)
import motion


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(json.load(open(a[0], encoding="utf-8")))
