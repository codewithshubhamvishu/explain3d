"""Explain3D for guests: a small, separate, read-only server with a password, and a public link through a Cloudflare Quick Tunnel.
The real app (server.py) stays reachable from this computer only. This program never writes into projects, settings or progress and never uses an AI key.
python share.py            start sharing          python share.py password   set a new password (everybody has to log in again)"""
import ctypes, getpass, hashlib, hmac, html, json, mimetypes, os, re, secrets, shutil, subprocess, sys, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import server as S      # only its data and pure functions are used, its web server is not started

PORT = int(os.environ.get("E3D_SHARE_PORT", 8801)); CONF = S.dp("share.json"); DAYS = 30; WIN = os.name == "nt"
STATIC = {"app.css", "app.js", "player.js", "mock.js", "mock_ccdv.json", "guest.js", "labsim.js", "lab.js", "lab2.js", "lab3.js", "lab4.js", "lab5.js", "lab.css"}
MEDIA = re.compile(r"(?:video_\w+\.mp4|voice_\w+\.m4a|captions_\w+\.srt|frames_\w+/[\w-]+/[\w.-]+\.(?:json|jpg))\Z")
HEAD = {"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "X-Robots-Tag": "noindex, nofollow"}
BAD = {}; BLOCK = threading.Lock(); SLOTS = threading.BoundedSemaphore(60); C = {}


# ---------------------------------------------------------------- password and login
def digest(pw, salt): return hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt), 400_000).hex()


def set_password(pw):
    if len(pw) < 8: raise ValueError("Please use at least 8 characters.")
    salt = secrets.token_hex(16); c = {"salt": salt, "hash": digest(pw, salt), "secret": secrets.token_hex(32)}; S.wjson(CONF, c); C.clear(); C.update(c)


def ticket(): e = str(int(time.time()) + DAYS * 86400); return e + "." + sign(e)
def sign(e): return hmac.new(bytes.fromhex(C["secret"]), e.encode(), "sha256").hexdigest()
def valid(t):
    e, _, m = (t or "").partition("."); return bool(re.fullmatch(r"\d{10}", e) and re.fullmatch(r"[0-9a-f]{64}", m)) and hmac.compare_digest(m, sign(e)) and int(e) > time.time()


def tries(who, add=False):
    """wrong passwords in the last 15 minutes: of this visitor and of everybody"""
    now = time.time()
    with BLOCK:
        for k in list(BAD):
            BAD[k] = [t for t in BAD[k] if now - t < 900]
            if not BAD[k]: del BAD[k]
        if add: BAD.setdefault(who, []).append(now)
        return len(BAD.get(who, [])), sum(map(len, BAD.values()))


LOGIN = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Explain3D</title><style>*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f4efe5;color:#1d2622;font:17px/1.5 system-ui,sans-serif;padding:20px}form{background:#fffdf8;border:1px solid #dfd7c7;border-radius:16px;padding:30px;width:min(400px,100%%)}h1{margin:0 0 6px;font-size:28px}p{margin:0 0 18px;color:#5a645e}label{display:block;font-weight:650;margin-bottom:6px}input{width:100%%;font:inherit;padding:12px 14px;border:1px solid #b9b09d;border-radius:10px;background:#fff}button{width:100%%;margin-top:16px;font:inherit;font-weight:650;color:#fff;background:#1f5d47;border:0;border-radius:10px;padding:12px;cursor:pointer}.e{color:#ab3527;margin:12px 0 0}</style></head><body><form method="post" action="/login"><h1>Explain3D</h1><p>3D lessons. Please enter the password you were given.</p><label for="p">Password</label><input id="p" name="password" type="password" autocomplete="current-password" required autofocus>%s<button>Open the lessons</button></form></body></html>"""
PAGE = lambda: open(os.path.join(S.ROOT, "static", "index.html"), encoding="utf-8").read().replace('<script src="/static/app.js">', '<script src="/static/guest.js"></script><script src="/static/app.js">').replace("</body>", "<script>guestReady()</script></body>")


# ---------------------------------------------------------------- what guests may read
SEEN = {}
def project(mid):
    """one lesson from the disk, read again only when the file has changed"""
    f = os.path.join(S.pdir(mid), "project.json")
    try: t = os.path.getmtime(f)
    except OSError: return None
    if mid not in SEEN or SEEN[mid][0] != t:
        p = S.rjson(f)
        if not p or not p.get("story"): return None
        SEEN[mid] = (t, p)
    return SEEN[mid][1]


def videos(p, light=False):
    r = {}
    for q, v in (p.get("videos") or {}).items():
        if os.path.isfile(os.path.join(S.pdir(p["id"]), v["file"])): r[q] = {"dur": v["dur"], "langs": v.get("langs")} if light else {**{k: v.get(k) for k in ("quality", "langs", "lang", "audio", "file", "dur", "made", "timeline", "silent")}, "old": v.get("story") != S.story_key(p["story"], v["lang"])}
    return r


def module(b): return next((m for m in S.COURSE["modules"] if m["id"] == b.get("id")), None)


def course():
    S.course_reload(); out = []
    for m in S.COURSE["modules"]:
        p = project(m["id"])
        if p: out.append({**{k: m[k] for k in ("id", "title", "week", "goal", "outcome", "refs")}, "lines": sum(len(s["lines"]) for s in p["story"]["scenes"]), "videos": videos(p, True), "job": None, "queued": [], "course": m.get("course") or "", "seen": 0, "steps": len(p["story"]["scenes"]), "test": len(m.get("quiz") or [])})
    return {"title": S.COURSE["title"], "agents": {k: S.AGENTS.get(k) for k in ("title", "about")}, "extra": S.EXTRA, "modules": out, "quiz": [], "task": "", "pass": 70, "paused": False, "waiting": 0, "progress": {}}


def ask(b, p):
    """explanations come from the lesson's own glossary, no AI is called"""
    st = p["story"]; q = str(b.get("q") or "")[:400]; r = b.get("region") if isinstance(b.get("region"), dict) else None; names = [str(x)[:120] for x in (r.get("names") if r and isinstance(r.get("names"), list) else [])[:12]]
    full = lambda g: g and S.full({"topic": g["term"], "what": g["answer"], "why": g.get("why"), "how": g.get("how"), "example": g.get("example"), "hi": g.get("hi")})
    text = S.norm(" ".join(names) if r else q); near = sorted((g for g in st.get("glossary", []) if any(len(S.norm(x)) > 2 and re.search(r"\b%s\b" % re.escape(S.norm(x)), text) for x in [g["term"]] + list(g.get("aliases") or []))), key=lambda g: -len(g["term"]))
    a = next((x for x in [full(S.gloss(st, t)) for t in (names if r else [re.sub(r"^(what|why|how) (is|are|does|do) ", "", q.lower())])] + [full(g) for g in near] if x), None)
    if not a: raise S.Bad("In this shared version only the terms of the lesson can be explained. Press one of the \"Explain\" buttons under the picture.")
    return {**a, "note": "", "from": "video", "text": "", "links": [], "line": b.get("line") or 0, "say": "", "say_lang": "en"}


def api(path, b):
    if path == "state": return {"version": S.VERSION, "projects": [], "cfg": {"ready": True, "subject": "", "voice_mode": "both"}, "voices": {"en": {}, "hi": {}}, "health": {"bpy": True, "edge_tts": True, "ffmpeg": True}}
    if path == "course": return course()
    m = module(b)
    if path in ("project", "practice", "assess", "ask") and not m: raise S.Bad("Lesson not found.")
    if path == "practice": return {"practice": m.get("practice") or {}, "cases": m.get("cases") or []}
    if path == "assess": return assess(m, b)
    if path in ("project", "ask"):
        p = project(m["id"])
        if not p: raise S.Bad("Lesson not found.")
        if path == "ask": return ask(b, p)
        return {"id": p["id"], "title": p["title"], "week": p.get("week"), "course": p.get("course"), "approved": True, "summary": "", "refs": [], "asks": [], "story": p["story"], "sum": S.summary(p["story"]), "videos": videos(p), "queued": [], "job": None, "busy": None}
    raise S.Bad("This works only on the owner's computer.")


def assess(m, b):
    Q = m.get("quiz") or []; A = b.get("answers")
    if not Q: raise S.Bad("This lesson has no assessment.")
    if not isinstance(A, list): return {"title": m["title"], "pass": 80, "quiz": [{"q": x["q"], "options": x["options"]} for x in Q]}
    res = [{"ok": (A[i] if i < len(A) else None) == x["answer"], "answer": x["answer"], "why": x["why"], "scene": x.get("scene")} for i, x in enumerate(Q)]; sc = round(100 * sum(r["ok"] for r in res) / len(Q))
    ids = [x["id"] for x in S.COURSE["modules"] if x.get("course") == m.get("course")]; i = ids.index(m["id"]); return {"results": res, "score": sc, "passed": sc >= 80, "next": ids[i + 1] if i + 1 < len(ids) else ""}


class H(S.H):
    timeout = 40; server_version = "Explain3D"; sys_version = ""
    def end_headers(s):
        for k, v in HEAD.items():
            if k != "X-Content-Type-Options" or not s.twice: s.send_header(k, v)
        super().end_headers()
    twice = False
    def send_header(s, k, v): super().send_header(k, "private, no-cache" if k == "Cache-Control" and v == "no-cache" else v)      # nothing may stay in a public cache
    def out(s, *a, **k): s.twice = True; super().out(*a, **k); s.twice = False
    def who(s): return (s.headers.get("Cf-Connecting-Ip") or s.client_address[0])[:60]
    def inside(s):
        c = dict(x.strip().partition("=")[::2] for x in (s.headers.get("Cookie") or "").split(";")); return valid(c.get("e3d_guest"))
    def go(s, to, cookie=None):
        s.send_response(303); s.send_header("Location", to); s.send_header("Content-Length", "0"); s.send_header("Cache-Control", "no-store")
        if cookie: s.send_header("Set-Cookie", "e3d_guest=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax%s" % (cookie, DAYS * 86400, "; Secure" if s.headers.get("X-Forwarded-Proto") == "https" else ""))
        s.end_headers()
    def page(s, code=200, msg=""): s.out(code, (LOGIN % ('<p class="e" role="alert">%s</p>' % html.escape(msg) if msg else "")).encode("utf-8"), "text/html; charset=utf-8")

    def do_GET(s):
        if not SLOTS.acquire(timeout=5): s.close_connection = True; return s.out(503, {"error": "Too many visitors at the moment. Please try again in a minute."})
        try:
            p = urllib.parse.unquote(urllib.parse.urlparse(s.path).path)
            if p == "/robots.txt": return s.out(200, b"User-agent: *\nDisallow: /\n", "text/plain")
            if not s.inside(): return s.page() if p in ("/", "/login") else s.out(401, {"error": "Please log in again."})
            if p == "/login": return s.go("/")
            if p == "/": return s.out(200, PAGE().encode("utf-8"), "text/html; charset=utf-8")
            if p.startswith("/static/") and p[8:] in STATIC: return s.file(os.path.join(S.ROOT, "static", p[8:]))
            m = re.fullmatch(r"/media/([a-z0-9_-]{3,60})/(.+)", p)
            if m and module({"id": m[1]}) and MEDIA.match(m[2]) and ".." not in m[2]:
                base = os.path.realpath(S.pdir(m[1])); f = os.path.realpath(os.path.join(base, m[2]))
                if f.startswith(base + os.sep): return s.file(f)
            s.out(404, {"error": "Page not found."})
        except (BrokenPipeError, ConnectionError, TimeoutError): s.close_connection = True
        except S.Bad as e: s.out(400, {"error": str(e)})
        except Exception as e: print("  Problem:", type(e).__name__, e); s.close_connection = True
        finally: SLOTS.release()
    do_HEAD = do_GET

    def do_POST(s):
        try:
            n = s.headers.get("Content-Length") or "0"; n = int(n) if n.isdigit() else -1
            if s.path == "/login":
                if not 0 < n <= 4000: s.close_connection = True; return s.page(400, "Please try again.")
                pw = (urllib.parse.parse_qs(s.rfile.read(n).decode("utf-8", "replace")).get("password") or [""])[0]; mine, all_ = tries(s.who())
                if mine >= 8 or all_ >= 200: return s.page(429, "Too many wrong passwords. Please try again in 15 minutes.")
                if hmac.compare_digest(digest(pw, C["salt"]), C["hash"]): print("  A guest has logged in."); return s.go("/", ticket())
                tries(s.who(), True); time.sleep(.6); return s.page(401, "This password is not right.")
            if not 0 <= n <= 1_500_000: s.close_connection = True; return s.out(413, {"error": "That is too much data."})
            raw = s.rfile.read(n)
            if not s.inside(): return s.out(401, {"error": "Please log in again."})
            if not s.path.startswith("/api/") or "application/json" not in (s.headers.get("Content-Type") or ""): return s.out(404, {"error": "Page not found."})
            try: b = json.loads(raw or b"{}")
            except ValueError: b = None
            if not isinstance(b, dict): return s.out(400, {"error": "The data did not arrive correctly."})
            s.out(200, api(s.path[5:].split("?")[0], b))
        except S.Bad as e: s.out(400, {"error": str(e)})
        except (BrokenPipeError, ConnectionError, TimeoutError): s.close_connection = True
        except Exception as e: print("  Problem:", type(e).__name__, e); s.out(500, {"error": "Unexpected problem. Please try again."})


# ---------------------------------------------------------------- the public link
def cloudflared():
    L = [shutil.which("cloudflared")] + [os.path.join(os.environ.get(k) or "", *p) for k, p in (("ProgramFiles(x86)", ("cloudflared", "cloudflared.exe")), ("ProgramFiles", ("cloudflared", "cloudflared.exe")), ("LOCALAPPDATA", ("Microsoft", "WinGet", "Links", "cloudflared.exe")))]
    return next((x for x in L if x and os.path.isfile(x)), None)


def tunnel(exe):
    """runs the tunnel and shows its link. When it ends by itself it is started again, then the link is a new one"""
    fails = 0
    while fails < 5:
        t0 = time.time(); p = TUN["p"] = subprocess.Popen([exe, "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:%d" % PORT], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace"); last = []
        for ln in p.stdout:
            last = (last + [ln.strip()])[-6:]; m = re.search(r"https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com", ln)
            if m: show(m[0])
        p.wait()
        if TUN.get("stop"): return
        fails = fails + 1 if time.time() - t0 < 60 else 1; print("\n  The link has stopped. Trying again.\n   ", "\n    ".join(last)); time.sleep(4 * fails)
    print("\n  No link could be made. Check the internet connection and start share.bat again.")


TUN = {}
def show(url):
    try:
        with open(S.dp("share_link.txt"), "w", encoding="utf-8") as f: f.write(url + "\n")
        if WIN: subprocess.run("clip", input=url, text=True, shell=True, timeout=5)
    except Exception: pass
    print("\n" + "=" * 78 + "\n  Your link (already copied, just paste it):\n\n      %s\n\n  Give your guests this link and the password. It can take a minute to work.\n  The link works while this window is open. Close the window to stop sharing.\n" % url + "=" * 78 + "\n", flush=True)


def new_password():
    print("\n  Choose a password for your guests (at least 8 characters).\n  You will not see the letters while you type. Do not use a password that you use elsewhere.\n")
    while True:
        a = getpass.getpass("  Password: ")
        if a != getpass.getpass("  The same again: "): print("  The two are not the same. Please try again.\n"); continue
        try: set_password(a); print("  Saved.\n"); return
        except ValueError as e: print(" ", e, "\n")


def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for t, e in (("text/javascript", ".js"), ("video/mp4", ".mp4"), ("audio/mp4", ".m4a"), ("text/css", ".css")): mimetypes.add_type(t, e)
    C.update(S.rjson(CONF, {}) or {})
    if not C.get("hash") or "password" in sys.argv: new_password()
    exe = cloudflared()
    if not exe and "--no-link" not in sys.argv: print("  cloudflared is missing. Start share.bat, it installs it."); return 1
    try: srv = S.Srv(("127.0.0.1", PORT), H)
    except OSError: print("  Sharing is already running in another window."); return 1
    if WIN: ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # the computer must not fall asleep while guests are watching
    print("  Guests can use the lessons, but they cannot change anything here.\n  Preparing the link ...", flush=True)
    if exe and "--no-link" not in sys.argv: threading.Thread(target=tunnel, args=(exe,), daemon=True).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        TUN["stop"] = True
        if TUN.get("p"): TUN["p"].terminate()
    return 0


if __name__ == "__main__": sys.exit(main())
