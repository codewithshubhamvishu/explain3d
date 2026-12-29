"""python tests/test_agents.py   (needs langgraph). A small stand-in for the AI models checks the way of the work, not the wording"""
import json, os, subprocess, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = {"bad": 1, "fail": 0, "calls": []}
class H(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); code = 200
        if s.path == "/mcp": r = {"result": {"isError": False, "structuredContent": {"passages": [{"title": "Tools", "text": "A tool is a function. %s" % b["params"]["arguments"]["vendor"], "url": "https://x"}]}}}
        else:
            p = b["prompt"]; S["calls"].append(p[:30])
            if S["fail"]: S["fail"] -= 1; code = 400; r = {"error": "busy"}
            else:
                if "supervisor" in p: j = {"tasks": [{"vendor": v, "goal": "g", "query": "tools"} for v in ("Anthropic", "OpenAI", "Gemini", "Anthropic")]}
                elif "researcher" in p[:30]: j = {"enough": "more" in p, "facts": [{"text": "A tool is a function", "passage": 1}, {"text": "x", "passage": 9}], "query": "more"}
                elif "writer" in p[:30]: j = {"draft": "A tool is a function [1]."}
                else: j = {"problems": ["wrong"] if S["bad"] else []}; S["bad"] = max(0, S["bad"] - 1)
                r = {"json": j, "model": "test", "tokens_in": 1, "tokens_out": 1, "counted": True}
        d = json.dumps(r).encode(); s.send_response(code); s.send_header("Content-Length", str(len(d))); s.end_headers(); s.wfile.write(d)
class T(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=c.s.serve_forever, daemon=True).start(); c.d = tempfile.mkdtemp(); c.env = dict(os.environ, E3D_DATA=c.d, E3D_PORT=str(c.s.server_port), E3D_KB_PORT=str(c.s.server_port))
    def go(s, *a): r = subprocess.run([sys.executable, os.path.join(ROOT, "agents.py"), *a], capture_output=True, text=True, env=s.env); s.err = r.stderr; return [json.loads(l) for l in r.stdout.splitlines()]
    def test_run_correct_approve(s):
        S.update(bad=1, fail=1); E = s.go("run", "a", "What is a tool?"); K = [e["kind"] for e in E]; s.assertEqual(K[-1], "waiting", s.err)
        s.assertEqual(len({e["who"] for e in E if e["who"].startswith("researcher")}), 3); s.assertEqual(K.count("check"), 2); s.assertEqual(len(E[-1]["notes"]), 3)
        E = s.go("approve", "a", "yes"); s.assertEqual(E[-1]["kind"], "done", s.err); s.assertIn("## Sources", open(E[-1]["file"], encoding="utf-8").read())
    def test_stops_after_two_fixes(s): S.update(bad=99); E = s.go("run", "b", "q"); s.assertEqual([e["kind"] for e in E].count("check"), 3); s.assertEqual(E[-1]["kind"], "waiting"); s.assertTrue(E[-1]["problems"]); S.update(bad=0)
    def test_no_saves_nothing(s): S.update(bad=0); s.go("run", "c", "q"); E = s.go("approve", "c", "no"); s.assertEqual(E[-1]["file"], "")
unittest.main()
