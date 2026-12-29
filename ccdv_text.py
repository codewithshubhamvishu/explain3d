"""Reads the lesson files ccdv_*.txt. One line = one thing, so that a lesson stays easy to read and to change.
@ id | part | title | goal | refs            N id:Label:kind@SLOT, ...  (slots A B C D behind, E F G H in front)
F fact      S part | title      L acts || English || Hindi || number of the fact or - || terms
acts: +a,b come · -a leave · >a,b,Text send · !a bad · =a good · ~a calm · 0a off · %a,icon,motion[,good|bad] symbol · $a,icon other symbol · #a trembles · "a,Text speech · ^a look · * all at once · P title/row/row
U what|..|..   G term|aliases|answer|why|how|example|Hindi   Q scene|question|right|wrong|wrong|wrong|why   R the same, practice   C title|why|fix|result"""
import glob, json, os, random
from make_security import lesson
HERE = os.path.dirname(os.path.abspath(__file__)); ICONS = set(json.load(open(os.path.join(HERE, "icons3d.json"))))
SLOT = {k: (x, y) for k, x, y in [("A", -6.8, 0), ("B", -2.8, 0), ("C", 1.4, 0), ("D", 6.2, 0), ("E", -6.8, -3.7), ("F", -2.8, -3.7), ("G", 1.4, -3.7), ("H", 6.2, -3.7)]}
D = "https://platform.claude.com/docs/en/"; K = "https://code.claude.com/docs/en/"; E_ = "https://www.anthropic.com/engineering/"
REFS = {"GUI": ("Anthropic: CCDV-P exam guide", "https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf"),
 "STO": ("Claude Docs: Stop reasons", D + "build-with-claude/handling-stop-reasons"), "CTX": ("Claude Docs: Context windows", D + "build-with-claude/context-windows"), "TOO": ("Claude Docs: Tool use", D + "agents-and-tools/tool-use/overview"),
 "MCP": ("Model Context Protocol: Architecture", "https://modelcontextprotocol.io/docs/learn/architecture"), "HOO": ("Claude Code: Hooks", K + "hooks-guide"), "SKI": ("Claude Code: Skills", K + "skills"), "CAC": ("Claude Docs: Prompt caching", D + "build-with-claude/prompt-caching"),
 "EFF": ("Anthropic: Building effective agents", E_ + "building-effective-agents"), "MUL": ("Anthropic: Multi-agent research system", E_ + "multi-agent-research-system"), "HAR": ("Anthropic: Harnesses for long-running agents", E_ + "effective-harnesses-for-long-running-agents"),
 "COM": ("Claude Docs: Compaction", D + "build-with-claude/compaction"), "MEM": ("Claude Docs: Memory tool", D + "agents-and-tools/tool-use/memory-tool"), "TSE": ("Claude Docs: Tool search", D + "agents-and-tools/tool-use/tool-search-tool"), "RAT": ("Claude Docs: Rate limits", D + "api/rate-limits"),
 "BAT": ("Claude Docs: Batch processing", D + "build-with-claude/batch-processing"), "MCO": ("Claude Docs: MCP connector", D + "agents-and-tools/mcp-connector"), "RET": ("Anthropic: Contextual retrieval", E_ + "contextual-retrieval"), "CIT": ("Claude Docs: Citations", D + "build-with-claude/citations"),
 "CDI": ("Claude Docs: Cache diagnostics", D + "build-with-claude/cache-diagnostics"), "RTN": ("Claude Docs: API and data retention", D + "manage-claude/api-and-data-retention"), "SLO": ("Google SRE: Alerting on SLOs", "https://sre.google/workbook/alerting-on-slos/"), "SRE": ("Google SRE: Best practices", "https://sre.google/sre-book/service-best-practices/"),
 "REF": ("Claude Docs: Refusals and fallback", D + "build-with-claude/refusals-and-fallback"), "ERR": ("Claude Docs: API errors", D + "api/errors"), "EVA": ("Anthropic: Evals for AI agents", E_ + "demystifying-evals-for-ai-agents"), "DEV": ("Claude Docs: Build evaluations", D + "test-and-evaluate/develop-tests"),
 "EFO": ("Claude Docs: Effort", D + "build-with-claude/effort"), "STR": ("Claude Docs: Streaming", D + "build-with-claude/streaming"), "INJ": ("Claude Docs: Jailbreaks and prompt injection", D + "test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks"), "WIF": ("Claude Docs: Workload identity federation", D + "manage-claude/workload-identity-federation"),
 "WOR": ("Claude Code: Worktrees", K + "worktrees"), "REV": ("Claude Code: Code Review", K + "code-review"), "HEA": ("Claude Code: Run programmatically", K + "headless"), "ROU": ("Claude Code: Routines", K + "routines"), "MAN": ("Claude Code: Managed settings", K + "managed-settings"), "MMC": ("Claude Code: Managed MCP", K + "managed-mcp"), "MON": ("Claude Code: Monitoring", K + "monitoring-usage"), "SAN": ("Claude Code: Sandboxing", K + "sandboxing"),
 "RMF": ("NIST: AI Risk Management Framework", "https://airc.nist.gov/airmf-resources/airmf/5-sec-core/"), "JUD": ("Study: Position bias of LLM judges", "https://arxiv.org/abs/2602.02219"), "SEC": ("Claude Docs: Secure deployment", D + "managed-agents/secure-deployment"),
 "OWL": ("OWASP: Top 10 for LLM Applications 2026", "https://genai.owasp.org/top-10-for-llm-applications-2026/")}
def acts(s, I, where):
    a = {}
    for t in [x.strip() for x in s.split(";") if x.strip()]:
        c, r = t[0], t[1:].strip(); f = [x.strip() for x in r.split(",")]
        if c in "+-!=~0#^": a.setdefault({"+": "add", "-": "drop", "!": "bad", "=": "good", "~": "calm", "0": "off", "#": "shake", "^": "look"}[c], []).extend(f)
        elif c == ">": f = [x.strip() for x in r.split(",", 2)]; a.setdefault("send", []).append(f)
        elif c == '"': a.setdefault("say", []).append([x.strip() for x in r.split(",", 1)])
        elif c == "%": assert f[1] in ICONS, (where, "icon", f[1]); assert f[2] in ("spin", "turn", "flip", "shake", "tumble", "pulse"), (where, f); a.setdefault("icon", []).append(f)
        elif c == "$": assert f[1] in ICONS, (where, "icon", f[1]); a.setdefault("swap", []).append(f)
        elif c == "*": a["all"] = 1
        elif c == "P": t = r.split("/"); a["panel"] = {"title": t[0].strip(), "rows": [x.strip() for x in t[1:]]}; assert len(t) <= 10, where
        else: raise AssertionError((where, t))
    return a
def mix(seed, right, wrong, why): o = [right] + wrong; assert len(o) == len(set(o)) == 4, (seed, o); random.Random(seed).shuffle(o); return o, o.index(right)
def read(path):
    out, m = [], None
    for l in open(path, encoding="utf-8").read().splitlines() + ["@"]:
        if not l.strip(): continue
        c, r = l[0], l[1:].strip()
        if c == "@":
            if m: out.append(m)
            if r: h = [x.strip() for x in r.split("|")]; m = dict(h=h, N=[], F=[], S=[], U={}, G=[], Q=[], R=[], C=[])
        elif c == "N":
            for x in r.split(","): a, slot = x.strip().rsplit("@", 1); i, lb, k = a.split(":", 2); assert not k.startswith("i:") or k[2:] in ICONS, (m["h"][0], k); m["N"].append((i, lb, k, *SLOT[slot], len(m["N"]) % 8))
        elif c == "F": m["F"].append(r)
        elif c == "S": p, t = [x.strip() for x in r.split("|", 1)]; m["S"].append((p, t, []))
        elif c == "L":
            f = [x.strip() for x in r.split("||")]; assert len(f) >= 4, (m["h"][0], l[:80]); w = (m["h"][0], m["S"][-1][1]); m["S"][-1][2].append((acts(f[0], None, w), f[1], f[2], None if f[3] == "-" else int(f[3]), [x.strip() for x in f[4].split(",")] if len(f) > 4 and f[4] else []))
        elif c == "U": k, *v = [x.strip() for x in r.split("|")]; m["U"][k] = v
        elif c in "GQRC": m[c].append([x.strip() for x in r.split("|")])
        else: raise AssertionError((m["h"][0], l[:60]))
    return out
def build():
    M, num = [], {}
    for f in sorted(glob.glob(os.path.join(HERE, "ccdv_*.txt"))):
        for m in read(f):
            id, part, title, goal, refs = m["h"]; num[part] = num.get(part, 0) + 1
            for l in m["G"]: assert len(l) == 7, (id, l)
            for l in m["Q"] + m["R"]: assert len(l) == 7, (id, l)
            for l in m["C"]: assert len(l) == 4, (id, l)
            quiz = []
            for s, q, right, a, b, c, why in m["Q"]: o, i = mix(id + q, right, [a, b, c], why); quiz.append((int(s), q, o, i, why))
            for k in range(20):      # the right answers must not all stand at the same place
                if len({x[3] for x in quiz}) > 2: break
                quiz = [(s, q, *mix(id + q + str(k), o[i], [x for j, x in enumerate(o) if j != i], w), w) for s, q, o, i, w in quiz]
            gl = [(t, [x.strip() for x in al.split(",") if x.strip()], *rest) for t, al, *rest in m["G"]]
            front = {x[0]: x[2] for x in m["N"] if x[4] < 0}; own = {x[0]: x[2] for x in m["N"]}
            for _, _, ls in m["S"]:
                for x in ls:
                    a = x[0]; ic = a.pop("icon", []); sy = a.pop("say", [])
                    for i in ic:
                        if own.get(i[0]) == "i:" + i[1]: a.setdefault("move", []).append([i[0], i[2]])
                        elif i[0] not in front: a.setdefault("icon", []).append(i)
                        elif front[i[0]].startswith("i:"): a.setdefault("move", []).append([i[0], i[2]])
                        elif i[0] not in a.get("shake", []): a.setdefault("shake", []).append(i[0])
                    for i in sy: a.setdefault("under" if i[0] in front else "say", []).append(i)
            L = lesson(id, "CCDV-P: %s, lesson %d" % (part, num[part]), title, goal, [REFS[x.strip()] for x in refs.split(",")], m["F"], m["N"], m["S"], [m["U"][k] for k in ("what", "why", "how", "example")], gl, quiz)
            P = {}
            for s, q, right, a, b, c, why in m["R"]: o, i = mix(id + q, right, [a, b, c], why); P.setdefault(s, []).append({"q": q, "options": o, "answer": i, "why": why})
            n = len(m["S"]); assert set(P) == {str(i) for i in range(n - 1)} and all(3 <= len(x) <= 4 for x in P.values()), (id, "practice", {k: len(v) for k, v in P.items()}, n)
            assert 3 <= len(m["C"]) <= 4 and len(m["U"]["example"]) >= 4, (id, "cases or examples")
            T = {x[0].lower() for x in gl} | {y.lower() for x in gl for y in x[1]}
            for _, t, ls in m["S"]:
                for x in ls:
                    for y in x[4]: assert y.lower() in T, (id, "term without glossary", y)
                    import re; assert not re.search(r"\bwait\b|रुक", x[1] + x[2], re.I), (id, "wait", x[1])
            L["practice"] = P; L["cases"] = [dict(zip(("title", "why", "fix", "result"), c)) for c in m["C"]]; M.append(L)
    return M
