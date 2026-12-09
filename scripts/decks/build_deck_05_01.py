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
.task .mdtable th, .task .mdtable td { font-size: 21pt !important; padding: .09in .12in; vertical-align: middle; }
.task .mdtable td:first-child { font-weight: bold; white-space: nowrap; }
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





slide("Live Demo", "Session 5.1: What Can AI See? A Live Demo",
      '<div class="figrow" style="grid-template-columns: 1.45fr 1fr;">' + fig("demo_all", "A box around every object, and a count for each kind")
      + '<div class="card fitbox" data-start="22"><div class="tag">WATCH THREE THINGS</div>'
      + ul(["**Boxes:** one around each object",
            "**Name + number:** what it is, and how sure the AI is (0 to 1)",
            "**Counts** at the top, updated many times a second",
            "Today: build a program like this, **starting from a problem**"])
      + "</div></div>")

slide("The Problem", "Can I Write a Program That Counts the Cars?",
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

slide("Task 1", "Task 1: Get the Video",
      '<div class="stack"><div class="card task">'
      + table([['Question', 'Possible answers', 'This project'], ['Where from?', 'a live camera (URL), a video file, the webcam', 'live city camera: `cv2.VideoCapture(URL)`'], ['Format?', 'MJPEG, HLS (`.m3u8`), RTSP, MP4 file', 'MJPEG over `https://`; OpenCV reads all four'], ['Resolution?', '640 x 360, 1280 x 720 (HD), 1920 x 1080', '**640 x 360**: more pixels = more detail, slower'], ['Frames per second?', '2 to 60', '**2 to 4**: enough to count cars'], ['May we use it?', 'open data, own camera, private (ask first)', 'open government data: free'], ['What can go wrong?', 'no internet, the stream stops', 'closes every ~30 s: open it again']])
      + '</div><div class="check">A file would be <code>cv2.VideoCapture("traffic.mp4")</code>, the webcam <code>cv2.VideoCapture(0)</code>: same code after that.</div></div>')

slide("Task 2", "Task 2: Find the Cars",
      '<div class="stack"><div class="card task">'
      + table([['Question', 'Possible answers', 'This project'], ['What to find?', '80 kinds: people, cars, buses, scooters, ...', 'cars only: `classes=[2]`'], ['Which model?', 'five sizes: `n` (fastest) to `x` (most accurate)', '`yolo11n.pt`: 5.4 MB, fast on a laptop'], ['Fast enough?', 'done before the next frame arrives', 'under **250 ms** per frame'], ['Accurate enough?', 'misses small, far, hidden cars', 'fine for "how busy is the road?"'], ['Train our own?', 'label thousands of photos, then train', 'no: use the ready-made model']])
      + '</div><div class="check">Choosing a model is a trade-off: a bigger model sees more, but more slowly.</div></div>')

slide("Task 3", "Task 3: Write a Number",
      '<div class="stack"><div class="card task">'
      + table([['Question', 'Possible answers', 'This project'], ['Which number?', 'frame number, car count, a status word', 'Step 3: frame; Exercise 1: cars'], ['Where?', 'a pixel address (x, y)', '`(20, 60)`: top-left, away from the road'], ['How should it look?', 'font, size, color (B, G, R), thickness', 'red `(0, 0, 255)`, size `2`, thickness `4`'], ['When updated?', 'once, or every frame', 'every frame, before it is shown']])
      + '</div><div class="check">The answers become the inputs of one command: <code>cv2.putText()</code>.</div></div>')

slide("Task 4", "Task 4: Show It, Again and Again",
      '<div class="stack"><div class="card task">'
      + table([['Question', 'Possible answers', 'This project'], ['Where shown?', 'a window, a saved file, a web page', 'a window: `cv2.imshow()`'], ['How often?', 'once, or every frame', 'every frame: `while True:`'], ['How to stop?', 'a key, a time limit', 'press `q`: `cv2.waitKey(1)`'], ['No frame arrives?', 'crash, or try again', 'open the camera again, `continue`'], ['Close at the end?', 'the camera and the window', '`camera.release()`, `cv2.destroyAllWindows()`']])
      + '</div><div class="check">Planning the loop first tells you which Python you need: <code>while</code>, <code>if</code>, <code>break</code>, <code>continue</code>.</div></div>')

slide("Basics", "Basic 1: A Video Is Pictures, One After Another",
      '<div class="stack">' + fig("video_frames", "Three frames 0.6 seconds apart")
      + '<div class="check">Each picture is a <b>frame</b>: this camera sends 2 to 4 a second. '
        'A program reads one frame at a time, so tasks 1 to 3 sit inside a <b>loop</b>.</div></div>')

slide("Basics", "Basic 2: A Picture Is a Grid of Pixels",
      '<div class="stack">' + fig("pixel_grid", "A frame and a zoom into its pixels")
      + '<div class="check">A <b>pixel</b> is one tiny square of one color: three numbers <b>(Blue, Green, Red)</b>, 0 to 255. '
        '<code>frame.shape</code> = <code>(360, 640, 3)</code>: 360 high, 640 wide, 3 colors.</div></div>')

slide("Basics", "Basic 3: Each Pixel Has an Address (x, y)",
      '<div class="stack">' + fig("pixel_xy", "Pixel addresses on the frame")
      + '<div class="check"><code>(0, 0)</code> is the <b>top-left</b> corner; <code>x</code> counts pixels from the left, '
        '<code>y</code> from the top: <b>y grows down</b>. YOLO boxes and <code>putText</code> positions are pixel addresses.</div></div>')

slide("Plan", "Find a Package for Each Task",
      '<div class="grid2" style="grid-template-columns: 1fr 1fr;"><div class="card fitbox" data-start="23"><div class="tag">HOW TO FIND ONE</div>'
      + '<ol class="tight"><li>Describe the task in plain words</li>'
        '<li>Search, or ask the AI Agent Chat: <i>"Which Python package can read a live video stream from a URL? Show a 5-line example."</i></li>'
        '<li>Open its page on <b>PyPI</b> (pypi.org), the free online store of Python packages where <code>pip</code> downloads from: recently updated? clear examples?</li>'
        '<li>Install with <code>pip</code>, then test it on one small job (the computer check)</li></ol>'
      + '</div><div class="card fitbox" data-start="23"><div class="tag">TODAY&#39;S TWO PACKAGES</div>'
      + ul(["**OpenCV** (`cv2`): reads video, draws text, shows a window: tasks 1, 3, 4",
            "**Ultralytics YOLO**: an AI model already trained by others to find cars, buses, people: task 2",
            "We use YOLO like a calculator: give it a picture, read its answer"])
      + "</div></div>")

slide("Packages", "OpenCV: Read Video, Draw, Show",
      '<div class="stack">' + fig("opencv", "OpenCV reads, draws, and shows pictures")
      + '<div class="check">OpenCV (<code>cv2</code>) does tasks 1, 3, and 4. To OpenCV, a frame is just numbers: the pixels\' colors.</div></div>')

slide("Packages", "YOLO: Picture In, Boxes Out",
      '<div class="stack">' + fig("yolo", "YOLO takes a frame and returns boxes")
      + '<div class="check">YOLO does task 2. We do not teach it what a car is: others already trained it. We only read its answer.</div></div>')

slide("Plan", "What YOLO Gives Back for Each Car",
      '<div class="stack">' + fig("one_box", "A box, a name, and a confidence")
      + '<div class="check">One box per car, so <b>the number of boxes is the number of cars</b>. '
        'Cameras also film people and plates: keep only the numbers, never the pictures.</div></div>')

slide("Setup", "Before Class: Install; In Class: Open a Live Camera",
      '<div class="grid2" style="grid-template-columns: 1fr 1.25fr;"><div class="card fitbox" data-start="22"><div class="tag">INSTALL AT HOME: ANTIGRAVITY TERMINAL</div>'
      + '<p><b>Mac:</b></p><pre class="cmd">python3 -m pip install ultralytics pandas</pre>'
        '<p><b>Windows (Command Prompt):</b></p><pre class="cmd">python -m pip install ultralytics pandas</pre>'
      + ul(["`ultralytics` brings OpenCV (`cv2`) with it", "`yolo11n.pt` (5.4 MB) downloads on first use"])
      + '</div><div class="card fitbox" data-start="22"><div class="tag">LIVE TAICHUNG CAMERAS (session_05_01_cameras.csv)</div>'
      + table([["Camera", "Location"], ["`C000060`", "Taiwan Blvd / Liming Rd: **Steps 1 to 3**"], ["`C000026`", "Taiwan Blvd / Minquan Rd"],
               ["`C000027`", "Wuquan W. Rd / Wuquan Rd"], ["`C000015`", "Daya Interchange / Huanzhong Rd"]], rowcls=["best", None, None, None])
      + '<p>Plus <code>session_05_01_frame.jpg</code>: one saved frame, the same for everyone.</p></div></div>')

code_slide("Check", "Before Step 1: Check the Computer", "YourName_S51_check.py", codes[0],
           ["Imports work: the packages are installed",
            "GPU `False` is fine: the main processor runs it",
            "Under 250 ms per frame: keeps up with the camera"],
           next(o for o in outs if "One frame" in o), "uses the saved frame, so it works without the camera", start="19", width="w62", wrap=True)

code_slide("Step 1", "Step 1: One Frame from the Camera", "YourName_S51_step_1.py", codes[1],
           ["`camera.read()` gives `ok` and one `frame`: task 1",
            "`model(frame, classes=[2])[0]`: the cars: task 2",
            "`waitKey(0)` waits for any key"],
           "Frame arrived: True | size: (360, 640, 3)\nA window shows the frame with a box around each car.",
           "`model.names[2]` is `car`; the model knows `80` classes", start="19", width="w62", wrap=True)

code_slide("Step 2", "Step 2: Show the Live Video with the Cars", "YourName_S51_step_2.py", codes[2],
           ["`while True:` read, find, show; `q` stops (`break`)",
            "No frame: open the camera again (the stream closes about every 30 s)",
            "`[0]`: the result for this frame; `result.plot()` draws the boxes"],
           "A window opens: the live camera with a box around each car.\nClick the window, then press q to stop.",
           "`classes=[2, 3, 5]`: scooters and buses get their own boxes", start="19", width="w62", wrap=True)

code_slide("Step 3", "Step 3: Write a Number on the Screen", "YourName_S51_step_3.py", codes[3],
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
