"""Explain3D simulations: scenes where the viewer watches the real mechanism happen (cutting tokens, choosing the next word, scanning for private data, typing a prompt, a scale that tips).
Same rules as motion.py: st_<step> returns pose(k) and the points the camera must show."""
import math, re
import engine as E
from engine import R, mat, box, cyl, ball, torus, rod, poly, empty
from motion import Scene, V, PAL, cl, ez, seg, stag, back, size, show, arc, rect, own, shine, hue, lit, card, machine, work, shape, fill, WHITE, DINK, PANEL, GUN


def typed(s, w, h, cap, loc, m, parent):
    """left-aligned text that can be typed letter by letter -> (object, full text)"""
    s = " ".join(str(s or "").split()); best = (0, s)
    if not s: return None
    part = re.split(r"\s+(?=(?:\d\.|Test \d:)\s)", s)          # every numbered point starts on its own line
    for n in range(12, 90):
        t = "\n".join(E.wrap(x, n) for x in part); L = t.split("\n"); z = min(cap, w / (max(map(len, L)) * .5), h / (len(L) * 1.2))
        if z > best[0] * 1.01: best = (z, t)
    o = E.text(best[1], best[0], loc, m, parent, maxw=w, maxh=h, align="LEFT", ext=0, line=1.12)
    o.data.align_y = "TOP"; return o, o.data.body
def write(t, k):
    if t: t[0].data.body = t[1][:max(0, round(len(t[1]) * cl(k)))] or " "


class Tokens(Scene):
    """a blade divides a sentence into tokens, then every block turns over and shows its number"""
    order = ("show", "cut", "number"); ground = 0; el = 13; az = -6; turn = 12
    def build(s):
        P = [str(x) for x in (s.d.get("pieces") or ["Token", "ization"])][:9]; ids = [str(x) for x in (s.d.get("ids") or [])]; n = s.n = len(P); W = [max(.75, .27 * len(p.strip()) + .3) for p in P]; k = min(1.25, 9.2 / sum(W)); W = s.W = [w * k for w in W]; H = 1.05; T = sum(W); s.gap = .2; s.z = 1.22; x = -T / 2; s.b = []; X = (T + s.gap * (n - 1)) / 2; s.X = X
        wd = E.wood("bench", "#3b2414", "#8a5a34", .33, (.5, 5, 5), .4); box((2 * X + 2.4, 2.3, .34), (0, .1, .5), wd, None, .06)
        for sx in (-1, 1): box((.3, 1.9, .33), (sx * X, .1, .165), E.STEEL(), None, .02)
        for i, p in enumerate(P):
            c = PAL[i % 8]; e = empty((x + W[i] / 2, 0, s.z)); m = own("#eef2f8"); box((W[i] - .014, .8, H), (0, 0, 0), m, e, .03); f = empty((0, 0, 0), e); fill(p.strip(), W[i] - .14, .6, .5, (0, -.408, .06), DINK(), f, ext=0); cap = empty((0, 0, 0), e); box((W[i] - .1, .02, .09), (0, -.402, -H / 2 + .13), hue(c), cap, .004)
            q = empty((0, 0, 0), e); q.rotation_euler = (R(180), 0, 0); box((W[i] - .06, .012, H - .08), (0, -.402, 0), hue(c), q, .01); fill(ids[i] if i < len(ids) else "", W[i] - .16, .55, .42, (0, -.412, 0), WHITE(), q, ext=0)
            s.b.append((e, x + W[i] / 2, m, cap)); e["w"], e["h"] = W[i] + .5, 1.6; x += W[i]; size(cap, 0)
        s.end = []; g = -X
        for w in W: s.end.append(g + w / 2); g += w + s.gap
        bl = s.bl = empty((0, 0, 4)); poly([(-.012, 0), (.012, 0), (.05, .25), (.05, 1.25), (-.05, 1.25), (-.05, .25)], 1.15, (0, 0, 0), E.STEEL(), bl, (R(90), 0, 0), .003); box((.2, 1.35, .32), (0, 0, 1.36), E.wood("handle", "#1d0f07", "#4b2814"), bl, .05); size(bl, 0)
        s.items = [b[0] for b in s.b]; s.all = rect((0, 0, 1.25), 2 * X + .7, 2.5, 1)
    def st_show(s, a):
        def f(k):
            for e, x, m, _ in s.b: size(e, back(seg(k, 0, .3))); e.location = (x, 0, s.z + 1.1 * (1 - seg(k, 0, .4))); shine(m, .35 * math.sin(math.pi * seg(k, .45, .95)))
        return f, s.all
    def st_cut(s, a):
        n = s.n - 1
        def f(k):
            u = cl((k - .04) / .86) * n; i = min(max(0, n - 1), int(u)); v = u - i; size(s.bl, 1 if n and .01 < k < .95 else 0); done = [ez(cl((u - j - .42) * 3)) for j in range(n)]; off = -s.gap * sum(done) / 2
            for j, (e, x, m, cap) in enumerate(s.b): e.location = (x + s.gap * sum(done[:j]) + off, 0, s.z); size(cap, done[min(j, n - 1)] if n else 1)
            if n: s.bl.location = (s.b[i][0].location.x + s.W[i] / 2 + s.gap * done[i] / 2, 0, 3.0 - 2.25 * (seg(v, .25, .45) - seg(v, .6, .92)))
        return f, rect((0, 0, 2.0), 2 * s.X + .7, 3.9, 1)
    def st_number(s, a):
        def f(k):
            size(s.bl, 0)
            for i, (e, x, m, cap) in enumerate(s.b): q = stag(k, i, s.n, .04, .8, .4); e.rotation_euler.x = R(180) * q; e.location = (s.end[i], -.35 * math.sin(math.pi * q), s.z + .8 * math.sin(math.pi * q)); size(cap, 1 - q)
        return f, s.all


class Predict(Scene):
    """the next word is chosen from probabilities, then it joins the sentence"""
    order = ("show", "guess", "pick"); az = 4; el = 9; turn = 10; ground = 0
    def build(s):
        O = s.lst("options", 5) or [{"label": "mat", "value": 60}]; n = s.n = len(O); s.v = [float(o.get("value") or 0) for o in O]; hi = max(s.v + [1]); s.win = s.v.index(max(s.v)); s.H = [1.9 * v / hi + .08 for v in s.v]
        s.bar = empty((0, .5, 4.1)); box((8.8, .14, .95), (0, 0, 0), PANEL(), s.bar, .06); fill(str(s.g("text", "The cat sat on the")), 5.9, .72, .5, (-1.25, -.08, 0), WHITE(), s.bar, ext=0); s.slot = own("#ffc21a", .5)
        for z in (-.36, .36): box((2.1, .03, .04), (3.15, -.08, z), s.slot, s.bar, 0)
        for x in (-1.05, 1.05): box((.04, .03, .76), (3.15 + x, -.08, 0), s.slot, s.bar, 0)
        s.M = machine(s.g("machine", "LLM"), "#2f7de0", (-3.6, .6, 1.25), 2.2, 2.0); s.c = []
        for i, o in enumerate(O):
            x = -1.2 + i * 1.5; c = "#23a26d" if i == s.win else "#6d8fc0"; cyl(.56, .16, (x, .3, .08), GUN(), None, .03); m = own(c, .35); h = empty((x, .3, .16)); cyl(.42, 1, (0, 0, .5), m, h, 0); h.scale = (1, 1, .001); lb = card("", o.get("label"), 1.36, .56, c, (x, -.62, .34), None, True); num = E.text("%d%%" % round(s.v[i]), .34, (x, .2, 0), WHITE(), ext=.002); s.c.append((h, m, lb, num, x)); size(lb, 0); show(num, False)
        s.fly = card("", O[s.win].get("label"), 1.95, .64, "#23a26d", (0, 0, 0)); size(s.fly, 0); s.items = [c[2] for c in s.c]; s.all = [V((x, 0, z)) for x in (-4.8, max(4.6, s.c[-1][4] + .7)) for z in (0, 4.6)]
    def st_show(s, a): return (lambda k: (size(s.bar, back(seg(k, 0, .3))), size(s.M["root"], back(seg(k, .15, .45))), work(s.M, k, .2, 1), shine(s.slot, .4 + 1.6 * abs(math.sin(k * 9))))), s.all
    def st_guess(s, a):
        def f(k):
            work(s.M, k, math.sin(math.pi * k), 5)
            for i, (h, m, lb, num, x) in enumerate(s.c): q = stag(k, i, s.n, .08, .9, .5); size(lb, back(seg(q, 0, .4))); h.scale.z = max(.001, s.H[i] * q); show(num, q > .25); num.data.body = "%d%%" % round(s.v[i] * q); num.location.z = .42 + s.H[i] * q
        return f, s.all
    def st_pick(s, a):
        h, m, lb, num, x = s.c[s.win]
        def f(k):
            q = seg(k, .25, .7); work(s.M, k, .1, 1); shine(m, .35 + 1.3 * seg(k, 0, .25)); size(s.fly, back(seg(k, .1, .3))); s.fly.location = arc((x, -.7, .5), (3.15, .37, 4.1), q, .3) + V((0, -.8 * math.sin(math.pi * q), 0)); shine(s.slot, .5 + 2 * seg(k, .7, .9), "#23a26d" if k > .7 else "#ffc21a")
            for i, c in enumerate(s.c):
                if i != s.win: shine(c[1], .35 * (1 - q))
        return f, s.all


class Gate(Scene):
    """a belt runs through a scanner: risky items are masked or thrown out, safe ones pass"""
    order = ("show", "run", "result"); az = -10; el = 15; turn = 12; ground = 0
    def build(s):
        I = s.lst("items", 5) or [{"label": "Item"}]; n = s.n = len(I); s.block = str(s.g("mode")) == "block"; T = 13.6; box((T, 1.7, .26), (0, 0, .92), mat("rub", "#15181d", .75, 0, .25, 40), None, .06); s.rl = []
        for y in (-.92, .92): box((T, .09, .4), (0, y, .92), E.STEEL(), None, .02); [box((.16, .16, .75), (x, y * .87, .37), GUN(), None, .02) for x in (-5.2, -1.9, 1.9, 5.2)]
        for i in range(27): s.rl.append(box((.05, 1.66, .012), (-6.6 + i * .5, 0, 1.056), mat("rib", "#48505c", .6), None, 0))
        box((1.0, .24, 3.1), (0, 1.14, 1.55), GUN(), None, .06); [box((.14, .14, 3.1), (x, -1.18, 1.55), GUN(), None, .03) for x in (-.43, .43)]
        box((1.0, 2.52, .66), (0, 0, 3.3), GUN(), None, .08); s.lm = own("#39d0ff", 2); box((.8, .03, 1.7), (0, 1.0, 2.05), s.lm, None, 0); [box((.05, .03, 2.0), (x, -1.265, 1.9), s.lm, None, 0) for x in (-.43, .43)]; s.beam = box((.03, 1.95, .035), (.45, 0, 2.0), own("#39d0ff", 5), None, 0); nm = empty((0, -1.3, 3.35)); box((3.5, .06, .7), (0, 0, 0), PANEL(), nm, .03); fill(s.g("machine", "Filter"), 3.2, .5, .38, (0, -.035, 0), WHITE(), nm)
        s.o = []; w, h = 2.4, 1.05
        for i, x in enumerate(I):
            bad = bool(x.get("bad")); e = empty((-6, 0, 1.06)); m = own("#eef2f8"); box((w, .5, h), (0, 0, h / 2), m, e, .04); a = empty((0, 0, 0), e); fill(x.get("label"), w - .22, h - .34, .32, (0, -.256, h / 2 - .04), DINK(), a, ext=0); b = empty((0, 0, 0), e)
            if bad and not s.block: box((w - .1, .02, h - .12), (0, -.256, h / 2), mat("blk", "#0b0e13", .5), b, .01); fill(x.get("mask") or "[HIDDEN]", w - .3, h - .4, .34, (0, -.27, h / 2), lit("#5fe3a1", 1.4), b, ext=0)
            size(b, 0); st = empty((w / 2 - .1, -.3, h), e); cyl(.22, .06, (0, 0, 0), own("#ff3b2e" if bad else "#1c9c63", .25), st, .01, (R(90), 0, 0)); fill("!" if bad else "OK", .3, .3, .3, (0, -.035, 0), WHITE(), st, ext=0); size(st, 0); s.o.append((e, bad, a, b, st, m)); e["w"], e["h"] = w, h * 1.6; size(e, 0)
        s.items = [x[0] for x in s.o]; s.all = [V((x, y, z)) for x in (-5.6, 5.6) for y in (-1.2, 1.2) for z in (.2, 3.7)]
    def ribs(s, t):
        for i, r in enumerate(s.rl): r.location.x = -6.6 + (i * .5 + t) % 13.2
    def st_show(s, a):
        def f(k):
            s.ribs(k * 2); shine(s.lm, 1 + 1.5 * abs(math.sin(k * 8))); s.beam.location.z = 1.15 + 1.6 * abs(math.sin(k * 6))
            for i, x in enumerate(s.o[:2]): size(x[0], back(seg(k, .1 + .2 * i, .4 + .2 * i))); x[0].location = (-6.2 - 2.7 * i + 2.6 * k, -.05, 1.06) if i == 0 else (-8.9 + 2.6 * k, -.05, 1.06)
        return f, s.all
    def st_run(s, a):
        n = s.n; gap = 2.75; D = 3.6 + gap * (n - 1) + 6.2      # everything moves with the belt at one speed
        def f(k):
            t = D * k; s.ribs(2 + t); hit = 0
            for i, (e, bad, x, b, sg, m) in enumerate(s.o):
                px = -3.6 - gap * i + t; y, z, ro, sc = -.05, 1.06, 0, 1; ps = seg(px, -.25, .35); size(sg, back(ps)); hit = max(hit, 1 - min(1, abs(px) / .9))
                if bad and not s.block: size(b, ps); show(x, ps < .5)
                if bad and s.block:
                    q = cl((px - .5) / 2.2); shine(m, .3 * ps, "#ff8d84" if ps > .5 else "#eef2f8")
                    if q > 0: y = -.05 - 3.2 * q; z = 1.06 + .6 * math.sin(math.pi * min(1, q * 1.3)) - 1.0 * q * q; ro = R(-60) * q; sc = 1 - seg(q, .75, 1); px = .5 + 1.2 * q
                sc *= seg(px, -6.6, -5.9) * (1 - seg(px, 5.6, 6.3)); size(e, sc); e.location = (px, y, z); e.rotation_euler = (0, ro, 0)
            shine(s.lm, 1 + 3 * hit); s.beam.location.z = 1.15 + 1.6 * abs(math.sin(k * 30))
        return f, s.all
    def st_result(s, a):
        ok = [x for x in s.o if not (x[1] and s.block)] or s.o[:1]; m = len(ok); sp = 2.65
        def f(k):
            s.ribs(1)
            for x in s.o: size(x[0], 0)
            for i, x in enumerate(ok):
                q = stag(k, i, m, 0, .7); e = x[0]; e.rotation_euler = (0, 0, 0); e.location = ((i - (m - 1) / 2) * sp, -1.8 - 1.6 * q, .2 + .75 * q); show(e); size(x[4], 1); size(x[3], 1 if x[1] and not s.block else 0); show(x[2], not (x[1] and not s.block)); size(e, back(q))
        w = max(m, 3.2) * sp / 2 + .3; return f, [V((x, -3.4, z)) for x in (-w, w) for z in (.4, 3.4)]


class Screen(Scene):
    """a real desk with a monitor: a prompt is typed, the AI answers"""
    order = ("show", "type", "answer", "mark"); az = 7; el = 7; turn = 12; ground = -1.2
    def build(s):
        wd = E.wood("desk", "#4a2f1c", "#9b6b42", .34, (.55, 6, 6), .35); box((13, 5.2, .16), (0, .7, -.08), wd, None, .03); [box((.3, 4.6, 1.05), (x, .7, -.68), GUN(), None, .03) for x in (-5.8, 5.8)]
        W, H = 7.4, 4.3; e = s.root = empty((0, 1.1, 0)); al = mat("mon", "#1a1d22", .35, .4, coat=.3); box((W + .22, .16, H + .22), (0, 0, H / 2 + .75), al, e, .06); box((W, .02, H), (0, -.085, H / 2 + .75), own("#e9eef6", .45), e, .01); box((.5, .12, 1.0), (0, .16, .5), E.STEEL(), e, .03); box((2.2, 1.2, .07), (0, .1, .035), E.STEEL(), e, .03)
        y = -.1; top = H + .75; box((W, .012, .48), (0, y, top - .24), own("#1d2f4a", .3), e, 0); fill(s.g("app", "AI chat"), 4, .34, .27, (0, y - .01, top - .24), WHITE(), e, ext=0); [ball(.07, (-W / 2 + .3 + i * .24, y - .01, top - .24), lit(c, 1), e, (1, .2, 1)) for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840"))]
        A = s.g("answer"); w = W - .5; ph = 1.62 if A else 3.4
        def panel(z, h, col, lab, lc): p = empty((0, 0, 0), e); box((w, .014, h), (0, y, z), own(col, .5), p, .05); box((1.9, .01, .27), (-w / 2 + 1.05, y - .008, z + h / 2 - .2), hue(lc), p, .0); fill(lab, 1.7, .21, .18, (-w / 2 + 1.05, y - .016, z + h / 2 - .2), WHITE(), p, ext=0); return p
        z = top - .6 - ph / 2; s.P = panel(z, ph, "#cfe1ff", s.g("prompt_label", "Your prompt"), "#2f7de0"); s.pt = typed(s.g("prompt", " "), w - .4, ph - .5, .42, (-w / 2 + .2, y - .016, z + ph / 2 - .42), DINK(), s.P); s.A = s.at = None
        if A: ah = H - .6 - ph - .26; z = top - .6 - ph - .12 - ah / 2; s.A = panel(z, ah, "#ffffff", s.g("answer_label", "AI answer"), "#23a26d" if str(s.g("tone", "good")) != "bad" else "#cf4545"); s.at = typed(A, w - .4, ah - .5, .42, (-w / 2 + .2, y - .016, z + ah / 2 - .42), DINK(), s.A)
        kb = empty((-.3, -1.15, 0)); box((3.5, 1.15, .1), (0, 0, .05), mat("kb", "#c9ccd1", .35, .6), kb, .03); s.keys = [box((.2, .2, .05), (-1.53 + c * .235, .4 - r * .235, .125), mat("key", "#22262c", .5), kb, .02) for r in range(4) for c in range(14)]; ball(.3, (2.5, -1.1, .07), mat("mouse", "#22262c", .3, coat=.5), None, (.62, 1, .42))
        mg = mat("mug", "#b5472f", .3, coat=.7); cyl(.3, .62, (4.7, -.5, .31), mg, None, .03); cyl(.26, .02, (4.7, -.5, .615), mat("coffee", "#2a1509", .1), None, 0); torus(.17, .045, (5.04, -.5, .33), mg, None, (R(90), 0, 0)); shape("books", "#2f8a63", "", (-4.9, .4, 0), 3.0)
        v = str(s.g("verdict")); c = "#23a26d" if str(s.g("tone", "good")) != "bad" else "#cf4545"; bw = min(4.6, .6 + .19 * len(v)); s.mk = empty((W / 2 - bw / 2 + .3, .7, .56))
        if v: box((bw, .12, .68), (0, 0, 0), hue(c), s.mk, .06); fill(v, bw - .3, .46, .36, (0, -.07, 0), WHITE(), s.mk, ext=0)
        size(s.mk, 0); size(s.P, 0); (size(s.A, 0) if s.A else None); s.items = [s.root]; s.root["w"], s.root["h"] = 4, 4; s.wide = [V((x, y, z)) for x in (-5.2, 5.2) for y in (-1.6, 1.1) for z in (0, 5.3)]; s.all = [V((x, 1, z)) for x in (-W / 2 - .1, W / 2 + .1) for z in (.2, top + .15)]
    def tap(s, k):
        for i, o in enumerate(s.keys): o.location.z = .125 - (.028 if k is not None and (int(k * 60) * 31 + 7) % 56 == i else 0)
    def st_show(s, a): return (lambda k: None), s.wide
    def st_type(s, a): return (lambda k: (size(s.P, 1 if k > .03 else 0), write(s.pt, (k - .05) / .8), s.tap(k if .05 < k < .85 else None))), s.all
    def st_answer(s, a):
        def f(k):
            s.tap(None); size(s.P, 1); write(s.pt, 1)
            if s.A: size(s.A, 1 if k > .05 else 0); write(s.at, (k - .08) / .75)
        return f, s.all
    def st_mark(s, a): return (lambda k: (size(s.mk, back(seg(k, .05, .35))), setattr(s.mk, "rotation_euler", (0, R(-14) * (1 - seg(k, .05, .4)), 0)))), s.all


class Balance(Scene):
    """a big brass scale: it tips unfairly, then it is made level"""
    order = ("show", "tilt", "level"); az = -8; el = 8; turn = 14; ground = 0
    def build(s):
        b = E.BRASS(); cyl(1.5, .28, (0, .4, .14), E.wood("sb", "#2a160b", "#6b4023", .3, (2, 6, 6), .5), None, .07); cyl(1.1, .16, (0, .4, .36), b, None, .04); cyl(.13, 4.0, (0, .4, 2.3), b, None, .02, r2=.08); ball(.22, (0, .4, 4.45), b); s.beam = empty((0, .4, 4.3)); rod((-3, 0, 0), (3, 0, 0), .075, b, s.beam); s.pan = []
        for i, x in enumerate((-3, 3)):
            d = s.d.get("left" if i == 0 else "right"); d = d if isinstance(d, dict) else {"label": str(d or "")}; p = empty((x, .4, 4.3)); [rod((0, 0, 0), (.95 * math.cos(a), .95 * math.sin(a), -2.1), .014, b, p) for a in (.6, 2.7, 4.7)]; cyl(.75, .16, (0, 0, -2.18), b, p, .02, r2=1.02); shape(d.get("kind") or "person", PAL[i], d.get("label") or "", (0, 0, -2.1), 3.6, p); c = card(d.get("label"), d.get("text") or "", 2.6, .95, PAL[i], (0, -1.0, -2.7), p); c["w"], c["h"] = 2.6, 1.6
            res = [card("", d.get(k), 2.4, .56, col, (0, -1.0, -3.5), p, True) if d.get(k) else None for k, col in (("result", "#ff5648" if d.get("bad") else "#7f9cc4"), ("fixed", "#23a26d"))]; [size(q, 0) for q in res if q]; s.pan.append((p, x, *res, c))
        s.sg = -1 if str(s.g("heavy", "right")) == "left" else 1; ir = mat("iron", "#2b2f36", .45, .8, .2, 90); s.w = empty((3 * s.sg, .1, 6.5)); box((1.3, .55, .6), (0, 0, 0), ir, s.w, .08); torus(.2, .05, (0, 0, .36), ir, s.w, (R(90), 0, 0)); fill(s.g("weight", "Bias"), 1.15, .42, .34, (0, -.29, 0), WHITE(), s.w, ext=0); size(s.w, 0); s.items = [p[4] for p in s.pan]; s.all = [V((x, 0, z)) for x in (-4.4, 4.4) for z in (0, 4.9)]
    def tip(s, a):
        s.beam.rotation_euler.y = a
        for p, x, *_ in s.pan: p.location = (x * math.cos(a), .4, 4.3 - x * math.sin(a))
    def hang(s): p = s.pan[1 if s.sg > 0 else 0][0].location; return V((p.x + 1.15 * s.sg, -.15, p.z - 1.95))
    def st_show(s, a): return (lambda k: s.tip(R(4) * math.sin(k * 9) * (1 - k))), s.all
    def st_tilt(s, a):
        def f(k):
            s.tip(s.sg * R(8) * (seg(k, .28, .6) + .14 * math.sin(math.pi * seg(k, .5, .95)))); size(s.w, back(seg(k, .05, .25))); s.w.location = s.hang() + V((0, 0, 2.6 * (1 - seg(k, .1, .32))))
            for p in s.pan: (size(p[2], back(seg(k, .6, .8))) if p[2] else None)
        return f, s.all
    def st_level(s, a):
        def f(k):
            s.tip(s.sg * R(8) * (1 - seg(k, .2, .6)) + R(1.6) * math.sin(k * 14) * (1 - k) * seg(k, .3, .6)); q = seg(k, .03, .35); s.w.location = s.hang() + V((1.2 * q * s.sg, 0, 3.0 * q)); size(s.w, 1 - seg(k, .25, .4))
            for p in s.pan: (size(p[2], 1 - seg(k, .4, .5)) if p[2] else None); (size(p[3], back(seg(k, .55, .8))) if p[3] else None)
        return f, s.all


TYPES = {"tokens": Tokens, "predict": Predict, "gate": Gate, "screen": Screen, "balance": Balance}
