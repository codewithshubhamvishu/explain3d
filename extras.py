"""Downloads the free extra parts once: Redis (fast memory) and the offline voices. Nothing here is a must: without them the app uses its fall-backs."""
import hashlib, os, shutil, sys, tarfile, urllib.request, zipfile
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
DATA = os.environ.get("E3D_DATA") or os.path.join(os.path.expanduser("~"), "Explain3D_data"); LOC = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "Explain3D"); V = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-%s.tar.bz2"
REDIS = ("https://github.com/redis-windows/redis-windows/releases/download/8.8.3/Redis-8.8.3-Windows-x64-msys2.zip", "c2ebc76c007a12c96d7dd64e252a194d9e6a06fe801dfb834ca071314fd662e7")
VOICES = {"en_US-ryan-medium": "c546af78b6395b4e7c4ce1ed899438b64426a362f5d4ec5fecd090ded9ad7505", "en_US-hfc_female-medium": "3fffdceb0c65bd9415a085d09c3cb88cc82f9d74a6ca453f8ce7fc5eaee81ff8", "hi_IN-rohan-medium": "f0bb7781724951e9c90c49f68abfe821cffcbc198a9ae0031366d045a6ad5488", "hi_IN-priyamvada-medium": "399d91cc97eb288725633261f26b715f9a971e3bf7ec4fa1d7910cd0080d37eb"}


def get(url, sha, to):
    h = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Explain3D/3.0"}), timeout=60) as r, open(to, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b); h.update(b)
    if h.hexdigest() != sha: os.remove(to); raise RuntimeError("the downloaded file is not the expected one, so it was deleted")


def step(name, done, f):
    if os.path.exists(done): print("  OK    %s (already here)" % name, flush=True); return
    for i in range(2):
        try: f(); print("  OK    %s" % name, flush=True); return
        except Exception as e: err = e
    print("  SKIPPED %s: %s. The app uses its fall-back." % (name, err), flush=True)


def redis():
    os.makedirs(LOC, exist_ok=True); z = os.path.join(LOC, "redis.zip"); t = os.path.join(LOC, "redis.part"); get(*REDIS, z); shutil.rmtree(t, ignore_errors=True)
    with zipfile.ZipFile(z) as a: a.extractall(t)
    d = os.path.join(t, os.listdir(t)[0]); shutil.rmtree(os.path.join(LOC, "redis"), ignore_errors=True); shutil.move(d, os.path.join(LOC, "redis")); shutil.rmtree(t, ignore_errors=True); os.remove(z)


def voice(n):
    d = os.path.join(DATA, "voices"); os.makedirs(d, exist_ok=True); z = os.path.join(d, n + ".tar.bz2"); t = os.path.join(d, n + ".part"); get(V % n, VOICES[n], z); shutil.rmtree(t, ignore_errors=True)
    with tarfile.open(z) as a: a.extractall(t, filter="data")
    os.replace(os.path.join(t, "vits-piper-" + n), os.path.join(d, "vits-piper-" + n)); shutil.rmtree(t, ignore_errors=True); os.remove(z)


def model():      # the small search model (all-MiniLM-L6-v2, Apache licence)
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "minilm"); os.makedirs(d, exist_ok=True); z = os.path.join(d, "m.tgz"); get("https://registry.npmjs.org/tryaii-minilm-int8/-/tryaii-minilm-int8-1.0.0.tgz", "275787b67a187341800f7b90470f2cae06ce2230d2bdf06b36c29f596f2e8940", z)
    with tarfile.open(z) as a, open(os.path.join(d, "model.part"), "wb") as f: shutil.copyfileobj(a.extractfile("package/model.onnx"), f)
    os.replace(os.path.join(d, "model.part"), os.path.join(d, "model.onnx")); os.remove(z)


step("Search model", os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "minilm", "model.onnx"), model)
step("Redis, fast memory", os.path.join(LOC, "redis", "redis-server.exe"), redis)
for n in VOICES: step("Offline voice " + n, os.path.join(DATA, "voices", "vits-piper-" + n), lambda: voice(n))
