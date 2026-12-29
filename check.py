"""A short real test after setup: 3D engine, ffmpeg, voice."""
import json, os, subprocess, sys, tempfile
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import server as A
bad = 0
def step(name, f):
    global bad
    try: print("  OK    %s %s" % (name, f() or ""), flush=True)
    except Exception as e: bad += 1; print("  FAILED %s: %s" % (name, str(e)[-400:]), flush=True)
d = tempfile.mkdtemp(prefix="explain3d")
def three():
    j = {"quality": "preview", "out": d, "story": {"scenes": [{"place": "office", "props": [{"id": "a", "kind": "robot", "label": "Hello"}], "lines": [{"focus": "a"}]}, {"anim": "flow", "part": "how", "title": "Test", "data": {"nodes": [{"label": "Start", "kind": "box"}, {"label": "End", "kind": "robot"}]}, "lines": [{"step": "show"}]}]}}; p = os.path.join(d, "j.json"); json.dump(j, open(p, "w"))
    r = subprocess.run([sys.executable, "-W", "ignore", os.path.join(A.ROOT, "engine.py"), p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, MFT="2")); o = r.stdout.decode("utf-8", "replace")
    if r.returncode or "DONE" not in o: raise RuntimeError(o)
    return "(%s, 6 frames in %s seconds)" % (o.split("DEVICE ")[1].splitlines()[0], o.split("DONE ")[1].split()[0])
print("Explain3D check: this can take 1-3 minutes...", flush=True)
step("ffmpeg", lambda: A.run([A.ffmpeg(), "-version"], "ffmpeg"))
step("3D engine", three)
step("Topic articles (internet)", lambda: "(found: %s)" % A.wiki_page("Photosynthesis")["title"])
def offline():
    p = os.path.join(d, "o.wav"); [A.offline("Hello, the offline voice works." if v[:2] == "en" else "नमस्ते, यह आवाज़ बिना internet के चलती है।", v, 0, p) for v in ("en-IN-PrabhatNeural", "en-IN-NeerjaNeural", "hi-IN-MadhurNeural", "hi-IN-SwaraNeural")]; return "(4 voices)"
def know(): b = A.B.Brain(); b.put("check", [{"text": "Mask private data in a prompt.", "kind": "", "title": "", "url": ""}]); r = b.search("hide personal details", "check", 1); return "(%s)" % b.kind if r else 1 / 0
def cache(): c = A.B.CACHE; c.start(); c.set("check", 1); k = c.kind; assert c.get("check") == 1; c.stop(); return "(%s)" % k
def soft(name, f):
    try: print("  OK    %s %s" % (name, f() or ""), flush=True)
    except Exception as e: print("  FALL-BACK %s: %s" % (name, str(e)[-200:]), flush=True)
A.B.start_logs(); soft("Knowledge search", know); soft("Fast memory", cache); soft("Offline voices", offline)
step("Voice (internet)", lambda: "(%.1f second)" % A.wav_len(A.tts("Hello, the RAG system is ready.", "en-IN-PrabhatNeural", -8, d)))
print("\nEverything is ready." if not bad else "\n%d item(s) failed. Send the FAILED message above to Claude." % bad); sys.exit(1 if bad else 0)
