"""three mock exams for CCDV-P. mock_ccdv.txt -> static/mock_ccdv.json. Own questions, not real exam questions"""
import json, os, random, re, sys
R = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "static")
DOM = [("Agent Architecture", range(9, 13), 17), ("Production and Reliability", range(13, 17), 20), ("Observability", range(17, 20), 12), ("Debugging and Incidents", range(20, 22), 10), ("Evaluation and QA", range(22, 25), 12), ("Cost and Latency", range(25, 27), 8), ("Guardrails and Security", range(27, 30), 11), ("Agent Fleets", range(30, 34), 10)]
ids = {i + 1: m["id"] for i, m in enumerate(json.load(open(os.path.join(R, "course_ccdv.json"), encoding="utf-8"))["modules"])}
papers = [[], [], []]; n = 0; seen = set()
for ln in open(os.path.join(R, "mock_ccdv.txt"), encoding="utf-8"):
    ln = ln.strip()
    if not ln: continue
    if ln[0] == "@": les = int(ln[1:]); k = 0; continue
    p = [x.strip() for x in ln.split("|")]; assert len(p) == 6 and all(p), ln; assert len(set(p[1:5])) == 4, ln; assert p[0] not in seen, ln; seen.add(p[0])
    rnd = random.Random(p[0]); o = p[1:5]; rnd.shuffle(o); d = next(i for i, x in enumerate(DOM) if les in x[1]); n += 1
    papers[k % 3].append({"id": "m%03d" % n, "d": d, "l": ids[les], "q": p[0], "o": o, "a": o.index(p[1]), "why": p[5]}); k += 1
for i, P in enumerate(papers):
    random.Random(i + 7).shuffle(P); assert len(P) == 70, len(P)
json.dump({"minutes": 120, "pass": 72, "domains": [{"name": d[0], "weight": d[2]} for d in DOM], "papers": papers}, open(os.path.join(out, "mock_ccdv.json"), "w", encoding="utf-8"), ensure_ascii=False)
from collections import Counter
print(n, [dict(sorted(Counter(q["d"] for q in P).items())) for P in papers], Counter(q["a"] for P in papers for q in P), "right is longest:", round(sum(len(q["o"][q["a"]]) == max(map(len, q["o"])) for P in papers for q in P) / n, 2))
