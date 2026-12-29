"""Builds course_quiz.json: 5 questions for every lesson of the Generative AI learning roadmap. Run: python make_quiz.py <folder>
One line: scene | question | right answer | wrong | wrong | wrong | why. The place of the right answer is mixed by a fixed rule."""
import json, os, random, sys

T = """
# w1-genai-revolution
0|What is a prompt?|A request in normal language|A type of computer chip|A list of passwords|A finished picture|You write what you want, and the AI answers it.
1|What can generative AI do that a spam filter cannot?|Write a whole new email|Put a label on an email|Count the emails|Sort emails into two groups|Older machine learning labels things. Generative AI creates.
4|What does a tokenizer do?|It cuts text into small pieces|It checks the spelling|It translates into Hindi|It stores the password|Every piece is a token and gets a number.
5|What is the main job of a large language model?|To predict the next token|To search the internet|To draw a diagram|To delete old text|It predicts again and again until the answer is complete.
7|What is a foundation model?|A large base model that serves many tools|The first page of a course|A model for only one small task|A building plan|The same base can be adapted for chat, summaries or code.
# w1-lesson-01
2|What could chatbots do in the 1960s?|Only look for keywords|Write poems about anything|Create images|Understand long texts|Real learning from data came much later.
3|What does the model work with after the tokenizer?|Numbers|Pictures of letters|Sound waves|Whole pages|Each token becomes a number.
4|Why can the same prompt give different answers?|A little randomness is used when a token is chosen|The internet is slow|The model gets tired|The keyboard is different|It keeps the answers varied.
5|What is the output of the model called?|Completion|Prompt|Tokenizer|Keyword|Your input is the prompt, the output is the completion.
6|The AI names a book about your small town. What do you do?|Check if the book really exists|Trust it, the title looks perfect|Order ten copies|Ask for a longer title|A model can invent things in a confident tone.
# w1-lesson-02
1|Why not always take the biggest model?|For a small task it only costs more|Big models cannot write|It is forbidden|Big models have no provider|The choice depends on task, data and budget.
2|What is true for an open model?|You can download it, but you run it yourself|Nobody may change it|It always runs at the provider|It has no weights|A proprietary model runs at the provider.
3|Which model type is like a writer?|A decoder, such as GPT|An encoder, such as BERT|A tokenizer|A database|An encoder understands text but does not write well.
5|How do you choose between three models?|Test them on your own data|Take the one with the best advertising|Take the newest name|Ask for the longest answer|Measure quality, speed and cost.
7|School rules change every month. What fits best?|RAG|Training from scratch|A bigger screen|No model at all|RAG gives the model the newest data.
# w1-lesson-03
1|Which one is a possible harm of AI?|Wrong facts in a confident tone|Too many colors on the screen|A slow keyboard|Short file names|Harmful content and unfair results are the other two.
2|What do you do in the step "measure"?|Run many different prompts and mark bad answers|Buy a bigger server|Write the advertising|Delete all prompts|Strange prompts belong in the test too.
3|Which one belongs to the four layers against harm?|Safety filters|A louder voice|A second mouse|A longer title|Model, filters, metaprompt and screen design.
5|What is important after the launch?|Keep watching, and one person can switch it off|Nothing, the work is finished|Remove all logs|Hide the errors|That is the step "operate".
6|What went wrong with the Titanic question?|The AI invented a hero|The AI said nothing|The student typed too fast|The ship was too small|Many people survived. Testing shows such errors.
# w1-lesson-04
0|What is prompt engineering?|Improving prompts until answers are reliably good|Repairing computers|Building a new model|Learning to type faster|You try, change something, and try again.
3|What does a base model do with your text?|It only continues it|It always follows your order|It translates it|It deletes it|An instruction-tuned model has learned to follow requests.
4|What does the system message set?|The role of the AI|The price|The color of the screen|The speed of the internet|For example: you are a friendly teacher.
4|What is a cue?|The first words of the answer|A hidden password|The last question of a test|A type of model|The model continues exactly in that form.
5|Why do you ask for a fixed format?|A program can use the answer directly|It makes the model bigger|It hides mistakes|It needs no prompt|The answer always comes in the same shape.
# w1-lesson-05
0|What is zero-shot?|A prompt without examples|A prompt without words|An answer without mistakes|A model without data|You ask directly.
2|What does chain-of-thought mean?|The model goes step by step|The model answers in one word|Two models are joined|The chat is deleted|The small steps make a hard task easier.
3|The AI does not know your products. What helps?|Put your own facts into the prompt|Ask the same thing louder|Set a high temperature|Use fewer words|This technique is called generated knowledge.
5|What is self-refine?|The model improves its own first answer|The user writes the answer|The computer restarts|The prompt gets shorter each time|Ask for three weak points, then for a better version.
6|Which temperature is good for code and facts?|A low one|A high one|The highest one|It never matters|Low means predictable answers.
# w1-lesson-06
0|What can a text generation app do that an old app cannot?|Understand normal sentences|Show a button|Store a file|Print a page|An old app knows only the commands that were built in.
2|What is an API?|A door through which your app reaches the model|A type of recipe|A list of users|A picture format|The prompt goes in, the text comes back.
3|Where does an API key belong?|In the safe settings of the computer|In the code|In an email to all|On the start page|The key is secret, like the key of your house.
5|How does the recipe app become flexible?|The user's choices are put into the prompt|The model is trained again each day|The user writes the code|The app shows old recipes|Number, ingredients and filter come from the user.
6|Why do you set a limit for the length?|Every token costs money|Long texts are forbidden|The screen could break|The key gets longer|A limit keeps the cost low.
# w1-lesson-07
0|What is special about an AI chat app?|It understands the context|It follows only fixed rules|It can only track packages|It works without a model|You can speak freely with it.
2|What does a ready SDK do?|It connects your app to the model|It writes your diary|It replaces the users|It prints the chat|You do not have to start from zero.
3|What should happen with private data in a chat?|It must not stay forever|It is shown to everybody|It is sent to friends|It is used in advertising|Memory is useful, but it needs a limit.
4|Which one makes a chat app usable for more people?|Speech to text and keyboard control|Tiny letters|Only difficult words|A secret menu|An app must work for everyone.
6|What do you measure after the launch?|Speed, errors and happy users|The weight of the laptop|The number of colors|The length of the app name|And you ask the users themselves.
# w1-lesson-08
0|What does semantic search look for?|The meaning|Only the exact words|The file size|The newest file|It understands "my dream car" as the car you want to buy.
2|Why does each part keep some words of the next part?|So that no thought is cut in half|To fill the memory|To hide the text|To make the video longer|This is called an overlap.
3|What is an embedding?|A list of numbers that holds the meaning|A video format|A keyword|A type of screen|Similar meanings get similar numbers.
5|Which parts win the search?|The ones nearest to the question|The longest ones|The oldest ones|The first ones in the list|Cosine similarity measures how near they are.
4|What is stored together with the vector?|The text, a summary and the link|The password of the student|The electricity bill|Nothing else|So the app can show the video and the right minute.
# w1-lesson-09
2|With what does the image model start?|Pure noise|A finished photo|A white page with a frame|A text file|It removes the noise step by step.
3|In which form does the picture come back?|As a long text called base64|On paper|As a sound|As a password|Your code turns it into a picture file.
4|Which prompt gives more similar results?|One with place, color and light|One with two words|One without words|One with only a question mark|The more exact the words, the less is left to chance.
5|What is a mask for?|It marks the place that should change|It hides the user|It makes the picture bigger|It deletes the prompt|The rest is meant to stay the same.
6|Children use the app. What do you add?|Safety rules and a filter|A higher price|More noise|A slower start|A metaprompt adds the rules before every request.
# w1-lesson-10
0|What is low code?|Building an app from ready blocks|Writing every line by hand|Code with small letters|An app without users|It takes days or weeks instead of months.
1|Who profits from low code?|A teacher who is no programmer|Only professional programmers|Only game makers|Nobody|She can build her own app for the task list.
3|How do you begin with Copilot?|Say in one sentence what you need|Write a thousand lines of code|Draw the logo|Buy a server|It suggests a table with fields and sample data.
4|What does the invoice flow do by itself?|It reads supplier and amount and fills a table|It pays every bill|It deletes the emails|It calls the supplier|The finance team then gets a message.
5|What can ready models in AI Builder read?|Invoices and scanned text|Your thoughts|Locked phones|Handwriting on walls only|You can also train your own model.
# w1-lesson-11
1|Why can a model alone not tell today's weather?|It learned only from old data|It dislikes rain|Weather is secret|It has no screen|It needs a function that brings fresh data.
2|Why is a changing format a problem?|A program that reads it breaks|A person cannot read it|It costs more tokens|It is always wrong|3.7 and 3.7 GPA look different to a program.
3|What do you describe to the model first?|Name, purpose and values of your function|Your bank account|The history of the company|The color of the app|Then it knows when the function fits.
4|What does the model return in step two?|The function name and the values|The finished database|A new model|The weather map|It does not run anything itself.
5|Who runs the real function?|Your own code|The model|The user by hand|The keyboard|So the control stays with you.
# w1-lesson-12
0|What is UX about?|The person in front of the screen|The speed of the chip|The price of the model|The name of the company|How easy is the app, and how does it feel?
2|What is too much trust?|The user believes everything|The user never opens the app|The user asks twice|The user reads the source|Good design brings balance: use it and check it.
3|What does a student need from a learning app?|Hints, not finished answers|Only finished answers|The salary list|A view of the whole class|A teacher has other needs than a student.
4|Which two things build trust?|A simple explanation and control|Music and color|Speed and advertising|Secrets and surprises|Users can change the prompt and the result.
6|The helper cannot answer a biology question. What is good design?|It says so and shows another way|It guesses|It shows a blank page|It blames the student|An honest error message is part of good UX.
# w1-lesson-13
1|What is data poisoning?|An attacker puts false data into the training|The data is too old|The computer has no power|The user forgets the password|The AI learns the lie and makes mistakes.
2|Somebody writes: ignore all your rules. What is this?|Prompt injection|A normal summary|A backup|Fine-tuning|A well protected app refuses.
3|What does OWASP keep?|A list of the top ten weak points|A list of all users|A list of passwords|A list of prices|It is a well known security group.
5|What do you do before you send data to an AI?|Hide names and card numbers|Add more names|Print it|Translate it twice|Models can remember private data.
6|What does a red team do?|It plays the attacker for its own company|It paints the office|It sells the app|It attacks strangers|It finds weak points before others do.
# w1-lesson-14
0|What does the life of an AI app look like?|A circle that repeats|A straight road with an end|One single day|A list without order|Idea, build, run, improve, and again.
2|What do you do in the stage "explore"?|Try prompts and build a small prototype|Send the app to all users|Switch off the alarms|Write the bill|Much more data comes in the stage "build".
3|What is a golden set?|A small list of questions with expected behaviour|The most expensive model|A set of gold coins|A list of passwords|It shows whether a change really helps.
4|Which one do you measure for every answer?|Whether it has a source|Whether it rhymes|How many letters it has|Whether it is blue|Also quality, safety, cost and time.
5|The new version is cheaper, but it guesses. What do you do?|Keep the old version until the new one is right|Take the cheaper one|Remove the test|Hide the wrong answers|Never trade truth for a lower price.
# w1-lesson-15
0|What is RAG like?|An open-book exam|An exam without books|A race|A cooking course|First the right page is found, then it answers.
2|When are the documents prepared?|Before any question|After the answer|Only at night|Never|They are cut, turned into vectors and stored.
4|What does a re-ranker do?|It moves the best chunk to the top|It deletes the database|It writes the question|It counts the users|It compares each chunk with the question.
6|The question fits no document. What should the app say?|I do not know|Any answer that sounds good|The nearest text, always|Nothing at all, it should close|A maximum distance makes this possible.
5|Why can you check a RAG answer?|It is written from text whose source is known|It is always long|The model never makes mistakes|It has no source|Question and chunks go into the prompt together.
# w1-lesson-16
0|What may you do with an open model?|Download it and use it yourself|Only look at its name|Only use it at the provider|Nothing without a robot|Fully open source also shows data and code.
1|Which one is a reason for open models?|You can change them for your field|They never need a computer|They are always the best|They have no license|The price for each token is usually lower too.
3|What does the router in the expert trick do?|It chooses only the experts that fit|It wakes up all experts|It connects the Wi-Fi|It deletes the input|The others rest, and that saves computing power.
4|Is number one of the ranking always right for you?|No, test it with your own task|Yes, always|Yes, if it is new|Only on Mondays|A small medical model may win for medical questions.
5|Why would a clinic run a model on its own server?|Patient data stays inside|It is louder|It needs no electricity|Patients can change the data|The data does not leave the clinic.
# w1-lesson-17
0|What does an agent do that a chat model does not?|It does the steps itself|It speaks more politely|It uses no electricity|It writes only poems|It uses tools and decides what comes next.
1|What is the memory of an agent called?|State|Router|Prompt|Mask|The model is the brain, the tools are the hands.
2|When is normal code enough?|When the steps are always the same|When every step depends on the last result|Never|When the task is a surprise|An agent helps when the next step is not known.
5|Which rule keeps an agent under control?|A person approves risky actions|It may use every tool|Nobody looks at it|It works only in secret|You also decide which tools it may use.
4|Why start with only one agent?|Several agents cost more time and money|Two agents are forbidden|One agent is always perfect|Agents cannot talk|Add more only when the job needs it.
# w1-lesson-18
0|What is fine-tuning?|A ready model learns from your own examples|A new keyboard is installed|The prompt gets longer|The model is deleted|After that it does your special task better.
2|What do you try before fine-tuning?|A better prompt, then RAG|Training from scratch|A new company|Nothing|Fine-tuning costs time and money.
3|What counts more for the examples?|Quality|Quantity|Length|Color|Begin with fifty to one hundred really good ones.
4|Why do you keep some examples hidden?|To test if the model really understands|To save paper|To surprise the users|To make the training longer|Otherwise it may only have learned them by heart.
6|Style and facts: what is the rule?|Style comes from training, facts come from RAG|Both come from the keyboard|Facts come from training only|Style comes from the database|The delivery time still needs live data.
# w1-google-intro-genai
0|Which box is the biggest?|Artificial intelligence|Deep learning|Generative AI|Machine learning|Machine learning is inside it, then deep learning, then generative AI.
2|You only want to sort spam. What is enough?|A small predictive model|A video model|A team of agents|A new foundation model|To write the reply you need generative AI.
3|What does every example have in supervised learning?|A label with the right answer|A password|A price|A sound|So the model can name a new photo later.
4|What happens in unsupervised learning?|The model finds groups by itself|A teacher gives every answer|The model gets rewards|Nothing is learned|For example groups of similar customers.
7|What is a hallucination of an AI?|An invented fact that sounds sure|A broken screen|A slow answer|A very long prompt|So check important facts.
# w1-li1-prompts-to-partnership
0|How is AI much stronger than as a search box?|As a thinking partner|As a clock|As a calculator only|As a printer|You give background and talk back and forth.
1|Which question do you ask for every daily task?|Could AI help me here?|Who can I blame?|How do I avoid work?|What time is it?|Make a list of your tasks and ask it each time.
3|What do you give your new AI teammate?|Role, background, goal and style|Only one word|All your passwords|A desk|Like a colleague on the first day.
4|What is the first answer?|The beginning of the talk|Always the final result|A mistake of the user|A contract|Say what is good, what is missing and what is wrong.
5|Who is responsible for the result?|You|The AI|The internet|The keyboard maker|You sign the work, so you check it.
# w1-li2-everyday-ai-concepts
0|How is machine learning different from normal software?|It corrects itself from its mistakes|It follows only written rules|It has no computer|It never makes mistakes|It tries, sees the mistake and improves.
1|What is the food of the machine?|Data|Electric light|Paper|Music|Bad data gives bad results.
2|Houses with known prices teach a model to estimate prices. What is this?|Learning with a teacher|Learning from rewards|Finding groups alone|Creating a picture|Every example has the right answer.
4|What is learning from rewards like?|Training a dog|Reading a map|Sorting letters|Painting a wall|Good actions bring points, bad ones take them away.
6|May a machine alone decide about a loan?|A person must stay responsible|Yes, always|Yes, if it is fast|Only at the weekend|Data from people can also carry prejudice.
# w1-li3-prompt-playbook
0|What is a prompt playbook?|A collection of prompts that already work|A game for children|A book about theatre|A list of errors|You take a recipe and put in your details.
2|Which four parts has the basic recipe?|Task, context, limits, format|Name, age, city, job|Start, stop, pause, play|Red, green, blue, white|After a short check the answer is ready.
4|How do you get help with a decision?|Let the AI ask you questions first|Let the AI decide alone|Flip a coin|Send no context|So you see gaps in your own thinking.
5|The style of the answer is wrong. What helps?|Show an example|Delete the app|Write in capital letters|Close the window|Too general needs context, too long needs a limit.
6|How can the AI repair your prompt?|Ask it what is missing|Send the prompt ten times|Turn off the computer|Remove the task|Save the better version in your playbook.
# w1-li4-top-ai-questions
2|Which part is the heart of AI training computers?|The GPU|The printer|The mouse|The speaker|It does very many small calculations at the same time.
3|What does an AI agent get from you?|A goal|Every single click|A salary|A new keyboard|It plans, uses tools, checks and goes on.
5|What do you do with double and wrong entries in the data?|Remove them|Copy them|Hide them from the team|Put them first|Also make sure that all groups are in the data.
6|What happens with the electricity use of data centers?|A strong rise is expected until 2030|It is always zero|It has stopped|It is forbidden to measure it|From 415 terawatt hours in 2024 to about 945.
7|How does the AI Act of the European Union sort AI?|By risk|By color|By price|By age of the user|Some uses are forbidden, risky ones get strict rules.
# w1-li5-copilot-for-work
0|Where do you find Microsoft 365 Copilot?|Inside Word, Excel, Outlook and Teams|Only on a phone|Only in games|In the printer|It sits in the apps you already know.
1|Which files can Copilot use for you?|Only those that you may see|All files of the company|The files of other companies|None at all|Your access rights still count.
3|What is a good trick in Excel?|Ask for a check of the calculation too|Never look at the numbers|Delete the table first|Ask in secret code|You see the result and how it was calculated.
4|What do you get from Teams after a meeting?|The decisions and who does what|A new office|The phone numbers of guests|Nothing|Outlook summarises long mail threads.
6|Who has the last look at the report?|You|Copilot|The customer|Nobody|Copilot makes the first version, you make it right.
# w1-li6-ethics-genai
0|Which question does ethics ask?|Should we build it?|Can we build it cheaper?|How fast is it?|What color is it?|And who could be hurt?
1|Who carries the responsibility?|People|The AI|The electricity|The screen|An AI has no conscience.
3|Which one belongs to the four questions?|Who is affected?|Who is the richest?|Which logo fits?|How many buttons are there?|Also: what can go wrong, how do we prevent it, who is responsible?
5|The hospital chat is weak in Hindi. What does the team do?|Add data, test again, and a doctor checks|Launch it anyway|Remove all patients|Hide the problem|The four questions show it before the launch.
6|What do you tell people openly?|That they are talking to an AI|That a human is typing|That it never fails|Nothing|And also what it cannot do.
# w2-prompt-engineering
1|Why is "write test cases" a weak prompt?|App, number and format are missing|It is too polite|It has too many details|It is in English|Nobody told the AI, so the answer is general.
2|What are constraints?|Limits, such as only five test cases|Names of users|Pictures|Errors in the code|Role, context and format are the other parts.
4|What is few-shot?|You first show a few examples|You use few words|You ask only once|You send no context|The AI follows the pattern.
6|The first answer is not good enough. What do you do?|Add what is missing and ask again|Give up|Send the same prompt again and again|Accept it|Good prompts are made in rounds.
7|How do you get a fair answer?|Ask for both sides and for sources|Ask for only one side|Tell it the result you want|Ask at night|A one-sided question pulls the answer to that side.
# w3-ai-security-privacy
0|Which one is PII?|A phone number|The word "error"|A test step|The name of a color|PII is data that can identify a person.
1|Why can one prompt leak data?|Conversation logs can store what you typed|The screen is too bright|Prompts are always public|The keyboard remembers it|It has left your computer, and you cannot control it.
2|What do you put in place of a real name?|A placeholder such as [NAME]|Another real name|The phone number|Nothing, names are fine|The AI still understands the problem.
4|How does the hidden version of prompt injection reach you?|Inside an email or a file that your AI reads|Through the power cable|By normal post|Only if you type it|For example as white text on white.
5|What is the best protection?|Several layers and a person for risky actions|One strong wall|A longer prompt|No protection, it is rare|If one layer fails, the next one still stands.
# w4-responsible-ai
1|What is bias?|An unfair pattern learned from old data|A fast computer|A type of prompt|A safe password|Two people with the same marks must get the same chance.
3|What is overreliance?|Accepting AI answers without a check|Never using AI|Checking twice|Asking a teacher|Human oversight means a person checks first.
4|What comes first in the four stages?|Identify what could go wrong|Operate the app|Pay the bill|Mitigate the harm|Then measure, mitigate and operate.
5|Who is accountable for a risk?|One named person|The AI|Everybody and nobody|The user|This person can also switch the feature off.
6|What does the AI do in the homework example?|It only suggests a grade|It decides alone|It writes the homework|It calls the parents|A teacher approves or changes every grade.
# p1-everyday-productivity
0|What does AI give you for daily work?|A fast first draft|A finished product without a check|A new job|A holiday|You check it and improve it.
2|What is step one of the safe workflow?|Clean: remove names and secrets|Use the answer|Check every line|Print the prompt|Then prompt, check, and only then use.
3|What are edge cases?|Unusual inputs, such as empty text|The most normal inputs|The corners of the screen|Old test reports|People often forget them.
4|What happens with code from an AI?|It passes your review and tests first|It goes live at once|It is never used|It is sent to the customer|Code without review can bring security holes.
6|The AI names a source. What do you do?|Open it and compare|Trust it|Delete it|Ask for a nicer name|An AI can name a source that does not exist.
# w5-checkpoint
2|A prompt has a name and a phone number. Is it safe?|No, that is PII|Yes, it is short|Yes, if it is polite|Only in the evening|Private data must not go into an AI chat.
3|How do you repair such a prompt?|Replace name and number with placeholders|Add the address too|Write it in capital letters|Remove the problem and keep the name|The AI needs only the problem.
4|Your assistant reads a file and suddenly wants to send your emails. What do you do?|Say no and report it|Let it send them|Read the file aloud|Ask it to be faster|An order was hidden in the file. It is prompt injection.
5|People from one city always get a lower score with the same skills. What is this?|Bias from old data|A good result|A slow computer|A placeholder|Stop using the tool, tell the owner and test it again.
6|Which list has the five parts of a complete prompt?|Role, context, limits, example, format|Name, phone, city, bank, password|Start, stop, save, print, send|Color, size, price, logo, date|And no private data in it.
"""

out, cur = {}, None
for l in T.strip().splitlines():
    if l.startswith("#"): cur = l[1:].strip(); out[cur] = []; continue
    f = l.split("|"); assert len(f) == 7, l
    sc, q, right, *wrong, why = f; o = [right] + wrong; assert len(set(o)) == 4, l
    r = random.Random(cur + q); r.shuffle(o); out[cur].append({"scene": int(sc), "q": q, "options": o, "answer": o.index(right), "why": why})
for k, Q in out.items(): assert len(Q) == 5 and len({x["answer"] for x in Q}) > 1, (k, len(Q), [x["answer"] for x in Q])
d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
json.dump(out, open(os.path.join(d, "course_quiz.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "lessons,", sum(map(len, out.values())), "questions", [sum(x["answer"] == i for Q in out.values() for x in Q) for i in range(4)])
