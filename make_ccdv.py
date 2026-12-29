"""Builds course_ccdv.json: preparation for the exam Claude Certified Developer, Professional. Run: python make_ccdv.py <folder>
The form of a lesson is explained in make_security.py. All questions are our own, written from the official documents."""
import json, os, sys
from make_security import lesson

GUI = ("Anthropic: CCDV-P exam guide", "https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf")
ERR = ("Claude Docs: API errors and retries", "https://platform.claude.com/docs/en/api/errors")
REF = ("Claude Docs: Refusals and fallback", "https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback")
STO = ("Claude Docs: Stop reasons", "https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons")
CIR = ("Microsoft: Circuit Breaker pattern", "https://learn.microsoft.com/azure/architecture/patterns/circuit-breaker")
JIT = ("Microsoft: Handle transient faults", "https://learn.microsoft.com/azure/well-architected/design-guides/handle-transient-faults")

M = []
M.append(lesson("cd-13-resilience", "CCDV-P: Production and Reliability, lesson 1", "Retry, Circuit Breaker and Fallback", "Keep a Claude app alive when the API is busy, slow or says no.", [GUI, ERR, REF, STO, CIR, JIT],
 ["Error 529 is overloaded_error: the API is temporarily overloaded. It can occur when the API has high traffic across all users.",
  "Error 429 is rate_limit_error: your organization has hit a rate limit. Error 529 means that the API itself is overloaded.",
  "Error 400 is invalid_request_error: there is an issue with the format or content of your request.",
  "By default the SDK retries a failed request up to 2 times. Without a retry-after header it uses exponential backoff from 0.5 to 8 seconds.",
  "If the response has a retry-after header, the SDK waits as long as the header says.",
  "Jitter is a random delay added to retry intervals. It prevents many clients from retrying at the same time.",
  "A circuit breaker opens when the number of recent failures passes a threshold. While it is open, calls fail at once and do not reach the service.",
  "When the timer of the circuit breaker ends, it is half-open: a few test calls go through. If they succeed, it closes.",
  "The exam guide lists fallbacks across models, regions and platforms, and graceful degradation.",
  "A refusal has the HTTP status 200, so error handlers and automatic retries do not catch it.",
  "Branch by stop reason: raise the token budget on a length stop, and send a refusal to a safety path. The same model usually declines the same request again."],
 [("you", "Customers", "person", -6.8, 0, 0), ("app", "Your app", "laptop", -2.8, 0, 1), ("brk", "Circuit breaker", "i:circuit-switch-closed", 1.4, 0, 2), ("api", "Claude API", "robot", 6.2, 0, 3), ("bk", "Backup model", "robot", 6.2, -3.7, 6), ("safe", "Safety path", "i:shield-check", -2.8, -3.7, 4), ("less", "Simple mode", "i:mail", 1.4, -3.7, 7)],
 [("what", "A Normal Order", [
   ({"add": ["you", "app", "api"], "send": [["you", "app", "Order"], ["app", "api", "Request"]], "icon": [["api", "chef-hat", "turn"]]}, "Think of a restaurant. The customer orders, your app is the waiter, and the Claude API is the kitchen.", "एक restaurant सोचिए। Customer order देता है, आपका app waiter है, और Claude API kitchen है।", None, ["API"]),
   ({"send": [["api", "app", "Answer"], ["app", "you"]], "good": ["api"], "icon": [["api", "circle-check", "pulse", "good"]]}, "On a good day, the food comes back quickly. But what happens when the kitchen cannot answer?", "अच्छे दिन पर खाना जल्दी आ जाता है। लेकिन अगर kitchen जवाब ही न दे पाए, तो क्या होगा?", None)]),
  ("why", "A Rush in the Kitchen", [
   ({"bad": ["api"], "send": [["api", "app", "Error 529"]], "icon": [["api", "urgent", "shake", "bad"]], "shake": ["api"]}, "The kitchen is full. The API sends error 529. It is overloaded for a short time.", "Kitchen भर गई है। API error 529 भेजता है। यानी वह थोड़ी देर के लिए overloaded है।", 0, ["Error 529"]),
   ({"send": [["app", "api", "Again!"], ["app", "api", "Again!"], ["app", "api", "Again!"]], "bad": ["app"], "icon": [["app", "repeat", "spin", "bad"], ["api", "urgent", "shake", "bad"]], "shake": ["api", "app"]}, "A weak app now shouts again and again, without any pause. If all apps do this, the rush gets even worse. This is a retry storm.", "कमज़ोर app अब बिना ठहरे बार-बार चिल्लाता है। सारे apps ऐसा करें, तो भीड़ और बढ़ जाती है। इसे retry storm कहते हैं।", None, ["Retry storm"])]),
  ("how", "Step 1: Read the Error", [
   ({"calm": ["app"], "say": [["app", "429: my limit"], ["api", "529: API is busy"]], "icon": [["app", "traffic-lights", "pulse"], ["api", "urgent", "shake", "bad"]]}, "First, read the code. Error 429 is about you: you reached your own limit. Error 529 is about the API: it is busy.", "सबसे पहले code पढ़िए। Error 429 आपके बारे में है: आपकी अपनी limit पूरी हो गई। Error 529 API के बारे में है: वह व्यस्त है।", 1, ["Error 429", "Error 529"]),
   ({"bad": ["app"], "calm": ["api"], "say": [["app", "400: my order is wrong"]], "icon": [["app", "file-x", "shake", "bad"]]}, "Error 400 is different. Something in your request is wrong. Do not send it again. Repair it first.", "Error 400 अलग है। आपकी request में ही कुछ गलत है। उसे दोबारा मत भेजिए। पहले उसे ठीक कीजिए।", 2, ["Error 400"])]),
  ("how", "Step 2: Retry With a Pause", [
   ({"calm": ["app"], "send": [["app", "api", "Short pause, try 1"], ["app", "api", "Longer pause, try 2"]], "icon": [["app", "hourglass", "flip"]]}, "For a short problem, pause and try again, and make each pause longer. This is exponential backoff. The official SDK does it by itself, up to 2 times.", "छोटी समस्या हो, तो थोड़ा ठहरकर फिर कोशिश कीजिए, और हर बार थोड़ा ज़्यादा ठहरिए। इसे exponential backoff कहते हैं। Official SDK यह खुद करता है, 2 बार तक।", 3, ["Exponential backoff"]),
   ({"send": [["api", "app", "retry-after"]], "good": ["app"], "icon": [["app", "clock-hour-4", "spin"]]}, "Sometimes the API tells you how long to pause. This is the retry-after header. Then pause exactly that long.", "कभी-कभी API खुद बताता है कि कितना ठहरना है। यह retry-after header है। तब ठीक उतना ही ठहरिए।", 4, ["retry-after"]),
   ({"say": [["app", "Plus a random delay"]], "icon": [["app", "dice-5", "tumble"]]}, "Add a small random delay too. Otherwise all apps come back at the same moment. This is called jitter.", "साथ में एक छोटी random देरी भी जोड़िए। वरना सारे apps एक ही पल में लौट आएँगे। इसे jitter कहते हैं।", 5, ["Jitter"])]),
  ("how", "Step 3: The Circuit Breaker", [
   ({"cut": True, "calm": ["app"], "add": ["brk"], "send": [["you", "app"], ["app", "brk", "Request"]], "bad": ["brk", "api"], "say": [["brk", "Open: no call"]], "swap": [["brk", "circuit-switch-open"]]}, "What if the kitchen stays closed for long? Put a circuit breaker in between. After too many failures it opens, and no call goes through.", "अगर kitchen लंबे समय तक बंद रहे तो? बीच में एक circuit breaker लगाइए। बहुत सारे failures के बाद वह open हो जाता है, और कोई call आगे नहीं जाती।", 6, ["Circuit breaker"]),
   ({"calm": ["api"], "good": ["brk"], "send": [["brk", "api", "One test call"], ["api", "brk", "It works"]], "say": [["brk", "Closed: calls flow"]], "swap": [["brk", "circuit-switch-closed"]]}, "After a while, it lets a few test calls through. This is half-open. If they work, the breaker closes, and everything flows again.", "थोड़ी देर बाद वह कुछ test calls जाने देता है। इसे half-open कहते हैं। वे सफल हों, तो breaker close हो जाता है, और सब फिर चलने लगता है।", 7, ["Half-open"])]),
  ("how", "Step 4: Plan B", [
   ({"add": ["bk"], "bad": ["api", "brk"], "send": [["brk", "bk", "Fallback"], ["bk", "brk", "Answer"]], "good": ["bk"], "swap": [["brk", "circuit-switch-open"]], "icon": [["api", "urgent", "shake", "bad"]]}, "While the breaker is open, use plan B. Another model, another region or another platform answers. This is a fallback.", "जब तक breaker open है, plan B चलाइए। दूसरा model, दूसरा region या दूसरा platform जवाब देता है। इसे fallback कहते हैं।", 8, ["Fallback"]),
   ({"add": ["less"], "send": [["brk", "less", "We reply by email soon"]]}, "And if plan B fails too, offer less, but stay useful. This is graceful degradation.", "और अगर plan B भी न चले, तो कम दीजिए, पर काम का दीजिए। इसे graceful degradation कहते हैं।", 8, ["Graceful degradation"])]),
  ("how", "Exam Trap: A Refusal Is Not an Error", [
   ({"drop": ["less"], "calm": ["bk", "brk"], "good": ["api"], "send": [["api", "brk", "Status 200"], ["brk", "app", "stop_reason: refusal"]], "swap": [["brk", "circuit-switch-closed"]], "icon": [["app", "hand-stop", "pulse", "bad"]]}, "Now an exam trap. When Claude declines, the status is 200. It looks like success, so automatic retries do not see it. Always read the stop reason.", "अब exam का एक trap। जब Claude मना करता है, तब status 200 होता है। वह सफलता जैसा दिखता है, इसलिए automatic retry उसे पकड़ता नहीं। हमेशा stop reason पढ़िए।", 9, ["Refusal", "Stop reason"]),
   ({"add": ["safe"], "good": ["safe"], "send": [["app", "safe", "Refusal"], ["app", "brk", "Cut off: more max_tokens"]], "icon": [["app", "scissors", "shake"]]}, "A refusal goes to a safety path, not back to the same model. And if the answer was only cut off, raise the token limit.", "Refusal को safety path पर भेजिए, उसी model के पास वापस नहीं। और अगर जवाब बस बीच में कट गया हो, तो token limit बढ़ाइए।", 10, ["Safety path"])]),
  ("example", "Friday Evening", [
   ({"drop": ["safe"], "look": ["you", "app", "brk", "api"], "bad": ["api"], "send": [["you", "app", "Where is my order?"], ["app", "brk"], ["brk", "api"], ["api", "brk", "Error 529"]], "icon": [["api", "urgent", "shake", "bad"]], "shake": ["api"]}, "Friday evening in a support chat. A customer asks a question, and the API is overloaded. The app pauses, tries again, and it fails again.", "शुक्रवार की शाम, एक support chat। Customer सवाल पूछता है, और API overloaded है। App थोड़ा ठहरता है, फिर कोशिश करता है, और फिर fail होता है।", None),
   ({"good": ["bk", "you"], "bad": ["brk"], "send": [["brk", "bk", "Question"], ["bk", "brk", "Answer"], ["brk", "app"], ["app", "you", "It arrives tomorrow"]], "swap": [["brk", "circuit-switch-open"]], "icon": [["you", "circle-check", "pulse", "good"], ["app", "bell-ringing", "shake"]]}, "The breaker opens, and the backup model answers. The customer notices almost nothing, and your team gets an alarm.", "Breaker open होता है, और backup model जवाब देता है। Customer को लगभग कुछ पता नहीं चलता, और आपकी team को alarm मिल जाता है।", None)]),
  ("recap", "First the Reason, Then the Action", [
   ({"calm": ["api", "bk", "you", "brk"], "panel": {"title": "WHAT DO YOU DO?", "rows": ["429 | wait, send less", "529 | backoff and jitter", "400 | repair the request", "Refusal | safety path", "Cut off | raise max_tokens", "Long failure | breaker, plan B", "= First the reason"]}}, "Remember one rule for the exam: first find the reason, then choose the action. One action for every problem is almost always wrong.", "Exam के लिए एक rule याद रखिए: पहले वजह पहचानिए, फिर कदम चुनिए। हर समस्या के लिए एक ही कदम लगभग हमेशा गलत होता है।", None, ["Circuit breaker", "Fallback"])])],
 (["Resilience means that your app stays useful when the API is busy, slow or says no.", "Retry, circuit breaker and fallback work together."],
  ["Errors are normal in production.", "Retries without a pause make an overload worse."],
  ["Read the error code or the stop reason.", "Retry short problems with backoff and jitter.", "Open a circuit breaker when failures continue.", "Switch to a fallback, or offer a simple mode."],
  ["Support chat: error 529, two retries, the breaker opens, the backup model answers.", "UPI payment app: the bank does not respond, so the app shows \"pending\" and does not press Pay again and again.", "Train booking at 10 am: too many requests of your own bring a 429, so you use a queue.", "Food delivery: the map service is down, so the app shows the address as text. This is graceful degradation.", "House wiring: the fuse opens before the cable burns. A circuit breaker in software does the same."]),
 [("API", ["Claude API", "Request"], "An API is the door through which your app talks to Claude.", "Your app and the model are on different computers.", "The app sends a request. The API answers with a status and a text.", "The waiter brings the order to the kitchen.", "API वह दरवाज़ा है जिससे आपका app Claude से बात करता है।"),
  ("Error 429", ["429", "Rate limit", "429: my limit"], "Error 429 means that your organization reached a rate limit.", "The limit is yours, so other customers can still work.", "Wait. Respect retry-after. Send fewer requests or use a queue.", "You sent too many requests in one minute.", "Error 429 यानी आपकी अपनी rate limit पूरी हो गई।"),
  ("Error 529", ["529", "Overloaded", "529: API is busy"], "Error 529 means that the API is overloaded for a short time.", "It can happen with high traffic from all users.", "Wait with backoff and jitter. If it continues, use a fallback.", "The kitchen is full.", "Error 529 यानी API अभी overloaded है।"),
  ("Error 400", ["400", "400: my order is wrong"], "Error 400 means that something in your request is wrong.", "The same request will fail again.", "Read the message. Repair the request. Send it once more.", "A field has the wrong format.", "Error 400 यानी आपकी request में गलती है।"),
  ("Retry storm", ["Again!"], "A retry storm is many clients that repeat their requests at the same time.", "It keeps an overloaded service down.", "Everybody fails. Everybody repeats at once. The load grows.", "All customers shout into the kitchen together.", "Retry storm यानी सब clients का एक साथ बार-बार request भेजना।"),
  ("Exponential backoff", ["Backoff", "Short pause, try 1", "Longer pause, try 2"], "Exponential backoff means that every pause is longer than the last one.", "The service gets time to recover.", "Fail. Wait a little. Fail. Wait longer. Stop after a few tries.", "Wait one second, then two, then four.", "Exponential backoff यानी हर बार पहले से ज़्यादा रुकना।"),
  ("retry-after", ["retry-after header"], "Retry-after is a header that says how long you should wait.", "The server knows better than you when it is ready.", "Read the header. Wait that long. Then try again.", "retry-after: 20 means wait twenty seconds.", "retry-after header बताता है कि कितनी देर रुकना है।"),
  ("Jitter", ["Plus a random delay", "Random delay"], "Jitter is a small random delay before a retry.", "Without it, all clients come back at the same second.", "Calculate the pause. Add a random part. Then send.", "One app waits 2.1 seconds, another 2.7.", "Jitter यानी retry से पहले छोटी random देरी।"),
  ("Circuit breaker", ["Breaker", "Open: no call", "Closed: calls flow"], "A circuit breaker stops calls to a service that keeps failing.", "Your app does not wait for calls that will fail anyway.", "Closed: calls flow. Open: calls are blocked. Half-open: a few tests.", "Like the fuse in your house.", "Circuit breaker बार-बार fail होने वाली service की calls रोक देता है।"),
  ("Half-open", ["One test call"], "Half-open means that the breaker lets a few test calls through.", "A service that recovers should not be flooded at once.", "The timer ends. A test call goes out. Success closes the breaker, failure opens it again.", "One guest tries if the kitchen is open again.", "Half-open यानी breaker कुछ test calls जाने देता है।"),
  ("Fallback", ["Plan B", "Backup model"], "A fallback is another way to get the answer.", "The customer gets help although the first way is down.", "The first way fails. The app switches to another model, region or platform.", "A second kitchen cooks the order.", "Fallback यानी जवाब पाने का दूसरा रास्ता।"),
  ("Graceful degradation", ["Simple mode", "We reply by email soon"], "Graceful degradation means to offer less, but stay useful.", "A small service is better than a white error page.", "Decide what is really needed. Offer only that until all is well.", "A saved answer or a message: we reply soon.", "Graceful degradation यानी कम सुविधा, पर काम चलता रहे।"),
  ("Refusal", ["stop_reason: refusal"], "A refusal means that Claude declined the request. The status is still 200.", "Error handlers do not see it.", "Read stop_reason. Discard partial text. Use a safety path or another model.", "The answer is empty and the stop reason says refusal.", "Refusal यानी Claude ने मना किया, पर status 200 ही रहता है।"),
  ("Stop reason", ["stop_reason", "Cut off: more max_tokens"], "The stop reason says why Claude stopped writing.", "It tells you what to do next.", "end_turn: finished. max_tokens: cut off. refusal: declined. tool_use: run the tool.", "max_tokens means the answer was cut off.", "Stop reason बताता है कि Claude ने लिखना क्यों रोका।"),
  ("Safety path", [], "A safety path is the planned way for declined requests.", "To send the same request again usually brings the same refusal.", "Show a clear message. Log it. Send it to a person or another allowed model.", "The chat offers to connect a support person.", "Safety path यानी मना की गई requests के लिए तय रास्ता।")],
 [(2, "Your app gets error 529 at noon. Your own usage is far below the limit. What does it tell you?", ["Your API key has expired", "The API is overloaded for a short time", "Your request has a wrong format", "You reached your own rate limit"], 1, "529 is about the API. 429 would be about your own limit."),
  (3, "A thousand clients fail at the same second and all wait exactly 2 seconds. What is missing?", ["A longer prompt", "A bigger max_tokens value", "A new API key", "Jitter, a random part in the pause"], 3, "Without jitter they all come back together."),
  (4, "The API has failed for ten minutes. Every customer waits for three slow retries. What is the best next step?", ["Open a circuit breaker and use a fallback", "Raise the number of retries to ten", "Remove the pause between the retries", "Ask the customers to reload the page"], 0, "The failure is not short any more, so stop the calls and use plan B."),
  (6, "Some answers are empty, but your error dashboard shows zero errors. What do you check first?", ["The Wi-Fi of the customers", "The price of the model", "The stop reason, it may be a refusal", "The size of the server"], 2, "A refusal comes with status 200, so error counts do not show it."),
  (6, "One handler repeats every failed or incomplete answer three times. Which change is best?", ["Repeat five times instead of three", "Choose the action by reason: wait, raise the limit or use the safety path", "Tell the model in the prompt to always answer completely", "Repeat only at night when it is quiet"], 1, "A rate limit, a length stop and a refusal need three different actions.")]))

# ---- practice after every step: scene|question|right|wrong|wrong|wrong|why. And real problems with their solution
PRACTICE = {"cd-13-resilience": """
0|In our story, what is the Claude API?|The kitchen|The waiter|The customer|The bill|Your app is the waiter that carries the order.
0|What does your app send to the API?|A request|A password for the customer|A finished answer|An invoice|The API answers the request.
0|Who talks directly to the customer?|Your app|The Claude API|The circuit breaker|Anthropic support|The customer sees only your app.
1|What does error 529 say?|The API is overloaded for a short time|Your key is wrong|Your text is too short|You must pay|It can happen to all users.
1|What is a retry storm?|Many clients repeat at the same time without a pause|A very long answer|A test of the network|A slow keyboard|It makes the overload worse.
1|Your app repeats a failed call 50 times in one second. What do you change first?|Add pauses and a limit for the retries|Repeat 100 times|Hide the error|Use a longer prompt|More calls would only add load.
2|You get a 429. Whose limit is reached?|The limit of your own organization|The limit of all users|The limit of the browser|No limit at all|429 is a rate limit error.
2|You get a 400. What is the right step?|Repair the request|Send it again at once|Open the circuit breaker|Change the region|The same wrong request fails again.
2|Which pair is correct?|429 is my limit, 529 is a busy API|429 is a busy API, 529 is my limit|Both mean a wrong key|Both mean a refusal|This pair is a typical exam trap.
3|The pauses are 1, 2 and 4 seconds. What is this?|Exponential backoff|Jitter|A fallback|Streaming|Every pause is longer than the last one.
3|The answer has a header retry-after: 20. What do you do?|Pause 20 seconds|Pause 1 second|Send 20 requests|Ignore it|The server says when it is ready.
3|Why do you add jitter?|So that clients do not all come back together|To make the answer longer|To save tokens|To hide errors|The random part spreads the load.
4|The breaker is open. What happens to a call?|It fails at once and does not reach the API|It goes through as usual|It is sent twice|It gets a longer answer|Open means blocked. This is easy to mix up.
4|What does half-open mean?|A few test calls may go through|Half of the answer is missing|Half of the customers are blocked|The price is lower|Success closes the breaker again.
4|When is a breaker better than more retries?|When the failure lasts long|When one single call fails|When the prompt is too long|When the answer is good|Retries are for short problems.
5|Which one is a fallback?|Another model answers|The same call again|A longer pause|A new logo|The way to the answer is different.
5|Search is down, so the shop shows only the top ten products. What is this?|Graceful degradation|A retry storm|Error 400|Jitter|Less service, but still useful.
5|Your fallback model was never tested. What is the risk?|It may give bad answers exactly when you need it|None, all models are the same|The breaker cannot open|The key expires|Test plan B before the emergency.
6|Claude declines a request. Which HTTP status do you see?|200|429|500|529|A refusal is a normal response.
6|The stop reason is max_tokens. What happened?|The answer was cut off at the limit|Claude declined|The API was overloaded|The answer is complete|Raise the limit or continue the answer.
6|Why does the automatic retry not see a refusal?|It looks at errors, and a refusal is not an error|It is switched off at night|It reads only Hindi|The answer is too long|So your code must read the stop reason.
7|What does the customer notice when plan B works well?|Almost nothing|A white page|An error code|A new login|That is the goal of resilience.
7|Why does the team still need an alarm?|The main way is down, and somebody must look at it|To wake the customer|To stop plan B|To delete the logs|A fallback hides the problem, it does not solve it.
7|What is the right order?|Retry with pauses, then breaker, then fallback|Fallback, then 100 retries|Breaker first, then no action|Refusal, then retry|Short problems first, long ones after.
"""}
CASES = {"cd-13-resilience": [
 ["The support chat dies every evening", "At 7 pm many users come. The API sends 529, and the app repeats at once, again and again.", "Backoff with jitter, at most 2 retries, then a circuit breaker and a backup model.", "Most customers get an answer, and the team sees an alarm instead of angry calls."],
 ["A nightly report brings a wave of 429 errors", "5,000 documents are sent in the same minute. The limit of the organization is reached.", "Put the documents into a queue and send them slowly, or use the Batch API, because nobody needs the report at once. Respect retry-after.", "The report is ready in the morning, and the daytime chat keeps its share of the limit."],
 ["Empty answers, but the dashboard is green", "Claude declined some requests. The status is 200, so nobody counted them as a problem.", "Read stop_reason on every response. Count refusals separately. Send them to a safety path or an allowed fallback model.", "The team sees the real number and can repair the prompt or the flow."],
 ["A contract summary stops in the middle of a sentence", "The stop reason is max_tokens. The code repeats the same call three times and gets the same half answer.", "Raise max_tokens or let Claude continue the answer. Do not repeat the same call.", "The summary is complete, and three useless calls are saved."]]}
def practice(id, n):
    import random; out = {}
    for l in PRACTICE[id].strip().splitlines():
        f = l.split("|"); assert len(f) == 7, l
        k, q, right, *wrong, why = f; o = [right] + wrong; assert len(set(o)) == 4 and 0 <= int(k) < n, l; random.Random(id + q).shuffle(o); out.setdefault(k, []).append({"q": q, "options": o, "answer": o.index(right), "why": why})
    assert all(3 <= len(x) <= 4 for x in out.values()); return out
for m in M: m["practice"] = practice(m["id"], len(m["story"]["scenes"])); m["cases"] = [dict(zip(("title", "why", "fix", "result"), c)) for c in CASES[m["id"]]]; assert 3 <= len(m["cases"]) <= 4

from ccdv_text import build
ORDER = ["Foundation", "Agent Architecture", "Production and Reliability", "Observability", "Debugging and Incidents", "Evaluation and QA", "Cost and Latency", "Guardrails and Security", "Agent Fleets"]
_part = lambda m: m["week"].split(": ", 1)[1].split(",")[0]
M = sorted(M + build(), key=lambda m: ORDER.index(_part(m)))
for _p in ORDER:
    for _i, m in enumerate([m for m in M if _part(m) == _p]): m["week"] = "CCDV-P: %s, lesson %d" % (_p, _i + 1)

OUT = {"key": "ccdv", "title": "Claude Developer Professional (CCDV-P) preparation", "about": "From zero to exam level, told as one restaurant story. Facts come from Anthropic's exam guide and documents. This is a private practice course, not an official one.", "modules": M}
if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(d, "course_ccdv.json"), "w", encoding="utf-8") as h: json.dump(OUT, h, ensure_ascii=False, indent=1)
    print([(m["id"], len(m["story"]["scenes"]), sum(len(s["lines"]) for s in m["story"]["scenes"])) for m in M])
