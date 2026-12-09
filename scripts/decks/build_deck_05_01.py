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





slide("The Problem", "Session 5.1: Can I Write a Program That Counts the Cars?",
      '<div class="stack">' + fig("problem", "Eight of Taichung's live traffic cameras")
      + '<div class="check"><b>The problem:</b> Taichung has 300+ live traffic cameras, but a camera shows a picture, not a number. '
        'Nobody can count the cars on every screen all day.</div></div>')

slide("The Result", "The Result: About 25 Lines of Python",
      '<div class="figrow" style="grid-template-columns: 1.45fr 1fr;">' + fig("count", "The camera picture with a box around each car and Cars: 11")
      + '<div class="card fitbox" data-start="22"><div class="tag">WHAT YOU WILL BUILD</div>'
      + ul(["Opens the live camera, boxes every car, writes the count",
            "Uses what you know: variables, `while`, `if`, `len()`, f-strings",
            "A ready-made AI model (**YOLO**) finds the cars; your code uses its answer",
            "The hard part is the **plan**, not the code"])
      + "</div></div>")

slide("Plan", "Plan First: Split the Problem into Tasks",
      '<div class="stack">' + fig("tasks", "Four tasks in order, each with its package and command")
      + '<div class="check">Ask: what must happen, in what order, for <b>one</b> picture? Then repeat it for every picture '
        '(a video is a series of <b>frames</b>, 2 to 4 per second).</div></div>')

slide("Plan", "Find a Package for Each Task",
      '<div class="grid2" style="grid-template-columns: 1fr 1fr;"><div class="card fitbox" data-start="23"><div class="tag">HOW TO FIND ONE</div>'
      + '<ol class="tight"><li>Describe the task in plain words</li>'
        '<li>Search, or ask the AI Agent Chat: <i>"Which Python package can read a live video stream from a URL? Show a 5-line example."</i></li>'
        '<li>Check its page on <b>PyPI</b>: widely used, recently updated, free?</li>'
        '<li>Install with <code>pip</code>, then test it on one small job (Step 1)</li></ol>'
      + '</div><div class="card fitbox" data-start="23"><div class="tag">TODAY&#39;S TWO PACKAGES</div>'
      + ul(["**OpenCV** (`cv2`): reads video, draws text, shows a window: tasks 1, 3, 4",
            "**Ultralytics YOLO**: an AI model already trained by others to find cars, buses, people: task 2",
            "We use YOLO like a calculator: give it a picture, read its answer"])
      + "</div></div>")

slide("Plan", "What YOLO Gives Back for Each Car",
      '<div class="stack">' + fig("one_box", "A box, a name, and a confidence")
      + '<div class="check">One box per car, so <b>the number of boxes is the number of cars</b>. '
        'Cameras also film people and plates: keep only the numbers, never the pictures.</div></div>')

slide("Setup", "Before Class: Install; In Class: Open a Live Camera",
      '<div class="grid2" style="grid-template-columns: 1fr 1.25fr;"><div class="card fitbox" data-start="22"><div class="tag">INSTALL AT HOME (LARGE DOWNLOAD)</div>'
      + '<p><b>Mac:</b></p><pre class="cmd">source .venv/bin/activate\npython -m pip install ultralytics pandas</pre>'
        '<p><b>Windows (Command Prompt):</b></p><pre class="cmd">.venv\\Scripts\\activate\npython -m pip install ultralytics pandas</pre>'
      + ul(["`ultralytics` brings OpenCV (`cv2`) with it", "`yolo11n.pt` (5.4 MB) downloads on first use"])
      + '</div><div class="card fitbox" data-start="22"><div class="tag">LIVE TAICHUNG CAMERAS (session_05_01_cameras.csv)</div>'
      + table([["Camera", "Location"], ["`C000060`", "Taiwan Blvd / Liming Rd: **Steps 1 to 3**"], ["`C000026`", "Taiwan Blvd / Minquan Rd"],
               ["`C000027`", "Wuquan W. Rd / Wuquan Rd"], ["`C000015`", "Daya Interchange / Huanzhong Rd"]], rowcls=["best", None, None, None])
      + '<p>Plus <code>session_05_01_frame.jpg</code>: one saved frame, the same for everyone.</p></div></div>')

code_slide("Step 1", "Step 1: Check Each Tool on Its Own", "YourName_S51_step_1.py", codes[0],
           ["Versions print: installed",
            "A frame arrives: task 1 works",
            "Cars found: task 2 works"],
           next(o for o in outs if "One frame" in o), "`model.names[2]` is `car`; the model knows `80` classes", start="19", width="w62", wrap=True)

slide("Step 1", "Step 1: Is This Computer Fast Enough?",
      '<div class="stack"><div class="card fitbox" data-start="25">'
      + table([["", "Time per frame", "Frames per second"],
               ["The camera sends", "about 250 ms", "2 to 4"],
               ["A laptop runs YOLO in", "about 20 to 100 ms", "10 to 50"],
               ["This test computer (no GPU)", "14 ms", "72"]], rowcls=["old", "best", None])
      + '</div><div class="check">Less than 250 ms per frame: your computer keeps up with the live camera. '
        '<b>Common mistake:</b> testing everything at once in the final program; when it fails, you cannot tell which task is broken.</div></div>')

code_slide("Step 2", "Step 2: Show the Live Video with the Cars", "YourName_S51_step_2.py", codes[1],
           ["`while True:` read, find, show; `q` stops (`break`)",
            "No frame: open the camera again (the stream closes about every 30 s)",
            "`[0]`: the result for this frame; `result.plot()` draws the boxes"],
           "A window opens: the live camera with a box around each car.\nClick the window, then press q to stop.",
           "`classes=[2, 3, 5]`: scooters and buses get their own boxes", start="19", width="w62", wrap=True)

slide("Step 2", "Step 2: What You See",
      '<div class="figrow" style="grid-template-columns: 1.45fr 1fr;">' + fig("detect", "The live frame with a box around each car")
      + '<div class="card fitbox" data-start="22">'
      + ul(["The picture changes 2 to 4 times a second; the boxes follow the cars",
            "Small cars far away are sometimes missed",
            "**Common mistake:** forgetting `[0]`: `model(frame)` returns a list"])
      + "</div></div>")

code_slide("Step 3", "Step 3: Write a Number on the Screen", "YourName_S51_step_3.py", codes[2],
           ["`count = 0` once, before the loop",
            "`count = count + 1` for every frame",
            "`cv2.putText()` writes `f\"Frame: {count}\"`, then `imshow()` shows it"],
           "The same window, with Frame: 1, 2, 3, ... in red,\ngoing up 2 to 4 times a second.",
           "`(0, 255, 0)` makes the number green", start="19", width="w62", wrap=True)

slide("Step 3", "Step 3: The Seven Inputs of cv2.putText()",
      '<div class="figrow" style="grid-template-columns: 1fr 1.1fr;">' + fig("frame_number", "The frame with Frame: 15 in red")
      + '<div class="card fitbox" data-start="22">'
      + table([["Input", "In the code"], ["picture", "`picture`"], ["text", "`f\"Frame: {count}\"`"], ["position", "`(20, 60)`: left, top"],
               ["font", "`cv2.FONT_HERSHEY_SIMPLEX`"], ["size", "`2`"], ["color", "`(0, 0, 255)`: **(Blue, Green, Red)** = red"], ["thickness", "`4`"]])
      + "</div></div>")

slide("Summary", "From Problem to Program",
      '<div class="stack">' + fig("pipeline", "Read a frame, find the cars, write a number, show it, repeat")
      + '<div class="check"><b>Remember:</b> problem &#8594; tasks in order &#8594; a package for each task &#8594; test each tool &#8594; build one small step at a time.</div></div>')

def ex_slide(n, level, title, goal, file, steps, check):
    slide(f"Exercise {n}: {level}", f"Exercise {n}: {title}",
          '<div class="stack"><div class="card fitbox" data-start="24">'
          f'<p><b>Goal:</b> {inline(goal)}</p><p><b>Script:</b> <code>{file}</code></p>' + ul(steps)
          + f'</div><div class="check"><b>Check:</b> {inline(check)}</div></div>')








ex_slide(1, "Guided", "Count the Cars",
         "write the number of cars on the screen",
         "YourName_S51_cars.py",
         ["On the saved frame: `cars = len(result.boxes)`, then `putText` and `imwrite`",
          "Go live: in your Step 3 script, write `f\"Cars: {cars}\"` instead of the frame number",
          "Why does the live number change when no car leaves?"],
         "`Cars: 11` and `Saved: cars_count.jpg` for the saved frame")
ex_slide(2, "Applied", "Busy or OK?",
         "let the program decide: BUSY in red for 8 or more cars, OK in green otherwise",
         "YourName_S51_busy.py",
         ["`traffic_status(cars)` returns two values: a word and a color",
          "Test it on `3`, `8`, and `11` before using the camera",
          "Write `f\"{status}: {cars} cars\"` in that color; then go live"],
         "`3` OK, `8` BUSY, `11` BUSY; the saved frame shows `BUSY: 11 cars` in red")
ex_slide(3, "Advanced", "Traffic Log",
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
