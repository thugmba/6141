"""Hand-built story-order deck for Session 5.2: three businesses, one program, three changes, then: can we trust the count?"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from cycle_05_02 import svg as cycle_svg
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
here = Path(__file__).resolve().parent
old = (here / "deck_template.html").read_text()
head = old[:old.index("</style>")]
script = old[old.rindex("<script>"):].replace("[...box.querySelectorAll('pre')].some((pre) => pre.scrollHeight > pre.clientHeight + 6 || pre.scrollWidth > pre.clientWidth + 6)", "[...box.querySelectorAll('pre, .outbox')].some((pre) => pre.scrollHeight > pre.clientHeight + 6 || pre.scrollWidth > pre.clientWidth + 2)")
assert ".outbox')].some" in script
head = head.replace("<title>Session 3.1 Lecture</title>", "<title>Session 5.2 Lecture</title>")
EXTRA = """
.stack { display: flex; flex-direction: column; gap: .14in; width: 100%; min-height: 0; height: 100%; }
.mdtable td, .mdtable th { vertical-align: middle; }
.mdtable tr.best td { background: #DCFCE7; font-weight: bold; }
.check { font-size: 22pt; }
.check p { margin: 0; }
.stack .card { flex-shrink: 0; }
.outbox.wrap { white-space: pre-wrap; overflow-wrap: anywhere; }
.code-panel.w62 { width: 62%; }
.code-panel.w58 { width: 58%; }
.figbox { flex: 1 1 0; min-height: 0; display: flex; align-items: center; justify-content: center; }
.figbox img { max-width: 100%; max-height: 100%; object-fit: contain; display: block; }
.figrow { display: grid; gap: .22in; width: 100%; min-height: 0; height: 100%; }
.figrow > .figbox { height: 100%; }
.figrow > .card { align-self: center; }
pre.cmd { font: 0.85em "DejaVu Sans Mono", monospace; background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 6px; padding: .06in .14in; margin: .04in 0 .12in; white-space: pre; }
.card p { margin: .04in 0; }
.mdtable.files code { white-space: nowrap; }
.big .mdtable th, .big .mdtable td { font-size: 20pt !important; padding: .08in .12in; }
.slide.cover .cover-body { flex: 1; display: flex; flex-direction: column; justify-content: space-between; padding: .3in 0 .35in; }
.cover .sans { font-family: Arial, "Liberation Sans", Helvetica, sans-serif; }
.cover .course { color: #64748B; font-size: 14pt; letter-spacing: .14em; text-transform: uppercase; }
.cover .accent { width: 1.1in; height: 5px; background: #2251FF; margin-bottom: .32in; }
.cover .session-title { font-family: Georgia, "Times New Roman", serif; color: #051C2C; font-size: 60pt; line-height: 1.05; font-weight: normal; margin: 0 0 .26in; max-width: 12in; }
.cover .subtitle { color: #334155; font-size: 24pt; line-height: 1.3; max-width: 11in; }
.cover .meta { display: flex; gap: .5in; color: #051C2C; font-size: 15pt; border-top: 1px solid #CBD5E1; padding-top: .16in; }
.cover .meta b { color: #2251FF; font-weight: bold; margin-right: .08in; }
"""
md = (ROOT / "6141.md").read_text()
sec = md[md.index('<a id="session-05-02"></a>'):]
codes = [re.sub(r"(?m)^    ", "", c) for c in re.findall(r"```python\n(.*?)```", sec, re.S)]
outs = [re.sub(r"(?m)^    ", "", c) for c in re.findall(r"```text\n(.*?)```", sec, re.S)]
e = html.escape


def inline(t):
    t = e(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def code_html(c):
    return "\n".join(f'<span class="sec">{e(ln)}</span>' if re.match(r"\s*# \d\.", ln) else e(ln)
                     for ln in c.rstrip("\n").split("\n"))


def table(rows, cls="mdtable", rowcls=None):
    h = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
    body = ""
    for i, r in enumerate(rows[1:]):
        rc = f' class="{rowcls[i]}"' if rowcls and rowcls[i] else ""
        body += f"<tr{rc}>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'


def ul(items):
    return '<ul class="tight">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"


slides = []


def fig(name, alt):
    return f'<div class="figbox"><img src="../assets/session_05_02_fig_{name}.png" alt="{e(alt)}"></div>'


def slide(kicker, title, body, cls="body"):
    slides.append((kicker, title, body, cls))


def code_slide(kicker, title, fname, code, how, out, check, start="19", width="w62"):
    slide(kicker, title,
          f'<div class="code-panel {width} fitbox" data-start="{start}" data-floor="12"><div class="code-header">'
          '<span class="dot" style="background:#EF4444"></span><span class="dot" style="background:#F59E0B"></span>'
          f'<span class="dot" style="background:#22C55E"></span>&nbsp;{fname}<span class="ipo">Input &#8594; Process &#8594; Output</span></div>'
          f"<pre>{code_html(code)}</pre></div>"
          '<div class="notes"><div class="card fitbox how" data-start="21"><div class="tag">WHAT CHANGED</div>' + ul(how) + "</div>"
          f'<div class="card fitbox out" data-start="21"><div class="tag">OUTPUT</div><div class="outbox wrap">{e(out.rstrip())}</div></div>'
          f'<div class="check fitbox" data-start="20"><p><b>Quick Check:</b> {inline(check)}</p></div></div>')


def fig_slide(kicker, title, name, alt, card_tag, items, cols="1.45fr 1fr"):
    slide(kicker, title,
          f'<div class="figrow" style="grid-template-columns: {cols};">' + fig(name, alt)
          + f'<div class="card fitbox" data-start="22"><div class="tag">{card_tag}</div>' + ul(items) + "</div></div>")


slide("", "", "", "cover")  # title slide

slide("Framework", "Applying AI in a Business: Deming's PDCA Cycle",
      '<div class="stack"><div class="figbox">' + cycle_svg() + '</div>'
      '<div class="check"><b>PDCA</b> (Plan, Do, Check, Act) is W. Edwards Deming\'s cycle for improving quality, step by step. '
      'Today we run it for three businesses.</div></div>')

slide("The Problem", "Last Week's Car Counter, Three New Businesses",
      '<div class="stack">' + fig("problem", "A restaurant line, a scooter parking area, and a fruit shelf")
      + '<div class="check">Each owner decides by <b>looking and counting</b>, but nobody can count all day. '
        '<b>Can last week\'s car counter answer their questions too?</b></div></div>')

slide("The Result", "The Result: One Program, Three Answers",
      '<div class="stack">' + fig("results", "Wait: about 6.5 min, Free spaces: 8, Restock: bananas")
      + '<div class="check"><b>Yes.</b> The code is Session 5.1\'s Exercise 1 program. The new part is the <b>business thinking</b>: '
        'what to count, which rule, and can we trust the count?</div></div>')

slide("Key Idea", "One Program, Three Changes",
      '<div class="stack">' + fig("three_changes", "The same program with three red slots")
      + '<div class="check">Programmers rarely start from an empty file: they take code that works and <b>change as little as possible</b>.</div></div>')

slide("Key Idea", "The Three Changes, Business by Business",
      '<div class="stack"><div class="card big">'
      + table([["Change", "Traffic (5.1)", "Restaurant", "Scooter parking", "Fruit shop"],
               ["**1. Photo**", "traffic camera", "`queue.jpg`", "`scooters.jpg`", "`fruit.jpg`"],
               ["**2. Count**", "`[2]` cars", "`[0]` people", "`[3]` scooters", "`[46, 47, 49]` fruit"],
               ["**3. Rule**", "8 or more: BUSY", "0.5 min per person", "20 spaces - scooters", "fewer than 3: restock"]])
      + '</div><div class="check">Everything else stays: <code>imread</code>, <code>YOLO(...)</code>, <code>model(...)[0]</code>, '
        '<code>len(result.boxes)</code>, <code>putText</code>, <code>imwrite</code>.</div></div>')

slide("Change 2", "What to Count Is a Class Number",
      '<div class="stack"><div class="card big">'
      + table([["Number", "Class", "Who might count it"],
               ["`0`", "`person`", "restaurant lines, shops, bus stops"],
               ["`1`", "`bicycle`", "YouBike stations"],
               ["`2`", "`car`", "parking lots, drive-throughs"],
               ["`3`", "`motorcycle`", "scooter parking (scooters are \"motorcycle\")"],
               ["`39` / `41`", "`bottle` / `cup`", "drink fridges, drink shops"],
               ["`46`, `47`, `49`", "`banana`, `apple`, `orange`", "fruit shops, cafeterias"],
               ["`56`", "`chair`", "free seats in a library or cafe"]])
      + '</div><div class="check"><code>yolo11n.pt</code> knows the <b>80 COCO classes</b> (<code>print(model.names)</code>): no bubble tea, no mango; a drink is a <code>cup</code>. '
        'Other models know other lists: <code>yolov8n-oiv7.pt</code> knows 601.</div></div>')

slide("Change 3", "A Rule Turns a Number into a Decision",
      '<div class="stack"><div class="card big">'
      + table([["Count", "Rule", "Decision"],
               ["13 people in line", "13 x 0.5 minutes", "\"Wait: about 6.5 min\" at the door"],
               ["12 scooters", "20 spaces - 12", "\"Free spaces: 8\" at the entrance"],
               ["2 bananas", "fewer than 3?", "\"Restock: bananas\" to the manager"]])
      + '</div><div class="check">0.5 minutes, 20 spaces, 3 fruits are <b>business choices</b>: keep each in one named line, '
        'such as <code>SPACES = 20</code>, so the owner can change it.</div></div>')

slide("Key Idea", "Can We Trust the AI's Count?",
      '<div class="stack">' + fig("trust", "Crowded scooters: AI 9, real more than 100. Apples: AI 6, real 5")
      + '<div class="check">Counts well: <b>separate, large, fully visible</b>. Counts badly: <b>packed, small, far, hidden</b>. '
        '<b>Look at the picture before you trust the number.</b></div></div>')

slide("Setup", "Nothing New to Install; Four Photos",
      '<div class="grid2" style="grid-template-columns: 1fr 1.3fr;"><div class="card fitbox" data-start="22"><div class="tag">READY FROM SESSION 5.1</div>'
      + ul(["Same packages (`ultralytics`), same `yolo11n.pt`",
            "**No live camera:** saved photos, so everyone gets the same numbers",
            "**One new file per task:** copy, rename, change only the copy",
            "Photos of people are personal data: keep the numbers, not the photos"])
      + '</div><div class="card fitbox" data-start="22"><div class="tag">THE PHOTOS (data folder)</div>'
      + ul(["`queue.jpg`: Step 1 (CC0)", "`scooters.jpg`: Step 2 (CC0)",
            "`fruit.jpg`: Step 3 (AI-generated for the course)", "`scooter_sea.jpg`: Exercise 2 (CC BY-SA 2.0, Joe Lewis)"])
      + '<p>All names start with <code>session_05_02_</code>.</p>'
      + '<p>Credits: <code>session_05_02_photo_credits.csv</code></p></div></div>')

code_slide("Step 1", "Step 1: How Long Is the Wait?", "YourName_S52_queue.py", codes[0],
           ["Photo: `session_05_02_queue.jpg`",
            "Count: `classes=[0]`: people",
            "Rule: `wait = people * 0.5` (30 s per person)",
            "Name: `NAME = \"YourName\"`: your own name on the picture"],
           outs[1], "change `0.5` to `1`: `Wait: 13 minutes`; the count stays 13")

fig_slide("Step 1", "Step 1: Look at the Picture", "queue", "The line with a box around each person and Wait: about 6.5 min",
          "CHECK THE COUNT", ["AI: **13** people; counting yourself: **13 or 14**",
                              "Close enough for a waiting time: here the AI can be trusted",
                              "Keep business numbers in one place, with a comment"])

slide("Step 1: Extra", "Extra Practice: Other Lines from the Internet",
      '<div class="grid2" style="grid-template-columns: 1fr 1.15fr;"><div class="card fitbox" data-start="22"><div class="tag">TRY IT</div>'
      + '<p><b>Script:</b> copy Step 1 as <code>YourName_S52_other_lines.py</code></p>'
      + '<ol class="tight"><li>Search: <i>people waiting in line</i>, <i>restaurant queue</i>, <i>bubble tea queue</i>, ...</li>'
        '<li>Pick <b>five photos</b>, one of each kind on the right</li>'
        '<li><b>Save image as</b> into <code>data</code>: <code>line_1.jpg</code> to <code>line_5.jpg</code></li>'
        '<li>Change the names: <code>imread("data/line_1.jpg")</code>, <code>imwrite("line_1_wait.jpg", ...)</code>; run</li>'
        '<li>AI count vs. your count: what <b>rule</b> do you find?</li></ol>'
      + '</div><div class="card fitbox" data-start="22"><div class="tag">FIVE PHOTOS: WHEN IS THE COUNT WRONG?</div>'
      + table([["Photo", "What it shows", "Result"],
               ["1", "one line, seen from the side", "**close**"],
               ["2", "packed: people behind others", "**too few**"],
               ["3", "far away, or seen from above", "**too few**"],
               ["4", "staff or people walking past", "**too many**"],
               ["5", "posters, mannequins, reflections", "**too many**"]])
      + '<p>Use the photos for practice only: do not share them again.</p></div></div>')

code_slide("Step 2", "Step 2: How Many Spaces Are Free?", "YourName_S52_scooters.py", codes[1],
           ["Photo: `session_05_02_scooters.jpg`",
            "Count: `classes=[3]`: scooters are `motorcycle`",
            "Rule: `free = SPACES - scooters`, with `SPACES = 20` at the top"],
           outs[2], "`SPACES = 15`: `Free spaces: 3`")

step3 = codes[2].split("restock = []\n")
slide("Step 2: Extra", "Extra Practice: YouBike, Which Angle Counts Best?",
      '<div class="grid2" style="grid-template-columns: 1fr 1.15fr;"><div class="card fitbox" data-start="22"><div class="tag">TRY IT</div>'
      + '<p><b>Script:</b> copy Step 2 as <code>YourName_S52_youbike.py</code></p>'
      + '<ol class="tight"><li>Find <b>five YouBike station photos</b>, one for each angle on the right</li>'
        '<li><b>Save image as</b> into <code>data</code>: <code>bike_1.jpg</code> to <code>bike_5.jpg</code></li>'
        '<li>Change: <code>imread("data/bike_1.jpg")</code>, <code>imwrite("bike_1_free.jpg", ...)</code></li>'
        '<li>Count bikes: <code>classes=[1]</code>; <code>SPACES</code> = docks in the photo</li>'
        '<li>AI count vs. your count: what <b>rule</b> do you find?</li></ol>'
      + '</div><div class="card fitbox" data-start="22"><div class="tag">FIVE PHOTOS: WHICH ANGLE?</div>'
      + table([["Photo", "Camera angle", "Result"],
               ["1", "front of the row, a little to one side", "**close**"],
               ["2", "end of the row, looking along it", "**too few**"],
               ["3", "far away", "**too few**"],
               ["4", "high above, looking down", "**too few**"],
               ["5", "at night, or against the light", "**too few**"]])
      + '<p>Tell the operator: where should the station camera be?</p></div></div>')

code_slide("Step 3", "Step 3: Which Fruit Is Running Out? (1/2) Count Each Kind", "YourName_S52_fruit.py (first half)", step3[0],
           ["Count three kinds: `classes=[46, 47, 49]`",
            "`result.boxes.cls`: class number per box",
            "`model.names[int(c)]`: number to name; `.count()` counts one kind"],
           "Not printed yet. The variables:\nnames = ['banana', 'banana', ...]\napples = 6, oranges = 5\nbananas = 2",
           "add `print(names)` at the end: the list has 13 names, starting `['banana', 'banana', 'orange', ...]`", width="w62")

code_slide("Step 3", "Step 3: Which Fruit Is Running Out? (2/2) The Rule", "YourName_S52_fruit.py (second half)", "restock = []\n" + step3[1],
           ["Rule: three `if` lines; each fruit below `LIMIT` joins `restock`",
            "`\", \".join(restock)` makes one text: `bananas`",
            "`LIMIT = 3` sits at the top with the photo and the model"],
           outs[3], "`LIMIT = 6`: `Restock: ['oranges', 'bananas']`; apples are missing. Why?")

fig_slide("Step 3", "Step 3: Five Apples, but the AI Says 6", "fruit", "The fruit shelf with one extra box around the row of apples",
          "LOOK AT THE PICTURE", ["One large box around the **whole row** of apples",
                                  "Limit 3: no harm (6 and 5 are both above 3)",
                                  "Limit 6: the extra box **changes the decision**: no apples ordered",
                                  "Always open the saved picture, not only the Terminal"])

slide("Summary", "One Program, Many Businesses",
      '<div class="stack"><div class="card big">'
      + table([["Business", "Count", "Rule", "Answer"],
               ["Traffic office (5.1)", "cars `[2]`", "8 or more: BUSY", "`BUSY: 11 cars`"],
               ["Restaurant", "people `[0]`", "0.5 min per person", "`Wait: about 6.5 min`"],
               ["Scooter parking", "scooters `[3]`", "20 spaces - scooters", "`Free spaces: 8`"],
               ["Fruit shop", "fruit `[46, 47, 49]`", "fewer than 3: restock", "`Restock: bananas`"]])
      + '</div><div class="check"><b>Remember:</b> photo, class numbers, rule: three changes make a new business tool. '
        'Then look at the picture before you trust the number.</div></div>')


def ex_slide(n, level, title, goal, file, steps, check):
    slide(f"Exercise {n}: {level}", f"Exercise {n}: {title}",
          '<div class="stack"><div class="card fitbox" data-start="24">'
          f'<p><b>Goal:</b> {inline(goal)}</p><p><b>Files:</b> {inline(file)}</p>' + ul(steps)
          + f'</div><div class="check"><b>Check:</b> {inline(check)}</div></div>')


ex_slide(1, "Guided", "Change the Rules",
         "change only the business numbers; the counts stay the same",
         "four new files: `YourName_S52_ex1_queue.py`, `..._ex1_scooters.py`, `..._ex1_fruit.py`, `..._ex1_full.py`",
         ["Lunch rush: `wait = people * 0.75` (45 s per person)",
          "Repairs: `SPACES = 15`; restock earlier: `LIMIT = 6`",
          "`SPACES = 10`: add an `if` so the picture says `FULL`"],
         "`Wait: 9.75 minutes`, `Free spaces: 3`, `['oranges', 'bananas']`, and `FULL`")
ex_slide(2, "Applied", "Can We Trust the Number?",
         "check the scooter counter on a crowded parking area before anyone builds a sign",
         "`YourName_S52_trust.py`, `YourName_S52_trust.docx` (Word)",
         ["Run it on `session_05_02_scooter_sea.jpg`; then estimate the real number yourself",
          "Compare with the Step 2 and Step 3 pictures: where is the AI right, and where not?",
          "Three-line memo to the manager: result, reason, advice"],
         "AI `Scooters: 9`, your estimate 100 to 200: do **not** use this count for an exact sign")
ex_slide(3, "Advanced", "Your Own Business",
         "choose a business, a photo, what to count, and a rule; then check the AI",
         "`YourName_S52_my_business.py`, `YourName_S52_my_business.docx` (Word)",
         ["Your own photo: drink fridge, YouBike station, free chairs, ... (objects, not faces)",
          "Copy the closest Step script as `YourName_S52_my_business.py`; make the three changes; save `my_business.jpg`",
          "Memo: problem, AI result, check (your own count), decision"],
         "a box around each object, the decision on the picture, one named business setting")

N = len(slides)
parts = []
for i, (kicker, title, body, cls) in enumerate(slides, 1):
    if cls == "cover":
        parts.append('<section class="slide cover">\n  <div class="cover-body">'
                     '<div class="course sans">Business Analytics and AI Application&nbsp;&nbsp;|&nbsp;&nbsp;Course 6141</div>'
                     '<div><div class="accent"></div>'
                     '<div class="session-title">Examples of AI Business Applications</div>'
                     '<div class="subtitle sans">Counting people, scooters, and fruit to make decisions</div></div>'
                     '<div class="meta sans"><span><b>Module 5</b>Computer Vision: AI That Sees</span><span><b>Session 5.2</b>3 periods: lecture and lab</span></div></div>\n'
                     f'  <div class="footer"><span>Business Analytics &amp; AI Application | Course 6141</span><span>Slide {i} / {N}</span></div>\n</section>\n')
        continue
    parts.append(f'<section class="slide">\n  <div><span class="eyebrow">MODULE 5</span><span class="kicker">{e(kicker)}</span></div>\n'
                 f'  <div class="title">{e(title)}</div><div class="rule"></div>\n  <div class="{cls}">{body}</div>\n'
                 f'  <div class="footer"><span>Business Analytics &amp; AI Application | Course 6141</span><span>Slide {i} / {N}</span></div>\n</section>\n')
out = head + EXTRA + "</style>\n</head>\n<body>\n" + "\n".join(parts) + "\n" + script
(ROOT / "slides_src" / "session_05_02.html").write_text(out)
print("slides:", N)
