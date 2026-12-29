"""One fixed 3D stage that is built up step by step while real messages travel on it: the form of the course "Agentic AI and Multi-Agent Systems".
data: nodes [{id,label,kind,x,y}], have [ids that already stand], links [[a,b]] that already exist, meters [[name,value]], tone {id: good|bad|off}, panel {title,rows}, acts [one per spoken line].
act: add, drop [ids] · send [[from,to,text]] one after the other · all 1 = send at the same time · say [[id,text]] · meter [[name,value]] · good, bad, off [ids] · panel {title,rows:["left | right"]} · look [ids]
icon [[id,name,motion]]: a real symbol from icons3d.json stands above the part and moves (spin, turn, flip, shake, tumble, pulse) · swap [[id,name]]: a part of the kind "i:name" shows another symbol · shake [ids]: the part itself trembles · move [[id,motion]]: the own symbol of a part moves · under [[id,text]]: speech below the name, for parts in the front row"""
import bpy, json, math, os
import engine as E
from engine import R, box, cyl, torus, rod, text, fill, empty, mat
from motion import Scene, V, PAL, HX, HZ, LENS, seg, stag, back, cl, ez, size, show, own, shine, flat, lit, tag, shape, arc, rect, WHITE, PANEL, GUN

C = {"good": "#35c27e", "bad": "#ff5a4a", "off": "#46546a"}
D = .5
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons3d.json"), encoding="utf-8") as _f: ICONS = json.load(_f)
    for _k, _v in ICONS.items():      # every symbol gets the same size, whatever its shape
        _x = [q[0] for P in _v for q in P]; _y = [q[1] for P in _v for q in P]; _m = max(max(_x) - min(_x), max(_y) - min(_y)) / .82; ICONS[_k] = [[[(a - (max(_x) + min(_x)) / 2) / _m, (b - (max(_y) + min(_y)) / 2) / _m] for a, b in P] for P in _v]
except (OSError, ValueError): ICONS = {}
def icon(name, col, w=1.5, parent=None, glow=.55):
    """a line icon as round metal tubes. It stands upright, its middle is the origin"""
    e = empty((0, 0, 0), parent); m = own(col, glow); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .55; m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .22
    cu = bpy.data.curves.new("icon", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .046; cu.bevel_resolution = 4; cu.use_fill_caps = True; cu.materials.append(m)
    for P in ICONS.get(name) or [[[-.3, -.3], [.3, .3]], [[-.3, .3], [.3, -.3]]]:
        ring = len(P) > 3 and abs(P[0][0] - P[-1][0]) + abs(P[0][1] - P[-1][1]) < .002; P = P[:-1] if ring else P
        q = cu.splines.new("POLY"); q.points.add(len(P) - 1); q.use_cyclic_u = ring
        for i, (x, y) in enumerate(P): q.points[i].co = (x, 0, y, 1)
        if not ring:
            for x, y in (P[0], P[-1]): E.ball(.046 * w, (x * w, 0, y * w), m, e)
    o = bpy.data.objects.new("icon", cu); bpy.context.collection.objects.link(o); o.parent = e; o.scale = (w, w, w); return e
def swing(o, how, k):
    """the motion that fits the meaning. At the end of the line the symbol stands straight again"""
    t = math.tau; u = math.sin(math.pi * cl(k)); r = [0, 0, 0]; z = 1
    if how == "spin": r[1] = t * 2 * ez(cl(k))
    elif how == "turn": r[2] = t * ez(cl(k))
    elif how == "flip": n = 3; j = min(n - 1, int(cl(k) * n)); r[1] = math.pi * (j + ez(cl((k * n - j) * 2.2))) if k < 1 else 0
    elif how == "shake": r[1] = .30 * math.sin(k * t * 9) * u; z = 1 + .12 * u
    elif how == "tumble": r = [t * 2 * ez(cl(k)), t * ez(cl(k)), t * ez(cl(k))]
    elif how == "pulse": z = 1 + .13 * abs(math.sin(k * t * 1.5)) * (k < 1)
    o.rotation_euler = r; o.scale = (z, z, z)
class Journey(Scene):
    """a system whose parts talk to each other"""
    order = ("go",); az = -32; el = 30; turn = 5; view_top = .47; view_right = 1.0
    def build(s):
        s.N = {}; s.nodes = s.lst("nodes", 12); c_, s_ = math.cos(R(s.az)), math.sin(R(s.az)); G = lambda n: (lambda x, y: V((x * c_ - y * s_, x * s_ + y * c_, 0)))(float(n.get("x") or 0) * .98, float(n.get("y") or 0) * 1.34); P = [G(n) for n in s.nodes] or [V()]; s.k = max(1, min(1.45, max(max(p.x for p in P) - min(p.x for p in P), max(p.y for p in P) - min(p.y for p in P)) / 8)); near = s.near = V((math.sin(R(s.az)), -math.cos(R(s.az)), 0))
        for i, n in enumerate(s.nodes):
            c = PAL[int(n.get("c") if isinstance(n.get("c"), (int, float)) else i) % 8]; e = empty(G(n)); m = own(c, .5); box((1.9, 1.9, .3), (0, 0, .15), GUN(), e, .1); box((1.97, 1.97, .13), (0, 0, .1), m, e, .03)
            kd = str(n.get("kind") or "box"); alt = {}
            if kd.startswith("i:"):
                o = empty((0, 0, .3), e); names = [kd[2:]] + [str(w[1]) for q in s.d.get("acts") or [] for w in q.get("swap") or [] if str(w[0]) == str(n.get("id"))] + ([s.d.get("now", {}).get(str(n.get("id")))] if s.d.get("now", {}).get(str(n.get("id"))) else [])
                for w in dict.fromkeys(names): h = empty((0, 0, 1.15), o); icon(w, C["bad"] if w.endswith("-open") else C["good"] if w.endswith("-closed") else c, 2.25, h, .9); alt[w] = h
                first = s.d.get("now", {}).get(str(n.get("id"))) or kd[2:]; [size(h, 1 if w == first else 0) for w, h in alt.items()]
            else: o = shape(n.get("kind") or "box", c, n.get("label") if n.get("kind") in ("document", "laptop", "phone", "board") else "", (0, .1, .3), 4.1, e); o.rotation_euler.z = R(s.az * .75)
            lb = empty((0, 0, 0), e); t = tag(n.get("label"), near * 1.62 + V((0, 0, .22)), .37 * s.k, None, lb, 3.6 * s.k); s.N[str(n.get("id"))] = dict(e=e, m=m, c=c, o=o, p=G(n), chip=None, ico=None, alt=alt, cur=(first if alt else ""), tone="", lb=t); size(e, 0)
        g = mat("grid", "#3b5578", .6)
        xs = [n["p"].x for n in s.N.values()] or [0]; ys = [n["p"].y for n in s.N.values()] or [0]; x0, x1, y0, y1 = min(xs) - 5, max(xs) + 5, min(ys) - 4, max(ys) + 4
        for k in range(int((x1 - x0) / 1.1) + 1): box((.014, y1 - y0, .004), (x0 + k * 1.1, (y0 + y1) / 2, .002), g, None, 0)
        for k in range(int((y1 - y0) / 1.1) + 1): box((x1 - x0, .014, .004), ((x0 + x1) / 2, y0 + k * 1.1, .002), g, None, 0)
        s.have = [str(x) for x in s.d.get("have") or [] if str(x) in s.N]; s.L = {}; [size(s.N[i]["e"], 1) for i in s.have]
        for l in s.d.get("links") or []: size(s.link(str(l[0]), str(l[1])), 1)
        for i, t in (s.d.get("tone") or {}).items(): s.paint(i, t)
        s.cam = bpy.context.scene.camera; s.M = {}; s.row = empty((0, 0, 0), s.cam); s.mx = -HX * D * .95; W = {}
        for a in [s.d] + list(s.d.get("acts") or []):
            for n, v in a.get("meters" if a is s.d else "meter") or []: W.setdefault(str(n), []).append(str(v))
        for n, vs in W.items(): s.gauge(n, vs[0] if any(str(x[0]) == n for x in s.d.get("meters") or []) else "", vs)
        s.pan = None
        if s.d.get("panel"): s.pan = s.board(s.d["panel"]); s.view_right = .30
        s.all = s.view(s.have or list(s.N)); s.items = [n["e"] for n in s.N.values()]
    def view(s, ids): return [q for i in ids for q in rect(s.N[i]["p"] + V((-.3, -.5, .95)), 2.5, 2.0, 1.3)] or [V((0, 0, 1))]
    def paint(s, i, t):
        if i in s.N: n = s.N[i]; n["tone"] = t; shine(n["m"], {"good": 3.2, "bad": 4, "off": .05}.get(t, .5), C.get(t, n["c"]))
    def link(s, a, b):
        """a cable on the floor with an arrow head at the end it leads to; a cable that exists is used again"""
        if a not in s.N or b not in s.N: return None
        k = tuple(sorted((a, b)))
        if k in s.L: return s.L[k]
        p, q = s.N[a]["p"], s.N[b]["p"]; d = q - p; L = lambda v: 1.12 / max(abs(v.x), abs(v.y), .001) if max(abs(v.x), abs(v.y)) else 1; f = L(d); u, w = p + d * f + V((0, 0, .06)), q - d * f + V((0, 0, .06)); g = empty(); m = own("#8fb4e6", 1.1); rod(u, w, .035, m, g)
        for x, y in ((u, w), (w, u)): v = (y - x).normalized(); o = cyl(.12, .28, y - v * .1, m, g, 0, r2=.001, v=20); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = v.to_track_quat("Z", "Y")
        g["m"] = m.name; s.L[k] = g; size(g, 0); return g
    def chip(s, t, col="#ffffff", loc=(0, 0, 0), parent=None): return tag(E.wrap(str(t), 24), loc, .36 * s.k, col, parent, 5.2 * s.k)
    # ---- fixed on the picture: meters and the board
    def gauge(s, name, v, vs):
        e = empty((0, 0, 0), s.cam); r = (0, 0, 0); z = HZ * D * .87 - .0375; a = text(name, .0068, (0, z + .0062, -D + .0004), flat("#9fb6d6"), e, r, ext=0, align="LEFT"); W = 0
        b = text(max(vs, key=len), .0118, (0, z - .0062, -D + .0004), flat("#ffffff"), e, r, ext=0, align="LEFT"); bpy.context.view_layer.update(); W = max(a.dimensions.x, b.dimensions.x) + .013; x = s.mx; a.location.x = b.location.x = x + .0065; box((W, .0285, .0002), (x + W / 2, z, -D - .0002), flat("#14233c"), e, 0); bar = box((.0016, .0285, .0002), (x + .0008, z, -D), flat("#ffc21a"), e, 0); b.data.body = v or "-"; s.mx += W + .006; show(bar, False)
        b["read"] = 1; a["read"] = 1; s.M[name] = dict(t=b, bar=bar, v=v or "-"); [setattr(o, "visible_shadow", False) for o in e.children_recursive]
    def board(s, p):
        """a table at the right side. A row "a | b" has two columns, a row that starts with "=" is the result"""
        e = empty((0, 0, 0), s.cam); r = (0, 0, 0); rows = [str(x) for x in p.get("rows") or []][:9]; w = HX * D * .60; h = .0185 * len(rows) + .024; x1 = HX * D * .95; x0 = x1 - w; y1 = min(HZ * D * .52, h / 2 + .0); y0 = y1 - h; F = lambda c: flat(c)
        box((w, h, .0002), ((x0 + x1) / 2, (y0 + y1) / 2, -D - .0004), F("#0f1c33"), e, 0); t = text(p.get("title") or "", .0098, (x0 + .007, y1 - .0115, -D + .0004), F("#ffc21a"), e, r, maxw=w - .014, ext=0, align="LEFT"); t["read"] = 1
        for i, l in enumerate(rows):
            y = y1 - .031 - .0185 * i; res = l.startswith("="); a, _, b = l.lstrip("=").partition("|"); a, b = a.strip(), b.strip(); col = F("#ffffff" if res else "#dbe6f6")
            if res: box((w - .006, .0165, .0002), ((x0 + x1) / 2, y, -D - .0002), F("#1f7a52"), e, 0)
            q = [text(a, .0088, (x0 + .007, y, -D + .0004), col, e, r, maxw=(w - .014) * (.62 if b else 1), ext=0, align="LEFT")]
            if b: bpy.context.view_layer.update(); q.append(text(b, .0088, (x1 - .007, y, -D + .0004), col, e, r, maxw=w - .022 - q[0].dimensions.x, ext=0, align="RIGHT"))
            for o in q: o["read"] = 1
        for o in e.children_recursive: o.visible_shadow = False
        size(e, 1); return e
    def st_look(s, a): return (lambda k: None), s.all
    def st_go(s, i):
        A = s.d.get("acts") or [{}]; a = A[max(0, min(len(A) - 1, i or 0))] or {}; ids = lambda k: [str(x) for x in a.get(k) or [] if str(x) in s.N]
        add = [x for x in ids("add") if x not in s.have]; drop = ids("drop"); send = [(str(h[0]), str(h[1]), str(h[2]) if len(h) > 2 else "") for h in a.get("send") or [] if len(h) > 1 and str(h[0]) in s.N and str(h[1]) in s.N]; s.have = [x for x in s.have + add if x not in drop]
        old = [n["chip"] for n in s.N.values() if n["chip"]]; new = {}; ics = {}; oldi = [n["ico"] for n in s.N.values() if n["ico"]]
        for h in a.get("icon") or []:
            if str(h[0]) in s.N: n = s.N[str(h[0])]; e = empty(n["p"] + s.near * .15 + V((0, 0, 3.05 + .25 * s.k))); q = e.constraints.new("COPY_ROTATION"); q.target = s.cam; w = empty((0, 0, 0), e); w.rotation_euler.x = R(-90); g = empty((0, 0, 0), w); icon(str(h[1]), C["bad"] if len(h) > 3 and h[3] == "bad" else C["good"] if len(h) > 3 and h[3] == "good" else "#ffc94a", 1.25 * s.k, g, .9); ics[str(h[0])] = (e, g, str(h[2]) if len(h) > 2 else "pulse"); size(e, 0)
        for x, n in s.N.items(): n["ico"] = ics[x][0] if x in ics else None
        sw = [(s.N[str(w[0])], str(w[1])) for w in a.get("swap") or [] if str(w[0]) in s.N and str(w[1]) in s.N[str(w[0])]["alt"]]; sw = [(n, n["cur"], w) for n, w in sw if n["cur"] != w]
        for n, _, w in sw: n["cur"] = w
        for h in a.get("say") or []:
            if str(h[0]) in s.N: n = s.N[str(h[0])]; e = s.chip(h[1], "#ffffff", n["p"] + s.near * .3 + V((0, 0, (1.55 * s.k + .75 if str(h[0]) in ics else .35 if s.N[str(h[0])]["alt"] else 0) + 2.4 + s.k * (.17 + .22 * (len(E.wrap(str(h[1]), 24).split("\n")) - 1))))); new[str(h[0])] = e; size(e, 0)
        for h in a.get("under") or []:
            if str(h[0]) in s.N: n = s.N[str(h[0])]; e = s.chip(h[1], "#ffd873", n["p"] + s.near * (1.62 + 1.0 * s.k) + V((0, 0, .5))); new[str(h[0])] = e; size(e, 0)
        for x, n in s.N.items(): n["chip"] = new.get(x)
        # who sends: a glowing ball with its text; the cable appears when it is used for the first time
        gone = [g for q, g in s.L.items() if a.get("cut") or set(q) & set(drop)]; s.L = {q: g for q, g in s.L.items() if g not in gone}; P = []; fresh = []
        for x, y, t in send:
            k = tuple(sorted((x, y))); f = k not in s.L; g = s.link(x, y); e = empty(s.N[x]["p"]); E.ball(.17, (0, 0, .62), lit("#ffc21a", 4), e); c = s.chip(t, "#ffd873", s.near * 1.1 + V((0, 0, 1.0 + .16 * s.k)), e) if t else None; size(e, 0); P.append((x, y, e, g, f)); fresh += [g] if f else []
        late = bool(add) and bool(send); t0 = .32 if late else .06; t1 = .92; n = max(1, len(send)); together = bool(a.get("all")); tone = {x: t for t in ("good", "bad", "off") for x in ids(t)}; tone.update({x: "" for x in ids("calm")}); was = {x: s.N[x]["tone"] for x in tone}; mt = [(s.M[str(m[0])], str(m[1])) for m in a.get("meter") or [] if str(m[0]) in s.M]; before = [m["v"] for m, _ in mt]
        for m, v in mt: m["v"] = v
        pan = s.board(a["panel"]) if a.get("panel") else None; oldp = s.pan if pan or a.get("clear") else None
        if pan: size(pan, 0); s.pan = pan
        elif a.get("clear"): s.pan = None
        s.view_right = .30 if s.pan else 1.0; end = .55 if mt and not send else .8
        s.all = s.view(s.have or list(s.N)); pts = s.view(ids("look")) if ids("look") else s.all
        for h in a.get("say") or []:
            if str(h[0]) in s.N: pts = pts + [s.N[str(h[0])]["p"] + V((0, 0, (1.55 * s.k + .75 if str(h[0]) in ics else 0) + 2.6 + s.k * (.35 + .42 * (len(E.wrap(str(h[1]), 24).split("\n")) - 1))))]
        for x in ics: pts = pts + [s.N[x]["p"] + V((0, 0, 3.3 + .95 * s.k))]
        for h in a.get("under") or []:
            if str(h[0]) in s.N: pts = pts + [s.N[str(h[0])]["p"] + s.near * (1.62 + 1.6 * s.k)]
        tremble = ids("shake"); mv = [(s.N[str(m[0])], str(m[1])) for m in a.get("move") or [] if str(m[0]) in s.N and s.N[str(m[0])]["alt"]]
        def f(k):
            for x, (e, g, how) in ics.items(): size(e, back(seg(k, .08, .3))); swing(g, how, cl((k - .12) / .8))
            for c in oldi: size(c, 1 - seg(k, 0, .08))
            for nd, how in mv: g = nd["alt"][nd["cur"]].children[0]; swing(g, how, cl((k - .15) / .75))
            for nd, w0, w1 in sw: h = seg(k, .4, .58); size(nd["alt"][w0], 1 - cl(h * 2)); size(nd["alt"][w1], cl(h * 2 - 1)); nd["alt"][w1].rotation_euler.z = R(90) * (1 - cl(h * 2 - 1)); nd["alt"][w0].rotation_euler.z = -R(90) * cl(h * 2)
            for c in old: size(c, 1 - seg(k, 0, .08))
            for j, x in enumerate(add): q = stag(k, j, len(add), 0, .3 if late else .5); size(s.N[x]["e"], back(q)); s.N[x]["o"].rotation_euler.z = R(s.az * .75) - R(80) * (1 - q)
            for x in drop: size(s.N[x]["e"], 1 - seg(k, 0, .35))
            for g in gone: size(g, 1 if k < .18 else 0)
            hit = {}
            for j, (x, y, e, g, fr) in enumerate(P):
                w = (t1 - t0) / (1 if together else n); u = (k - t0 - (0 if together else j * w)) / (w * .86); 
                if fr: size(g, 1 if u > -.05 else 0)
                size(e, min(seg(u, 0, .12), 1 - seg(u, .93, 1.02)) if k < 1 else 0); d = s.N[y]["p"] - s.N[x]["p"]; e.location = s.N[x]["p"] + d * ez(cl((u - .1) / .82)) + V((0, 0, .25 + .55 * math.sin(math.pi * cl((u - .1) / .82))))
                if .85 < u < 1.25: hit[y] = math.sin(math.pi * cl((u - .85) / .4))
            for x, nd in s.N.items():
                if x not in tone: shine(nd["m"], {"good": 3.2, "bad": 4, "off": .05}.get(nd["tone"], .5) + 2.4 * hit.get(x, 0), C.get(nd["tone"], nd["c"]))
                h = hit.get(x, 0); nd["o"].scale = V((1, 1, 1)) * (1 + .1 * h); nd["o"].rotation_euler.x = R(7) * math.sin(k * 60) * math.sin(math.pi * cl(k)) if x in tremble else 0
            for x, t in tone.items(): s.paint(x, t if k > .45 else was[x])
            for x, c in new.items(): size(c, back(seg(k, end - .1 if send else .25, end + .1 if send else .5)))
            for (m, v), b in zip(mt, before): m["t"].data.body = v if k > end else b; show(m["bar"], k > end - .02)
            for m in s.M.values():
                if all(m is not x for x, _ in mt): show(m["bar"], False)
            if oldp: size(oldp, 1 - seg(k, 0, .1))
            if pan: size(pan, 1 if k > .12 else 0)
        return f, pts


TYPES = {"journey": Journey}
