"""The official knowledge base: collecting, searching, MCP and every fall-back. Uses small local test sites, never the internet."""
import json, os, shutil, subprocess, sys, tempfile, threading, time, unittest, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
T = tempfile.mkdtemp(); SITE = 8961; os.environ.update(E3D_DATA=T, E3D_KB_PORT="8962", E3D_REDIS_PORT="6397"); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
U = "http://127.0.0.1:%d" % SITE; os.environ["E3D_KB_SOURCES"] = json.dumps({v: [U + "/%s/llms.txt" % v[0], U.replace(".", r"\.") + r"/%s/[\w-]+\.md" % v[0], "secret"] for v in ("Anthropic", "OpenAI", "Google Gemini")}); os.environ["NO_PROXY"] = "127.0.0.1"
P = {"/A/tokens.md": "---\ntitle: Tokens\n---\n# Tokens\nTokens are the smallest units of a language model.\n\n## Count\nUse the count endpoint to see how many tokens a message has before you send it.\n", "/A/xml.md": "# Prompt with tags\n\nUse XML tags to separate instructions, context and examples in the prompt. " + "This keeps the parts apart and the answer gets better. " * 60 + "\n\n```python\n# not a heading\nprint(1)\n```\n", "/O/embeddings.md": "# Vector embeddings\n\nAn embedding is a vector of floating point numbers. The distance between two vectors measures their relatedness.\n", "/G/tokens.md": "# Understand and count tokens\n\nFor Gemini models, a token is equivalent to about 4 characters.\n", "/G/secret.md": "# Hidden"}
HIT = []; DOWN = set()
class S(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        HIT.append(s.path); v = s.path[:3]
        if v in DOWN: return s.send_error(404)
        b = "\n".join("- [x](%s%s)" % (U, k) for k in list(P) if k.startswith(v)) if s.path.endswith("llms.txt") else P.get(s.path)
        if b is None: return s.send_error(404)
        import hashlib; e = '"%s"' % hashlib.md5(b.encode()).hexdigest()
        if s.headers.get("If-None-Match") == e: s.send_response(304); s.end_headers(); return
        s.send_response(200); s.send_header("ETag", e); s.end_headers(); s.wfile.write(b.encode())
web = ThreadingHTTPServer(("127.0.0.1", SITE), S); threading.Thread(target=web.serve_forever, daemon=True).start()
import kb
B = kb.B

class Kb(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.p = subprocess.Popen([sys.executable, "-W", "ignore", os.path.join(ROOT, "kb.py")], env=dict(os.environ, E3D_PARENT=str(os.getpid())), stdout=subprocess.DEVNULL); e = time.time() + 60
        while time.time() < e:
            try:
                if kb.call("official_docs_status")["last_update"]: return
            except Exception: pass
            time.sleep(.4)
        raise AssertionError("no update")
    @classmethod
    def tearDownClass(c): c.p.kill()
    def test_1_status_and_search(s):
        r = kb.call("official_docs_status"); s.assertEqual({k: v["pages"] for k, v in r["vendors"].items()}, {"Anthropic": 2, "OpenAI": 1, "Google Gemini": 1}); s.assertEqual((r["search"], r["cache"]), ("Chroma + BM25", "redis"))
        t = kb.call("search_official_docs", query="how many characters is a token for Gemini")["passages"][0]; s.assertEqual((t["vendor"], t["title"]), ("Google Gemini", "Understand and count tokens")); s.assertFalse(t["url"].endswith(".md")); s.assertEqual({x["vendor"] for x in kb.call("search_official_docs", query="tokens", vendor="Anthropic")["passages"]}, {"Anthropic"})
        s.assertIn("relatedness", kb.call("search_official_docs", query="how similar are two texts")["passages"][0]["text"]); s.assertEqual(kb.call("search_official_docs", query="  ")["passages"], [])
    def test_2_chunks_keep_chapters(s):
        c = kb.split("T", kb.clean(P["/A/xml.md"])[1]); s.assertGreater(len(c), 3); s.assertTrue(all(len(x) < 1100 for _, x in c)); s.assertTrue(all(h == "Prompt with tags" for h, _ in c)); s.assertRaises(ValueError, kb.clean, "<!DOCTYPE html><p>x")
    def test_2b_one_language(s):
        c = "Text\n\n```python Python\nx = 1\n```\n\n  ```typescript TypeScript\n  let x = 1;\n  ```\n```json\n{}\n```\nEnd"; o = kb.clean(c)[1]; s.assertIn("x = 1", o); s.assertNotIn("let x", o); s.assertIn("{}", o); s.assertIn("End", o); s.assertIn("let y", kb.clean("```js\nlet y\n```")[1])
    def test_3_only_changed_pages(s):
        P["/G/tokens.md"] += "\n## New\nThe context window limits the number of tokens for input and output together.\n"; P["/O/new.md"] = "# Fresh page\n\nThis page about batch processing is completely new today.\n"; del P["/A/tokens.md"]
        s.assertEqual(kb.call("update_official_docs")["state"], "started"); time.sleep(.5)
        while kb.call("official_docs_status")["updating"]: time.sleep(.2)
        r = kb.call("official_docs_status"); s.assertEqual({k: v["pages"] for k, v in r["vendors"].items()}, {"Anthropic": 1, "OpenAI": 2, "Google Gemini": 1}); s.assertEqual(r["result"]["OpenAI"]["new or changed"], 1); s.assertEqual(r["result"]["OpenAI"]["same"], 1); s.assertIn("context window", kb.call("search_official_docs", query="limit of the context window")["passages"][0]["text"])
        DOWN.add("/O/"); kb.call("update_official_docs"); time.sleep(.5)
        while kb.call("official_docs_status")["updating"]: time.sleep(.2)
        r = kb.call("official_docs_status"); s.assertIn("error", r["result"]["OpenAI"]); s.assertEqual(r["vendors"]["OpenAI"]["pages"], 2)       # a site that is down never empties the copy
    def test_4_protocol(s):
        s.assertEqual(kb.send({"jsonrpc": "2.0", "id": 5, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}})["result"]["protocolVersion"], "2025-03-26"); s.assertIsNone(kb.send({"jsonrpc": "2.0", "method": "notifications/initialized"})); s.assertEqual(kb.send({"jsonrpc": "2.0", "id": 1, "method": "nope"})["error"]["code"], -32601); s.assertEqual(kb.send({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "rm"}})["error"]["code"], -32602); s.assertRaises(RuntimeError, kb.call, "read_official_page", url="http://evil")
        for h in ({"Origin": "https://evil.example"}, {"Host": "evil.example"}):
            with s.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8962/mcp", b"{}", dict(h, **{"Content-Type": "application/json"})))
            s.assertEqual(e.exception.code, 403)
    def test_5_fallbacks(s):
        s.assertEqual(kb.offline("relatedness of vectors")[0]["title"], "Vector embeddings")
        for env, kind in (({"E3D_NO_CHROMA": "1"}, "own vectors + BM25"), ({"E3D_NO_REDIS": "1", "E3D_REDIS_PORT": "6398"}, "Chroma + BM25")):
            d = tempfile.mkdtemp(); shutil.copytree(os.path.join(T, "knowledge"), os.path.join(d, "knowledge")); shutil.rmtree(os.path.join(d, "knowledge", "vectors"))      # also a lost vector database: it must be filled again from SQLite
            o = subprocess.run([sys.executable, "-W", "ignore", "-c", "import kb;kb.K.start();print('OUT',kb.K.kind,'|',kb.B.CACHE.kind,'|',kb.K.search('how similar are two texts')[0]['title'])"], cwd=ROOT, env=dict(os.environ, E3D_DATA=d, **env), capture_output=True, text=True); s.assertIn("OUT %s | %s | Vector embeddings" % (kind, "sqlite" if "E3D_NO_REDIS" in env else "redis"), o.stdout, o.stderr[-800:])
    def test_6_stdio(s):
        i = "\n".join(json.dumps(x) for x in ({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}}, {"jsonrpc": "2.0", "method": "notifications/initialized"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "search_official_docs", "arguments": {"query": "XML tags"}}})) + "\n"
        for port in ("8962", "8999"):          # with the running server, and alone
            o = subprocess.run([sys.executable, "-W", "ignore", os.path.join(ROOT, "kb.py"), "--stdio"], input=i, env=dict(os.environ, E3D_KB_PORT=port), capture_output=True, text=True, timeout=90).stdout.strip().split("\n"); s.assertEqual(len(o), 2); s.assertIn("Prompt with tags", o[1])

if __name__ == "__main__": unittest.main()
