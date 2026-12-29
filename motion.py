"""Explain3D moving scenes. Each class is one kind of 3D animation that works for any topic: the script only supplies names, texts and numbers.
A scene has steps (st_<name>). One spoken line plays one step: the step returns pose(k), k = 0..1 over the whole line, and the points the camera must keep in view."""
import bpy, math, random
from mathutils import Vector
import engine as E
from engine import R, mat, box, cyl, ball, torus, rod, poly, text, fill, empty, srgb

PAL = ["#2f7de0", "#e0762f", "#23a26d", "#9a5bd6", "#d6a821", "#d64f6e", "#2fa7b8", "#7b8794"]
PART = {"what": ("WHAT", "#2f7de0"), "why": ("WHY", "#d64f6e"), "how": ("HOW", "#23a26d"), "example": ("EXAMPLE", "#e0762f"), "recap": ("RECAP", "#9a5bd6")}
V = Vector
LENS, HX = 42, 18 / 42
HZ = HX * 9 / 16
cl = lambda x: max(0.0, min(1.0, x))
ez = lambda k: (lambda k: k * k * (3 - 2 * k))(cl(k))
def seg(k, a, b): return ez((k - a) / max(1e-6, b - a))
def stag(k, i, n, a=0, b=1, o=.55):
    """item i of n starts a little after the one before it"""
    L = (b - a) / (1 + (n - 1) * (1 - o)); t = a + i * (1 - o) * L; return seg(k, t, t + L)
def back(k): k = cl(k); return 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2
WHITE = lambda: mat("tw", "#ffffff", .5, emit=1.1)
SOFT = lambda: mat("ts", "#c9d8ee", .5, emit=.9)
DINK = lambda: mat("dink", "#101722", .6)
FACE = lambda: mat("face", "#eef2f8", .45, coat=.2)
PANEL = lambda: mat("panel", "#22314a", .35, .1, coat=.3)
GUN = lambda: mat("gun", "#b4bfcd", .3, .35, coat=.4)
hue = lambda c: mat("hue" + c, c, .38, .1, coat=.4)
lit = lambda c, e=3: mat("lit%s%s" % (c, e), c, .4, emit=e)


def flat(c):
    """pure colour that no lamp can wash out: title line and name plates"""
    k = ("flat", c)
    if k not in E._M:
        m = bpy.data.materials.new("flat"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e = n.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = srgb(c); o = n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0], o.inputs[0]); E._M[k] = m
    return E._M[k]


def own(c, e=0):
    """a material that only one object uses, so its light can be animated"""
    m = mat("own", c, .35, coat=.4).copy(); n = m.node_tree.nodes["Principled BSDF"]; n.inputs["Emission Color"].default_value = srgb(c); n.inputs["Emission Strength"].default_value = e; return m
def shine(m, e, c=None):
    n = m.node_tree.nodes["Principled BSDF"]; n.inputs["Emission Strength"].default_value = e
    if c: n.inputs["Emission Color"].default_value = srgb(c); n.inputs["Base Color"].default_value = srgb(c)
def show(o, v=True):
    for x in [o] + list(o.children_recursive): x.hide_render = not v
def size(o, k):
    show(o, k > .004); k = max(k, .0001); o.scale = (k, k, k)
def arc(a, b, k, h=0): return V(a).lerp(V(b), k) + V((0, 0, h * math.sin(math.pi * k)))
def rect(p, w, h, d=.1): return [V(p) + V((x * w / 2, y * d, z * h / 2)) for x in (-1, 1) for z in (-1, 1) for y in (-1, 1)]


def card(label, body="", w=1.7, h=1.0, col=PAL[0], loc=(0, 0, 0), parent=None, dark=False):
    """a thick panel with a coloured title bar. The origin is its centre"""
    e = empty(loc, parent); e["w"], e["h"] = w, h; box((w, .09, h), (0, 0, 0), PANEL() if dark else FACE(), e, .035); label = str(label or ""); body = str(body or "")
    if label and body:
        t = min(.34, h * .32); box((w - .06, .02, t), (0, -.045, h / 2 - t / 2 - .03), hue(col), e, .008); fill(label, w - .22, t * .74, t * .62, (0, -.0575, h / 2 - t / 2 - .03), WHITE(), e)
        fill(body, w - .2, h - t - .16, .26, (0, -.048, -t / 2 + .005), SOFT() if dark else DINK(), e)
    else: box((.07, .02, h - .1), (-w / 2 + .075, -.045, 0), hue(col), e, .008); fill(label or body, w - .3, h - .16, .3, (.045, -.048, 0), SOFT() if dark else DINK(), e)
    return e


def tag(s, loc, sz=.2, col=None, parent=None, maxw=2.6, cam=True, lift=0):
    """floating name plate that always faces the camera"""
    e = empty(loc, parent); s = str(s or "").strip()
    if not s: return e
    o = text(E.wrap(s, 20), sz, (0, lift, .012), flat(col or "#ffffff"), e, (0, 0, 0), maxw=maxw, ext=0); bpy.context.view_layer.update(); w, h = o.dimensions.x, max(sz * o.scale.x, o.dimensions.y)
    box((w + sz * .7, h + sz * .5, .004), (0, lift, 0), flat("#0f1c33"), e, 0)
    c = e.constraints.new("COPY_ROTATION"); c.target = bpy.context.scene.camera; return e


def machine(label, col="#2f7de0", loc=(0, 0, 0), w=1.9, h=1.7):
    """the thing that does the work: goes in on the left, comes out on the right"""
    e = empty(loc); e["w"], e["h"] = w, h; box((w, 1.05, h), (0, .1, 0), GUN(), e, .09); box((w - .24, .03, h * .46), (0, -.44, h * .17), PANEL(), e, .02); fill(label, w - .42, h * .36, .3, (0, -.462, h * .17), WHITE(), e)
    m = own(col, .8); rings = []
    for x in (-1, 1): torus(.36, .055, (x * w / 2, .1, 0), m, e, (0, R(90), 0)); cyl(.34, .02, (x * w / 2, .1, 0), mat("hole", "#05070b", .7), e, 0, (0, R(90), 0))
    for i in range(3): g = empty((-.45 + i * .45, -.45, -h * .27), e); torus(.15, .022, (0, 0, 0), m, g, (R(90), 0, 0)); rings.append(g); [box((.035, .03, .1), (.15 * math.cos(a), 0, .15 * math.sin(a)), m, g, 0, (0, -a + R(90), 0)) for a in [j * math.pi / 3 for j in range(6)]]
    e2 = {"root": e, "m": m, "rings": rings, "a": 0.0}; return e2
def work(M, k, on, turns=2):
    for i, g in enumerate(M["rings"]): g.rotation_euler.y = M["a"] + k * turns * math.tau * (1 if i % 2 == 0 else -1)
    shine(M["m"], .8 + 1.8 * on)


def arrow(a, b, col="#5f7694", r=.035, e=.5):
    a, b = V(a), V(b); d = (b - a).normalized(); g = empty(); rod(a, b - d * .2, r, lit(col, e), g); o = cyl(r * 3, .24, b - d * .12, lit(col, e), g, 0, r2=.001, v=24); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return g


def vector(vals, more, loc, col, w=.95, h=2.0, parent=None):
    """a list of numbers as a column of cells; longer coloured bar = bigger number"""
    e = empty(loc, parent); e["w"], e["h"] = w, h; box((w, .1, h), (0, 0, 0), PANEL(), e, .04); vals = [str(x) for x in vals][:5]; n = len(vals) + (1 if more else 0); rh = (h - .12) / n
    for i, x in enumerate(vals):
        z = h / 2 - .06 - rh * (i + .5); box((w - .14, .02, rh - .05), (0, -.05, z), mat("cell", "#34496b", .4), e, .01)
        try: q = min(1, abs(float(x)) * 3)
        except ValueError: q = .5
        box((max(.03, (w - .18) * q), .012, .03), (-(w - .18) / 2 + max(.03, (w - .18) * q) / 2, -.064, z - rh / 2 + .055), lit(col, 2.5), e, 0); fill(x, w - .22, rh - .12, .24, (0, -.0625, z + .02), WHITE(), e)
    if more: fill(more, w - .12, rh - .06, .17, (0, -.056, -h / 2 + .06 + rh / 2), SOFT(), e)
    return e


def shape(kind, col, label, loc, k=2.7, parent=None):
    """one of the realistic objects, enlarged for the studio"""
    e = empty(loc, parent); b = empty((0, 0, 0), e); b.scale = (k, k, k); b["name"] = str(label or kind)
    if not E.load_custom(str(kind), b): E.PROPS.get(kind, E.p_box)(b, col, label)
    return e


def studio(ground=0):
    """a bright photo studio: floor and wall are one smooth sweep, so there is no hard horizon"""
    sc = bpy.context.scene; P = [(-30, 0)] + [(9 + 6 * math.sin(a * math.pi / 24), 6 - 6 * math.cos(a * math.pi / 24)) for a in range(13)] + [(15, 30)]; v = [(x, y, z + ground) for y, z in P for x in (-60, 60)]
    me = bpy.data.meshes.new("sweep"); me.from_pydata(v, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]); me.update(); o = bpy.data.objects.new("sweep", me); sc.collection.objects.link(o)
    m = bpy.data.materials.new("sweep"); m.use_nodes = True; n = m.node_tree; L = n.links.new; b = n.nodes["Principled BSDF"]; g = n.nodes.new("ShaderNodeNewGeometry"); d = n.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (0, 5, 2.6); q = n.nodes.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = 3; q.inputs["From Max"].default_value = 23; r = n.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = srgb("#3d5c80"); r.color_ramp.elements[1].color = srgb("#0a1220"); x = r.color_ramp.elements.new(.45); x.color = srgb("#1c3049")
    L(g.outputs["Position"], d.inputs[0]); L(d.outputs["Value"], q.inputs["Value"]); L(q.outputs["Result"], r.inputs["Fac"]); L(r.outputs["Color"], b.inputs["Base Color"]); L(r.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .2
    t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1.6; t.inputs["Detail"].default_value = 7; z = n.nodes.new("ShaderNodeMapRange"); z.inputs["To Min"].default_value = .16; z.inputs["To Max"].default_value = .42; L(g.outputs["Position"], t.inputs["Vector"]); L(t.outputs["Fac"], z.inputs["Value"]); sx = n.nodes.new("ShaderNodeSeparateXYZ"); h = n.nodes.new("ShaderNodeMapRange"); h.inputs["From Min"].default_value = ground + .1; h.inputs["From Max"].default_value = ground + 1.5; h.inputs["To Max"].default_value = .8; mx = n.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L(g.outputs["Position"], sx.inputs[0]); L(sx.outputs["Z"], h.inputs["Value"]); L(z.outputs["Result"], mx.inputs[0]); L(h.outputs["Result"], mx.inputs[1]); L(mx.outputs[0], b.inputs["Roughness"])      # polished concrete: soft, uneven reflections
    b.inputs["Specular IOR Level"].default_value = .55; me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    E.area((-6.5, -7, 9), (0, 0, 1.5), 4, 1750, "#ffe9cf"); E.area((8, -7, 5), (0, 0, 1.5), 6, 520, "#cfe0ff"); E.area((5.5, 6, 7.5), (0, 0, 1.5), 3, 1150, "#9cc7ff"); E.area((-7, 5, 5), (0, 0, 1.5), 2.5, 620, "#ffb98a")
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = srgb("#7f97ba"); w.node_tree.nodes["Background"].inputs[1].default_value = .42


def hud(cam, part, title, note="", plate=False):
    """WHAT / WHY / HOW / EXAMPLE and the scene title, fixed at the top of the picture"""
    e = empty((0, 0, 0), cam); d = .5; x0 = -HX * d * .95; z = HZ * d * .87; x = x0; r = (0, 0, 0)
    if part in PART:
        n, c = PART[part]; t = text(n, .0135, (0, 0, -d + .0004), flat("#ffffff"), e, r, ext=0, align="LEFT"); bpy.context.view_layer.update(); w = t.dimensions.x + .014; t.location = (x + .007, z, -d + .0004)
        q = box((w, .021, .0002), (x + w / 2, z, -d), flat(c), e, 0); x += w + .009
    t = text(title, .0135, (x, z, -d + .0004), flat("#ffffff"), e, r, maxw=HX * d * .95 - x, ext=0, align="LEFT")
    if plate: bpy.context.view_layer.update(); w = t.dimensions.x + .014; t.location.x = x + .002; box((w, .021, .0002), (x - .009 + w / 2, z, -d - .0002), flat("#0f1c33"), e, 0)
    if note: text(note, .0095, (x0, -HZ * d * .93, -d), flat("#c9d8ee"), e, r, ext=0, align="LEFT")
    for o in e.children_recursive: o.visible_shadow = False
    return e


def fit(pts, az, el, top=.72, right=1.0):
    """camera place from which every point is inside the picture, below the title line"""
    d = V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); rt = V((math.cos(az), math.sin(az), 0)); up = rt.cross(-d) * 1; up = V((-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)))
    c = sum(pts, V()) / len(pts); D = 8.0; X, T, B = HX * .93, HZ * top, HZ * .92; XR = X * right; mid = (XR - X) / 2
    for _ in range(40):
        P = [((p - c).dot(rt), (p - c).dot(up), D - (p - c).dot(d)) for p in pts]
        if min(p[2] for p in P) < .5: D += 1; continue
        x0, x1 = min(p[0] / p[2] for p in P), max(p[0] / p[2] for p in P); z0, z1 = min(p[1] / p[2] for p in P), max(p[1] / p[2] for p in P)
        c = c + rt * ((x0 + x1) / 2 - mid) * D + up * ((z0 + z1) / 2 - (T - B) / 2) * D; D = max(2.4, D * (.35 + .65 * max((x1 - x0) / (X + XR), (z1 - z0) / (T + B))))
    return c + d * D, c


class Scene:
    order = ()                     # normal order of the steps
    ground = 0                     # height of the floor
    az, el, turn = 0, 8, 7        # camera: side angle, height angle, slow turn per scene (degrees)
    def __init__(s, d): s.d = d or {}; s.items = []; s.all = []; s.build()
    def g(s, k, dv=""): return s.d.get(k) or dv
    def lst(s, k, n): v = s.d.get(k); return [x if isinstance(x, dict) else {"label": str(x)} for x in v][:n] if isinstance(v, list) else []
    def st_look(s, a): return (lambda k: None), s.all
    def st_focus(s, a):
        if not s.items: return s.st_look(a)
        o = s.items[max(0, min(len(s.items) - 1, a))]; p = o.location.copy(); sc = o.scale.copy(); w, h = o.get("w", 1.4), o.get("h", 1.4)
        def f(k): q = math.sin(math.pi * k); o.location = p + V((0, -.35 * q, .06 * q)); o.scale = sc * (1 + .1 * q)
        return f, rect(p, w * 1.9, h * 1.9)
    def begin(s): pass


class Split(Scene):
    """one whole breaks into parts"""
    order = ("show", "split", "spread"); ground = -.4
    def build(s):
        P = s.lst("parts", 6) or [{"label": "Part %d" % (i + 1)} for i in range(3)]; n = len(P); s.n = n; src = s.g("source", {}); src = src if isinstance(src, dict) else {"label": str(src)}; s.H = 3.3; w = 2.6; rh = (s.H - .62) / n
        s.src = empty((0, 0, 1.95)); s.top = card(src.get("label") or "Source", "", w, .5, "#7b8794", (0, 0, s.H / 2 - .25), s.src, True); s.back = box((w + .12, .06, s.H + .1), (0, .1, 0), PANEL(), s.src, .04); s.pieces = []; s.cards = []; cols = 3 if n > 4 else n; rows = math.ceil(n / cols); cw, ch = (2.05, 1.25)
        for i, p in enumerate(P):
            c = PAL[i % 8]; z = s.H / 2 - .56 - rh * (i + .5); e = empty((0, 0, 1.95 + z)); m = own("#e9eef6"); box((w, .09, rh - .012), (0, 0, 0), m, e, .012); s.pieces.append((e, m, c)); fill(p.get("text") or p.get("label") or "", w - .24, rh * .62, .2, (0, -.05, 0), DINK(), e)
            r, q = divmod(i, cols); k = min(cols, n - r * cols); dst = V(((q - (k - 1) / 2) * (cw + .25), -.3, 1.95 + ((rows - 1) / 2 - r) * (ch + .3))); s.cards.append((card(p.get("label") or "Part %d" % (i + 1), p.get("text") or "", cw, ch, c, dst), dst))
        for c, _ in s.cards: size(c, 0)
        s.items = [c for c, _ in s.cards]; s.all = rect((0, 0, 1.95), 3.2, 3.6); s.wide = [q for c, d in s.cards for q in rect(d, cw, ch)]
    def st_show(s, a):
        def f(k):
            q = back(seg(k, 0, .3)); s.src.rotation_euler.z = R(-28) * (1 - seg(k, 0, .7));
            for i, (e, m, c) in enumerate(s.pieces): size(e, q); e.rotation_euler.z = s.src.rotation_euler.z; shine(m, .5 * math.sin(math.pi * seg(k, .35 + .5 * i / s.n, .5 + .5 * i / s.n)))
            size(s.src, q)
        return f, s.all
    def st_split(s, a):
        z0 = [e.location.z for e, _, _ in s.pieces]; mid = (s.n - 1) / 2
        def f(k):
            for i, (e, m, c) in enumerate(s.pieces):
                q = stag(k, i, s.n, .08, .75); e.location = V((math.sin(i * 2.1) * .22 * q, -.45 * q, z0[i] + (mid - i) * .16 * q)); e.rotation_euler = (0, R(3 if i % 2 else -3) * q, 0); shine(m, .9 * math.sin(math.pi * q));
            s.src.location.y = .5 * seg(k, 0, .6)
        return f, rect((0, -.3, 1.95), 3.6, 3.6 + .16 * s.n)
    def st_spread(s, a):
        p0 = [e.location.copy() for e, _, _ in s.pieces]
        def f(k):
            size(s.src, 1 - seg(k, 0, .3))
            for i, (e, m, c) in enumerate(s.pieces):
                q = stag(k, i, s.n, .05, .8); o, d = s.cards[i]; e.location = arc(p0[i], d, q, .3); size(e, 1 - seg(q, .5, .8)); size(o, back(seg(q, .5, 1)) if q > .5 else 0); o.location = e.location.copy(); o.rotation_euler.z = R(40) * (1 - q)
        return f, s.wide


class Transform(Scene):
    """things go into a machine and come out changed (text -> numbers, water -> steam ...)"""
    order = ("show", "run", "result"); az = -8; ground = -.75
    def build(s):
        s.I = s.lst("inputs", 4) or [{"label": "Input"}]; O = s.d.get("outputs"); O = O if isinstance(O, list) else []; n = len(s.I); s.n = n; s.M = machine(s.g("machine", "Process"), loc=(0, .4, 1.6), w=2.3, h=2.1); sp = 1.28; s.inp = []; s.out = []; s.more = str(s.g("more"))
        no = max(1, len(O)); s.no = no; vec = any(isinstance(o, dict) and isinstance(o.get("values"), list) or isinstance(o, list) for o in O); s.vec = vec
        for i, p in enumerate(s.I): c = PAL[i % 8]; e = card(p.get("label"), p.get("text") or "", 2.0, 1.08, c, (-3.6, -.1, 1.6 + ((n - 1) / 2 - i) * sp)); s.inp.append(e)
        for i, o in enumerate(O[:4]):
            c = PAL[i % 8]; o = {"values": o} if isinstance(o, list) else o if isinstance(o, dict) else {"label": str(o)}
            if isinstance(o.get("values"), list): x = 2.25 + i * 1.08; e = vector(o["values"], s.more, (x, -.1, 1.75), c); (fill(o.get("label"), .95, .24, .2, (0, -.02, 1.2), WHITE(), e))
            else: e = card(o.get("label"), o.get("text") or "", 2.0, 1.08, c, (3.6, -.1, 1.6 + ((no - 1) / 2 - i) * sp))
            s.out.append((e, e.location.copy())); size(e, 0)
        s.items = [e for e, _ in s.out] or s.inp; xm = 2.25 + (len(s.out) - 1) * 1.08 + .6 if vec else 4.7; hh = max(3.1, n * sp + .1, no * sp + .1 if not vec else 0); s.all = [V((x, 0, z)) for x in (-4.7, xm) for z in (1.6 - hh / 2, 1.6 + hh / 2)]; s.half = [V((x, 0, z)) for x in (-4.7, 1.4) for z in (1.6 - hh / 2, 1.6 + hh / 2)]
    def st_show(s, a):
        def f(k):
            size(s.M["root"], back(seg(k, 0, .3))); work(s.M, k, .1, 1)
            for i, e in enumerate(s.inp): q = stag(k, i, s.n, .2, .8); size(e, back(q)); e.rotation_euler.z = R(-50) * (1 - q)
        return f, s.half
    def st_run(s, a):
        p0 = [e.location.copy() for e in s.inp]; m = s.M["root"].location; W = 1.15
        def f(k):
            work(s.M, k, math.sin(math.pi * cl(k * 1.02)), 5)
            for i, e in enumerate(s.inp): q = stag(k, i, s.n, .03, .62, .3); e.location = arc(p0[i], (m.x - W + .3, m.y + .1, m.z), q, .25); size(e, 1 - .86 * seg(q, .45, .95) if q < .97 else 0)
            for i, (e, d) in enumerate(s.out): q = stag(k, i, len(s.out), .4, .97, .3); e.location = arc((m.x + W - .2, m.y + .1, m.z), d, q, .25); size(e, seg(q, .02, .75)); e.rotation_euler.z = R(35) * (1 - q)
        return f, s.all
    def st_result(s, a):
        def f(k):
            for i, (e, d) in enumerate(s.out): q = math.sin(math.pi * stag(k, i, len(s.out), .1, .9)); e.location = d + V((0, -.4 * q, 0))
        return f, [V((x, 0, z)) for x in (1.3, max(p.x for p in s.all)) for z in (.3, 3.2)]


class Space(Scene):
    """points in a real 3D space: near = similar"""
    order = ("axes", "store", "query", "measure", "pick"); az = 10; el = 11; turn = 30
    def build(s):
        P = (s.lst("points", 10) or [{"label": "Item %d" % i} for i in range(5)]); s.P = P; s.n = len(P); LX, LY, LZ = 7.4, 3.4, 4.0; s.cage = empty(); g = lit("#a9c6f0", .55); z0 = .1
        for i in range(9): t = -LX / 2 + LX * i / 8; rod((t, -LY / 2, z0), (t, LY / 2, z0), .008, g, s.cage); rod((t, LY / 2, z0), (t, LY / 2, z0 + LZ), .007, g, s.cage)
        for i in range(5): rod((-LX / 2, -LY / 2 + LY * i / 4, z0), (LX / 2, -LY / 2 + LY * i / 4, z0), .008, g, s.cage); rod((-LX / 2, LY / 2, z0 + LZ * i / 4), (LX / 2, LY / 2, z0 + LZ * i / 4), .007, g, s.cage)
        o = V((-LX / 2, -LY / 2, z0)); s.ax = [arrow(o, o + V(d) * (l + .45), c, .035, .9) for d, c, l in (((1, 0, 0), "#ff5a4d", LX), ((0, 1, 0), "#2fc46f", LY), ((0, 0, 1), "#3f8cff", LZ))]
        s.q = V((0, -.2, 2.1)); s.pt = []; sc = [float(x["score"]) if isinstance(x.get("score"), (int, float)) else None for x in P]; hi = max([x for x in sc if x is not None] or [1]); lo = min([x for x in sc if x is not None] or [0]); s.sc = sc
        groups = []; [groups.append(str(p.get("group") or i)) for i, p in enumerate(P) if str(p.get("group") or i) not in groups]; od = sorted(range(s.n), key=lambda i: groups.index(str(P[i].get("group") or i))); s.pt = [None] * s.n
        for j, i in enumerate(od):      # same group = same side; the distance to the question follows the score
            p = P[i]; a = -math.pi / 2 + .62 + (math.tau - 1.24) * (j + (.5 if s.n == 1 else 0)) / max(1, s.n - 1); far = .5 if sc[i] is None else (hi - sc[i]) / max(1e-6, hi - lo); r = 1.2 + .55 * far; pos = V((1.72 * r * math.cos(a), .55 * math.sin(i * 2.3), 2.1 + .98 * r * math.sin(a))); c = PAL[groups.index(str(p.get("group") or i)) % 8]; m = own(c, .25); b = empty(pos); ball(.17, (0, 0, 0), m, b); tag(p.get("label") or "", (0, 0, 0), .23, None, b, 1.75, True, (.36 if len(str(p.get("label") or "")) <= 20 else .48) * (1 if math.sin(a) > -.15 else -1)); s.pt[i] = (b, pos, m, c); size(b, 0)
        s.qb = empty(s.q); s.qm = own("#ffc21a", 1.2); ball(.21, (0, 0, 0), s.qm, s.qb); tag(s.g("query", "Question"), (0, 0, 0), .26, "#ffd34d", s.qb, 1.8, True, -.45); size(s.qb, 0); s.ln = []
        rank = sorted([i for i in range(s.n) if sc[i] is not None], key=lambda i: -sc[i]); s.top = rank[:max(1, int(s.d.get("top") or 2))] or list(range(min(2, s.n)))
        for i in (rank or range(s.n)): m = own("#dfe9f8", .4); r = rod(s.q, s.pt[i][1], .02, m); mid = s.q.lerp(s.pt[i][1], .66) + V((0, -.15, 0)); t = tag("%.2f" % sc[i], mid, .24, "#ffe08a") if sc[i] is not None else empty(mid); s.ln.append((i, r, m, t)); show(r, False); size(t, 0)
        s.items = [b for b, _, _, _ in s.pt]; s.all = [V((x, y, z)) for x in (-3.8, 3.8) for y in (-1.8, 1.8) for z in (.1, 4.3)]
    def st_axes(s, a):
        def f(k): size(s.cage, seg(k, 0, .35)); [size(x, back(stag(k, i, 3, .2, .8))) for i, x in enumerate(s.ax)]
        return f, s.all
    def st_store(s, a):
        def f(k):
            for i, (b, p, m, c) in enumerate(s.pt): q = stag(k, i, s.n, .02, .9, .5); b.location = arc((-5.2, -2, 2.4), p, q, .8); size(b, seg(q, .02, .3)); shine(m, .25 + 1.6 * math.sin(math.pi * q))
        return f, s.all
    def st_query(s, a):
        def f(k): q = seg(k, .05, .6); s.qb.location = arc((4.2, -2, 3.2), s.q, q, .5); size(s.qb, seg(q, .02, .4)); shine(s.qm, 1.2 + 2 * math.sin(math.pi * seg(k, .55, 1)))
        return f, s.all
    def st_measure(s, a):
        def f(k):
            for j, (i, r, m, t) in enumerate(s.ln):
                q = stag(k, j, len(s.ln), .03, .9, .3); show(r, q > .01); v = s.pt[i][1] - s.q; r.scale = (1, 1, max(.001, q)); r.location = s.q + v * q / 2; size(t, back(seg(q, .5, 1)) if q > .5 else 0)
        return f, s.all
    def st_pick(s, a):
        def f(k):
            q = seg(k, .05, .5)
            for i, r, m, t in s.ln:
                if i in s.top: shine(m, .4 + 1.2 * q, "#1fc46a" if q > .4 else None); r.scale.x = r.scale.y = 1 + 1.3 * q; size(t, 1 + .25 * q)
                else: show(r, q < .5); size(t, 1 - q)
            for i, (b, p, m, c) in enumerate(s.pt):
                if i in s.top: size(b, 1 + .15 * q + .04 * math.sin(k * 14)); shine(m, .25 + .9 * q, "#1fc46a" if q > .4 else None)
                else: size(b, 1 - .2 * q); shine(m, .25 - .25 * q, "#6d7f99" if q > .4 else None)
        return f, s.all


class Layers(Scene):
    """a search that hops through a graph with several layers: few points on top, all points at the bottom"""
    order = ("show", "enter", "search", "found"); az = 26; el = 19; turn = 16
    def build(s):
        names = [x.get("label") for x in s.lst("layers", 4)] or ["Layer 2: few points", "Layer 1: more points", "Layer 0: all points"]; n = len(names); s.nl = n; s.names = names; best = None; X, Y = 2.5, 1.5
        for seed in range(400):       # find a layout where the search really moves on every layer (true greedy search, nothing faked)
            rnd = random.Random(seed); cnt = [26, 11, 5, 3] if n > 3 else [26, 10, 4]; pts = []
            for _ in range(4000):
                p = (rnd.uniform(-X, X), rnd.uniform(-Y, Y))
                if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > .36 for q in pts): pts.append(p)
                if len(pts) == cnt[0]: break
            if len(pts) < cnt[0]: continue
            q = (1.75, -.75); lay = [list(range(min(cnt[min(i, len(cnt) - 1)], len(pts)))) for i in range(n)]; D = lambda a, b: math.dist(a, b); ed = []
            for L in lay: e = {i: set() for i in L}; [(e[i].add(j), e[j].add(i)) for i in L for j in sorted((x for x in L if x != i), key=lambda x: D(pts[i], pts[x]))[:2 if len(L) < 6 else 3]]; ed.append(e)
            cur = max(lay[-1], key=lambda i: D(pts[i], q)); path = []
            for li in range(n - 1, -1, -1):
                hop = [cur]
                while True:
                    nb = min(ed[li][cur], key=lambda j: D(pts[j], q), default=cur)
                    if D(pts[nb], q) < D(pts[cur], q) - 1e-9: cur = nb; hop.append(cur)
                    else: break
                path.append((li, hop))
            true = min(range(len(pts)), key=lambda i: D(pts[i], q)); v = sum(min(len(h) - 1, 2) for _, h in path) + 5 * (cur == true) + 2 * all(len(h) > 1 for _, h in path)
            if best is None or v > best[0]: best = (v, pts, lay, ed, path, q, cur)
            if v >= 5 + 2 + 2 * n - 2: break
        _, pts, lay, ed, path, q, cur = best; s.gap = 1.55; zz = lambda li: .35 + li * s.gap; s.nodes = {}; s.pl = []; s.path = []
        for li in range(n):
            e = empty((0, 0, 0)); box((5.7, 3.7, .03), (0, 0, zz(li) - .1), mat("lg%d" % li, "#cfe0f7", .22, 0, trans=.55, coat=.2), e, .01); box((5.75, .03, .05), (0, -1.85, zz(li) - .1), lit(PAL[li % 8], 1.6), e, 0); text(names[n - 1 - li], .32, (-2.8, -1.9, zz(li) + .1), WHITE(), e, maxw=5.6, align="LEFT")
            for i, es in ed[li].items():
                for j in es:
                    if i < j: rod((*pts[i], zz(li)), (*pts[j], zz(li)), .009, mat("edge", "#41628f", .5), e)
            for i in lay[li]: m = own("#31588f", .1); ball(.1, (*pts[i], zz(li)), m, e); s.nodes[(li, i)] = m
            s.pl.append(e); size(e, 0)
        for li, hop in path: s.path.append((li, [V((*pts[i], zz(li))) for i in hop], hop))
        s.q = V((*q, zz(0))); s.qt = empty(s.q); torus(.17, .02, (0, 0, 0), lit("#ffc21a", 1.6), s.qt); rod((0, 0, 0), (0, 0, zz(n - 1) + .6 - zz(0)), .008, lit("#ffc21a", 1.2), s.qt); tag(s.g("target", "Question"), (0, 0, zz(n - 1) + .85 - zz(0)), .22, "#ffd34d", s.qt, 2); size(s.qt, 0)
        s.b = empty(s.path[0][1][0]); s.bm = own("#ff9a1f", 2); ball(.17, (0, 0, 0), s.bm, s.b); size(s.b, 0); s.trail = []; s.last = (0, cur)
        T = []; prev = None
        for li, P, H in s.path:
            for p, i in zip(P, H):
                if prev is not None: T.append((prev, p, li, i))
                prev = p
        s.T = T
        for a, b, li, i in T: r = rod(a, b, .03, lit("#ff9a1f", 1.6)); r["a"] = a; r["b"] = b; show(r, False); s.trail.append(r)
        s.items = s.pl; s.all = [V((x, y, z)) for x in (-2.95, 2.95) for y in (-1.9, 1.9) for z in (.1, zz(n - 1) + .95)]
    def st_show(s, a):
        def f(k): [size(e, back(stag(k, s.nl - 1 - i, s.nl, 0, .85))) for i, e in enumerate(s.pl)]
        return f, s.all
    def st_enter(s, a):
        m = s.nodes[(s.path[0][0], s.path[0][2][0])]
        def f(k): size(s.qt, back(seg(k, 0, .35)) if k > 0 else 0); q = seg(k, .35, .8); s.b.location = s.path[0][1][0] + V((0, 0, 1.2 * (1 - q))); size(s.b, seg(k, .35, .5)); shine(m, .1 + 1.5 * seg(k, .75, .9), "#ff9a1f" if k > .8 else None)
        return f, s.all
    def st_search(s, a):
        n = len(s.T)
        def f(k):
            t = cl(k / .94) * n
            for j, (p, q, li, i) in enumerate(s.T):
                u = ez(cl((t - j) / .8)); r = s.trail[j]; show(r, u > .01); r.scale = (1, 1, max(.001, u)); r.location = V(p) + (V(q) - V(p)) * u / 2
                if t >= j: s.b.location = V(p).lerp(V(q), u)
                if u > .9: shine(s.nodes[(li, i)], 1.6, "#ff9a1f")
            for j, li in enumerate(range(s.nl)): pass
        return f, s.all
    def st_found(s, a):
        m = s.nodes[(0, s.last[1])]; p = V(s.b.location)
        def f(k): q = seg(k, .05, .4); shine(m, 1.5, "#1fc46a" if k > .1 else None); shine(s.bm, 1.6 + 1.5 * math.sin(math.pi * seg(k, .1, .5)), "#1fc46a" if k > .1 else None); size(s.b, 1 + .8 * math.sin(math.pi * seg(k, .1, .5)) + .3 * q)
        return f, s.all


class Rank(Scene):
    """cards with scores that change places"""
    order = ("show", "score", "reorder", "keep"); az = -7; ground = -.35
    def build(s):
        I = s.lst("items", 5) or [{"label": "A"}, {"label": "B"}]; s.I = I; n = s.n = len(I); s.dy = 1.0; num = lambda x: float(x) if isinstance(x, (int, float)) else 0.0; s.new = sorted(range(n), key=lambda i: -num(I[i].get("after", I[i].get("before")))); top = max([abs(num(x.get("after", x.get("before")))) for x in I] + [.001]); s.z = lambda r: .65 + (n - 1 - r) * s.dy; s.c = []; keep = int(s.d.get("keep") or 0) or max(1, n // 2); s.keepn = keep
        s.J = machine(s.g("judge", "Scoring"), "#9a5bd6", (3.35, .5, .65 + (n - 1) * s.dy / 2), 2.0, 1.9)
        for i, x in enumerate(I):
            e = card(x.get("label"), x.get("text") or "", 3.0, .86, PAL[i % 8], (-1.4, 0, s.z(i))); m = own("#4f9bff", .8); v = num(x.get("after", x.get("before"))); L = max(.05, 1.25 * abs(v) / top); b = empty((1.6, 0, 0), e); box((1.3, .04, .16), (.7, .02, -.2), PANEL(), b, .01); br = box((1, .06, .13), (.5, 0, 0), m, None, 0); h = empty((.06, 0, -.2), b); br.parent = h; h.scale = (.001, 1, 1)
            old = text(str(x.get("before", "")), .32, (.7, -.02, .13), WHITE(), b, maxw=1.2) if x.get("before") is not None else None; nw = text(str(x.get("after_label") or x.get("after", x.get("before", ""))), .3, (.7, -.02, .12), lit("#ffd95e", 1.6), b, maxw=1.2); nw.hide_render = True; s.c.append({"e": e, "h": h, "m": m, "L": L, "old": old, "new": nw}); size(e, 0)
        s.items = [c["e"] for c in s.c]; s.all = [V((x, 0, z)) for x in (-3.0, 4.5) for z in (.15, s.z(0) + .5)]; s.keep = lambda r: r < keep; size(s.J["root"], 0)
        s.rk = []
        for r in range(n): t = text("%d" % (r + 1), .42, (-3.35, 0, s.z(r)), WHITE()); s.rk.append(t); t.hide_render = True
        s.all += [V((-3.7, 0, .15))]
    def st_show(s, a):
        def f(k):
            for i, c in enumerate(s.c): q = stag(k, i, s.n, 0, .75); size(c["e"], back(q)); c["e"].location.x = -1.4 - 1.5 * (1 - q); s.rk[i].hide_render = q < .8
            for c in s.c: c["new"].hide_render = True
        return f, s.all
    def st_score(s, a):
        def f(k):
            size(s.J["root"], back(seg(k, 0, .2))); work(s.J, k, math.sin(math.pi * k), 5)
            for i, c in enumerate(s.c):
                q = stag(k, i, s.n, .2, .95, .2); c["h"].scale.x = max(.001, c["L"] * q); c["e"].location.y = -.4 * math.sin(math.pi * q); sw = q > .5; c["new"].hide_render = not sw
                if c["old"]: c["old"].hide_render = sw
        return f, s.all
    def st_reorder(s, a):
        def f(k):
            work(s.J, k, .2, 1)
            for i, c in enumerate(s.c): r = s.new.index(i); q = seg(k, .08, .7); c["e"].location = V((-1.4, -.9 * math.sin(math.pi * q) * (1 if r < i else -.55 if r > i else 0), s.z(i) + (s.z(r) - s.z(i)) * q))
        return f, s.all
    def st_keep(s, a):
        def f(k):
            q = seg(k, .05, .5)
            for i, c in enumerate(s.c):
                r = s.new.index(i)
                if s.keep(r): shine(c["m"], .8 + .8 * q, "#1fc46a" if q > .4 else None); c["e"].location.y = -.35 * q
                else: c["e"].location.x = -1.4 - 5.5 * q; size(c["e"], 1 - q); s.rk[r].hide_render = q > .5
        return f, s.all


class Merge(Scene):
    """parts join into one packet, a machine reads it and writes the answer word by word"""
    order = ("show", "join", "run", "answer"); az = -6; ground = -.75
    def build(s):
        P = s.lst("parts", 5) or [{"label": "Input"}]; n = s.n = len(P); s.p = []; sp = 1.22; zc = 2.0 + .61 * max(0, n - 4)
        for i, x in enumerate(P): d = V((-4.0, -.1, zc + ((n - 1) / 2 - i) * sp)); e = card(x.get("label"), x.get("text") or "", 2.5, 1.05, PAL[i % 8], d); s.p.append((e, d)); size(e, 0)
        s.H = n * .98 + .75; s.box = empty((-.75, .1, zc)); box((2.65, .08, s.H), (0, .1, 0), PANEL(), s.box, .04); m = lit("#ffd34d", 2)
        for x in (-1, 1): box((.05, .1, s.H + .05), (x * 1.33, .08, 0), m, s.box, .01)
        fill(s.g("into", "Prompt"), 2.4, .4, .32, (0, -.0, s.H / 2 - .3), lit("#ffd34d", 2), s.box); s.slot = [V((-.75, -.02, zc + s.H / 2 - .56 - .98 * (i + .5))) for i in range(n)]; size(s.box, 0)
        s.M = machine(s.g("machine", "AI model"), loc=(2.35, .4, zc), w=2.1, h=2.0); size(s.M["root"], 0); s.ans = str(s.g("answer", "Answer")); s.A = empty((5.35, -.1, zc)); box((3.1, .1, 2.3), (0, 0, 0), PANEL(), s.A, .05); box((3.04, .02, .42), (0, -.05, .91), hue("#23a26d"), s.A, .01); fill(s.g("answer_label", "Answer"), 2.7, .3, .28, (0, -.063, .91), WHITE(), s.A); size(s.A, 0)
        s.T = fill(s.ans, 2.75, 1.5, .36, (0, -.056, -.2), WHITE(), s.A); s.full = s.T.data.body; s.T.data.body = " "; hh = max(s.H, n * sp, 2.6); s.all = [V((x, 0, z)) for x in (-5.3, 6.95) for z in (zc - hh / 2, zc + hh / 2)]; s.left = [V((x, 0, z)) for x in (-5.3, .7) for z in (zc - hh / 2, zc + hh / 2)]; s.right = [V((x, 0, z)) for x in (1.2, 6.95) for z in (zc - 1.3, zc + 1.3)]; s.items = [e for e, _ in s.p]
    def st_show(s, a):
        def f(k):
            for i, (e, d) in enumerate(s.p): q = stag(k, i, s.n, 0, .85); size(e, back(q)); e.rotation_euler.z = R(-60) * (1 - q)
            size(s.box, back(seg(k, .5, .9)) if k > .5 else 0)
        return f, s.left
    def st_join(s, a):
        def f(k):
            size(s.M["root"], back(seg(k, .6, .95)) if k > .6 else 0)
            for i, (e, d) in enumerate(s.p): q = stag(k, i, s.n, .03, .75, .25); e.location = arc(d, s.slot[i], q, .5) + V((0, -.7 * math.sin(math.pi * q), 0)); size(e, 1 - .14 * q)
        return f, [p if p.x < 0 else V((3.6, p.y, p.z)) for p in s.left]
    def st_run(s, a):
        p0 = [e.location.copy() for e, _ in s.p]; b0 = s.box.location.copy(); m = V((1.5, .4, 2.0))
        def f(k):
            work(s.M, k, math.sin(math.pi * k), 6); q = seg(k, .05, .55); g = 1 - .9 * seg(q, .35, 1)
            s.box.location = b0.lerp(m, q); size(s.box, g if q < .97 else 0)
            for (e, d), p in zip(s.p, p0): e.location = s.box.location + (p - b0) * g; size(e, .86 * g if q < .97 else 0)
            size(s.A, back(seg(k, .7, 1)) if k > .7 else 0)
        return f, [V((x, 0, z)) for x in (-2.2, 6.95) for z in (.5, 3.5)]
    def st_answer(s, a):
        W = s.full.split(" ")
        def f(k): work(s.M, k, .5, 3); n = round(cl(k / .8) * len(s.full)); s.T.data.body = s.full[:n] or " "
        return f, s.right


class Flow(Scene):
    """stations with a parcel travelling between them; loop = a circle"""
    order = ("show", "go"); az = -5; el = 14
    def build(s):
        N = s.lst("nodes", 6) or [{"label": "Start"}, {"label": "End"}]; n = s.n = len(N); s.loop = bool(s.d.get("loop")) and n > 2; s.pos = []; s.nd = []; zig = n > 4 and not s.loop; gap = 1.8 if zig else 2.55
        for i in range(n): s.pos.append(V((3.1 * math.sin(i * math.tau / n), -2.1 * math.cos(i * math.tau / n + math.pi), 0)) if s.loop else V(((i - (n - 1) / 2) * gap, 0 if zig else .25 * math.sin(i * 1.8), 1.65 * (i % 2) if zig else 0)))
        if s.loop: s.el = 30
        for i, (x, p) in enumerate(zip(N, s.pos)):
            c = PAL[i % 8]; e = empty(p); e["w"], e["h"] = 1.8, 2.0; cyl(.8, .5, (0, 0, .25), GUN(), e, .03); m = own(c, .4); torus(.8, .03, (0, 0, .5), m, e); (cyl(.62, p.z, (0, 0, -p.z / 2), GUN(), e, .02) if p.z else None); o = shape(x.get("kind") or "box", c, x.get("text") or (x.get("label") if x.get("kind") in ("document", "laptop", "phone", "board") else ""), (0, 0, .5), 3.7, e); lb = empty((0, -.86, .25), e); w = 2.0; box((w, .05, .46), (0, 0, 0), PANEL(), lb, .02); fill(x.get("label"), w - .16, .38, .26, (0, -.03, 0), WHITE(), lb); s.nd.append((e, m, c, o)); size(e, 0)
        s.ar = []
        for i in range(n if s.loop else n - 1): a, b = s.pos[i], s.pos[(i + 1) % n]; d = (b - a).normalized(); g = arrow(a + d * .86 + V((0, 0, .32)), b - d * .86 + V((0, 0, .32)), "#7f9cc4", .035, 1.2); s.ar.append(g); size(g, 0)
        s.pk = empty(s.pos[0] + V((0, 0, 2.35))); ball(.15, (0, 0, 0), lit("#ffc21a", 2), s.pk); size(s.pk, 0); s.at = 0; s.items = [e for e, *_ in s.nd]; s.all = [q for p in s.pos for q in rect(p + V((0, 0, 1.25)), 2.1, 2.5, .9)]
    def st_show(s, a):
        def f(k):
            for i, (e, m, c, o) in enumerate(s.nd): q = stag(k, i, s.n, 0, .9); size(e, back(q)); o.rotation_euler.z = R(-90) * (1 - q)
            for i, g in enumerate(s.ar): size(g, 1) if stag(k, i, s.n, .1, 1) > .6 else size(g, 0)
        return f, s.all
    def st_go(s, a):
        t = a if a is not None else s.at + 1; t = t % s.n if s.loop else max(0, min(s.n - 1, t)); hops = []; c = s.at
        while c != t and len(hops) < s.n: nx = (c + 1) % s.n if s.loop else c + (1 if t > c else -1); hops.append((c, nx)); c = nx
        s.at = t; up = V((0, 0, 2.35)); o = s.nd[t][3]
        def f(k):
            size(s.pk, 1); u = cl(k / .5) * max(1, len(hops)); q = seg(k, .45, .7)
            if not hops: s.pk.location = s.pos[t] + up
            for j, (x, y) in enumerate(hops):
                if u >= j: s.pk.location = arc(s.pos[x], s.pos[y], ez(cl(u - j)), .55) + up
            for i, (e, m, c, _) in enumerate(s.nd): shine(m, .4 + 2.2 * q if i == t else .4)
            o.rotation_euler.z = R(24) * math.sin(math.tau * seg(k, .5, 1)); o.scale = V((1, 1, 1)) * (1 + .12 * math.sin(math.pi * seg(k, .5, 1)))
        near = [s.pos[t]] + ([s.pos[hops[-1][0]]] if hops else []); return f, [q for p in near for q in rect(p + V((0, 0, 1.3)), 2.3, 2.6, .9)] if s.n > 3 else s.all
    def st_all(s, a): return (lambda k: [shine(m, .4 + 2 * math.sin(math.pi * stag(k, i, s.n, 0, 1, .4))) for i, (e, m, c, o) in enumerate(s.nd)]), s.all


class Compare(Scene):
    """two things side by side"""
    order = ("show", "left", "right", "verdict")
    def build(s):
        s.S = []; m = max([len(x.get("points")) if isinstance(x, dict) and isinstance(x.get("points"), list) else 0 for x in (s.d.get("left"), s.d.get("right"))]); m = max(1, min(3, m)); s.top = 2.15 + m * .82 + .3
        for i, k in enumerate(("left", "right")):
            x = s.d.get(k); x = x if isinstance(x, dict) else {"label": str(x or k)}; c = PAL[i]; X = -2.45 if i == 0 else 2.45; e = empty((X, 0, 0)); cyl(.95, .1, (0, .2, .05), GUN(), e, .02); m = own(c, .6); torus(.96, .03, (0, .2, .1), m, e); o = shape(x.get("kind") or "box", c, x.get("text") or (x.get("label") if x.get("kind") in ("document", "laptop", "phone", "board") else ""), (0, .2, .1), 4.2, e); t = card(x.get("label"), "", 4.0, .62, c, (0, 0, s.top), e, True)
            P = [str(q) for q in (x.get("points") or [])][:3] if isinstance(x.get("points"), list) else []; pc = []
            for j, q in enumerate(P): b = card("", q, 4.0, .74, c, (0, -.05, s.top - .75 - j * .82), e); pc.append(b); size(b, 0)
            s.S.append((e, m, o, pc, c)); size(e, 0)
        s.w = {"left": 0, "right": 1}.get(str(s.d.get("winner")), None); s.items = [x[0] for x in s.S]; s.all = [V((x, 0, z)) for x in (-4.6, 4.6) for z in (0, s.top + .35)]
    def st_show(s, a): return (lambda k: [(size(e, back(stag(k, i, 2, 0, .7))), setattr(o.rotation_euler, "z", R(120) * (1 - seg(k, 0, 1)))) for i, (e, m, o, pc, c) in enumerate(s.S)]), s.all
    def _side(s, i):
        e, m, o, pc, c = s.S[i]
        def f(k): shine(m, .4 + 1.6 * math.sin(math.pi * k)); o.rotation_euler.z = R(25) * math.sin(math.tau * k); [size(b, back(stag(k, j, len(pc), .05, .9, .2))) for j, b in enumerate(pc)]
        X = e.location.x; return f, [V((x, 0, z)) for x in (X - 2.1, X + 2.1) for z in (0, s.top + .35)]
    def st_left(s, a): return s._side(0)
    def st_right(s, a): return s._side(1)
    def st_verdict(s, a):
        def f(k):
            for i, (e, m, o, pc, c) in enumerate(s.S):
                [size(b, 1) for b in pc]
                if s.w is not None: q = seg(k, .1, .5); shine(m, .4 + 1.6 * q if i == s.w else .2, "#1fc46a" if i == s.w and q > .4 else None); e.location.y = (-.7 if i == s.w else .5) * q
        return f, s.all + [p + V((0, -1.6, 0)) for p in s.all]


class Bars(Scene):
    """numbers as 3D columns; only for real figures"""
    order = ("show", "grow"); az = -14; el = 13
    def build(s):
        B = s.lst("bars", 7) or [{"label": "A", "value": 1}]; n = s.n = len(B); v = [abs(float(x.get("value"))) if isinstance(x.get("value"), (int, float)) else 0 for x in B]; top = max(v + [.0001]); s.b = []; box((n * 1.5 + .4, 1.7, .08), (0, 0, .04), GUN(), None, .03)
        for i, x in enumerate(B): X = (i - (n - 1) / 2) * 1.5; c = PAL[i % 8]; h = max(.04, 2.9 * v[i] / top); m = own(c, .15); e = empty((X, 0, .08)); e["w"] = 1.3; o = box((.85, .85, 1), (0, 0, .5), m, e, 0); lb = empty((X, -.95, .3)); lb.rotation_euler = (R(-14), 0, 0); box((1.4, .05, .44), (0, 0, 0), PANEL(), lb, .02); fill(x.get("label"), 1.26, .36, .22, (0, -.03, 0), WHITE(), lb); t = tag("%s%s" % (x.get("value"), s.g("unit")), (X, 0, .4), .3, "#ffe08a", None, 1.4); size(t, 0); e.scale = (1, 1, .01); s.b.append((e, h, t, m))
        s.items = [e for e, *_ in s.b]; s.all = [V((x, y, z)) for x in (-n * .75 - .2, n * .75 + .2) for y in (-1, .5) for z in (0, 3.6)]
    def st_show(s, a): return (lambda k: None), s.all
    def st_grow(s, a):
        def f(k):
            for i, (e, h, t, m) in enumerate(s.b): q = stag(k, i, s.n, .03, .9); e.scale.z = max(.01, h * q); t.location.z = .08 + h * q + .28; size(t, seg(q, .3, .8)); shine(m, .15 + .9 * math.sin(math.pi * q))
        return f, s.all
    def st_focus(s, a): i = max(0, min(s.n - 1, a)); return (lambda k: [shine(m, .15 + 1.4 * math.sin(math.pi * k) if j == i else .05) for j, (e, h, t, m) in enumerate(s.b)]), s.all


class Network(Scene):
    """a neural network with signals running through it"""
    order = ("show", "signal", "output"); az = -18; el = 12; turn = 22
    def build(s):
        L = [max(1, min(7, int(x))) for x in s.d.get("layers") or [] if isinstance(x, (int, float))][:6] or [3, 5, 5, 2]; names = s.d.get("names") if isinstance(s.d.get("names"), list) else []; n = s.nl = len(L); gx = 2.0; s.N = []; s.E = []; s.nt = []
        for i, c in enumerate(L):
            col = []
            for j in range(c): p = V(((i - (n - 1) / 2) * gx, .25 * math.sin(i + j * 2), 2.05 + ((c - 1) / 2 - j) * .58)); m = own(PAL[0] if i == 0 else PAL[2] if i == n - 1 else PAL[3], .1); e = empty(p); ball(.17, (0, 0, 0), m, e); col.append((e, p, m)); size(e, 0)
            s.N.append(col)
            if i < len(names): t = tag(str(names[i]), ((i - (n - 1) / 2) * gx, 0, .2), .27, None, None, 1.8); s.nt.append(t); size(t, 0)
        rk = random.Random(3)
        for i in range(n - 1):
            for a in s.N[i]:
                for b in s.N[i + 1]: r = rod(a[1], b[1], .011, mat("edge", "#5d7ba8", .5)); show(r, False); s.E.append((i, r, a[1], b[1], rk.random()))
        s.pk = [(x, empty()) for x in s.E if x[4] < .42]; [(ball(.055, (0, 0, 0), lit("#ffc21a", 2), e), size(e, 0)) for _, e in s.pk]; s.items = [c[0][0] for c in s.N]; W = (n - 1) * gx / 2 + .8; s.all = [V((x, y, z)) for x in (-W, W) for y in (-.3, .3) for z in (-.05, 4.0)]
    def st_show(s, a):
        def f(k):
            for i, c in enumerate(s.N): q = stag(k, i, s.nl, 0, .8); [size(e, back(q)) for e, _, _ in c]
            for i, r, *_ in s.E: show(r, k > .35 + .5 * i / s.nl)
            for i, t in enumerate(s.nt): size(t, stag(k, i, s.nl, .1, .9))
        return f, s.all
    def st_signal(s, a):
        n = s.nl - 1
        def f(k):
            u = cl(k / .95) * n
            for (i, r, p, q, z), e in s.pk: t = cl((u - i) / .85); e.location = p.lerp(q, t); size(e, 1 if 0 < t < 1 else 0)
            for i, c in enumerate(s.N): [shine(m, .1 + 1.8 * max(0, 1 - abs(u - i) / .7)) for _, _, m in c]
        return f, s.all
    def st_output(s, a):
        def f(k): [shine(m, .1 + (1.8 * seg(k, .1, .5) if j == 0 else 0)) for j, (_, _, m) in enumerate(s.N[-1])]; size(s.N[-1][0][0], 1 + .5 * seg(k, .1, .5))
        return f, s.all


class Tree(Scene):
    """one idea and its branches"""
    order = ("show", "grow")
    def build(s):
        B = s.lst("branches", 5) or [{"label": "Branch"}]; n = s.n = len(B); s.root = card(s.g("root", "Topic"), "", 2.9, .8, "#ffd34d", (0, 0, 3.7), None, True); size(s.root, 0); s.b = []; gx = 2.35
        for i, x in enumerate(B): X = (i - (n - 1) / 2) * gx; c = PAL[i % 8]; e = card(x.get("label"), x.get("text") or "", 2.15, 1.35, c, (X, 0, 1.5)); box((1.95, .02, 1.15), (0, .05, 0), hue(c), e, .02); torus(.26, .035, (0, .065, 0), FACE(), e, (R(90), 0, 0)); r = rod((0, .1, 3.35), (X, .1, 2.15), .035, lit(c, 2)); show(r, False); size(e, 0); s.b.append((e, r, V((0, .1, 3.35)), V((X, .1, 2.15))))
        s.items = [e for e, *_ in s.b]; W = max(1.7, (n - 1) * gx / 2 + 1.2); s.all = [V((x, 0, z)) for x in (-W, W) for z in (.7, 4.2)]
    def st_show(s, a):          # the cards arrive face down, so the viewer sees how many ideas will come
        def f(k):
            size(s.root, back(seg(k, 0, .3)))
            for i, (e, *_) in enumerate(s.b): t = stag(k, i, s.n, .25, .95, .4); size(e, back(t)); e.rotation_euler.z = math.pi + R(60) * (1 - t); e.location.z = 1.5 - .5 * (1 - t)
        return f, s.all
    def st_grow(s, a):
        def f(k):
            for i, (e, r, p, q) in enumerate(s.b): t = stag(k, i, s.n, .02, .9, .3); u = seg(t, 0, .5); show(r, u > .01); r.scale = (1, 1, max(.001, u)); r.location = p + (q - p) * u / 2; w = seg(t, .4, 1); size(e, 1); e.rotation_euler.z = math.pi * (1 - w); e.location = V((q.x, -.7 * math.sin(math.pi * w), 1.5))
        return f, s.all


class Timeline(Scene):
    """the camera travels along a road of events"""
    order = ("show", "go"); az = 14; el = 13
    def build(s):
        N = s.lst("events", 7) or [{"label": "Event"}]; n = s.n = len(N); gx = 3.0; s.at = -1; L = (n - 1) * gx; box((L + 5, .9, .06), (0, 0, .03), GUN(), None, .02); box((L + 5, .05, .02), (0, -.3, .07), lit("#ffd34d", 2), None, 0); s.e = []
        for i, x in enumerate(N): X = i * gx - L / 2; c = PAL[i % 8]; cyl(.05, 1.0, (X, .1, .5), GUN(), None, 0); m = own(c, .8); ball(.17, (X, -.3, .12), m); e = card(x.get("when") or x.get("label"), (x.get("label") if x.get("when") else "") or x.get("text") or "", 2.5, 1.5, c, (X, .1, 1.75)); size(e, 0); s.e.append((e, m, X))
        s.pk = empty((-L / 2 - 2, -.3, .3)); ball(.13, (0, 0, 0), lit("#ffc21a", 2), s.pk); s.items = [e for e, *_ in s.e]; s.all = [V((x, 0, z)) for x in (-L / 2 - 1.4, L / 2 + 1.4) for z in (0, 2.6)]
    def st_show(s, a): return (lambda k: [size(e, .5 * stag(k, i, s.n, .05, .9)) for i, (e, m, X) in enumerate(s.e)]), s.all
    def st_go(s, a):
        t = max(0, min(s.n - 1, s.at + 1 if a is None else a)); s.at = t; e, m, X = s.e[t]; x0 = s.pk.location.x; z0 = e.scale.x if not e.hide_render else 0
        def f(k): s.pk.location.x = x0 + (X - x0) * seg(k, 0, .45); q = seg(k, .35, .6); size(e, z0 + (1 - z0) * q); shine(m, .4 + 1.8 * q)
        return f, [V((x, 0, z)) for x in (X - 2.2, X + 2.2) for z in (0, 2.7)]


class Stack(Scene):
    """layers of one thing that open up"""
    order = ("show", "open"); az = 22; el = 16; turn = 14
    def build(s):
        N = s.lst("layers", 7) or [{"label": "Layer"}]; n = s.n = len(N); s.l = []
        for i, x in enumerate(N): c = PAL[i % 8]; e = empty((0, 0, .2 + (n - 1 - i) * .3)); e["w"], e["h"] = 3.2, .9; m = own(c, .15); box((2.6, 1.9, .26), (0, 0, 0), m, e, .05); t = tag(x.get("label") or "", (2.0, -.6, 0), .25, None, e, 2.6); t.location = (3.35, -.95, 0); r = rod((1.32, -.5, 0), (2.1, -.65, 0), .015, lit(c, 2), e); s.l.append((e, m, t, r)); size(t, 0); show(r, False)
        s.gap = min(.78, 3.6 / max(1, n - 1)); s.items = [e for e, *_ in s.l]; s.all = [V((x, y, z)) for x in (-1.6, 4.5) for y in (-.95, .9) for z in (0, .5 + (n - 1) * s.gap)]
    def st_show(s, a): return (lambda k: [(size(e, back(stag(k, s.n - 1 - i, s.n, 0, .85))), size(t, 0), show(r, False)) for i, (e, m, t, r) in enumerate(s.l)]), [V((x, y, z)) for x in (-2.2, 2.2) for y in (-1, 1) for z in (0, .6 + s.n * .3)]
    def st_open(s, a):
        z0 = [e.location.z for e, *_ in s.l]
        def f(k):
            for i, (e, m, t, r) in enumerate(s.l): q = seg(k, .05, .55); e.location.z = z0[i] + (.25 + (s.n - 1 - i) * s.gap - z0[i]) * q; u = stag(k, i, s.n, .4, .95); size(t, u); show(r, u > .1)
        return f, s.all
    def st_focus(s, a):
        i = max(0, min(s.n - 1, a)); e = s.l[i][0]; x0 = e.location.x
        def f(k): q = math.sin(math.pi * k); e.location.x = x0 - .0 * q; e.location.y = -.7 * q; [shine(m, .15 + 1.6 * q if j == i else .15) for j, (_, m, _, _) in enumerate(s.l)]
        return f, s.all


class Orbit(Scene):
    """bodies going round a centre (planets, electrons, tools around an app)"""
    order = ("show", "spin"); el = 24; turn = 14
    def build(s):
        N = s.lst("bodies", 8) or [{"label": "Body"}]; n = s.n = len(N); s.c = empty((0, 0, 1.2)); s.cm = own("#ffab2e", 1.3); ball(.62, (0, 0, 0), s.cm, s.c); tag(s.g("center", "Centre"), (0, 0, 0), .3, None, s.c, 2.4, True, .92); s.b = []; s.a = 0
        for i, x in enumerate(N): r = 1.35 + i * (2.9 / max(3, n - 1)); torus(r, .008, (0, 0, 1.2), lit("#b9cff0", .5)); e = empty(); z = max(.12, min(.36, .12 + .24 * float(x.get("size", .5) if isinstance(x.get("size", .5), (int, float)) else .5))); ball(z, (0, 0, 0), own(x["color"] if isinstance(x.get("color"), str) and len(x["color"]) == 7 and x["color"][0] == "#" else PAL[i % 8], .15), e); tag(x.get("label") or "", (0, 0, 0), .27, None, e, 1.8, True, z + .3); s.b.append((e, r, 1 / (r ** .8), i * 2.4)); size(e, 0)
        s.items = [e for e, *_ in s.b]; W = s.b[-1][1] + .4; s.all = [V((x, y, z)) for x in (-W, W) for y in (-W, W) for z in (.8, 1.9)]
    def pose(s, t):
        for e, r, v, a in s.b: q = a + t * v; e.location = (r * math.cos(q), r * math.sin(q), 1.2)
    def st_show(s, a): return (lambda k: (size(s.c, back(seg(k, 0, .3))), [size(e, back(stag(k, i, s.n, .2, .9))) for i, (e, *_) in enumerate(s.b)], s.pose(s.t0 + k * 1.6))), s.all
    def begin(s): s.t0 = s.a; s.a += 1.6
    def st_spin(s, a): return (lambda k: s.pose(s.t0 + k * 1.6)), s.all
    def st_look(s, a): return s.st_spin(a)
    def st_focus(s, a): return s.st_spin(a)


TYPES = {"split": Split, "transform": Transform, "space": Space, "layers": Layers, "rank": Rank, "merge": Merge, "flow": Flow, "compare": Compare, "bars": Bars, "network": Network, "tree": Tree, "timeline": Timeline, "stack": Stack, "orbit": Orbit}
import sims, journey
TYPES.update(sims.TYPES); TYPES.update(journey.TYPES)


def play(sn, cam):
    """-> one (pose(k)) per line; the camera glides to the new view in the first part of the line and keeps turning slowly"""
    cd = cam.data; cd.lens = LENS; cd.dof.use_dof = False; cd.clip_start = .05; studio(TYPES[sn["anim"]].ground); hud(cam, sn.get("part"), sn.get("title") or "", "Example values" if sn.get("illus") else ""); S = TYPES[sn["anim"]](sn.get("data") or {}); n = max(1, len(sn["lines"])); cur = None
    def put(p, t): cam.location = p; cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    played = set()
    for i, l in enumerate(sn["lines"]):
        name = l.get("step") or "look"; a = l.get("item"); j = S.order.index(name) if name in S.order else 1
        for x in S.order[:j]:          # a step without its own line still happens, so nothing is missing later
            if x not in played and x != "go": played.add(x); S.begin(); getattr(S, "st_" + x)(0)[0](1)
        played.add(name); S.begin(); fn = getattr(S, "st_" + name, S.st_look); f, pts = fn(a if isinstance(a, int) else (None if name == "go" else 0)); pts = [V(p) for p in pts] or [V((0, 0, 1))]
        ang = lambda u: R(S.az + S.turn * ((i + u) / n - .5)); el = R(S.el); k0 = cur
        def pose(k, f=f, pts=pts, ang=ang, el=el, k0=k0, top=getattr(S, "view_top", .72), right=getattr(S, "view_right", 1.0)):
            f(k); p, t = fit(pts, ang(k), el, top, right)
            if k0 is not None: q = ez(cl(k / .4)); p = k0[0].lerp(p, q); t = k0[1].lerp(t, q)
            else: q = ez(cl(k / .5)); p = p + (p - t) * .18 * (1 - q)
            put(p, t); return p, t
        yield pose; cur = tuple(x.copy() for x in pose(1))
