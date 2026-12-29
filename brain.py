"""Explain3D brain: logs, cache (Redis -> SQLite -> memory) and knowledge search (Chroma vectors + BM25 -> own vector search -> BM25 only).
Every part has a fall-back. When something fails the next one takes over and the change is written to the log as FALLBACK."""
import atexit, hashlib, json, logging, logging.handlers, math, os, re, socket, sqlite3, subprocess, sys, threading, time, unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__)); WIN = os.name == "nt"
DATA = os.environ.get("E3D_DATA") or os.path.join(os.path.expanduser("~"), "Explain3D_data")

# ------------------------------------------------------------------ logs: logs/app.log has everything, logs/errors.log only what needs attention
FALL = 35; logging.addLevelName(FALL, "FALLBACK"); L = logging.getLogger("explain3d"); L.setLevel(logging.DEBUG); L.propagate = False
SECRET = re.compile(r"(AIza[\w-]{10}|sk-[\w-]{6}|gsk_\w{6}|AQ\.[\w-]{6})[\w-]*")


class Clean(logging.Formatter):
    def format(s, r): return SECRET.sub(r"\1***", super().format(r))
class Color(Clean):
    C = {"ERROR": "\033[97;41m", "CRITICAL": "\033[97;41m", "FALLBACK": "\033[30;43m", "WARNING": "\033[33m"}
    def format(s, r): t = super().format(r); c = s.C.get(r.levelname); return c + t + "\033[0m" if c else t


def start_logs():
    if L.handlers: return
    if WIN: os.system("")           # switches on colours in the black window
    h = logging.StreamHandler(sys.stdout); h.setFormatter(Color("[%(asctime)s] %(levelname)-8s %(message)s", "%H:%M:%S")); h.setLevel(logging.INFO); L.addHandler(h); d = os.path.join(DATA, "logs")
    try:
        os.makedirs(d, exist_ok=True); f = Clean("%(asctime)s | %(levelname)-8s | %(threadName)s | %(message)s", "%Y-%m-%d %H:%M:%S")
        for n, lv in (("app.log", logging.DEBUG), ("errors.log", logging.WARNING)): h = logging.handlers.RotatingFileHandler(os.path.join(d, n), maxBytes=1_500_000, backupCount=4, encoding="utf-8", delay=True); h.setLevel(lv); h.setFormatter(f); L.addHandler(h)
        logging.raiseExceptions = False
    except OSError as e: L.warning("Log files cannot be written: %s", e)
def start_kb_logs():
    """the knowledge base is an own process, so it writes its own file"""
    if L.handlers: return
    try: d = os.path.join(DATA, "logs"); os.makedirs(d, exist_ok=True); h = logging.handlers.RotatingFileHandler(os.path.join(d, "knowledge.log"), maxBytes=1_000_000, backupCount=2, encoding="utf-8", delay=True); h.setFormatter(Clean("%(asctime)s | %(levelname)-8s | %(message)s", "%Y-%m-%d %H:%M:%S")); L.addHandler(h); logging.raiseExceptions = False
    except OSError: pass
    c = logging.StreamHandler(sys.stdout); c.setFormatter(Color("[%(asctime)s] %(levelname)-8s %(message)s", "%H:%M:%S")); c.setLevel(logging.INFO); L.addHandler(c)
def info(*a): L.info(" ".join(map(str, a)))
def warn(*a): L.warning(" ".join(map(str, a)))
def error(*a, exc=False): L.error(" ".join(map(str, a)), exc_info=exc)
def fall(what, to, why): L.log(FALL, "%s -> %s | reason: %s" % (what, to, " ".join(str(why).split())[:300]))
def tail(level="", n=300):
    try:
        with open(os.path.join(DATA, "logs", "errors.log" if level == "problems" else "app.log"), encoding="utf-8", errors="replace") as f: return f.read()[-120_000:].splitlines()[-n:]
    except OSError: return []


# ------------------------------------------------------------------ cache
class Cache:
    """answers that were already found. Redis when it runs, else a SQLite file, else memory"""
    PORT = int(os.environ.get("E3D_REDIS_PORT", 6391))
    def __init__(s): s.kind = "memory"; s.mem = {}; s.r = None; s.lock = threading.Lock(); s.proc = None; s.db = None
    def start(s):
        try: s.redis(); s.kind = "redis"; info("Cache: Redis on port", s.PORT); return
        except Exception as e: fall("Cache Redis", "SQLite", e)
        s.sqlite()
    def redis(s):
        import redis
        def up():
            with socket.socket() as k: k.settimeout(.3); return k.connect_ex(("127.0.0.1", s.PORT)) == 0
        if not up():
            exe = next((p for p in (os.path.join(ROOT, "tools", "redis", "redis-server.exe"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Explain3D", "redis", "redis-server.exe"), "/usr/bin/redis-server") if os.path.isfile(p)), None)
            if not exe or os.environ.get("E3D_NO_REDIS"): raise RuntimeError("redis-server is not installed")
            s.proc = subprocess.Popen([exe, "--port", str(s.PORT), "--bind", "127.0.0.1", "--save", "", "--appendonly", "no", "--maxmemory", "128mb", "--maxmemory-policy", "allkeys-lru"], cwd=os.path.dirname(exe) if WIN else None, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=0x08000000 if WIN else 0); atexit.register(s.stop)
            for _ in range(40):
                if up(): break
                if s.proc.poll() is not None: raise RuntimeError("redis-server stopped with code %s" % s.proc.returncode)
                time.sleep(.15)
        s.r = redis.Redis(port=s.PORT, socket_timeout=1.5, socket_connect_timeout=1, decode_responses=True); s.r.ping()
    def sqlite(s):
        try:
            os.makedirs(DATA, exist_ok=True); s.db = sqlite3.connect(os.path.join(DATA, "cache.db"), check_same_thread=False, timeout=5); s.db.execute("create table if not exists c(k text primary key, v text, t real)"); s.db.execute("delete from c where t<?", (time.time(),)); s.db.commit(); s.kind = "sqlite"
        except sqlite3.Error as e: fall("Cache SQLite", "memory", e); s.kind = "memory"
    def stop(s):
        if s.proc and s.proc.poll() is None: s.proc.terminate()
    def get(s, k):
        with s.lock:
            try:
                if s.kind == "redis": v = s.r.get("e3d:" + k)
                elif s.kind == "sqlite": r = s.db.execute("select v from c where k=? and t>?", (k, time.time())).fetchone(); v = r and r[0]
                else: v = s.mem.get(k)
                return json.loads(v) if v else None
            except Exception as e: s.drop(e); return None
    def set(s, k, v, sec=604800):
        v = json.dumps(v, ensure_ascii=False)
        with s.lock:
            for _ in range(3):
                try:
                    if s.kind == "redis": s.r.set("e3d:" + k, v, ex=sec)
                    elif s.kind == "sqlite": s.db.execute("insert or replace into c values(?,?,?)", (k, v, time.time() + sec)); s.db.commit()
                    else: s.mem[k] = v
                    return
                except Exception as e: s.drop(e)
    def drop(s, e):
        if s.kind == "redis": fall("Cache Redis", "SQLite", e); s.sqlite()
        elif s.kind == "sqlite": fall("Cache SQLite", "memory", e); s.kind = "memory"


CACHE = Cache()
key = lambda *a: hashlib.sha1(json.dumps(a, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ------------------------------------------------------------------ knowledge search
WORD = re.compile(r"[a-z0-9]+|[\u0900-\u097f]+")
STOP = set("a an the is are was were be of to in on for and or it its this that these those with as by from at what why how does do can i you we they not no explain tell me about mean means here please क्या है का की के को में से और यह वह क्यों कैसे होता होती मतलब".split())
def words(t): return [w[:-1] if len(w) > 4 and w.endswith("s") else w for w in WORD.findall(str(t).lower()) if w not in STOP]


def chunks(t, n=850, lap=120):
    """splits at sentences, with a little overlap"""
    out, cur = [], ""
    for s in re.split(r"(?<=[.!?।])\s+|\n+", str(t or "")):
        s = " ".join(s.split())
        if not s: continue
        if cur and len(cur) + len(s) > n: out.append(cur); cur = cur[-lap:].split(" ", 1)[-1]
        while len(s) > n: out.append((cur + " " + s[:n]).strip()); s = s[n:]; cur = ""
        cur = (cur + " " + s).strip()
    return out + ([cur] if cur else [])


class MiniLM:
    """all-MiniLM-L6-v2 on this computer: no key, no internet, no limit"""
    def __init__(s):
        import numpy, onnxruntime as ort
        d = os.path.join(ROOT, "models", "minilm"); s.np = numpy
        with open(os.path.join(d, "tokenizer.json"), encoding="utf-8") as f: s.voc = json.load(f)["model"]["vocab"]
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; s.s = ort.InferenceSession(os.path.join(d, "model.onnx"), o, providers=["CPUExecutionProvider"]); s.names = [i.name for i in s.s.get_inputs()]; s.lock = threading.Lock()
    def ids(s, t):
        """WordPiece, the way this model was trained"""
        t = "".join(c for c in unicodedata.normalize("NFD", str(t).lower()) if unicodedata.category(c) != "Mn"); out = [s.voc["[CLS]"]]
        for w in re.findall(r"\w+|[^\w\s]", t):
            i = 0; p = []
            while i < len(w):
                j = len(w)
                while j > i and ("##" if i else "") + w[i:j] not in s.voc: j -= 1
                if j == i: p = [s.voc["[UNK]"]]; break
                p.append(s.voc[("##" if i else "") + w[i:j]]); i = j
            out += p
        return out[:255] + [s.voc["[SEP]"]]
    def __call__(s, texts):
        np = s.np; out = []
        with s.lock:
            for i in range(0, len(texts), 32):
                e = [s.ids(t) for t in texts[i:i + 32]]; z = max(map(len, e)); ids = np.array([x + [0] * (z - len(x)) for x in e], dtype=np.int64); m = np.array([[1] * len(x) + [0] * (z - len(x)) for x in e], dtype=np.int64); f = {"input_ids": ids, "attention_mask": m, "token_type_ids": np.zeros_like(ids)}
                v = s.s.run(None, {k: f[k] for k in s.names})[0]
                if v.ndim == 3: v = (v * m[..., None]).sum(1) / np.maximum(m.sum(1, keepdims=True), 1)
                out += (v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)).tolist()
        return out


class Brain:
    def __init__(s): s.docs = {}; s.sig = {}; s.lock = threading.RLock(); s.emb = None; s.col = None; s.vec = {}; s.kind = "not started"; s.ready = False
    def start(s):
        with s.lock:
            if s.ready: return
            s.ready = True
            try: s.emb = MiniLM(); s.emb(["test"])
            except Exception as e: fall("Embedding model", "keyword search (BM25)", e); s.emb = None; s.kind = "BM25 keywords"; return
            try:
                if os.environ.get("E3D_NO_CHROMA"): raise RuntimeError("switched off")
                import chromadb; from chromadb.config import Settings
                s.col = chromadb.PersistentClient(os.path.join(DATA, "vectors"), Settings(anonymized_telemetry=False)).get_or_create_collection("explain3d_minilm", metadata={"hnsw:space": "cosine"}, embedding_function=None); s.kind = "Chroma + BM25"
            except Exception as e: fall("Vector database Chroma", "built-in vector search", e); s.kind = "built-in vectors + BM25"
            info("Knowledge search:", s.kind)
    def put(s, pid, docs):
        """docs = [{text, kind, title, url}] : everything known about one video"""
        s.start(); sig = key(docs)
        with s.lock:
            if s.sig.get(pid) == sig: return
            D = [dict(d, text=c, id="%s#%d" % (pid, i)) for i, (d, c) in enumerate((d, c) for d in docs for c in chunks(d["text"]))]; s.docs[pid] = D; s.sig[pid] = sig
            if not s.emb or not D: return
            try:
                if s.col:
                    old = s.col.get(where={"pid": pid}, limit=1, include=["metadatas"])
                    if old["ids"] and old["metadatas"][0].get("sig") == sig: return
                    s.col.delete(where={"pid": pid}); V = s.emb([d["text"] for d in D])
                    for i in range(0, len(D), 500): s.col.add(ids=[d["id"] for d in D[i:i + 500]], embeddings=V[i:i + 500], documents=[d["text"] for d in D[i:i + 500]], metadatas=[{"pid": pid, "sig": sig} for _ in D[i:i + 500]])
                    return
            except Exception as e: fall("Vector database Chroma", "built-in vector search", e); s.col = None; s.kind = "built-in vectors + BM25"
            s.vec[pid] = s.emb([d["text"] for d in D])
    def vectors(s, q, pid, k):
        if not s.emb: return []
        v = s.emb([q])[0]
        if s.col:
            try: r = s.col.query(query_embeddings=[v], n_results=k, where={"pid": pid}, include=["distances"]); return [(i, 1 - d) for i, d in zip(r["ids"][0], r["distances"][0])]
            except Exception as e: fall("Vector database Chroma", "built-in vector search", e); s.col = None; s.kind = "built-in vectors + BM25"
        if pid not in s.vec: s.vec[pid] = s.emb([d["text"] for d in s.docs.get(pid, [])]) if s.docs.get(pid) else []
        return sorted(((d["id"], sum(a * b for a, b in zip(v, w))) for d, w in zip(s.docs.get(pid, []), s.vec[pid])), key=lambda x: -x[1])[:k]
    def bm25(s, q, pid, k):
        D = s.docs.get(pid, []); Q = set(words(q)); T = [words(d["text"]) for d in D]; n = len(D) or 1; av = sum(map(len, T)) / n or 1; df = {w: sum(w in t for t in map(set, T)) for w in Q}; out = []
        for d, t in zip(D, T):
            z = sum(math.log(1 + (n - df[w] + .5) / (df[w] + .5)) * t.count(w) * 2.5 / (t.count(w) + 1.5 * (.25 + .75 * len(t) / av)) for w in Q if w in t)
            if z: out.append((d["id"], z))
        return sorted(out, key=lambda x: -x[1])[:k]
    def search(s, q, pid, k=6):
        """vectors and keywords together (reciprocal rank fusion). -> chunks, each with sim = how near its meaning is (None without vectors)"""
        s.start()
        with s.lock:
            by = {d["id"]: d for d in s.docs.get(pid, [])}; v = s.vectors(q, pid, 14); R = {}
            for lst in (v, s.bm25(q, pid, 14)):
                for r, (i, _) in enumerate(lst): R[i] = R.get(i, 0) + 1 / (60 + r)
            sim = dict(v); return [dict(by[i], sim=round(sim[i], 3) if i in sim else None) for i in sorted(R, key=lambda i: -R[i]) if i in by][:k]


BRAIN = Brain()
def status(): return {"cache": CACHE.kind, "search": BRAIN.kind}
