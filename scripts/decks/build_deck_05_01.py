"""Hand-built story-order deck for Session 5.1: the problem and the result first, then the three coded steps."""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
here = Path(__file__).resolve().parent
old = (here / "deck_template.html").read_text()
head = old[:old.index("</style>")]
script = old[old.rindex("<script>"):].replace("[...box.querySelectorAll('pre')].some((pre) => pre.scrollHeight > pre.clientHeight + 6 || pre.scrollWidth > pre.clientWidth + 6)", "[...box.querySelectorAll('pre, .outbox')].some((pre) => pre.scrollHeight > pre.clientHeight + 6 || pre.scrollWidth > pre.clientWidth + 2)")
assert ".outbox')].some" in script
head = head.replace("<title>Session 3.1 Lecture</title>", "<title>Session 5.1 Lecture</title>")
EXTRA = """
.stack { display: flex; flex-direction: column; gap: .14in; width: 100%; min-height: 0; }
.answer { font-size: 19pt; margin: .06in 0; line-height: 1.25; }
.answer b { color: #991B1B; }
.mdtable td.good { background: #DCFCE7; font-weight: bold; }
.mdtable td.bad { background: #FEE2E2; }
.mdtable tr.best td { background: #DCFCE7; font-weight: bold; }
.mdtable tr.old td { background: #FEF3C7; }
.code-panel.w55 { width: 55%; }
.code-panel.w48 { width: 48%; }
.lead-q { font-size: 22pt; font-style: italic; color: #991B1B; margin: .06in 0 .1in; }
.mdtable td, .mdtable th { vertical-align: middle; }
.check { font-size: 22pt; }
.check p { margin: 0; }
.stack .card { flex-shrink: 0; }
.mdtable.files code { white-space: nowrap; overflow-wrap: normal; }
.overview { grid-template-columns: 1fr 1.25fr; }
.answer { font-size: inherit; }
.outbox.wrap { white-space: pre-wrap; overflow-wrap: anywhere; }
.code-panel.w46 { width: 46%; }
.code-panel.w62 { width: 62%; }
.stack { height: 100%; }
.figbox { flex: 1 1 0; min-height: 0; display: flex; align-items: center; justify-content: center; }
.figbox img { max-width: 100%; max-height: 100%; object-fit: contain; display: block; }
.figrow { display: grid; gap: .22in; width: 100%; min-height: 0; }
.figrow > .figbox { height: 100%; }
.figrow > .card { align-self: center; }
pre.cmd { font: 0.85em "DejaVu Sans Mono", monospace; background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 6px; padding: .06in .14in; margin: .04in 0 .12in; white-space: pre; }
.card p { margin: .04in 0; }
"""
md = (ROOT / "6141.md").read_text()
sec = md[md.index('<a id="session-05-01"></a>'):]
codes = [re.sub(r"(?m)^    ", "", c) for c in re.findall(r"```python\n(.*?)```", sec, re.S)]
outs = [re.sub(r"(?m)^    ", "", c) for c in re.findall(r"```text\n(.*?)```", sec, re.S)]

e = html.escape


def inline(t):
    t = e(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def code_html(c):
    lines = []
    for ln in c.rstrip("\n").split("\n"):
        if re.match(r"\s*# \d\.", ln):
            lines.append(f'<span class="sec">{e(ln)}</span>')
        else:
            lines.append(e(ln))
    return "\n".join(lines)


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
    return f'<div class="figbox"><img src="../assets/session_05_01_fig_{name}.png" alt="{e(alt)}"></div>'


def slide(kicker, title, body, cls="body"):
    slides.append((kicker, title, body, cls))




def code_slide(kicker, title, fname, code, how, out, check, start="21", width="w55", wrap=False):
    slide(kicker, title,
          f'<div class="code-panel {width} fitbox" data-start="{start}" data-floor="13"><div class="code-header">'
          '<span class="dot" style="background:#EF4444"></span><span class="dot" style="background:#F59E0B"></span>'
          f'<span class="dot" style="background:#22C55E"></span>&nbsp;{fname}<span class="ipo">Input &#8594; Process &#8594; Output</span></div>'
          f"<pre>{code_html(code)}</pre></div>"
          '<div class="notes"><div class="card fitbox how" data-start="21"><div class="tag">HOW IT WORKS</div>' + ul(how) + "</div>"
          f'<div class="card fitbox out" data-start="21"><div class="tag">OUTPUT</div><div class="outbox{' wrap' if wrap else ''}">{e(out.rstrip())}</div></div>'
          f'<div class="check fitbox" data-start="20"><p><b>Quick Check:</b> {inline(check)}</p></div></div>')





slide("The Problem", "Session 5.1: Can a Computer Count the Cars for Us?",
      '<div class="stack">' + fig("problem", "Eight of Taichung's live traffic cameras")
      + '<div class="check"><b>The problem:</b> Taichung has 300+ live traffic cameras, but a camera shows a picture, not a number. '
        'Nobody can count the cars on every screen all day.</div></div>')

slide("The Result", "The Result: A Box Around Every Car, and the Count",
      '<div class="figrow" style="grid-template-columns: 1.45fr 1fr;">' + fig("count", "The camera picture with a box around each car and Cars: 11")
      + '<div class="card fitbox" data-start="22"><div class="tag">THE RESULT</div>'
      + ul(["**Yes:** `11` cars in this frame, counted again 2 to 4 times a second",
            "**A laptop is fast enough:** 15 to 100 ms per frame; a new frame comes every 250 ms",
            "**Not perfect:** small cars far away are missed",
            "Nobody wrote a rule for \"car\": **YOLO** learned it from labeled photos"])
      + "</div></div>")

slide("Key Ideas", "Video = Frames; Each Detection Has Three Parts",
      '<div class="stack">' + fig("one_box", "A box, a class, and a confidence")
      + '<div class="check">A video is a series of pictures (<b>frames</b>); this camera sends 2 to 4 frames per second. '
        '<b>Object detection</b> finds each object in a frame: where, what, and how sure.</div></div>')

slide("Key Ideas", "YOLO Learned from Labeled Photos, like Session 3.1",
      '<div class="grid2" style="grid-template-columns: 1.15fr 1fr;"><div class="card fitbox" data-start="23">'
      + ul(["**YOLO** = \"You Only Look Once\": one look finds all objects, fast enough for live video",
            "Trained on **COCO**: about 118,000 photos with a box and a name drawn for each object",
            "**Deep learning** (Session 3.1): a many-layered neural network",
            "**Pre-trained:** we only ask it questions; **YOLO11n** = nano, the smallest and fastest"])
      + '</div><div class="card fitbox" data-start="23"><div class="tag">5 OF ITS 80 CLASSES</div>'
      + table([["Number", "Class", "On the road"], ["`0`", "`person`", "pedestrians"], ["`2`", "`car`", "cars, taxis, vans"],
               ["`3`", "`motorcycle`", "scooters"], ["`5`", "`bus`", "city buses"], ["`7`", "`truck`", "trucks"]], rowcls=[None, "best", None, None, None])
      + "</div></div>")

slide("Key Ideas", "The Confidence Threshold Is Session 3.1's Threshold Again",
      '<div class="stack">' + fig("confidence", "The same frame at 0.25, 0.5, and 0.75")
      + '<div class="check">Boxes below the cut-off are dropped (default <code>0.25</code>). '
        'Lower: more boxes, more false alarms. Higher: fewer boxes, more missed cars.</div></div>')

slide("The Setup", "Before Class: Install the Packages; In Class: Open a Live Camera",
      '<div class="grid2" style="grid-template-columns: 1fr 1.25fr;"><div class="card fitbox" data-start="22"><div class="tag">INSTALL AT HOME (LARGE DOWNLOAD)</div>'
      + '<p><b>Mac:</b></p><pre class="cmd">source .venv/bin/activate\npython -m pip install ultralytics pandas</pre>'
        '<p><b>Windows (Command Prompt):</b></p><pre class="cmd">.venv\\Scripts\\activate\npython -m pip install ultralytics pandas</pre>'
      + ul(["YOLO, PyTorch, and OpenCV (`cv2`)", "`yolo11n.pt` (5.4 MB) downloads on first use"])
      + '</div><div class="card fitbox" data-start="22"><div class="tag">LIVE TAICHUNG CAMERAS (session_05_01_cameras.csv)</div>'
      + table([["Camera", "Location"], ["`C000060`", "Taiwan Blvd / Liming Rd: **Steps 1 to 3**"], ["`C000026`", "Taiwan Blvd / Minquan Rd"],
               ["`C000027`", "Wuquan W. Rd / Wuquan Rd"], ["`C000015`", "Daya Interchange / Huanzhong Rd"]], rowcls=["best", None, None, None])
      + '<p>Plus <code>session_05_01_frame.jpg</code>: one saved frame, the same for everyone.</p></div></div>')

code_slide("Step 1", "Step 1: Is My Computer Ready?", "YourName_S51_step_1.py", codes[0],
           ["`certifi` line: lets OpenCV open the city's `https://` video; before `import cv2`",
            "`camera.read()` gives `ok` and one `frame`",
            "Warm up once, then time 10 runs"],
           next(o for o in outs if "One frame" in o), "`print(model.names[2], model.names[3], len(model.names))` gives `car motorcycle 80`", start="19", width="w62", wrap=True)

slide("Step 1", "Step 1: Compare Two Speeds",
      '<div class="stack"><div class="card fitbox" data-start="25">'
      + table([["", "Time per frame", "Frames per second"],
               ["The camera sends", "about 250 ms", "2 to 4"],
               ["YOLO11n on a laptop CPU", "about 20 to 100 ms", "10 to 50"],
               ["This test computer (no GPU)", "14 ms", "72"]], rowcls=["old", "best", None])
      + '</div><div class="check">Less than 250 ms per frame: your computer keeps up with the live camera. '
        'A <b>GPU</b> (NVIDIA, or an Apple chip) is faster, but the CPU is enough today. Time only after a warm-up run.</div></div>')

code_slide("Step 2", "Step 2: Find the Cars in Every Frame", "YourName_S51_step_2.py", codes[1],
           ["`while True:` read, detect, show; `q` stops",
            "Lost frame: open the camera again (the server closes it about every 30 s)",
            "`classes=[2]`: cars only; `[0]`: the result for this frame"],
           "A window opens: the live camera with a box around each car.\nClick the window, then press q to stop.",
           "`classes=[2, 3, 5]`: scooters and buses get their own boxes", start="19", width="w62", wrap=True)

slide("Step 2", "Step 2: The Loop, Frame After Frame",
      '<div class="stack">' + fig("pipeline", "Read a frame, find the objects, count, show, repeat")
      + '<div class="check">Close cars get high confidence (<code>0.87</code>, <code>0.77</code>); small cars far away get low confidence '
        '(<code>0.27</code> to <code>0.38</code>) or no box. <b>Common mistake:</b> forgetting <code>[0]</code>: <code>model(frame)</code> returns a list.</div></div>')

code_slide("Step 3", "Step 3: Count the Cars", "YourName_S51_step_3.py", codes[2],
           ["`len(result.boxes)`: one box = one car",
            "`cv2.putText()` writes the count before `imshow()`",
            "Colors are **(Blue, Green, Red)**: `(0, 0, 255)` is red"],
           "The same window, with \"Cars: 11\" in red in the corner;\nthe number changes as cars come and go.",
           "`(0, 255, 0)` makes the count green", start="19", width="w62", wrap=True)

slide("Step 3", "Step 3: What the Count Does and Does Not Mean",
      '<div class="stack"><div class="card fitbox" data-start="30">'
      + ul(["The count = the number of **boxes**: missed cars are not counted; a small truck may be",
            "It describes **one moment**: a car waiting at a red light is counted in every frame",
            "Cars that **pass** in an hour need tracking: following each car from frame to frame",
            "**Use cameras responsibly:** keep only the numbers; never store faces or license plates (Taiwan's Personal Data Protection Act)"])
      + "</div></div>")

slide("Summary", "From Pixels to a Number",
      '<div class="stack"><div class="card fitbox" data-start="23">'
      + table([["Step", "What we did", "Key line"],
               ["1. Check the computer", "packages, one frame, ms per frame", "`model(frame)` x 10"],
               ["2. Find the objects", "YOLO on every frame, boxes in a window", "`model(frame, classes=[2])[0]`"],
               ["3. Count them", "the number of boxes on each frame", "`len(result.boxes)`"]])
      + '</div><div class="check"><b>Where it pays off:</b> traffic light timing, free parking spaces, people passing a shop, a drive-through queue. '
        '<b>Remember:</b> the count is only as good as the model and its threshold.</div></div>')

def ex_slide(n, level, title, goal, file, steps, check):
    slide(f"Exercise {n}: {level}", f"Exercise {n}: {title}",
          '<div class="stack"><div class="card fitbox" data-start="24">'
          f'<p><b>Goal:</b> {inline(goal)}</p><p><b>Script:</b> <code>{file}</code></p>' + ul(steps)
          + f'</div><div class="check"><b>Check:</b> {inline(check)}</div></div>')








ex_slide(1, "Guided", "Cars and Scooters",
         "count two kinds of vehicles, on the saved frame and then live",
         "YourName_S51_scooters.py",
         ["`classes=[2, 3]`: cars and scooters (`motorcycle`)",
          "`(result.boxes.cls == 3).sum()` counts one class",
          "Copy the counting lines into your Step 3 script and go live"],
         "`Cars: 11 | Scooters: 2` on the saved frame")
ex_slide(2, "Applied", "How Sure Must the Model Be?",
         "measure how the confidence threshold changes the count",
         "YourName_S51_confidence.py",
         ["Thresholds `0.25`, `0.5`, `0.75` on the saved frame",
          "Print the count and the lowest confidence kept",
          "Go live with `conf=0.5` on another camera from the CSV file"],
         "`11`, `7`, and `2` cars; lowest kept `0.27`, `0.56`, `0.77`")
ex_slide(3, "Advanced", "A One-Minute Traffic Log",
         "turn the live counts into a table and summarize it",
         "YourName_S51_log.py",
         ["Loop for 60 seconds; one row per frame: `Second`, `Cars`",
          "Save `data/traffic_log.csv`; print frames, average, and maximum",
          "Average cars per 10-second block; requirements in section 13"],
         "about 100 to 250 rows; blocks `0` to `50`; your numbers are live")

N = len(slides)
parts = []
for i, (kicker, title, body, cls) in enumerate(slides, 1):
    parts.append(f'<section class="slide">\n  <div><span class="eyebrow">MODULE 5</span><span class="kicker">{e(kicker)}</span></div>\n'
                 f'  <div class="title">{e(title)}</div><div class="rule"></div>\n  <div class="{cls}">{body}</div>\n'
                 f'  <div class="footer"><span>Business Analytics &amp; AI Application | Course 6141</span><span>Slide {i} / {N}</span></div>\n</section>\n')
out = head + EXTRA + "</style>\n</head>\n<body>\n" + "\n".join(parts) + "\n" + script
(ROOT / "slides_src" / "session_05_01.html").write_text(out)
print("slides:", N)
