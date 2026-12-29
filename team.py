"""Runs the real agent team (agents.py) for the app. LangGraph lives in its own environment, so it can never disturb the rest of the app."""
import json, os, re, shutil, subprocess, sys, threading, time
import brain as B
ROOT = os.path.dirname(os.path.abspath(__file__)); WIN = os.name == "nt"; BASE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Explain3D") if WIN else os.path.join(os.path.expanduser("~"), ".explain3d")
ENV = os.path.join(BASE, "agents"); PY = os.path.join(ENV, "Scripts" if WIN else "bin", "python.exe" if WIN else "python"); NEED = ["langgraph==1.3.6", "langgraph-checkpoint-sqlite==3.2.0"]
RUNS = {}; LOCK = threading.Lock(); SETUP = {"state": ""}; FLAG = 0x08000000 if WIN else 0

def python():
    if os.environ.get("E3D_AGENT_PY"): return os.environ["E3D_AGENT_PY"]
    return PY if os.path.isfile(PY) and os.path.isfile(os.path.join(ENV, "ready.txt")) else ""

def setup():
    """about 10 MB, once: LangGraph (MIT licence) in a separate folder"""
    if python(): return ""
    with LOCK:
        if python(): return ""
        SETUP["state"] = "Installing LangGraph, once"; B.info("Agent team: installing", ", ".join(NEED))
        uv = os.path.join(BASE, "uv", "uv.exe" if WIN else "uv"); uv = uv if os.path.isfile(uv) else shutil.which("uv")
        try:
            if uv: C = [[uv, "venv", "--allow-existing", "--python", sys.executable, ENV], [uv, "pip", "install", "--python", PY] + NEED]
            else: C = [[sys.executable, "-m", "venv", ENV], [PY, "-m", "pip", "install", "-q"] + NEED]
            for c in C:
                r = subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, creationflags=FLAG, stdin=subprocess.DEVNULL)
                if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-400:])
            open(os.path.join(ENV, "ready.txt"), "w").write("\n".join(NEED)); B.info("Agent team: LangGraph is ready"); return ""
        except Exception as e: B.error("Agent team: the installation failed:", e); return "LangGraph could not be installed. Check the internet and try again. (%s)" % str(e)[-200:]
        finally: SETUP["state"] = ""

def go(r, args, data):
    bad = setup()
    if bad: r.update(state="error", error=bad); return
    r["state"] = "run"; off = r["events"][-1]["t"] if r["events"] else 0; t0 = time.time()
    p = subprocess.Popen([python(), os.path.join(ROOT, "agents.py")] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, env=dict(os.environ, E3D_DATA=data, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1"), creationflags=FLAG); r["proc"] = p; err = []
    threading.Thread(target=lambda: err.extend(p.stderr.read().decode("utf-8", "replace").splitlines()[-8:]), daemon=True).start(); threading.Timer(600, p.kill).start()
    for l in p.stdout:
        try: e = json.loads(l)
        except ValueError: continue
        e["t"] = round(e["t"] + off, 2); r["events"].append(e)
        if e["kind"] in ("waiting", "done"): r["state"] = e["kind"]; r["result"] = {k: e[k] for k in ("draft", "problems", "notes", "file", "checkpoints")}
        elif e["kind"] == "error": r["state"] = "error"; r["error"] = e["text"]
    p.wait()
    if r["state"] == "run": time.sleep(.3); r.update(state="error", error="The team stopped. " + " ".join(err)[-300:])
    if r["state"] == "error": B.error("Agent team:", r["error"])
    else: B.info("Agent team: %s after %.0f s, %d events: %s" % (r["state"], time.time() - t0, len(r["events"]), r["question"][:80]))
    with open(os.path.join(data, "agents", "run_%s.json" % r["id"]), "w", encoding="utf-8") as f: json.dump(view(r), f, ensure_ascii=False, indent=1)

def view(r): return {k: r.get(k) for k in ("id", "question", "state", "events", "result", "error")} | {"step": SETUP["state"]}
def start(q, data):
    q = " ".join(str(q or "").split())[:400]
    if len(q) < 4: raise ValueError("Type a question for the team.")
    if any(r["state"] in ("run", "start") for r in RUNS.values()): raise ValueError("The team is still working on the last question.")
    os.makedirs(os.path.join(data, "agents"), exist_ok=True); i = time.strftime("%Y%m%d_%H%M%S"); r = RUNS[i] = {"id": i, "question": q, "state": "start", "events": []}; threading.Thread(target=go, args=(r, ["run", i, q], data), daemon=True).start(); return view(r)
def answer(i, yes, data):
    r = RUNS.get(i)
    if not r or r["state"] != "waiting": raise ValueError("Nothing is waiting for your approval.")
    r["state"] = "run"; threading.Thread(target=go, args=(r, ["approve", i, "yes" if yes else "no"], data), daemon=True).start(); return view(r)
