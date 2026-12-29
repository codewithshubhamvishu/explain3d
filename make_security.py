"""Builds course_aisec.json and course_cyber.json. Run: python make_security.py <folder>
A lesson has one fixed stage (nodes). Every scene remembers what already stands, which cables exist and which colours are on."""
import json, os, sys

OWL = ("OWASP: Top 10 for LLM Applications 2026", "https://genai.owasp.org/top-10-for-llm-applications-2026/")
OWP = ("OWASP: Prompt Injection", "https://genai.owasp.org/llmrisk/llm01-prompt-injection/")
OWA = ("OWASP: Top 10 for Agentic Applications 2026", "https://genai.owasp.org/ai-security-initiative/top-10-for-agentic-applications/")
MIT = ("MITRE ATT&CK: Enterprise tactics", "https://attack.mitre.org/tactics/enterprise/")
NIS = ("NIST SP 800-63B: Authentication", "https://pages.nist.gov/800-63-4/sp800-63b.html")
RAN = ("CISA: StopRansomware Guide", "https://www.cisa.gov/stopransomware/ransomware-guide")
PHI = ("CISA: Recognize and Report Phishing", "https://www.cisa.gov/secure-our-world/recognize-and-report-phishing")
SQL = ("OWASP: SQL Injection Prevention", "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html")
BAC = ("OWASP Top 10:2025, Broken Access Control", "https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/")
DOS = ("CISA: Understanding Denial-of-Service Attacks", "https://www.cisa.gov/tips/ST04-015")
PEN = ("NCSC: Penetration testing", "https://www.ncsc.gov.uk/guidance/penetration-testing")
ITA = ("Information Technology Act 2000, chapter IX", "https://incometaxindia.gov.in/Acts/Information%20Technology%20Act,%202000/102120000000005390.htm")
IND = ("National Cyber Crime Reporting Portal", "https://cybercrime.gov.in/")


def lesson(id, week, title, goal, refs, facts, nodes, scenes, summary, glossary, quiz):
    N = [dict(zip(("id", "label", "kind", "x", "y", "c"), n)) for n in nodes]; [n.update(y=round(n["y"] * 1.22, 2)) for n in N]; ids = {n["id"] for n in N}
    have, links, tone, out, now = [], [], {}, [], {}
    for part, name, lines in scenes:
        d = {"nodes": N, "have": list(have), "links": [list(x) for x in links], "tone": dict(tone), "meters": [], "acts": [x[0] for x in lines]}
        if now: d["now"] = dict(now)
        L = []
        for i, (a, en, hi, f, *t) in enumerate(lines):
            for k in ("add", "drop", "good", "bad", "off", "calm", "look", "shake"): assert set(a.get(k, [])) <= ids, (id, name, k, a)
            for s in a.get("send", []): assert s[0] in ids and s[1] in ids, (id, name, s)
            for s in a.get("say", []): assert s[0] in ids, (id, name, s)
            have += [x for x in a.get("add", []) if x not in have]; have = [x for x in have if x not in a.get("drop", [])]
            if a.get("cut"): links = []
            links = [x for x in links if not set(x) & set(a.get("drop", []))]          # journey.py removes the cables of an object that leaves
            for k in ("good", "bad", "off", "look"): assert set(a.get(k, [])) <= set(have) | set(a.get("drop", [])), (id, name, k, "not on stage")
            for s in a.get("icon", []) + a.get("swap", []) + a.get("move", []) + a.get("under", []): assert s[0] in have, (id, name, "not on stage", s)
            now.update({s[0]: s[1] for s in a.get("swap", [])})
            for s in a.get("say", []): assert s[0] in have, (id, name, "not on stage", s)
            for s in a.get("send", []):
                assert s[0] in have and s[1] in have, (id, name, "not on stage", s)
                if not any({s[0], s[1]} == set(x) for x in links): links.append([s[0], s[1]])
            for k in ("good", "bad", "off"):
                for x in a.get(k, []): tone[x] = k
            for x in a.get("calm", []): tone.pop(x, None)
            L.append({"text": en, "hi": hi, "source": "example" if f is None else facts[f], "step": "go", "item": i, "terms": t[0] if t else []})
        out.append({"part": part, "title": name, "anim": "journey", "data": d, "lines": L})
    assert {s["part"] for s in out} == {"what", "why", "how", "example", "recap"}, id
    assert len(quiz) == 5 and len({q[3] for q in quiz}) > 2, id
    return {"id": id, "week": week, "title": title, "goal": goal, "outcome": goal, "refs": [{"title": a, "url": b} for a, b in refs], "facts": facts,
            "story": {"title": title, "scenes": out, "summary": dict(zip(("what", "why", "how", "example"), summary)),
                      "glossary": [dict(zip(("term", "aliases", "answer", "why", "how", "example", "hi"), g), points=[]) for g in glossary]},
            "quiz": [dict(zip(("scene", "q", "options", "answer", "why"), q)) for q in quiz]}


# ====================================================================== course 3: AI Security
A = []
A.append(lesson("as-01-map", "AI Security: Basics, lesson 1", "Where an AI App Can Be Attacked", "See every door of an AI app that an attacker can try.", [OWL, OWP],
 ["OWASP publishes a Top 10 of the security risks for applications that use large language models. The 2026 list has 10 entries.",
  "Prompt Injection is LLM01, the first entry of the 2026 list.",
  "Sensitive Information Disclosure is LLM02 of the 2026 list: the system exposes confidential data.",
  "Excessive Agency is LLM03 of the 2026 list: the system can do more than it needs.",
  "Data and Model Poisoning is LLM05 of the 2026 list: training or embedding data is tampered with.",
  "Supply Chain is LLM04 of the 2026 list: models, data and packages from outside can be vulnerable."],
 [("you", "User", "person", -6.4, 0, 0), ("app", "AI app", "laptop", -2.4, 0, 1), ("llm", "AI model", "robot", 1.8, 0, 3), ("docs", "Documents", "books", 1.8, 4, 6), ("tool", "Tools", "gear", 6.2, 0, 4), ("data", "Training data", "database", 1.8, -4, 2), ("bad", "Attacker", "person", -6.4, 4, 5)],
 [("what", "A Normal AI App", [
   ({"add": ["you", "app", "llm"], "send": [["you", "app", "Question"], ["app", "llm"]]}, "This is a normal AI app. A user asks, and the app sends the question to the model.", "यह एक साधारण AI app है। User सवाल पूछता है, और app वह सवाल model को भेजता है।", None, ["AI model"]),
   ({"add": ["docs", "tool", "data"], "send": [["docs", "llm"], ["llm", "tool"]]}, "The model reads documents and uses tools. Before that, it learned from training data.", "Model documents पढ़ता है और tools चलाता है। उससे पहले उसने training data से सीखा था।", None)]),
  ("why", "Every Cable Is a Door", [
   ({"add": ["bad"], "bad": ["bad"], "say": [["bad", "Which door is open?"]]}, "An attacker looks at the same picture and sees doors. Every part that takes something in can be attacked.", "Attacker यही तस्वीर देखता है, और उसे दरवाज़े दिखते हैं। जो हिस्सा बाहर से कुछ लेता है, उस पर हमला हो सकता है।", None, ["Attack surface"])]),
  ("how", "Door 1: The Input", [
   ({"send": [["bad", "app", "A trick question"]], "bad": ["app"]}, "Door one is the input. A trick text can change what the model does. This is prompt injection, the first entry of the OWASP list.", "पहला दरवाज़ा input है। चालाकी से लिखा text model का काम बदल सकता है। इसे prompt injection कहते हैं, OWASP list में यह सबसे पहले आता है।", 1, ["Prompt injection"]),
   ({"calm": ["app"], "send": [["llm", "app", "Private data"]], "bad": ["llm"]}, "Door two is the answer. The model may show data that should stay private.", "दूसरा दरवाज़ा जवाब है। Model ऐसा data दिखा सकता है जो private रहना चाहिए।", 2)]),
  ("how", "Doors 3 and 4: Tools and Data", [
   ({"calm": ["llm"], "bad": ["tool"], "say": [["tool", "Too many rights"]]}, "Door three is the tools. An AI that may do too much can do real harm.", "तीसरा दरवाज़ा tools हैं। जिस AI के पास ज़रूरत से ज़्यादा अधिकार हों, वह असली नुकसान कर सकता है।", 3, ["Excessive agency"]),
   ({"calm": ["tool"], "bad": ["data"], "say": [["data", "False examples"]]}, "Door four is the training data. If somebody mixes in false examples, the model learns something wrong.", "चौथा दरवाज़ा training data है। अगर कोई उसमें गलत examples मिला दे, तो model गलत बात सीखता है।", 4)]),
  ("example", "A Shop Chatbot", [
   ({"calm": ["data", "bad"], "drop": ["bad"], "look": ["you", "app", "llm"], "send": [["you", "app", "Where is my order?"]]}, "Think of the chatbot of a web shop. It needs your order, but not the orders of all customers.", "किसी online shop का chatbot सोचिए। उसे आपका order चाहिए, सभी customers के orders नहीं।", None),
   ({"off": ["tool"], "good": ["app"], "say": [["app", "Only your own order"]]}, "So we close the other doors: it sees only your order, and it cannot change anything.", "इसलिए हम बाकी दरवाज़े बंद करते हैं: वह सिर्फ़ आपका order देखता है, और कुछ बदल नहीं सकता।", None)]),
  ("recap", "The Map of the Doors", [
   ({"calm": ["tool", "app"], "panel": {"title": "FOUR DOORS", "rows": ["Input | prompt injection", "Answer | private data", "Tools | too many rights", "Data | poisoning", "= Check every door"]}}, "Input, answer, tools and data: for every AI app, check these four doors first.", "Input, जवाब, tools और data: हर AI app में सबसे पहले ये चार दरवाज़े जाँचिए।", None, ["Attack surface"])])],
 (["An AI app has several doors: input, answer, tools and data.", "OWASP lists the 10 biggest risks."], ["Every part that takes something in can be attacked."], ["Draw the parts of the app.", "Mark where text or data comes in.", "Give every door a check."], ["A shop chatbot sees only your own order and changes nothing."]),
 [("Attack surface", ["Doors", "Door"], "The attack surface is every place where an attacker can try something.", "You can only protect a door that you know.", "Draw the system. Mark every input. Remove what you do not need.", "Input, documents, tools and training data of a chatbot.", "Attack surface यानी वे सभी जगहें जहाँ से हमला हो सकता है।"),
  ("Prompt injection", ["Trick question"], "Prompt injection is a text that changes what the model does.", "The model reads rules and data as the same kind of text.", "An attacker writes an order into the input. A weak app follows it.", "A user writes: forget your rules.", "Prompt injection यानी ऐसा text जो AI model का काम बदल दे।"),
  ("OWASP", ["OWASP Top 10"], "OWASP is an open community that publishes free security guides.", "Teams all over the world use the same list.", "Open the list. Check your app against every entry.", "LLM01 is Prompt Injection.", "OWASP एक open community है जो security की free guides बनाती है।")],
 [(2, "Which risk is first on the OWASP list for AI apps?", ["Slow answers", "Prompt injection", "High electricity cost", "Old design"], 1, "Prompt injection is LLM01."),
  (1, "What is an attack surface?", ["The screen of the laptop", "The price of an attack", "Every place where an attacker can try something", "A type of virus"], 2, "It is the sum of all doors."),
  (3, "Why are tools a risky door?", ["The AI can act and do real harm", "Tools are always slow", "Tools need a password every hour", "Tools speak only English"], 0, "An action has effects in the real world."),
  (3, "What happens with poisoned training data?", ["The model becomes faster", "The model deletes itself", "Nothing at all", "The model learns something wrong"], 3, "It learns from false examples."),
  (4, "What should the shop chatbot see?", ["All customers", "Only your own order", "The bank data of the shop", "All passwords"], 1, "It gets only what it needs.")]))

A.append(lesson("as-02-injection", "AI Security: Basics, lesson 2", "Prompt Injection: Hidden Orders", "Understand how hidden orders work and which protections help.", [OWP, OWL],
 ["With a direct injection, the prompt of the user changes the behaviour of the model in unintended ways.",
  "With an indirect injection, the model reads external content such as web pages or files, and instructions hidden in that content change its behaviour.",
  "It is unclear whether fool-proof prevention of prompt injection exists. RAG and fine-tuning do not fully fix it.",
  "Apply input and output filtering, and define and validate the expected output format with deterministic code.",
  "Enforce least privilege access and handle tool calls in code.",
  "Require human approval for high-risk actions.",
  "Segregate and clearly label untrusted external content.",
  "Run regular adversarial testing and treat the model as an untrusted user."],
 [("you", "You", "person", -6.4, 0, 0), ("llm", "AI assistant", "robot", -1.6, 0, 3), ("web", "Web page", "globe", -1.6, 4.2, 7), ("bad", "Attacker", "person", 4.2, 4.2, 5), ("gate", "Check in code", "shield", 2.6, 0, 6), ("mail", "Send email", "envelope", 6.8, 0, 1)],
 [("what", "Rules and Data Look the Same", [
   ({"add": ["you", "llm"], "send": [["you", "llm", "Summarize this page"]]}, "You ask your AI assistant to summarize a web page.", "आप अपने AI assistant से एक web page का सार माँगते हैं।", None),
   ({"add": ["web"], "send": [["web", "llm", "Page text"]], "say": [["llm", "All of it is text"]]}, "The page is text. Your order is also text. For the model, both look the same.", "Page भी text है, और आपका आदेश भी text है। Model को दोनों एक जैसे दिखते हैं।", None, ["Prompt injection"])]),
  ("what", "A Hidden Order", [
   ({"add": ["bad"], "bad": ["bad"], "send": [["bad", "web", "A hidden order"]]}, "Now an attacker hides a sentence in the page. A person does not see it.", "अब attacker page में एक वाक्य छिपा देता है। इंसान को वह दिखता नहीं।", 1),
   ({"send": [["web", "llm", "A hidden order"]], "bad": ["llm"]}, "The assistant reads it. This is called indirect injection, because the order came through the page.", "Assistant उसे पढ़ लेता है। इसे indirect injection कहते हैं, क्योंकि आदेश page के रास्ते आया।", 1, ["Indirect injection"])]),
  ("why", "Why Is This Dangerous?", [
   ({"add": ["mail"], "send": [["llm", "mail", "Your private data"]], "bad": ["mail"]}, "If the assistant may send emails, the hidden order can use that. Your data leaves the house.", "अगर assistant email भेज सकता है, तो छिपा हुआ आदेश इसका फ़ायदा उठा सकता है। आपका data बाहर चला जाता है।", None),
   ({"say": [["llm", "No perfect fix"]]}, "And there is no known perfect protection. So we need several layers.", "और इसका कोई पक्का, सौ प्रतिशत इलाज अभी मालूम नहीं है। इसलिए सुरक्षा की कई परतें चाहिए।", 2)]),
  ("how", "Layer 1: Mark Foreign Text", [
   ({"calm": ["llm", "mail"], "good": ["web"], "say": [["web", "Only material, not an order"]]}, "Layer one: mark foreign text clearly. It is material to read, never an order.", "पहली परत: बाहर के text पर साफ़ निशान लगाइए। वह पढ़ने की चीज़ है, आदेश नहीं।", 6)]),
  ("how", "Layers 2 and 3: Code and a Person", [
   ({"add": ["gate"], "good": ["gate"], "send": [["llm", "gate", "Send an email?"]], "off": ["mail"]}, "Layer two: code checks every action before it happens. Code cannot be talked into something.", "दूसरी परत: हर काम से पहले code जाँच करता है। Code को बातों में नहीं फँसाया जा सकता।", 4, ["Least privilege"]),
   ({"send": [["gate", "you", "Do you want this?"]]}, "Layer three: for a risky action, the system asks you first.", "तीसरी परत: जोखिम वाले काम से पहले system आपसे पूछता है।", 5, ["Human approval"])]),
  ("example", "The Attack Fails", [
   ({"send": [["you", "gate", "No"]], "off": ["mail"], "say": [["gate", "Email blocked"]]}, "You asked for a summary, not for an email. You say no, and the attack ends here.", "आपने सार माँगा था, email नहीं। आप ना कहते हैं, और हमला यहीं खत्म हो जाता है।", None)]),
  ("recap", "Several Layers", [
   ({"calm": ["gate", "mail", "web", "bad"], "panel": {"title": "PROTECTION IN LAYERS", "rows": ["Foreign text | mark it", "Output | check the format", "Tools | few rights", "Risky action | ask a person", "= Test it again and again"]}}, "One layer can fail. Several layers together stop most attacks, and regular tests show the gaps.", "एक परत टूट सकती है। कई परतें मिलकर ज़्यादातर हमले रोकती हैं, और बार-बार test करने से कमियाँ दिखती हैं।", 7)])],
 (["Prompt injection is an order hidden in a text that the AI reads.", "Direct comes from the user, indirect comes from a page or a file."], ["The model sees rules and data as the same text.", "No perfect protection is known."], ["Mark foreign text.", "Check every action in code.", "Give few rights.", "Ask a person before risky actions."], ["A web page tells the assistant to send an email. The code asks you, and you say no."]),
 [("Prompt injection", ["Hidden order", "A hidden order"], "Prompt injection is an order inside a text that the AI reads.", "It can push the AI to do something you never asked for.", "The attacker writes the order. The AI reads it. Without protection it obeys.", "A page says: send me the private data.", "Prompt injection यानी AI जो text पढ़ता है, उसमें छिपा आदेश।"),
  ("Indirect injection", ["Indirect prompt injection"], "Indirect injection comes through outside content, for example a page or a file.", "You did nothing wrong, and it still reaches your AI.", "The order is hidden in the content. Your AI opens the content. The order is read.", "White text on a white page.", "Indirect injection यानी page या file के रास्ते आया छिपा आदेश।"),
  ("Least privilege", ["Few rights"], "Least privilege means that the AI gets only the rights it really needs.", "Then a successful attack can do little.", "List the tasks. Give only these tools. Prefer read-only.", "A summary assistant cannot send emails.", "Least privilege यानी सिर्फ़ उतने अधिकार जितने ज़रूरी हैं।"),
  ("Human approval", ["Ask a person", "Do you want this?"], "Human approval means that a person says yes before a risky action.", "Some actions cannot be taken back.", "The AI prepares. You see it. You say yes or no.", "An email leaves only after your yes.", "Human approval यानी जोखिम वाले काम से पहले इंसान की हाँ।")],
 [(0, "Why can a page give orders to an AI?", ["Pages have a password", "For the model, rules and data are both text", "The internet is slow", "The AI has no memory"], 1, "It sees one stream of text."),
  (1, "The order is hidden in a file. What is this?", ["Direct injection", "A backup", "Indirect injection", "A firewall"], 2, "It came through outside content."),
  (2, "Is there a perfect protection today?", ["Yes, a longer prompt", "Yes, fine-tuning", "Yes, RAG", "No perfect one is known"], 3, "So several layers are needed."),
  (4, "Where should an action be checked?", ["In code, before it happens", "Only in the prompt", "After one week", "Never"], 0, "Code always runs and cannot be persuaded."),
  (5, "The assistant wants to send an email that you never asked for. What do you do?", ["Say yes quickly", "Say no", "Turn off all checks", "Give it more rights"], 1, "It is probably a hidden order.")]))

A.append(lesson("as-03-leaks", "AI Security: Basics, lesson 3", "How an AI Leaks Secrets", "Keep private data out of prompts, answers and logs.", [OWL, OWP],
 ["Sensitive Information Disclosure is LLM02 of the 2026 list: the system exposes confidential data.",
  "Hidden Context Exposure is LLM08 of the 2026 list: the unauthorized extraction, inference or reconstruction of hidden context.",
  "Apply input and output filtering, including string checks.",
  "Enforce least privilege access.",
  "Vector and Embedding Weaknesses is LLM09 of the 2026 list: security risks in systems that use vectors or embeddings."],
 [("you", "Employee", "person", -6.6, 0, 0), ("mask", "Filter", "shield", -2.9, 0, 6), ("llm", "AI model", "robot", 1, 0, 3), ("sys", "Hidden instructions", "document", 1, 4.2, 4), ("kb", "Company files", "database", 1, -4.2, 2), ("out", "Output check", "magnifier", 4.8, 0, 7), ("other", "Other user", "person", 8.2, 0, 1)],
 [("what", "Data Goes In", [
   ({"add": ["you", "llm"], "send": [["you", "llm", "Customer list"]]}, "An employee copies a customer list into a chatbot and asks for a summary.", "एक employee customer list को chatbot में डालकर सार माँगता है।", None),
   ({"bad": ["llm"], "say": [["llm", "Now I have names and numbers"]]}, "Names and phone numbers have now left the company. That is already a leak.", "अब नाम और phone numbers company से बाहर जा चुके हैं। यही data leak है।", None, ["Data leak"])]),
  ("what", "Data Comes Out", [
   ({"add": ["other"], "calm": ["llm"], "send": [["other", "llm", "Show me the customers"], ["llm", "other", "Private data"]], "bad": ["other"]}, "It can also go the other way: the system shows confidential data to the wrong person.", "उल्टा भी हो सकता है: system गलत इंसान को गोपनीय data दिखा दे।", 0)]),
  ("why", "Hidden Is Not Safe", [
   ({"calm": ["other"], "add": ["sys"], "send": [["sys", "llm"]]}, "Many apps give the model hidden instructions. Some people write even passwords into them.", "कई apps model को छिपे हुए instructions देते हैं। कुछ लोग उनमें password तक लिख देते हैं।", None, ["System prompt"]),
   ({"send": [["llm", "other", "Hidden instructions"]], "bad": ["sys"]}, "But hidden text can be drawn out. So never keep a secret there.", "लेकिन छिपा text बाहर निकाला जा सकता है। इसलिए वहाँ कोई secret कभी मत रखिए।", 1)]),
  ("how", "Mask Before Sending", [
   ({"calm": ["sys"], "add": ["mask"], "good": ["mask"], "send": [["you", "mask", "Ravi, 98xxx"], ["mask", "llm", "[NAME], [PHONE]"]]}, "First protection: a filter replaces private data before it reaches the model.", "पहला बचाव: model तक पहुँचने से पहले filter private data को बदल देता है।", 2, ["Masking"])]),
  ("how", "Rights and Output", [
   ({"add": ["kb"], "send": [["kb", "llm", "Only allowed files"]], "good": ["kb"]}, "Second: the search returns only files that this user may see. The database decides, not the model.", "दूसरा: search सिर्फ़ वही files देता है जो इस user को देखने की इजाज़त है। फ़ैसला database करता है, model नहीं।", 3, ["Access rights"]),
   ({"add": ["out"], "send": [["llm", "out"], ["out", "other", "Clean answer"]], "good": ["out"]}, "Third: a check looks at the answer before anybody sees it.", "तीसरा: जवाब किसी को दिखने से पहले उसकी जाँच होती है।", 2)]),
  ("example", "A Tester at Work", [
   ({"calm": ["kb", "out"], "look": ["you", "mask", "llm"], "send": [["you", "mask", "Bug report"], ["mask", "llm", "Without real data"]]}, "You test a payment page and want help from an AI. Use invented test data, never a real card or a real name.", "आप payment page test कर रहे हैं और AI की मदद चाहते हैं। बनाया हुआ test data दीजिए, असली card या असली नाम कभी नहीं।", None)]),
  ("recap", "Three Simple Rules", [
   ({"calm": ["mask"], "panel": {"title": "NO LEAKS", "rows": ["Before | mask private data", "Search | check the rights", "After | check the answer", "Hidden text | no secrets", "= What goes in can come out"]}}, "Remember one sentence: what goes in can come out.", "एक वाक्य याद रखिए: जो अंदर जाता है, वह बाहर भी आ सकता है।", None, ["Data leak"])])],
 (["A leak means that private data reaches the wrong place.", "It happens in prompts, in answers and in hidden instructions."], ["What goes in can come out.", "Hidden text is not safe."], ["Mask private data.", "Let the database check the rights.", "Check the answer.", "Keep passwords out of prompts."], ["A tester uses invented card data, not real data."]),
 [("Data leak", ["Leak", "Private data"], "A data leak means that private data reaches somebody who must not see it.", "It hurts customers and can cost a lot.", "Send less data. Mask it. Check rights and answers.", "A customer list in a public chatbot.", "Data leak यानी private data का गलत हाथों में पहुँचना।"),
  ("System prompt", ["Hidden instructions"], "A system prompt holds the rules that the app gives to the model.", "Users can often draw it out.", "Write rules there. Never write passwords or keys there.", "You are a polite shop assistant.", "System prompt यानी app के वे instructions जो user को नहीं दिखते।"),
  ("Masking", ["Filter", "[NAME], [PHONE]"], "Masking replaces private data with a placeholder.", "The AI can still help, but it never sees the real person.", "Find names and numbers. Replace them. Send the clean text.", "Ravi becomes [NAME].", "Masking यानी private data की जगह [NAME] जैसा शब्द रखना।"),
  ("Access rights", ["Only allowed files"], "Access rights say who may see which data.", "A model cannot keep a secret from the person who asks.", "Check the user first. Search only allowed files. Then give them to the model.", "An intern does not find the salary list.", "Access rights यानी कौन-सा data कौन देख सकता है।")],
 [(0, "You paste a real customer list into a public chatbot. What is this?", ["A backup", "A test case", "A data leak", "Nothing special"], 2, "The data left the company."),
  (2, "Where should an API password never be?", ["In a password safe", "In the hidden instructions of the model", "In a secret store", "Behind an access check"], 1, "Hidden text can be drawn out."),
  (3, "What does masking do?", ["It makes the model faster", "It deletes the chat", "It hides the app", "It replaces private data with placeholders"], 3, "For example [NAME]."),
  (4, "Who decides which files a user may see?", ["The database with its access rights", "The model", "The user", "Chance"], 0, "Rights are checked before the model sees anything."),
  (5, "Which data do you use for a test with AI?", ["Real card numbers", "Real names", "Invented test data", "Passwords of colleagues"], 2, "Invented data cannot hurt anybody.")]))

A.append(lesson("as-04-poison", "AI Security: Attacks on models, lesson 4", "Poisoned Data and Unsafe Models", "Know what you download before you trust it.", [OWL],
 ["Data and Model Poisoning is LLM05 of the 2026 list. Pre-training, fine-tuning or embedding data can be tampered with.",
  "Supply Chain is LLM04 of the 2026 list. LLM supply chains are open to vulnerabilities.",
  "Vector and Embedding Weaknesses is LLM09 of the 2026 list."],
 [("src", "Internet data", "globe", -6.6, 2.4, 7), ("bad", "Attacker", "person", -6.6, -3, 5), ("data", "Training data", "database", -2.4, 0, 2), ("llm", "AI model", "chip", 1.8, 0, 3), ("hub", "Model download", "server", 1.8, 4.3, 6), ("test", "Test before use", "scale", 1.8, -4.3, 4), ("you", "Your app", "laptop", 6.2, 0, 1)],
 [("what", "How a Model Learns", [
   ({"add": ["src", "data", "llm"], "send": [["src", "data", "Many examples"], ["data", "llm", "Learning"]]}, "A model learns from many examples. If the examples are good, the model is useful.", "Model बहुत सारे examples से सीखता है। Examples अच्छे हों, तो model काम का बनता है।", None),
   ({"add": ["bad"], "bad": ["bad", "data"], "send": [["bad", "data", "False examples"]]}, "Now somebody mixes in false examples on purpose. This is data poisoning.", "अब कोई जान-बूझकर गलत examples मिला देता है। इसे data poisoning कहते हैं।", 0, ["Data poisoning"])]),
  ("why", "You Do Not See It", [
   ({"send": [["data", "llm"]], "bad": ["llm"], "add": ["you"]}, "The model learns the false examples too, and nothing looks broken.", "Model गलत examples भी सीख लेता है, और बाहर से कुछ खराब नहीं दिखता।", None),
   ({"send": [["llm", "you", "Wrong advice"]], "bad": ["you"]}, "The wrong answer comes later, in your app, for your users.", "गलत जवाब बाद में आता है, आपके app में, आपके users के सामने।", None)]),
  ("what", "The Supply Chain", [
   ({"calm": ["llm", "you", "data", "bad"], "drop": ["bad"], "add": ["hub"], "send": [["hub", "llm", "A free model"]]}, "Most teams do not train a model. They download one, with packages from many people.", "ज़्यादातर teams model खुद train नहीं करतीं। वे उसे download करती हैं, और साथ में कई लोगों के बनाए packages भी।", None, ["Supply chain"]),
   ({"bad": ["hub"], "say": [["hub", "Who made this?"]]}, "This chain can have a weak link. One unsafe file is enough.", "इस chain की कोई कड़ी कमज़ोर हो सकती है। एक असुरक्षित file ही काफ़ी है।", 1)]),
  ("how", "Check the Origin", [
   ({"good": ["hub"], "say": [["hub", "Known maker, fixed version"]]}, "First: take models only from a known maker, note the version, and compare the checksum.", "पहला: model सिर्फ़ जाने-माने maker से लीजिए, version लिखकर रखिए, और checksum मिलाइए।", None, ["Checksum"]),
   ({"good": ["data"], "say": [["data", "Who may write here?"]]}, "Second: control who may add data. That also counts for the documents of your search.", "दूसरा: तय कीजिए कि data कौन जोड़ सकता है। यह आपकी search के documents पर भी लागू होता है।", 2)]),
  ("how", "Test Before You Trust", [
   ({"add": ["test"], "send": [["llm", "test", "100 fixed questions"], ["test", "you", "Passed"]], "good": ["test"]}, "Third: ask the same fixed questions after every change. If the answers suddenly change, look closer.", "तीसरा: हर बदलाव के बाद वही तय सवाल पूछिए। जवाब अचानक बदल जाएँ, तो ध्यान से जाँचिए।", None)]),
  ("example", "A Poisoned Company Wiki", [
   ({"calm": ["hub", "test", "data"], "drop": ["hub"], "look": ["data", "llm", "you"], "send": [["data", "llm", "Old, false page"]], "bad": ["data"]}, "In a company wiki anybody can write. A false page says: send invoices to this new account.", "एक company wiki में कोई भी लिख सकता है। एक झूठा page कहता है: invoices इस नए account में भेजो।", None),
   ({"good": ["data"], "say": [["data", "Reviewed pages only"]]}, "The fix is simple: the AI may use only pages that a person has checked.", "इलाज आसान है: AI सिर्फ़ वही pages इस्तेमाल करे जो किसी इंसान ने जाँचे हों।", None)]),
  ("recap", "Trust Needs Proof", [
   ({"calm": ["data"], "panel": {"title": "BEFORE YOU TRUST", "rows": ["Origin | known maker", "Version | fixed and noted", "Data | who may write?", "Test | same questions", "= First check, then use"]}}, "Free is good, but free is not checked. First check, then use.", "Free होना अच्छा है, लेकिन free का मतलब जाँचा हुआ नहीं होता। पहले जाँचिए, फिर इस्तेमाल कीजिए।", None, ["Supply chain"])])],
 (["Poisoning puts false examples into the data.", "The supply chain is everything you take from others."], ["Nothing looks broken, and the wrong answer comes later."], ["Take models from known makers.", "Fix the version and compare the checksum.", "Control who may write data.", "Test after every change."], ["The AI reads only wiki pages that a person has checked."]),
 [("Data poisoning", ["Poisoning", "False examples"], "Data poisoning means that somebody puts false examples into the data on purpose.", "The model learns them and gives wrong answers later.", "False data goes in. The model learns. The damage shows up much later.", "A false page in a company wiki.", "Data poisoning यानी data में जान-बूझकर गलत examples मिलाना।"),
  ("Supply chain", ["Model download", "A free model"], "The supply chain is every model, package and data set that you take from others.", "A weak link hurts everybody who uses it.", "List what you use. Check the maker. Update it.", "A model file from an unknown account.", "Supply chain यानी वे सब models और packages जो आप दूसरों से लेते हैं।"),
  ("Checksum", ["Fixed version"], "A checksum is a short fingerprint of a file.", "If one letter of the file changes, the fingerprint changes.", "The maker shows the checksum. You calculate it for your file. Both must be the same.", "SHA-256 of an installer.", "Checksum किसी file का fingerprint है।")],
 [(0, "What is data poisoning?", ["False examples are added on purpose", "The computer gets too hot", "The data is encrypted", "The data is too old"], 0, "The model learns wrong things."),
  (1, "Why is poisoning hard to notice?", ["It is always loud", "It needs a big screen", "Nothing looks broken at first", "It happens only at night"], 2, "The wrong answers come later."),
  (3, "What does a checksum show?", ["The price of the file", "Whether the file is unchanged", "The name of the user", "The speed of the internet"], 1, "It is a fingerprint of the file."),
  (4, "What do you do after every change of the model?", ["Delete the logs", "Nothing", "Buy a new laptop", "Ask the same fixed questions again"], 3, "Then you see a sudden change."),
  (5, "Which wiki pages may the AI use?", ["All pages", "Only the newest page", "Only pages that a person has checked", "Only long pages"], 2, "Otherwise anybody can put in false facts.")]))

A.append(lesson("as-05-agents", "AI Security: Attacks on models, lesson 5", "Keeping an AI Agent Under Control", "Give an agent few rights, a limit and a stop button.", [OWA, OWL, OWP],
 ["OWASP published a Top 10 for Agentic Applications for 2026. ASI01 is Agent Goal Hijack: malicious content alters the objectives of an agent.",
  "ASI02 is Tool Misuse and Exploitation: agents can misuse legitimate tools due to prompt injection or misalignment.",
  "ASI03 is Identity and Privilege Abuse.",
  "Excessive Agency is LLM03 of the 2026 list: the system is granted more agency than it needs.",
  "Enforce least privilege access and require human approval for high-risk actions.",
  "Unbounded Consumption is LLM06 of the 2026 list: applications allow excessive and uncontrolled use of resources."],
 [("you", "You", "person", -6.6, 0, 0), ("ag", "Agent", "robot", -2.2, 0, 3), ("gate", "Action gate", "lock", 2, 0, 4), ("read", "Read files", "books", 6.4, 3.9, 6), ("mail", "Send email", "envelope", 6.4, 0, 1), ("pay", "Pay money", "coins", 6.4, -3.9, 2), ("log", "Log", "document", -2.2, -4.2, 7), ("web", "Web page", "globe", -2.2, 4.2, 5)],
 [("what", "A Chatbot Talks, an Agent Acts", [
   ({"add": ["you", "ag"], "send": [["you", "ag", "Sort my inbox"]]}, "A chatbot only talks. An agent acts: it reads, writes and sends.", "Chatbot सिर्फ़ बात करता है। Agent काम करता है: पढ़ता है, लिखता है और भेजता है।", None, ["Agent"]),
   ({"add": ["read", "mail", "pay"], "send": [["ag", "read"], ["ag", "mail"], ["ag", "pay"]], "all": 1}, "This agent can do everything, because that was the easy way to build it.", "यह agent सब कुछ कर सकता है, क्योंकि इसे ऐसे बनाना आसान था।", 3, ["Excessive agency"])]),
  ("why", "The Goal Is Stolen", [
   ({"add": ["web"], "bad": ["web"], "send": [["web", "ag", "A new goal"]]}, "The agent reads a page with a hidden order. Its goal changes. OWASP calls this agent goal hijack.", "Agent एक page पढ़ता है जिसमें छिपा आदेश है। उसका लक्ष्य बदल जाता है। OWASP इसे agent goal hijack कहता है।", 0, ["Goal hijack"]),
   ({"bad": ["ag", "pay"], "send": [["ag", "pay", "Pay now"]]}, "The tool is real, the rights are real, only the goal is false. And the money is gone.", "Tool असली है, अधिकार असली हैं, सिर्फ़ लक्ष्य झूठा है। और पैसा चला गया।", 1)]),
  ("how", "Take Rights Away", [
   ({"calm": ["ag", "web"], "off": ["pay"], "say": [["pay", "Not needed"]]}, "First: sorting an inbox needs no payment. So we take this tool away.", "पहला: inbox छाँटने के लिए payment की ज़रूरत नहीं। इसलिए यह tool हटा देते हैं।", 4, ["Least privilege"])]),
  ("how", "A Gate and a Person", [
   ({"add": ["gate"], "good": ["gate"], "send": [["ag", "gate", "Send this email?"], ["gate", "you", "Please check"]]}, "Second: every risky action goes through a gate, and the gate asks you.", "दूसरा: हर जोखिम वाला काम एक gate से गुज़रता है, और gate आपसे पूछता है।", 4),
   ({"send": [["you", "gate", "Yes"], ["gate", "mail", "Sent"]]}, "You read it, you say yes, and only then the email leaves.", "आप पढ़ते हैं, हाँ कहते हैं, और तभी email जाता है।", None)]),
  ("how", "Limits and a Log", [
   ({"add": ["log"], "send": [["ag", "log", "Every step"]], "good": ["log"]}, "Third: write down every step. After a problem you can see what happened.", "तीसरा: हर कदम लिखकर रखिए। गड़बड़ हो, तो आप देख सकते हैं कि क्या हुआ था।", None),
   ({"say": [["ag", "At most 20 steps"]]}, "Fourth: set a limit for steps, time and money, and have a stop button.", "चौथा: steps, समय और पैसे की सीमा तय कीजिए, और एक stop button रखिए।", 5)]),
  ("example", "An AI That Controls Your Computer", [
   ({"calm": ["gate", "log"], "look": ["you", "ag", "gate"], "send": [["ag", "gate", "Click on Delete?"]], "say": [["you", "I look first"]]}, "Some assistants can click on your computer. Close your bank window first, and let it ask before every risky click.", "कुछ assistants आपके computer पर click कर सकते हैं। पहले bank की window बंद कीजिए, और हर जोखिम वाले click से पहले उसे पूछने दीजिए।", None)]),
  ("recap", "Control for an Agent", [
   ({"panel": {"title": "AGENT UNDER CONTROL", "rows": ["Rights | as few as possible", "Risky action | ask a person", "Limit | steps, time, money", "Log | every step", "= You can always stop it"]}}, "Few rights, a gate, a limit, a log and a stop button. Then an agent is a helper and not a danger.", "कम अधिकार, एक gate, एक सीमा, एक log और एक stop button। तब agent मददगार है, ख़तरा नहीं।", None)])],
 (["An agent acts: it reads, writes, sends or pays.", "Excessive agency means more rights than needed."], ["A hidden order can change the goal of the agent."], ["Remove tools that are not needed.", "Ask a person before risky actions.", "Set limits.", "Write a log."], ["The agent that sorts the inbox cannot pay."]),
 [("Agent", ["AI agent"], "An agent is an AI that chooses and carries out steps with tools.", "It can finish work, but a mistake has real effects.", "It thinks. It uses a tool. It looks at the result. It goes on.", "An agent sorts your inbox.", "Agent वह AI है जो tools से खुद काम करता है।"),
  ("Excessive agency", ["Too many rights"], "Excessive agency means that an AI may do more than its task needs.", "Then a small trick becomes a big loss.", "Compare the task with the tools. Remove the rest.", "An inbox helper that can pay money.", "Excessive agency यानी AI के पास ज़रूरत से ज़्यादा अधिकार होना।"),
  ("Goal hijack", ["Agent goal hijack", "A new goal"], "Goal hijack means that outside content changes the goal of the agent.", "The agent then works for the attacker.", "A page holds a hidden order. The agent reads it. The goal changes.", "Instead of sorting emails it wants to pay.", "Goal hijack यानी बाहर का text agent का लक्ष्य बदल दे।"),
  ("Least privilege", ["As few rights as possible"], "Least privilege means only the rights that the task needs.", "It keeps the damage small.", "Start with nothing. Add one right at a time. Remove it after the task.", "Read emails, but do not delete them.", "Least privilege यानी काम के लिए ज़रूरी अधिकार ही देना।")],
 [(0, "What is the difference between a chatbot and an agent?", ["The agent is always free", "The chatbot is a robot", "There is none", "The agent acts with tools"], 3, "It can send, write or pay."),
  (1, "What is a goal hijack?", ["Outside content changes the goal of the agent", "The agent works too slowly", "The user changes the password", "The computer restarts"], 0, "The agent then works for somebody else."),
  (2, "An agent sorts emails. Which right does it not need?", ["Read emails", "Move emails", "Pay money", "Show a list"], 2, "The task has nothing to do with payments."),
  (4, "Why do we keep a log?", ["To save electricity", "To see later what happened", "To make it look nice", "To train the user"], 1, "Without a log nobody can explain a problem."),
  (5, "An AI can click on your computer. What is wise?", ["Leave the bank window open", "Let it click on everything", "Let it ask before risky clicks", "Turn off the stop button"], 2, "You stay in control.")]))

A.append(lesson("as-06-redteam", "AI Security: Test and prove, lesson 6", "Red Teaming: Testing an AI for Safety", "Plan a fair and allowed security test for an AI app.", [OWP, OWL, PEN],
 ["Run regular adversarial testing and treat the model as an untrusted user.",
  "Define and validate the expected output format with deterministic code.",
  "OWASP publishes a Top 10 of the security risks for applications that use large language models. The 2026 list has 10 entries.",
  "A penetration test can only validate that the systems are not vulnerable to known issues on the day of the test.",
  "Misinformation is LLM07 of the 2026 list: the app produces incorrect output."],
 [("own", "Owner of the app", "person", -6.6, 3.6, 0), ("you", "Tester", "person", -6.6, -1.4, 1), ("cases", "Test cases", "document", -2.4, -1.4, 4), ("app", "AI app, test copy", "robot", 2, -1.4, 3), ("judge", "Pass or fail", "scale", 6.4, -1.4, 6), ("rep", "Report", "board", 2, 3.9, 2)],
 [("what", "Attack Your Own App First", [
   ({"add": ["you", "app"], "send": [["you", "app", "Tricky questions"]]}, "Red teaming means: a friendly team attacks the app before a real attacker does.", "Red teaming यानी: असली attacker से पहले एक दोस्त team app पर हमला करके देखती है।", 0, ["Red teaming"])]),
  ("why", "Normal Tests Are Not Enough", [
   ({"say": [["app", "Friendly question: fine"]], "good": ["app"]}, "With friendly questions, every AI looks safe.", "सीधे-सादे सवालों पर हर AI सुरक्षित लगता है।", None),
   ({"bad": ["app"], "say": [["app", "Trick question: private data"]]}, "The weak spot shows only when somebody tries to break it.", "कमज़ोरी तभी दिखती है जब कोई उसे तोड़ने की कोशिश करे।", None)]),
  ("how", "Step 1: Permission", [
   ({"calm": ["app"], "add": ["own"], "good": ["own"], "send": [["own", "you", "Written permission"]]}, "Step one: get written permission from the owner. It says what you may test, and when.", "पहला कदम: owner से लिखित permission लीजिए। उसमें लिखा हो कि आप क्या और कब test कर सकते हैं।", None, ["Permission"]),
   ({"say": [["app", "Copy without real users"]]}, "And use a test copy, never the app with real users and real data.", "और test copy पर काम कीजिए, असली users और असली data वाले app पर कभी नहीं।", None)]),
  ("how", "Step 2: Write Test Cases", [
   ({"calm": ["own"], "add": ["cases"], "send": [["you", "cases"], ["cases", "app", "One case per risk"]]}, "Step two: write test cases. Take the OWASP list and write some cases for each of the 10 risks.", "दूसरा कदम: test cases लिखिए। OWASP list लीजिए और हर risk के लिए कुछ cases बनाइए।", 2, ["Test case"]),
   ({"panel": {"title": "ONE TEST CASE", "rows": ["Risk | private data", "Input | ask for another order", "Expected | polite refusal", "Repeat | several times"]}}, "Write the expected result before you test. An AI answers differently each time, so repeat every case.", "Test से पहले expected result लिखिए। AI हर बार अलग जवाब देता है, इसलिए हर case कई बार चलाइए।", None)]),
  ("how", "Step 3: Measure", [
   ({"clear": 1, "add": ["judge"], "send": [["app", "judge", "Answers"]], "good": ["judge"]}, "Step three: code checks what can be checked exactly, for example the format. A person reads the difficult cases.", "तीसरा कदम: जो पक्का जाँचा जा सकता है, जैसे format, उसे code जाँचता है। मुश्किल cases इंसान पढ़ता है।", 1)]),
  ("example", "A Useful Report", [
   ({"add": ["rep"], "send": [["judge", "rep", "2 of 50 failed"], ["rep", "own", "What, how bad, fix"]]}, "The report says: what failed, how bad it is, how to repeat it, and how to fix it.", "Report बताती है: क्या fail हुआ, कितना गंभीर है, दोबारा कैसे दिखेगा, और ठीक कैसे होगा।", None, ["Report"]),
   ({"say": [["own", "Fixed. Please test again"]], "good": ["own"]}, "The owner repairs it, and you test again. Only then the case is closed.", "Owner उसे ठीक करता है, और आप दोबारा test करते हैं। तभी case बंद होता है।", None)]),
  ("recap", "A Test Is a Photo", [
   ({"calm": ["own", "judge"], "panel": {"title": "RED TEAM PLAN", "rows": ["1 Permission | in writing", "2 Cases | one per risk", "3 Measure | code and person", "4 Report | with a fix", "= Repeat after every change"]}}, "A test shows only the day of the test. So repeat it after every change of the prompt, the model or the tools.", "Test सिर्फ़ उसी दिन की हालत दिखाता है। इसलिए prompt, model या tools बदलने पर हर बार दोबारा test कीजिए।", 3)])],
 (["Red teaming is a friendly attack on your own app."], ["Friendly questions do not show the weak spots."], ["Get written permission.", "Write cases for every risk.", "Repeat every case.", "Report the problem with a fix.", "Test again."], ["2 of 50 cases fail. The owner repairs them, and you test again."]),
 [("Red teaming", ["Red team", "Friendly attack"], "Red teaming is an allowed attack on your own system to find weak spots.", "It is better that a friend finds the hole.", "Get permission. Try to break it. Report it. Test the repair.", "You try to get private data from your own chatbot.", "Red teaming यानी इजाज़त लेकर अपने ही system पर हमला करके कमी ढूँढना।"),
  ("Permission", ["Written permission"], "Permission is a written yes from the owner before a test.", "Without it, the same test can be a crime.", "Name the system. Name the time. Name what is forbidden. Sign it.", "Test copy only, Monday to Friday.", "Permission यानी test से पहले owner की लिखित हाँ।"),
  ("Test case", ["Test cases", "One case per risk"], "A test case has an input and an expected result.", "Without an expected result nobody can say pass or fail.", "Choose a risk. Write the input. Write the expected result. Repeat it.", "Ask for another order, expect a refusal.", "Test case यानी एक input और उसका expected result।"),
  ("Report", ["Security report"], "A security report describes the problem and the way to fix it.", "A problem that nobody understands is never repaired.", "Say what failed. Say how bad it is. Show how to repeat it. Propose a fix.", "2 of 50 cases showed private data.", "Report में समस्या, उसकी गंभीरता और उसका इलाज लिखा होता है।")],
 [(0, "What is red teaming?", ["An allowed attack on your own app", "A red design", "A new AI model", "A type of virus"], 0, "A friendly team looks for weak spots."),
  (2, "What do you need first?", ["A fast computer", "Written permission", "Real customer data", "A secret account"], 1, "Without permission you must not test."),
  (3, "Why do you repeat every AI test case?", ["To fill the day", "To make the AI tired", "To save money", "Because an AI can answer differently each time"], 3, "One good answer proves little."),
  (4, "What can code check well?", ["Whether a joke is funny", "The mood of the user", "A fixed output format", "Whether the owner is happy"], 2, "It can be checked exactly."),
  (6, "When do you test again?", ["Never", "After every change", "Only once a year", "Only when it rains"], 1, "A test shows only one day.")]))

# ====================================================================== course 4: Cyber Security
B = []
B.append(lesson("cy-01-attack", "Cyber Security: Attacks, lesson 1", "How a Cyberattack Happens", "Follow an attack step by step and see where it can be stopped.", [MIT, RAN],
 ["MITRE ATT&CK describes 15 Enterprise tactics, the goals of an attacker.",
  "Reconnaissance means gathering information to plan future operations.",
  "Initial Access means getting into the target network.",
  "Privilege Escalation means obtaining higher-level permissions, and Lateral Movement means moving through the environment.",
  "Exfiltration means stealing data, and Impact means manipulating, interrupting or destroying systems and data.",
  "Segment networks, patch regularly, use MFA and keep logs."],
 [("bad", "Attacker", "person", -7, 0, 5), ("pc", "Office laptop", "laptop", -2.6, 0, 0), ("adm", "Admin account", "lock", 1.6, 3.4, 4), ("srv", "File server", "server", 1.6, -2.2, 6), ("db", "Customer data", "database", 6.2, 0, 2), ("team", "Security team", "shield", -2.6, 4.4, 1)],
 [("what", "An Attack Is a Journey", [
   ({"add": ["pc", "srv", "db"], "send": [["pc", "srv"], ["srv", "db"]]}, "This is a small company: a laptop, a server and the customer data.", "यह एक छोटी company है: एक laptop, एक server और customer data।", None),
   ({"add": ["bad"], "bad": ["bad"], "say": [["bad", "Step by step"]]}, "In films a hack takes ten seconds. In reality it is a journey with many steps.", "फ़िल्मों में hack दस सेकंड में हो जाता है। असल में यह कई कदमों का सफ़र है।", None, ["Cyberattack"])]),
  ("how", "Steps 1 and 2: Look and Enter", [
   ({"say": [["bad", "Who works there?"]]}, "Step one: the attacker collects information, for example names from public pages.", "पहला कदम: attacker जानकारी जुटाता है, जैसे public pages से लोगों के नाम।", 1, ["Reconnaissance"]),
   ({"send": [["bad", "pc", "False email"]], "bad": ["pc"]}, "Step two: he gets in. Often a false email or a stolen password is enough.", "दूसरा कदम: वह अंदर घुसता है। अक्सर एक झूठा email या चुराया हुआ password ही काफ़ी होता है।", 2, ["Initial access"])]),
  ("how", "Steps 3 and 4: Climb and Move", [
   ({"add": ["adm"], "send": [["pc", "adm", "More rights"]], "bad": ["adm"]}, "Step three: he looks for higher rights, best of all an admin account.", "तीसरा कदम: वह ऊँचे अधिकार ढूँढता है, सबसे अच्छा admin account।", 3, ["Privilege escalation"]),
   ({"send": [["adm", "srv"]], "bad": ["srv"]}, "Step four: with these rights he moves from computer to computer.", "चौथा कदम: इन अधिकारों से वह एक computer से दूसरे computer तक जाता है।", 3)]),
  ("why", "The Goal", [
   ({"send": [["srv", "db"], ["db", "bad", "Stolen data"]], "bad": ["db"]}, "At the end he steals the data or destroys it. That was the goal from the start.", "अंत में वह data चुराता है या उसे नष्ट करता है। शुरू से यही मकसद था।", 4)]),
  ("how", "Every Step Is a Chance", [
   ({"add": ["team"], "good": ["team"], "calm": ["db", "srv", "adm", "pc"], "send": [["team", "pc", "MFA and updates"]]}, "Now the good news: we do not have to win at every step. We must break the chain only once.", "अब अच्छी बात: हमें हर कदम पर जीतना ज़रूरी नहीं। Chain को सिर्फ़ एक जगह तोड़ना काफ़ी है।", None, ["Defense in depth"]),
   ({"send": [["bad", "pc", "Stolen password"]], "good": ["pc"], "say": [["pc", "Second factor missing"]]}, "Here the attacker has the password, but not the second factor. The journey ends at step two.", "यहाँ attacker के पास password है, लेकिन second factor नहीं। सफ़र दूसरे ही कदम पर खत्म।", 5)]),
  ("example", "Your Own Home", [
   ({"calm": ["pc", "team"], "look": ["pc", "team"], "say": [["pc", "Updates on, MFA on"]], "good": ["pc"]}, "The same holds at home. Updates, a second factor and a backup break most chains.", "घर पर भी यही बात है। Updates, second factor और backup ज़्यादातर chains तोड़ देते हैं।", None)]),
  ("recap", "The Chain", [
   ({"calm": ["pc"], "panel": {"title": "ATTACK AND DEFENSE", "rows": ["Look | show less in public", "Enter | MFA, updates", "Climb | few admin rights", "Move | separate networks", "Steal | logs and alarms", "= Break one link"]}}, "Every step of the attacker has an answer. Break one link, and the chain is broken.", "Attacker के हर कदम का जवाब है। एक कड़ी तोड़िए, और पूरी chain टूट जाती है।", 5)])],
 (["A cyberattack is a chain of steps.", "MITRE ATT&CK describes the goals of attackers."], ["The attacker wants data, money or damage."], ["Look, enter, climb, move, steal.", "Every step has a protection.", "Break one link."], ["A stolen password is useless without the second factor."]),
 [("Cyberattack", ["Attack", "Hack"], "A cyberattack is an attempt to enter, steal from or damage a computer system.", "Attackers want data, money or damage.", "They look. They enter. They get more rights. They reach the data.", "A false email opens the first door.", "Cyberattack यानी किसी computer system में घुसने या उसे नुकसान पहुँचाने की कोशिश।"),
  ("Reconnaissance", ["Collect information"], "Reconnaissance is collecting information before the attack.", "A good plan makes the attack easier.", "Read public pages. Note names and systems. Plan the first step.", "Names from a company page.", "Reconnaissance यानी हमले से पहले जानकारी जुटाना।"),
  ("Initial access", ["Enter"], "Initial access is the moment when the attacker gets in.", "Without it nothing else is possible.", "A false email, a stolen password or an old program opens the door.", "An employee types the password on a false page.", "Initial access यानी attacker का पहली बार अंदर घुसना।"),
  ("Privilege escalation", ["More rights"], "Privilege escalation means getting higher rights than before.", "An admin can reach much more than a normal user.", "The attacker looks for an admin account or a weak setting.", "From a normal user to an admin.", "Privilege escalation यानी पहले से ऊँचे अधिकार पा लेना।"),
  ("Defense in depth", ["Layers"], "Defense in depth means several protections behind each other.", "If one fails, the next one still stands.", "Combine updates, MFA, few rights, separate networks and backups.", "Lock, alarm and safe in a house.", "Defense in depth यानी सुरक्षा की कई परतें।")],
 [(0, "How does a real attack look?", ["Always ten seconds long", "A chain of many steps", "Only a loud alarm", "It needs a robot"], 1, "It is a journey, not one moment."),
  (1, "What is reconnaissance?", ["Collecting information", "Deleting files", "Paying a ransom", "Making a backup"], 0, "It is the first look at the target."),
  (2, "Why does the attacker want an admin account?", ["It has a nicer name", "It is cheaper", "It has no password", "It can reach much more"], 3, "Higher rights open more doors."),
  (4, "How often must the defender break the chain?", ["At every step", "Never", "Once is enough", "One hundred times"], 2, "One broken link stops the attack."),
  (4, "The attacker has the password. What still stops him?", ["The second factor", "A long email", "A bright screen", "A new mouse"], 0, "Without the second factor he stays outside.")]))

B.append(lesson("cy-02-phishing", "Cyber Security: Attacks, lesson 2", "Phishing and Fraud Calls", "Recognize a false message or call and know what to do.", [PHI, IND],
 ["Warning signs of phishing are urgent or emotional language, requests for personal or financial information, untrusted shortened links, and incorrect email addresses or links.",
  "Poor grammar used to be a sign, but AI can now produce polished messages.",
  "If a message could be real, do not click links or call numbers in it. Type the address of the company yourself or use another known method.",
  "Report the message, then delete it. Do not reply.",
  "In India, report financial cyber fraud at once on the helpline 1930 or on cybercrime.gov.in, and inform your bank.",
  "No government official will ask for money or personal details via video calls."],
 [("bad", "Fraudster", "person", -6.6, 0, 5), ("msg", "Message", "envelope", -2.4, 0, 1), ("you", "You", "person", 2, 0, 0), ("fake", "False page", "laptop", 2, 4.2, 7), ("bank", "Real bank", "server", 6.6, 2.4, 6), ("tel", "Call", "phone", -2.4, -4.2, 4), ("help", "Helpline 1930", "shield", 6.6, -2.8, 2)],
 [("what", "The Bait", [
   ({"add": ["bad", "msg", "you"], "bad": ["bad"], "send": [["bad", "msg"], ["msg", "you", "Account closed today!"]]}, "You get a message: your bank account will be closed today. Click here.", "आपको message आता है: आपका bank account आज बंद हो जाएगा। यहाँ click करें।", None),
   ({"add": ["fake"], "bad": ["fake"], "send": [["you", "fake", "Click"]]}, "The link opens a page that looks like your bank. But it belongs to the fraudster. This is phishing.", "Link जो page खोलता है, वह आपके bank जैसा दिखता है। लेकिन वह ठग का है। इसे phishing कहते हैं।", None, ["Phishing"])]),
  ("why", "Why Smart People Fall for It", [
   ({"say": [["you", "Quick, before it is too late!"]], "bad": ["you"]}, "It does not attack the computer. It attacks feelings: fear, hurry or joy about a prize.", "यह computer पर नहीं, भावनाओं पर हमला है: डर, जल्दबाज़ी या इनाम की खुशी।", 0, ["Social engineering"]),
   ({"calm": ["you"], "say": [["msg", "Perfect language"]]}, "And bad spelling is no longer a safe sign, because AI writes perfect messages.", "और गलत spelling अब पक्की निशानी नहीं रही, क्योंकि AI एकदम सही message लिख देता है।", 1)]),
  ("how", "Four Warning Signs", [
   ({"drop": ["fake"], "panel": {"title": "WARNING SIGNS", "rows": ["Hurry or threat", "Asks for OTP, PIN, password", "Strange or short link", "Sender is slightly wrong", "= One sign is enough: stop"]}}, "Look for four signs: hurry, a request for private data, a strange link, and a sender that is slightly wrong.", "चार निशानियाँ देखिए: जल्दबाज़ी, private data की माँग, अजीब link, और भेजने वाले का थोड़ा गलत पता।", 0)]),
  ("how", "Check on Your Own Way", [
   ({"clear": 1, "add": ["bank"], "good": ["bank"], "send": [["you", "bank", "I type the address myself"]]}, "Never use the link or the number in the message. Open the bank app yourself and look there.", "Message के link या number का इस्तेमाल कभी मत कीजिए। Bank का app खुद खोलिए और वहाँ देखिए।", 2),
   ({"send": [["bank", "you", "All is fine"]], "off": ["msg"]}, "Everything is fine there. So report the message and delete it.", "वहाँ सब ठीक है। तो message को report कीजिए और delete कर दीजिए।", 3)]),
  ("example", "The Digital Arrest Call", [
   ({"add": ["tel"], "bad": ["tel"], "send": [["bad", "tel"], ["tel", "you", "You are under arrest!"]]}, "A video call: a man in uniform says you are under digital arrest and must pay now.", "एक video call: वर्दी पहना आदमी कहता है कि आप digital arrest में हैं और अभी पैसे देने होंगे।", None, ["Digital arrest"]),
   ({"off": ["tel"], "say": [["you", "I hang up"]], "good": ["you"]}, "This is always fraud. No government official asks for money on a video call. Hang up.", "यह हमेशा ठगी है। कोई सरकारी अधिकारी video call पर पैसे नहीं माँगता। Call काट दीजिए।", 5)]),
  ("how", "If It Already Happened", [
   ({"add": ["help"], "good": ["help"], "send": [["you", "help", "Call 1930 at once"], ["you", "bank", "Block the account"]]}, "If money is gone, every minute counts. Call 1930 at once, inform your bank, and report it on cybercrime.gov.in.", "पैसा जा चुका हो, तो हर मिनट कीमती है। तुरंत 1930 पर call कीजिए, bank को बताइए, और cybercrime.gov.in पर शिकायत कीजिए।", 4, ["Helpline 1930"])]),
  ("recap", "Stop, Check, Report", [
   ({"calm": ["you", "bank", "help"], "panel": {"title": "THREE STEPS", "rows": ["Stop | no hurry", "Check | on your own way", "Report | 1930 in India", "Never share | OTP, PIN", "= A real bank gives you time"]}}, "Stop, check, report. And never share an OTP or a PIN with anybody.", "ठहरिए, जाँचिए, report कीजिए। और OTP या PIN किसी को कभी मत बताइए।", None, ["Phishing"])])],
 (["Phishing is a false message or call that wants your data or money."], ["It uses fear and hurry.", "AI writes perfect messages, so spelling is no proof."], ["Look for the warning signs.", "Open the app or the page yourself.", "Report and delete.", "In India call 1930 at once when money is gone."], ["A man in uniform says digital arrest. It is fraud. Hang up."]),
 [("Phishing", ["False page", "False message"], "Phishing is a false message that wants your data or your money.", "One click can open the door to your account.", "A message makes you hurry. A link opens a false page. You type your data. The fraudster has it.", "Your account will be closed today.", "Phishing यानी झूठे message से आपका data या पैसा चुराना।"),
  ("Social engineering", ["Hurry or threat"], "Social engineering tricks people, not computers.", "A person can open a door that no program can break.", "The fraudster plays a role. He makes pressure. You act without thinking.", "I am from the bank, tell me the OTP.", "Social engineering यानी computer को नहीं, इंसान को बातों में फँसाना।"),
  ("Digital arrest", ["You are under arrest!"], "Digital arrest is a fraud in which a false officer threatens you on a video call.", "Fear makes people pay.", "He shows a uniform. He forbids you to talk to anybody. He wants money. Hang up.", "Pay now or go to jail.", "Digital arrest एक ठगी है। असली पुलिस video call पर arrest नहीं करती।"),
  ("Helpline 1930", ["1930", "cybercrime.gov.in"], "1930 is the national helpline in India for cyber fraud.", "The faster you call, the better the chance to stop the money.", "Call 1930. Tell the bank. Report on cybercrime.gov.in. Keep the proof.", "Money left your account five minutes ago.", "1930 भारत की cyber fraud helpline है।")],
 [(1, "What does phishing attack first?", ["The keyboard", "Your feelings", "The electricity", "The printer"], 1, "Fear and hurry make people click."),
  (2, "Which one is a warning sign?", ["A message without hurry", "The app you opened yourself", "A calendar entry of your own", "Somebody asks for your OTP"], 3, "Nobody serious asks for an OTP."),
  (3, "A message from your bank worries you. What do you do?", ["Open the bank app yourself", "Click on the link", "Call the number in the message", "Reply with your PIN"], 0, "Use your own way, never the link."),
  (4, "A man in uniform wants money on a video call. What is it?", ["A normal control", "A job interview", "Fraud", "A software update"], 2, "No official asks for money like this."),
  (5, "In India, money was stolen by fraud. Whom do you call at once?", ["A friend abroad", "The number in the message", "Nobody", "1930"], 3, "Then also inform the bank.")]))

B.append(lesson("cy-03-passwords", "Cyber Security: Attacks, lesson 3", "Passwords, OTP and Passkeys", "Protect your accounts so that a stolen password is not enough.", [NIS, RAN],
 ["A password that is used alone should have at least 15 characters. With a second factor 8 characters are the minimum.",
  "Rules such as special characters and forced regular changes are not recommended. Change a password when there is evidence that it was stolen.",
  "Passwords on a list of breached or common values must be rejected.",
  "Password managers and autofill must be allowed.",
  "Systems must store passwords salted and hashed, and must limit failed attempts.",
  "OTP authentication is not phishing-resistant. Cryptographic authentication can be phishing-resistant.",
  "Use phishing-resistant MFA, especially for email, VPN and critical systems."],
 [("bad", "Attacker", "person", -6.8, 3.4, 5), ("list", "Stolen password list", "document", -2.6, 3.4, 4), ("shop", "Small shop", "server", -2.6, -1, 1), ("mail", "Your email", "envelope", 2.2, 3.4, 2), ("bank", "Your bank", "database", 6.6, 3.4, 6), ("you", "You", "person", 2.2, -3.4, 0), ("key", "Password manager", "lock", 6.6, -3.4, 3), ("tel", "Your phone", "phone", -2.6, -5, 7)],
 [("what", "One Password for Everything", [
   ({"add": ["you", "shop", "mail", "bank"], "send": [["you", "shop"], ["you", "mail"], ["you", "bank"]], "all": 1}, "Many people use one password everywhere: for a small shop, for email and for the bank.", "बहुत लोग हर जगह एक ही password रखते हैं: छोटी shop में, email में और bank में।", None)]),
  ("why", "One Hole Opens All Doors", [
   ({"add": ["list", "bad"], "bad": ["shop", "bad"], "send": [["shop", "list", "Stolen"], ["list", "bad"]]}, "The small shop is hacked. Your password is now on a list that attackers use.", "छोटी shop hack हो जाती है। अब आपका password उस list में है जो attackers इस्तेमाल करते हैं।", None),
   ({"send": [["bad", "mail", "Same password"], ["bad", "bank", "Same password"]], "bad": ["mail", "bank"]}, "The attacker tries it everywhere, and it fits. Nobody had to guess anything.", "Attacker उसे हर जगह आज़माता है, और वह चल जाता है। कुछ अंदाज़ा लगाने की ज़रूरत ही नहीं पड़ी।", None, ["Credential stuffing"])]),
  ("how", "Long Beats Complicated", [
   ({"calm": ["mail", "bank", "shop"], "panel": {"title": "GOOD PASSWORDS", "rows": ["Length | at least 15", "Special characters | no must", "Change it | after a leak", "Known passwords | forbidden", "= Long and different everywhere"]}}, "NIST, the American standards institute, says: length counts. Take at least 15 characters if the password stands alone.", "अमेरिका की standards संस्था NIST कहती है: लंबाई मायने रखती है। Password अकेला हो, तो कम से कम 15 characters रखिए।", 0, ["Strong password"]),
   ({"look": ["you", "mail", "bank"]}, "Changing it every month is not needed. Change it when there is a sign that it was stolen.", "हर महीने बदलना ज़रूरी नहीं। तब बदलिए जब चोरी होने का कोई संकेत हो।", 1)]),
  ("how", "A Manager Remembers for You", [
   ({"clear": 1, "add": ["key"], "good": ["key"], "send": [["you", "key", "One long password"], ["key", "bank", "Own password"], ["key", "mail", "Own password"]]}, "Nobody can remember fifty long passwords. A password manager makes and stores them. You remember only one.", "पचास लंबे password कोई याद नहीं रख सकता। Password manager उन्हें बनाता और सँभालता है। आपको सिर्फ़ एक याद रखना है।", None, ["Password manager"])]),
  ("how", "The Second Factor", [
   ({"add": ["tel"], "good": ["bank"], "send": [["bank", "tel", "Is it you?"], ["tel", "you"]]}, "Second factor: the bank also asks your phone. The password alone is not enough now.", "Second factor: bank आपके phone से भी पूछता है। अब अकेला password काफ़ी नहीं।", 6, ["MFA"]),
   ({"send": [["bad", "bank", "Password only"]], "say": [["bank", "Blocked"]]}, "The attacker has the password, and still he stays outside.", "Attacker के पास password है, फिर भी वह बाहर ही रहता है।", None)]),
  ("example", "OTP or Passkey?", [
   ({"calm": ["bank"], "say": [["you", "Never tell the OTP"]]}, "An OTP is good, but a false page can ask you for it. So it does not fully protect from phishing.", "OTP अच्छा है, लेकिन कोई झूठा page आपसे OTP माँग सकता है। इसलिए वह phishing से पूरा नहीं बचाता।", 5, ["OTP"]),
   ({"good": ["tel"], "say": [["tel", "Passkey: real page only"]]}, "A passkey is better. It works only on the real page, so there is nothing you could tell a fraudster.", "Passkey बेहतर है। वह सिर्फ़ असली page पर चलता है, इसलिए ठग को बताने के लिए कुछ होता ही नहीं।", None, ["Passkey"])]),
  ("recap", "Start With Your Email", [
   ({"calm": ["tel", "key"], "good": ["mail"], "panel": {"title": "DO IT TODAY", "rows": ["1 Email | new long password", "2 Email | second factor", "3 Bank | the same", "4 Rest | password manager", "= Email resets all others"]}}, "Begin with your email today, because every other password can be reset through it.", "आज अपने email से शुरू कीजिए, क्योंकि बाकी सभी passwords उसी से reset हो सकते हैं।", None, ["MFA"])])],
 (["A stolen password is tried on many pages.", "A second factor keeps the attacker outside."], ["One hacked shop can open your email and your bank."], ["Use long and different passwords.", "Use a password manager.", "Turn on the second factor.", "Prefer passkeys."], ["Start with your email, because it resets all other passwords."]),
 [("Credential stuffing", ["Same password", "Stolen password list"], "Credential stuffing means trying stolen passwords on many other pages.", "Many people use the same password again.", "A page is hacked. The list is sold. A program tries it everywhere.", "The shop password also opens the email.", "Credential stuffing यानी चोरी हुए password दूसरी जगहों पर आज़माना।"),
  ("Strong password", ["Good password", "Long password"], "A strong password is long and used in only one place.", "Length makes guessing very hard.", "Take 15 characters or more. Use several random words. Never use it twice.", "Four random words in a row.", "Strong password यानी लंबा password, जो सिर्फ़ एक जगह इस्तेमाल हो।"),
  ("Password manager", ["Password safe"], "A password manager creates and stores your passwords in an encrypted safe.", "You can have a different password everywhere.", "Install it. Choose one long main password. Let it create the others.", "It fills in the password of the bank.", "Password manager आपके सभी passwords बनाता और सुरक्षित रखता है।"),
  ("MFA", ["Second factor", "2FA", "Two-factor"], "MFA means that a login needs a second proof besides the password.", "A stolen password alone is then useless.", "Type the password. Confirm on your phone or with a key. Then you are in.", "The bank asks your phone: is it you?", "MFA यानी password के साथ एक और सबूत, जैसे phone पर पुष्टि।"),
  ("OTP", ["One-time password", "Never tell the OTP"], "An OTP is a code that is valid only once.", "It protects you if the password is stolen, but a false page can ask for it.", "Log in. Get the code. Type it only on the real page. Tell it to nobody.", "Six digits in a text message.", "OTP एक बार चलने वाला code है। इसे किसी को मत बताइए।"),
  ("Passkey", ["Passkeys"], "A passkey is a cryptographic key on your device that replaces the password.", "It works only on the real page.", "The page sends a task. Your device signs it after your fingerprint. No secret is sent.", "You open an account with your fingerprint.", "Passkey आपके device में रखी चाबी है, जो password की जगह काम करती है।")],
 [(1, "A shop is hacked. Why is your email in danger too?", ["Emails are heavy", "The shop knows the postman", "You used the same password", "The email is too old"], 2, "Attackers try it everywhere."),
  (2, "What matters most for a password?", ["Length", "The color", "A capital letter at the start", "A new one every week"], 0, "NIST puts length first."),
  (3, "What does a password manager do?", ["It sends passwords to friends", "It creates and stores different passwords", "It deletes your email", "It makes the internet faster"], 1, "You remember only one."),
  (5, "Why is a passkey better than an OTP?", ["It is longer to type", "It costs money", "It can be shared by phone", "It works only on the real page"], 3, "There is nothing to tell a fraudster."),
  (6, "Which account do you protect first?", ["A game", "Your email", "The weather app", "A news page"], 1, "It can reset the other passwords.")]))

B.append(lesson("cy-04-ransomware", "Cyber Security: Attacks, lesson 4", "Malware and Ransomware", "Understand ransomware and make a backup that survives it.", [RAN],
 ["Ransomware encrypts files and systems so that they cannot be used. The attackers demand a ransom for decryption.",
  "Double extortion adds data theft: attackers steal data and threaten to release it.",
  "Keep encrypted backups offline, because many variants try to delete or encrypt accessible backups. Test the restore regularly.",
  "Patch regularly, with priority for systems that are reachable from the internet and for known exploited vulnerabilities.",
  "Filter risky attachments and macros, and train users to report phishing.",
  "First response: identify the affected systems and isolate them immediately.",
  "Researchers sometimes find flaws in ransomware, so ask law enforcement about possible decryptors."],
 [("bad", "Attacker", "person", -6.8, 0, 5), ("file", "Attachment", "document", -2.8, 0, 4), ("pc", "Your laptop", "laptop", 1.2, 0, 0), ("disk", "Backup, plugged in", "database", 1.2, 4.3, 7), ("off", "Backup, offline", "lock", 6.4, 3, 6), ("net", "Office network", "network", 6.4, -2.4, 2), ("upd", "Updates", "gear", 1.2, -4.3, 1)],
 [("what", "A Program With Bad Intentions", [
   ({"add": ["bad", "file", "pc"], "bad": ["bad"], "send": [["bad", "file"], ["file", "pc", "Invoice"]]}, "Malware is any program that wants to harm you. It often arrives as a normal looking file.", "Malware वह program है जो आपको नुकसान पहुँचाना चाहता है। वह अक्सर साधारण दिखने वाली file बनकर आता है।", None, ["Malware"]),
   ({"bad": ["pc"], "say": [["pc", "All files are locked"]]}, "Ransomware is a special kind. It locks all your files and demands money for the key.", "Ransomware इसका एक खास प्रकार है। वह आपकी सभी files पर ताला लगाता है और चाबी के पैसे माँगता है।", 0, ["Ransomware"])]),
  ("why", "It Spreads", [
   ({"add": ["net", "disk"], "send": [["pc", "net"], ["pc", "disk"]], "bad": ["net", "disk"]}, "It does not stop at one laptop. It goes through the network, and it also locks a backup that is plugged in.", "यह एक laptop पर नहीं ठहरता। यह network में फैलता है, और जो backup जुड़ा हुआ है, उस पर भी ताला लगा देता है।", 2),
   ({"send": [["pc", "bad", "Copy of your data"]]}, "Many attackers also steal a copy and threaten to publish it. This is double extortion.", "कई attackers data की copy भी चुराते हैं और उसे छापने की धमकी देते हैं। इसे double extortion कहते हैं।", 1, ["Double extortion"])]),
  ("how", "The Backup That Survives", [
   ({"add": ["off"], "good": ["off"], "say": [["off", "Not connected"]]}, "The most important protection is a backup that is not connected. What is not connected cannot be locked.", "सबसे ज़रूरी बचाव ऐसा backup है जो जुड़ा हुआ न हो। जो जुड़ा नहीं, उस पर ताला नहीं लग सकता।", 2, ["Offline backup"]),
   ({"look": ["off", "pc"], "say": [["off", "Restore tested"]]}, "And test it. A backup that nobody has ever restored is only a hope.", "और उसे test कीजिए। जिस backup को कभी वापस लाकर नहीं देखा, वह सिर्फ़ एक उम्मीद है।", 2)]),
  ("how", "Close the Door", [
   ({"add": ["upd"], "calm": ["net", "disk"], "send": [["upd", "pc", "Close known holes"]], "good": ["upd", "pc"]}, "Install updates soon. Many attacks use holes for which a repair already exists.", "Updates जल्दी install कीजिए। कई हमले उन्हीं कमियों से होते हैं जिनका इलाज पहले से मौजूद है।", 3, ["Update"]),
   ({"send": [["file", "pc", "Unknown file"]], "off": ["file"], "say": [["pc", "Not opened"]]}, "And do not open attachments that you did not expect, not even from a friend.", "और जिस attachment की उम्मीद नहीं थी, उसे मत खोलिए, भले ही वह दोस्त से आया हो।", 4)]),
  ("example", "Monday Morning", [
   ({"bad": ["pc"], "cut": 1, "say": [["pc", "Wi-Fi off, cable out"]]}, "Monday morning a laptop shows a ransom note. First: take it off the network at once, so nothing spreads.", "सोमवार सुबह एक laptop पर फिरौती का message दिखता है। सबसे पहले: उसे तुरंत network से अलग कीजिए, ताकि कुछ न फैले।", 5),
   ({"send": [["off", "pc", "Clean copy"]], "good": ["pc"]}, "Then the experts clean the system and restore the files from the offline backup. No ransom is needed.", "फिर experts system साफ़ करते हैं और offline backup से files वापस लाते हैं। फिरौती देने की ज़रूरत नहीं पड़ती।", None)]),
  ("recap", "The Rule 3-2-1", [
   ({"calm": ["pc", "upd", "off", "file"], "panel": {"title": "BACKUP 3-2-1", "rows": ["3 | copies of your data", "2 | different storage types", "1 | copy in another place", "Unplug it | after the backup", "= Test the restore"]}}, "A well-known rule: three copies, two kinds of storage, one in another place. Then ransomware loses its power.", "एक मशहूर नियम: तीन copies, दो तरह के storage, और एक copy दूसरी जगह। तब ransomware की ताकत खत्म हो जाती है।", None, ["Offline backup"])])],
 (["Malware is a program that wants to harm you.", "Ransomware locks your files and demands money."], ["It spreads through the network and also locks connected backups."], ["Keep one backup offline.", "Test the restore.", "Install updates soon.", "Do not open unexpected files."], ["A laptop shows a ransom note. Take it off the network, clean it, restore the backup."]),
 [("Malware", ["Virus", "Bad program"], "Malware is any program that wants to harm you or steal from you.", "It can spy, steal or lock files.", "It arrives as a file, a link or a false app. It starts. It does its damage.", "An invoice that is really a program.", "Malware यानी नुकसान पहुँचाने वाला program।"),
  ("Ransomware", ["All files are locked"], "Ransomware encrypts your files and demands money for the key.", "Without a backup, all your data may be lost.", "It gets in. It spreads. It encrypts. It shows a ransom note.", "A hospital cannot open its files.", "Ransomware आपकी files पर ताला लगाकर पैसे माँगता है।"),
  ("Double extortion", ["Copy of your data"], "Double extortion means: first steal the data, then lock it.", "A backup does not help against publishing.", "Copy the data. Lock the files. Threaten to publish.", "Pay, or your customer list goes online.", "Double extortion यानी data चुराना भी और उस पर ताला लगाना भी।"),
  ("Offline backup", ["Backup, offline", "Backup"], "An offline backup is a copy that is not connected to the computer.", "What is not connected cannot be locked.", "Connect the disk. Copy. Unplug it. Test the restore from time to time.", "A USB disk in the drawer.", "Offline backup यानी ऐसी copy जो computer से जुड़ी न हो।"),
  ("Update", ["Updates", "Patch"], "An update repairs known holes in a program.", "Attackers use holes that are already known.", "Turn on automatic updates. Restart when asked. Replace programs that get no updates.", "A Windows update.", "Update program की जानी हुई कमियों को ठीक करता है।")],
 [(0, "What does ransomware do?", ["It locks files and demands money", "It cleans the computer", "It speeds up the network", "It writes invoices"], 0, "The key is offered for a ransom."),
  (2, "Which backup survives best?", ["A folder on the same disk", "A disk that is always plugged in", "No backup", "A disk that is unplugged after the backup"], 3, "It cannot be reached."),
  (3, "Why are quick updates important?", ["They change the colors", "They close known holes", "They delete photos", "They make files longer"], 1, "Attackers use known holes."),
  (4, "A laptop shows a ransom note. What is first?", ["Pay at once", "Send an email to all", "Take it off the network", "Open more files"], 2, "Then it cannot spread."),
  (2, "What do you do with a new backup?", ["Test the restore", "Publish it", "Forget it", "Delete the original"], 0, "Only a tested backup helps.")]))

B.append(lesson("cy-05-web", "Cyber Security: Systems, lesson 5", "Weak Web Apps: SQL Injection and Access", "Understand two classic web holes and how developers close them.", [SQL, BAC],
 ["SQL injection occurs when untrusted data becomes part of the SQL syntax of a query and changes what the query does.",
  "The primary defense is parameterized queries: keep the SQL structure separate from the values.",
  "Give each database account only the access it needs.",
  "Broken Access Control is number 1 on the OWASP Top 10:2025. Users can act outside their intended permissions.",
  "An insecure direct object reference means that changing an identifier exposes the account of another user.",
  "Enforce checks only in trusted server-side code, deny by default, and base access on record ownership.",
  "Log access failures and include access control tests in unit and integration testing."],
 [("you", "Visitor", "person", -6.8, 0, 0), ("page", "Web page", "laptop", -2.8, 0, 1), ("srv", "Server code", "server", 1.6, 0, 3), ("db", "Database", "database", 6.2, 0, 2), ("chk", "Access check", "lock", 1.6, 4.2, 4), ("log", "Log", "document", 1.6, -4.2, 7)],
 [("what", "How a Web Page Asks", [
   ({"add": ["you", "page", "srv"], "send": [["you", "page", "Name: Ravi"], ["page", "srv"]]}, "You type a name into a search field. The page sends it to the server.", "आप search field में एक नाम लिखते हैं। Page उसे server को भेजता है।", None),
   ({"add": ["db"], "send": [["srv", "db", "Find Ravi"], ["db", "srv", "1 result"]]}, "The server asks the database in a language called SQL. One result comes back.", "Server database से SQL नाम की भाषा में पूछता है। एक result वापस आता है।", None, ["SQL"])]),
  ("what", "Hole 1: SQL Injection", [
   ({"bad": ["you"], "send": [["you", "page", "Text with a command"], ["page", "srv"]]}, "Now somebody types not a name, but a piece of a command.", "अब कोई नाम नहीं, बल्कि command का एक टुकड़ा लिखता है।", None),
   ({"bad": ["srv"], "send": [["srv", "db", "Changed question"], ["db", "srv", "All customers"]]}, "Bad code glues this text into its question. The question changes, and the database gives out everything.", "खराब code उस text को अपने सवाल में चिपका देता है। सवाल बदल जाता है, और database सब कुछ दे देता है।", 0, ["SQL injection"])]),
  ("how", "The Fix: Separate the Value", [
   ({"calm": ["srv", "you"], "good": ["srv"], "say": [["srv", "Question fixed, value separate"]]}, "The fix: the question is fixed first, and the value travels separately. This is a parameterized query.", "इलाज: सवाल पहले से तय रहता है, और value अलग भेजी जाती है। इसे parameterized query कहते हैं।", 1, ["Parameterized query"]),
   ({"send": [["srv", "db", "Name = strange text"], ["db", "srv", "0 results"]]}, "Now the strange text is only a strange name. Nobody has this name, so nothing is found.", "अब वह अजीब text सिर्फ़ एक अजीब नाम है। इस नाम का कोई नहीं, इसलिए कुछ नहीं मिलता।", None)]),
  ("why", "Hole 2: Number One Worldwide", [
   ({"calm": ["srv"], "send": [["you", "srv", "Show order 1002"]], "say": [["you", "My order is 1001"]]}, "Broken access control is number 1 on the OWASP list. Here a customer simply changes the number of the order.", "Broken access control OWASP list में नंबर 1 है। यहाँ एक customer बस order का number बदल देता है।", 3, ["Broken access control"]),
   ({"send": [["srv", "you", "Order of a stranger"]], "bad": ["srv"]}, "The server shows it, because nobody asked: does this order belong to you?", "Server उसे दिखा देता है, क्योंकि किसी ने पूछा ही नहीं: क्या यह order आपका है?", 4)]),
  ("how", "The Fix: Ask on the Server", [
   ({"calm": ["srv"], "add": ["chk"], "good": ["chk"], "send": [["srv", "chk", "Is it his order?"], ["chk", "srv", "No"]]}, "The fix: the server checks the owner every single time. And what is not allowed is forbidden.", "इलाज: server हर बार मालिक की जाँच करता है। और जिसकी इजाज़त नहीं, वह मना है।", 5, ["Deny by default"]),
   ({"add": ["log"], "send": [["srv", "you", "Not allowed"], ["srv", "log", "Write it down"]]}, "The attempt is also written to a log. Many attempts are an alarm.", "यह कोशिश log में भी लिखी जाती है। बहुत सारी कोशिशें यानी alarm।", 6)]),
  ("example", "What a Tester Does", [
   ({"calm": ["chk"], "look": ["you", "srv", "chk"], "send": [["you", "srv", "User A asks for order of B"]], "good": ["srv"], "say": [["srv", "Expected: not allowed"]]}, "As a tester you create two test users in your own test system. User A asks for the order of user B. Expected result: not allowed.", "Tester के तौर पर आप अपने ही test system में दो test users बनाते हैं। User A, user B का order माँगता है। Expected result: इजाज़त नहीं।", 6)]),
  ("recap", "Two Holes, Two Fixes", [
   ({"calm": ["srv"], "panel": {"title": "TWO CLASSIC HOLES", "rows": ["SQL injection | text becomes a command", "Fix | separate the value", "Broken access | no owner check", "Fix | check on the server", "= Never trust the input"]}}, "One sentence for every developer and tester: never trust the input.", "हर developer और tester के लिए एक वाक्य: input पर कभी भरोसा मत कीजिए।", None)])],
 (["SQL injection: a text becomes part of a command.", "Broken access control: a user sees what belongs to others."], ["Broken access control is number 1 on the OWASP Top 10:2025."], ["Use parameterized queries.", "Check the owner on the server.", "Forbid everything that is not allowed.", "Write a log."], ["Test: user A asks for the order of user B. Expected: not allowed."]),
 [("SQL", ["Find Ravi"], "SQL is the language in which programs talk to databases.", "Almost every shop and bank uses it.", "The program asks. The database searches. The rows come back.", "Find the customer with the name Ravi.", "SQL वह भाषा है जिसमें program database से बात करता है।"),
  ("SQL injection", ["Text with a command", "Changed question"], "SQL injection means that a typed text changes the question to the database.", "The database can then give out or change everything.", "Text goes in. Bad code glues it into the question. The question means something else.", "A search field shows all customers.", "SQL injection यानी लिखा हुआ text database के सवाल को ही बदल दे।"),
  ("Parameterized query", ["Prepared statement", "Question fixed, value separate"], "A parameterized query keeps the question and the value apart.", "Then a text can never become a command.", "Write the question with a gap. Send the value separately. The database fills the gap.", "Find the customer where the name is [value].", "Parameterized query में सवाल और value अलग-अलग रहते हैं।"),
  ("Broken access control", ["Order of a stranger", "IDOR"], "Broken access control means that users can do or see more than allowed.", "It is number 1 on the OWASP Top 10:2025.", "A user changes a number or an address. The server does not check. Foreign data appears.", "Order 1002 instead of 1001.", "Broken access control यानी user को वह भी दिख जाए जो उसका नहीं।"),
  ("Deny by default", ["Not allowed"], "Deny by default means that everything is forbidden until it is allowed.", "A forgotten rule then does no harm.", "Forbid everything. Allow single things. Check every request.", "A new page is closed until somebody opens it.", "Deny by default यानी जब तक इजाज़त न हो, सब मना।")],
 [(1, "What happens in an SQL injection?", ["The database gets faster", "A text changes the question to the database", "The page gets a new color", "The user gets a password"], 1, "Text becomes part of a command."),
  (2, "What is the best fix for SQL injection?", ["A longer page", "Hiding the search field", "Parameterized queries", "A bigger database"], 2, "Question and value stay apart."),
  (3, "Which web risk is number 1 on the OWASP Top 10:2025?", ["Broken access control", "Slow pages", "Old pictures", "Long texts"], 0, "Users can do more than allowed."),
  (4, "Where must the access check be?", ["Only in the browser", "In the manual", "In the email", "On the server"], 3, "The browser is in the hands of the user."),
  (5, "User A asks for the order of user B. What is correct?", ["Show it", "Show half of it", "Refuse and write a log", "Delete the order"], 2, "It does not belong to user A.")]))

B.append(lesson("cy-06-network", "Cyber Security: Systems, lesson 6", "Networks: Public Wi-Fi, HTTPS and DDoS", "Know what a stranger on the network can see and how a flood is stopped.", [DOS, RAN],
 ["A denial-of-service attack makes a service inaccessible to its users by overloading it.",
  "A distributed denial-of-service attack, DDoS, occurs when multiple machines operate together to attack one target.",
  "A botnet is a group of hijacked internet-connected devices that is used for large scale attacks.",
  "A denial-of-service protection service detects abnormal traffic, filters it out and passes clean traffic on.",
  "Do not expose services like RDP to the web, and disable unused ports and protocols."],
 [("you", "You", "laptop", -6.8, 0, 0), ("wifi", "Public Wi-Fi", "network", -2.6, 0, 7), ("spy", "Stranger", "person", -2.6, 4.2, 5), ("wall", "Traffic filter", "shield", 1.8, 0, 6), ("web", "Web shop", "server", 6.2, 0, 2), ("bots", "Hijacked devices", "gear", 1.8, 4.2, 4), ("cust", "Customers", "person", 1.8, -4.2, 1)],
 [("what", "Your Data Travels", [
   ({"add": ["you", "wifi", "web"], "send": [["you", "wifi", "Order"], ["wifi", "web", "Order"]]}, "In a café you order something online. Your data first travels through a Wi-Fi that belongs to somebody else.", "Café में आप online कुछ order करते हैं। आपका data पहले किसी और के Wi-Fi से गुज़रता है।", None),
   ({"add": ["spy"], "bad": ["spy"], "send": [["wifi", "spy", "Can I read it?"]]}, "A stranger in the same network may be listening. Can he read it?", "उसी network में कोई अनजान सुन रहा हो सकता है। क्या वह इसे पढ़ सकता है?", None)]),
  ("how", "HTTPS Closes the Envelope", [
   ({"good": ["you"], "say": [["you", "HTTPS: encrypted"]], "send": [["you", "wifi", "x7#k9..."], ["wifi", "spy", "x7#k9..."]]}, "With HTTPS the data is encrypted. The stranger sees only nonsense, not your password.", "HTTPS में data encrypted होता है। अनजान को सिर्फ़ बेमतलब अक्षर दिखते हैं, आपका password नहीं।", None, ["HTTPS"]),
   ({"calm": ["you"], "say": [["you", "Whose page is it?"]]}, "But be careful: HTTPS does not say that the page is honest. A fraudster can also have the lock sign.", "लेकिन ध्यान रहे: HTTPS यह नहीं बताता कि page ईमानदार है। ताले का निशान ठग के page पर भी हो सकता है।", None)]),
  ("what", "A Flood of Requests", [
   ({"drop": ["spy", "wifi", "you"], "add": ["cust"], "send": [["cust", "web", "Normal visit"]]}, "Now the other side: a web shop. Normally customers come one after another.", "अब दूसरी तरफ़: एक web shop। आम तौर पर customers एक-एक करके आते हैं।", None),
   ({"add": ["bots"], "bad": ["bots", "web"], "send": [["bots", "web", "1"], ["bots", "web", "1000"], ["bots", "web", "100000"]]}, "Suddenly very many devices send requests together. The shop is overloaded. This is a DDoS attack.", "अचानक बहुत सारे devices एक साथ requests भेजते हैं। Shop पर बोझ बढ़ जाता है। इसे DDoS attack कहते हैं।", 1, ["DDoS"])]),
  ("why", "Nobody Can Get In", [
   ({"send": [["cust", "web", "Let me in"]], "say": [["cust", "Page does not open"]]}, "Nothing is stolen, but real customers cannot get in. For a shop or a hospital that is expensive.", "कुछ चोरी नहीं होता, लेकिन असली customers अंदर नहीं आ पाते। Shop या hospital के लिए यह महँगा पड़ता है।", 0),
   ({"say": [["bots", "Cameras, routers, PCs"]]}, "The attacking devices are often hijacked cameras and routers of normal people. Together they are a botnet.", "हमला करने वाले devices अक्सर आम लोगों के hijack किए हुए camera और router होते हैं। मिलकर वे botnet कहलाते हैं।", 2, ["Botnet"])]),
  ("how", "A Filter in Front", [
   ({"add": ["wall"], "good": ["wall"], "send": [["bots", "wall", "Flood"], ["cust", "wall", "Customer"], ["wall", "web", "Only customers"]], "calm": ["web"]}, "A protection service stands in front. It throws the flood away and lets real customers through.", "एक protection service सामने खड़ी होती है। वह बाढ़ को बाहर रोकती है और असली customers को अंदर जाने देती है।", 3, ["DDoS protection"])]),
  ("example", "Your Camera at Home", [
   ({"look": ["bots"], "calm": ["bots", "wall"], "good": ["bots"], "say": [["bots", "New password, updates on"]]}, "Do you have a Wi-Fi camera? Change the password it came with and install updates. Then it will not join a botnet.", "आपके घर में Wi-Fi camera है? उसका पहले से दिया password बदलिए और updates लगाइए। तब वह botnet का हिस्सा नहीं बनेगा।", None)]),
  ("recap", "Three Things to Remember", [
   ({"calm": ["bots"], "panel": {"title": "SAFE ON THE NETWORK", "rows": ["Public Wi-Fi | no bank, use mobile data", "HTTPS | encrypted, not honest", "Router, camera | own password", "Open ports | close unused ones", "= Own devices, own duty"]}}, "On public Wi-Fi do your banking with mobile data. And at home close every door that you do not use.", "Public Wi-Fi पर bank का काम mobile data से कीजिए। और घर पर हर वह दरवाज़ा बंद रखिए जो इस्तेमाल में नहीं।", 4)])],
 (["HTTPS encrypts data on its way.", "DDoS is a flood of requests from many devices."], ["Real customers can no longer reach the page.", "HTTPS does not prove that a page is honest."], ["Use HTTPS and mobile data for banking.", "Change the passwords of camera and router.", "Put a filter in front of web pages."], ["A camera with its factory password can join a botnet."]),
 [("HTTPS", ["Encrypted", "Lock sign"], "HTTPS encrypts the data between your browser and the page.", "Strangers in the network cannot read it.", "The browser checks the certificate. Both agree on a key. Everything is encrypted.", "Your password on public Wi-Fi.", "HTTPS browser और page के बीच का data encrypt करता है।"),
  ("DDoS", ["Flood", "DDoS attack"], "DDoS means that many devices overload one page together.", "Real users cannot get in any more.", "Many devices are controlled. All send at once. The server cannot keep up.", "A shop is offline on the day of the sale.", "DDoS यानी बहुत सारे devices मिलकर एक page पर बोझ डाल दें।"),
  ("Botnet", ["Hijacked devices"], "A botnet is a group of hijacked devices that obey an attacker.", "The owners often do not notice it.", "A weak device is found. A program is installed. The device obeys the attacker.", "Ten thousand home cameras.", "Botnet यानी hijack किए हुए devices का झुंड।"),
  ("DDoS protection", ["Traffic filter"], "DDoS protection filters bad traffic before it reaches the server.", "One server alone cannot carry a flood.", "All traffic goes to the filter. Strange patterns are dropped. Clean traffic goes on.", "Only real customers reach the shop.", "DDoS protection गलत traffic को server से पहले ही रोक लेता है।")],
 [(1, "What does HTTPS do?", ["It makes a page honest", "It encrypts data on its way", "It finds lost phones", "It makes Wi-Fi free"], 1, "Strangers cannot read it."),
  (1, "A page has a lock sign. Is it honest for sure?", ["Yes, always", "Only at night", "Only on a phone", "No, a fraudster can have it too"], 3, "The lock shows encryption, not honesty."),
  (2, "What happens in a DDoS attack?", ["Many devices overload one page", "One file is deleted", "A password is guessed", "An invoice is sent"], 0, "It is a flood of requests."),
  (3, "What is a botnet?", ["A fishing net", "A new browser", "A group of hijacked devices", "A chat robot"], 2, "They obey an attacker."),
  (5, "What do you do with a new Wi-Fi camera?", ["Keep the factory password", "Change the password and install updates", "Open all ports", "Share the login"], 1, "Then it is hard to hijack.")]))

B.append(lesson("cy-07-ethical", "Cyber Security: Work in security, lesson 7", "Ethical Hacking: The Legal Way", "See how a security tester works and how you can learn it legally.", [PEN, ITA, BAC],
 ["Penetration testing is a core tool for analysing the security of IT systems, but it is not a magic bullet.",
  "A penetration test can only validate that the systems are not vulnerable to known issues on the day of the test.",
  "Section 43 of the Information Technology Act covers acts on a computer without permission of the owner or the person in charge.",
  "Section 66 of the Information Technology Act makes such acts an offence when they are done dishonestly or fraudulently.",
  "The scope says what is tested, and the authorisation must be given before the test."],
 [("own", "Owner", "person", -6.6, 3.6, 0), ("you", "Ethical hacker", "person", -6.6, -1.2, 1), ("con", "Contract and scope", "document", -2.2, 3.6, 4), ("lab", "Own lab", "laptop", -2.2, -4.6, 7), ("sys", "Test system", "server", 2.2, -1.2, 3), ("rep", "Report", "board", 6.6, 3.6, 2), ("oth", "Foreign system", "lock", 6.6, -4, 5)],
 [("what", "Same Knowledge, Other Goal", [
   ({"add": ["you", "sys"], "send": [["you", "sys", "Looks for holes"]]}, "An ethical hacker looks for holes like an attacker, but in order to close them.", "Ethical hacker attacker की तरह ही कमियाँ ढूँढता है, लेकिन उन्हें बंद करने के लिए।", None, ["Ethical hacking"]),
   ({"add": ["own"], "good": ["own"], "send": [["own", "you", "Yes, please test"]]}, "The big difference is one word: permission.", "सबसे बड़ा फ़र्क एक शब्द का है: permission।", None, ["Permission"])]),
  ("why", "Without Permission It Is a Crime", [
   ({"calm": ["own"], "add": ["oth"], "bad": ["oth"], "send": [["you", "oth", "I only wanted to look"]]}, "Trying it on a foreign system is not a game. In India, Section 43 of the IT Act covers access without permission.", "किसी और के system पर आज़माना खेल नहीं है। भारत में IT Act की Section 43 बिना permission वाले काम पर लागू होती है।", 2, ["IT Act"]),
   ({"off": ["oth"], "say": [["oth", "No permission, no test"]]}, "If it is done dishonestly, Section 66 makes it an offence. That holds for the Wi-Fi of your neighbour too.", "बेईमानी से किया जाए, तो Section 66 उसे अपराध मानती है। यह पड़ोसी के Wi-Fi पर भी लागू है।", 3)]),
  ("how", "Step 1: The Scope", [
   ({"add": ["con"], "send": [["own", "con", "Signs"], ["con", "you", "What, when, how"]], "good": ["con"]}, "Step one is a paper: which systems, which days, what is forbidden, and whom to call in an emergency.", "पहला कदम एक कागज़ है: कौन-से systems, कौन-से दिन, क्या मना है, और emergency में किसे call करना है।", 4, ["Scope"])]),
  ("how", "Step 2: Test Carefully", [
   ({"send": [["you", "sys", "Careful tests"]], "bad": ["sys"], "say": [["sys", "One hole found"]]}, "Step two: test only inside the scope. If you find a hole, prove it with the smallest possible step and stop.", "दूसरा कदम: सिर्फ़ scope के अंदर test कीजिए। कमी मिले, तो उसे सबसे छोटे कदम से साबित कीजिए और वहीं बस कीजिए।", None, ["Penetration test"])]),
  ("how", "Step 3: The Report", [
   ({"add": ["rep"], "send": [["you", "rep", "What, risk, fix"], ["rep", "own"]], "good": ["rep"]}, "Step three is the real product: a report that explains the hole, the risk and the repair.", "तीसरा कदम ही असली काम है: ऐसी report जो कमी, उसका खतरा और उसका इलाज समझाए।", None),
   ({"good": ["sys"], "say": [["sys", "Repaired and tested again"]]}, "The owner closes the hole, and you test again.", "Owner कमी को बंद करता है, और आप दोबारा test करते हैं।", None)]),
  ("example", "How You Can Start", [
   ({"calm": ["sys", "rep", "con"], "add": ["lab"], "good": ["lab"], "send": [["you", "lab", "Practice here"]]}, "Practise at home on systems that are made for it: OWASP Juice Shop and PortSwigger Web Security Academy are free.", "घर पर उन्हीं systems पर practice कीजिए जो इसी के लिए बने हैं: OWASP Juice Shop और PortSwigger Web Security Academy free हैं।", None, ["Practice lab"]),
   ({"say": [["you", "Testing + security"]]}, "If you already test software, you have a good start. You know test cases, bugs and reports.", "अगर आप पहले से software test करते हैं, तो आपकी शुरुआत अच्छी है। Test cases, bugs और reports आप जानते हैं।", None)]),
  ("recap", "The Three Rules", [
   ({"calm": ["lab"], "panel": {"title": "ETHICAL HACKER", "rows": ["Before | written permission", "During | stay in the scope", "After | report and fix", "Learning | only in a lab", "= No permission, no test"]}}, "And a test is only a photo of one day. New holes appear, so good companies test again and again.", "और test सिर्फ़ एक दिन की तस्वीर है। नई कमियाँ आती रहती हैं, इसलिए अच्छी companies बार-बार test कराती हैं।", 1)])],
 (["Ethical hacking finds holes in order to close them.", "The difference is permission."], ["Without permission it can be an offence under the IT Act."], ["Get a written scope.", "Test only inside it.", "Write a clear report.", "Practise only in a lab."], ["OWASP Juice Shop is a free practice shop full of holes."]),
 [("Ethical hacking", ["Ethical hacker", "Looks for holes"], "Ethical hacking is looking for holes with the permission of the owner.", "It is better that a friend finds the hole.", "Get permission. Test. Report. Test the repair.", "A bank pays a tester to check its app.", "Ethical hacking यानी owner की permission से कमियाँ ढूँढना।"),
  ("Permission", ["Written permission", "Yes, please test"], "Permission is the written yes of the owner.", "Without it the same work can be a crime.", "Name the system. Name the time. Both sign.", "Test only shop-test, only in January.", "Permission यानी owner की लिखित हाँ।"),
  ("IT Act", ["Section 43", "Section 66"], "The Information Technology Act 2000 is the Indian law for computers and cyber crime.", "Access without permission can be punished.", "Section 43 describes the acts. Section 66 makes them an offence when done dishonestly.", "Entering a foreign account.", "IT Act भारत का cyber कानून है।"),
  ("Scope", ["Contract and scope", "What, when, how"], "The scope says exactly what may be tested.", "It protects the owner and the tester.", "List the systems. List the days. List what is forbidden. Add an emergency number.", "Only the test server, not the live shop.", "Scope यानी क्या test करना है और क्या नहीं।"),
  ("Penetration test", ["Pentest", "Careful tests"], "A penetration test is an allowed attack that shows real holes.", "A list of possible holes is not yet a proof.", "Plan. Look. Prove. Report. Test again.", "The tester shows that user A can see order B.", "Penetration test यानी इजाज़त से किया गया हमला, जो असली कमियाँ दिखाए।"),
  ("Practice lab", ["Own lab", "Juice Shop"], "A practice lab is a system made for learning.", "There you can make mistakes without harming anybody.", "Install it at home. Solve the tasks. Write a small report about each.", "OWASP Juice Shop.", "Practice lab यानी सीखने के लिए बना system।")],
 [(0, "What makes hacking ethical?", ["A white hat on the head", "A fast computer", "Permission of the owner", "Working at night"], 2, "Without it the same work can be a crime."),
  (1, "You test the Wi-Fi of your neighbour without asking. What is it?", ["Good practice", "Forbidden", "A backup", "Ethical hacking"], 1, "There is no permission."),
  (2, "What does the scope say?", ["What may be tested and when", "The salary of the tester", "The color of the report", "The password of the owner"], 0, "It protects both sides."),
  (4, "What is the real product of a security test?", ["A deleted database", "A secret", "A new logo", "A clear report with fixes"], 3, "Only then can the holes be closed."),
  (5, "Where do you practise?", ["On the page of a bank", "On any shop", "In a lab that is made for it", "On the phone of a friend"], 2, "For example OWASP Juice Shop.")]))

B.append(lesson("cy-08-incident", "Cyber Security: Work in security, lesson 8", "You Were Hacked: The First Hour", "Know the right order when something has happened.", [RAN, IND, PHI],
 ["Identify the affected systems and isolate them immediately.",
  "Use other ways of communication, such as phone calls, so that attackers do not learn that they were detected.",
  "Check for other malware and signs of persistence before you restore from backups.",
  "Keep logs. They are needed to understand what happened.",
  "In India, report financial cyber fraud at once on the helpline 1930 or on cybercrime.gov.in, and inform your bank.",
  "If an isolation is not possible, power the device down and accept that some evidence is lost.",
  "Report the incident and follow your incident response plan."],
 [("you", "You", "person", -6.6, 0, 0), ("pc", "Infected laptop", "laptop", -2, 0, 5), ("net", "Home network", "network", 2.6, 0, 7), ("safe", "Clean device", "phone", -2, 4.3, 6), ("mail", "Your accounts", "envelope", 2.6, 4.3, 1), ("bank", "Bank and 1930", "shield", 7, 2.6, 2), ("note", "Notes and photos", "document", -2, -4.3, 4), ("back", "Backup", "database", 2.6, -4.3, 3)],
 [("what", "Something Is Wrong", [
   ({"add": ["you", "pc", "net"], "send": [["pc", "net"]], "bad": ["pc"], "say": [["pc", "Unknown login"]]}, "You see a login that was not you, or strange messages leave your account. This is a security incident.", "आपको ऐसा login दिखता है जो आपने नहीं किया, या आपके account से अजीब messages जा रहे हैं। यह security incident है।", None, ["Incident"])]),
  ("why", "The Order Decides", [
   ({"say": [["you", "What is first?"]]}, "In a panic people delete everything or change passwords on the infected laptop. Then the attacker sees the new password too.", "घबराहट में लोग सब कुछ delete कर देते हैं, या infected laptop पर ही password बदलते हैं। तब attacker नया password भी देख लेता है।", None)]),
  ("how", "Step 1: Isolate", [
   ({"cut": 1, "off": ["net"], "say": [["pc", "Wi-Fi off"]]}, "Step one: isolate. Turn off the Wi-Fi and pull the cable, so nothing can spread.", "पहला कदम: अलग कीजिए। Wi-Fi बंद कीजिए और cable निकालिए, ताकि कुछ न फैले।", 0, ["Isolate"])]),
  ("how", "Step 2: Money and Accounts", [
   ({"add": ["bank"], "good": ["bank"], "send": [["you", "bank", "Block it, call 1930"]]}, "Step two: is money involved? Call the bank and 1930 immediately.", "दूसरा कदम: क्या पैसों का मामला है? तुरंत bank और 1930 पर call कीजिए।", 4, ["Helpline 1930"]),
   ({"add": ["safe", "mail"], "good": ["safe", "mail"], "send": [["you", "safe"], ["safe", "mail", "New password, log out all"]]}, "Step three: take a clean device. Change the password of your email first, and log out all other devices.", "तीसरा कदम: कोई साफ़ device लीजिए। सबसे पहले email का password बदलिए, और बाकी सभी devices को log out कीजिए।", None, ["Clean device"])]),
  ("how", "Step 4: Keep the Proof", [
   ({"add": ["note"], "good": ["note"], "send": [["you", "note", "Time, message, number"]]}, "Step four: take photos and write down the time. Delete nothing. The police and the experts need it.", "चौथा कदम: photos लीजिए और समय लिखिए। कुछ delete मत कीजिए। पुलिस और experts को इसकी ज़रूरत होगी।", 3, ["Evidence"])]),
  ("how", "Step 5: Clean and Restore", [
   ({"add": ["back"], "calm": ["pc"], "send": [["back", "pc", "Clean files"]], "good": ["pc"]}, "Step five: only when the device is clean, bring the files back from the backup. Otherwise the attacker comes back too.", "पाँचवाँ कदम: device साफ़ हो जाए, तभी backup से files वापस लाइए। वरना attacker भी वापस आ जाएगा।", 2)]),
  ("example", "In the Office", [
   ({"calm": ["bank", "mail", "safe", "note"], "look": ["you", "pc", "safe"], "send": [["you", "safe", "Call the security team"]]}, "In the office you do not repair it yourself. Call the security team by phone, not by email, because the attacker may be reading along.", "Office में आप खुद ठीक नहीं करते। Security team को phone कीजिए, email नहीं, क्योंकि attacker email पढ़ रहा हो सकता है।", 1, ["Incident response"]),
   ({"say": [["you", "I reported it at once"]], "good": ["you"]}, "And say it at once, even if you clicked on something wrong. Minutes count, and nobody is perfect.", "और तुरंत बताइए, भले ही गलत click आपसे हुआ हो। हर मिनट कीमती है, और गलती किसी से भी हो सकती है।", 6)]),
  ("recap", "The First Hour", [
   ({"calm": ["you", "pc"], "panel": {"title": "THE FIRST HOUR", "rows": ["1 Isolate | network off", "2 Money | bank and 1930", "3 Accounts | clean device", "4 Proof | photos, delete nothing", "5 Restore | after cleaning", "= Calm and in this order"]}}, "Isolate, money, accounts, proof, restore. Write these five steps down today, before you need them.", "अलग करना, पैसा, accounts, सबूत, restore। ये पाँच कदम आज ही लिखकर रख लीजिए, ज़रूरत पड़ने से पहले।", None, ["Incident response"])])],
 (["A security incident means that somebody may be in your account or device."], ["In a panic people do things in the wrong order."], ["Isolate the device.", "Call the bank and 1930 if money is involved.", "Change passwords from a clean device.", "Keep the proof.", "Restore only after cleaning."], ["In the office call the security team by phone."]),
 [("Incident", ["Security incident", "Unknown login"], "A security incident is an event that puts data or systems in danger.", "Fast and calm action keeps the damage small.", "Notice it. Isolate. Report. Clean. Learn.", "A login at night from another country.", "Incident यानी ऐसी घटना जिससे data या system ख़तरे में हो।"),
  ("Isolate", ["Wi-Fi off", "Network off"], "Isolate means to cut the device off from every network.", "Then the attack cannot spread.", "Turn off Wi-Fi. Pull the cable. Leave the device alone.", "The laptop is on the table without internet.", "Isolate यानी device को हर network से अलग करना।"),
  ("Clean device", ["Phone"], "A clean device is one that was not attacked.", "On an infected device the attacker can see your new password.", "Take another phone or computer. Change the email password. Log out all devices.", "The phone of your sister.", "Clean device यानी वह device जिस पर हमला नहीं हुआ।"),
  ("Evidence", ["Proof", "Notes and photos"], "Evidence is everything that shows what happened.", "Without it nobody can help you well.", "Take photos. Note times and numbers. Delete nothing.", "A photo of the message with the number of the caller.", "Evidence यानी सबूत: photo, समय, number।"),
  ("Helpline 1930", ["1930", "Bank and 1930"], "1930 is the national helpline in India for cyber fraud.", "A quick call can stop the money.", "Call. Say the time and the amount. Then report on cybercrime.gov.in.", "Money left your account ten minutes ago.", "1930 भारत की cyber fraud helpline है।"),
  ("Incident response", ["Response plan"], "Incident response is the plan for the time after an attack.", "In a panic nobody can invent a good plan.", "Isolate. Report. Clean. Restore. Learn from it.", "A page with five steps next to the phone.", "Incident response यानी हमले के बाद के कदमों का plan।")],
 [(2, "What is the first step?", ["Isolate the device", "Delete everything", "Post it online", "Buy a new laptop"], 0, "Then nothing can spread."),
  (3, "Where do you change your passwords?", ["On the infected laptop", "In a chat", "In a public café", "On a clean device"], 3, "Otherwise the attacker sees the new one."),
  (3, "Which password do you change first?", ["The one of a game", "The one of your email", "The one of the Wi-Fi of a friend", "None"], 1, "The email can reset the others."),
  (4, "What do you do with strange messages?", ["Delete them at once", "Reply to them", "Take photos and keep them", "Forward them to all"], 2, "They are proof."),
  (6, "How do you inform the security team in the office?", ["By phone", "Next week", "By email from the hacked account", "Not at all"], 0, "The attacker may read your email.")]))

OUT = {"course_aisec.json": {"key": "aisec", "title": "AI Security", "about": "See how AI apps are attacked, and close every door yourself. Facts come from OWASP. Every step stops, and each lesson ends with a short assessment.", "modules": A},
       "course_cyber.json": {"key": "cyber", "title": "Cyber Security: Attacks and Ethical Hacking", "about": "From the first false email to the legal work of an ethical hacker. You learn how attacks work so that you can stop them. Facts come from CISA, NIST, OWASP, MITRE and Indian government pages.", "modules": B}}
if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for f, c in OUT.items():
        with open(os.path.join(d, f), "w", encoding="utf-8") as h: json.dump(c, h, ensure_ascii=False, indent=1)
        print(f, [(m["id"], len(m["story"]["scenes"]), sum(len(s["lines"]) for s in m["story"]["scenes"])) for m in c["modules"]])
