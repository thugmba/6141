# Session 5.1 opening demo (instructor only): YOLO looks at a live camera.
#
# Before class (once, about 10 to 15 minutes):
#   1. Python: in the Terminal, run  python3 --version  (Windows: python --version).
#      If no version appears (on Windows the Microsoft Store may open), install
#      Python from python.org first.
#   2. This file: github.com/thugmba/6141 -> labs/session_05_01/demo_live.py ->
#      the "Download raw file" button (top right). Keep it in one folder, for
#      example Downloads.
#   3. The campus camera's address: it is not in this file or anywhere in the
#      repository. Bring it to the classroom computer yourself (a private note or
#      an email to yourself); the program asks for it on the first run.
#   4. Install, run, and click every button once (see Setup and Run below), so the
#      model files are already downloaded on the day of the class.
# On the day of the class: only "Run" below.
#
# Setup (once, in the Terminal):
#   Mac:      python3 -m pip install ultralytics
#   Windows:  python -m pip install ultralytics
#   ultralytics also installs OpenCV, numpy, certifi, and torch.
#
# GPU: the program checks by itself and uses an NVIDIA card (Windows, Linux), the Apple
# GPU (Mac), or else the CPU. The button bar shows "AI runs on: ...".
#   - With the CPU only, the campus camera is looked at in a smaller size to keep up,
#     and the Small vs Big view is slow (the big AI needs over 0.5 s per frame).
#   - Windows with an NVIDIA card: pip installs a torch that uses only the CPU. The
#     program then prints this command in the Terminal; run it once and start again:
#   python -m pip install --force-reinstall torch torchvision --index-url https://download.pytorch.org/whl/cu128
#
# Run: first go to the folder with this file, then start it.
#   Mac:
#     cd ~/Downloads
#     python3 demo_live.py
#   Windows (Command Prompt):
#     cd %USERPROFILE%\Downloads
#     python demo_live.py
#   ("No such file" means the Terminal is in another folder: check the cd line.)
# The first run takes longer: the model files download (three of about 6 MB, one of
# 110 MB), and the program asks for the campus camera's address (see below).
#
# Click the buttons under the video:
#   Camera:  Tunghai main gate (1920 x 1080, about 20 frames/s)
#            Taichung Taiwan Blvd / Liming Rd (640 x 360, about 4 frames/s; the camera of Steps 1 to 3)
#   AI:      on / off  (the a key does the same)
#   View:    Detect  = a box around each object
#            Segment = the exact shape of each object, pixel by pixel
#            Pose    = the body joints and skeleton of each person
#            Small vs Big = the small model (yolo11n, 6 MB) and the big one (yolo11x, 110 MB)
#                      side by side: the big AI is slower; it often finds more far-away
#                      objects, while the small AI sometimes adds unsure (wrong) boxes
#   Find:    People, Cars, Motorcycles, or All (all 80 kinds; Pose finds people only)
#   Challenge (or the c key): Human vs AI
#            1st click: the video freezes; the class has 5 seconds to count (People, Cars,
#                       Motorcycles, or for All: people, cars, and motorcycles), shown by a countdown
#            2nd click: the AI counts the same frozen picture; each object gets a number,
#                       and the AI's time is shown next to the class's 5 seconds
#            3rd click: back to the live video
# Press q to stop.
#
# The campus camera's address is not stored in this file (the repository is public).
# On the first run, paste it when asked; it is saved next to this script in
# campus_camera_url.txt, which git ignores, and read from there afterwards.
#
# Camera servers send frames in bursts. To play smoothly, a background thread
# keeps reading frames into a buffer, and the main loop shows them at the
# camera's own frame rate.

# 1. Input: the cameras, the choices, and the YOLO models
import os, shutil, time, threading, urllib.request, certifi
from pathlib import Path
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = f"ca_file;{certifi.where()}"
import cv2
import numpy as np
from collections import Counter, deque
import torch
from ultralytics import YOLO

HERE = Path(__file__).resolve().parent
URL_FILE = HERE / "campus_camera_url.txt"  # local only, never in the repository
if URL_FILE.exists():
    CAMPUS_URL = URL_FILE.read_text().strip()
else:
    CAMPUS_URL = input("Paste the campus main-gate camera URL: ").strip()
    URL_FILE.write_text(CAMPUS_URL + "\n")

CAMERAS = [  # name, stream URL, frames per second, size the AI looks at (bigger = sees smaller objects, slower)
    ("Tunghai main gate", CAMPUS_URL, 20, 1280),  # 1920 x 1080 video: look at 1280 to find far people
    ("Taichung Taiwan Blvd", "https://tcnvr5.taichung.gov.tw/dc887d45", 4, 640),  # 640 x 360 video
]

# Which processor runs the AI? The program checks by itself; nothing to set.
if torch.cuda.is_available():  # NVIDIA graphics card (Windows or Linux)
    DEVICE, RUNNING_ON = "cuda", torch.cuda.get_device_name(0)
elif torch.backends.mps.is_available():  # Apple silicon Mac
    DEVICE, RUNNING_ON = "mps", "Apple GPU"
else:
    DEVICE, RUNNING_ON = "cpu", "CPU only (no GPU)"
    CAMERAS = [(name, url, fps, 640) for name, url, fps, _ in CAMERAS]  # look at a smaller picture to keep up
    if shutil.which("nvidia-smi"):  # an NVIDIA card is there, but this torch cannot use it
        print("This computer has an NVIDIA card, but torch was installed for the CPU only.")
        print("To use the card, run once and start again:")
        print("  python -m pip install --force-reinstall torch torchvision --index-url https://download.pytorch.org/whl/cu128")
print("The AI runs on:", RUNNING_ON)
VIEWS = [  # button label, model file
    ("Detect", "yolo11n.pt"),
    ("Segment", "yolo11n-seg.pt"),
    ("Pose", "yolo11n-pose.pt"),
    ("Small vs Big", "yolo11x.pt"),  # the big model, side by side with the small yolo11n.pt
]
TARGETS = [  # button label, YOLO class numbers (None = all 80 kinds)
    ("People", [0]),
    ("Cars", [2]),
    ("Motorcycles", [3]),
    ("All", None),
]
COUNT_SECONDS = 5  # the class's time in the Human vs AI challenge
W, H, BAR = 1280, 720, 120  # video size and the height of the button bar (two rows)
TITLE = "What does the AI see?"
MAX_BUFFER = 40  # if more frames wait than this, skip the oldest ones


def load_model(file):
    """Load a model; download it from Hugging Face first if it is not here yet."""
    path = HERE / file
    if not path.exists():
        print("Downloading", file, "...")
        urllib.request.urlretrieve(f"https://huggingface.co/Ultralytics/YOLO11/resolve/main/{file}", path)
    return YOLO(str(path))


models = [load_model(file) for _, file in VIEWS]
model_names = models[0].names
for m in models:  # warm up once, so the first answer in class is as fast as the rest
    for _, _, _, size in CAMERAS:
        m(np.zeros((360, 640, 3), np.uint8), imgsz=size, device=DEVICE, verbose=False)
PLURAL = {"person": "people", "car": "cars", "motorcycle": "motorcycles"}
VIVID = [(255, 0, 255), (0, 200, 255), (0, 255, 0), (255, 128, 0), (0, 0, 255),
         (255, 255, 0), (128, 0, 255), (0, 255, 255), (255, 0, 128), (0, 128, 255)]  # BGR


def draw_shapes(frame, result, names):
    """Segment view: fill each object's exact shape with its own color, then name it."""
    picture = frame.copy()
    if result.masks is None:
        return picture
    h, w = frame.shape[:2]
    for k, (mask, c) in enumerate(zip(result.masks.data.cpu().numpy(), result.boxes.cls.int().tolist())):
        inside = cv2.resize(mask, (w, h)) > 0.5
        color = np.array(VIVID[k % len(VIVID)], np.uint8)
        picture[inside] = (picture[inside] * 0.4 + color * 0.6).astype(np.uint8)
        outline, _ = cv2.findContours(inside.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(picture, outline, -1, (255, 255, 255), max(2, w // 640))
        x, y = int(result.boxes.xyxy[k][0]), int(result.boxes.xyxy[k][1])
        cv2.putText(picture, names[c], (x, max(30, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, w / 1100, (255, 255, 255), max(2, w // 500))
    return picture
state = {"camera": 0, "view": 0, "target": 3, "ai": False, "switch": True,
         "challenge": None, "frozen": None, "started": 0, "answer": None}


def read_frames(url, buffer, stop):
    """Background thread: read frames from one camera into its own buffer."""
    camera = cv2.VideoCapture(url)
    while not stop.is_set():
        ok, frame = camera.read()
        if not ok:  # the stream stopped: open it again
            camera = cv2.VideoCapture(url)
            continue
        buffer.append(frame)
        while len(buffer) > MAX_BUFFER:  # stay close to live
            buffer.popleft()
    camera.release()


def make_buttons():
    """Button rectangles (x1, y1, x2, y2) in two rows under the video, sized to their labels."""
    buttons, labels = [], []
    rows = [[("Camera", "camera", [c[0] for c in CAMERAS]), ("", "ai", ["AI: OFF"]),
             ("", "challenge", ["Back to live"])],
            [("View", "view", [v[0] for v in VIEWS]), ("Find", "target", [t[0] for t in TARGETS])]]
    for r, groups in enumerate(rows):
        x, y1 = 10, H + 8 + r * 56
        y2 = y1 + 46
        for title, kind, names in groups:
            if title:
                labels.append((title + ":", (x, y1 + 31)))
                x += cv2.getTextSize(title + ":", cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0][0] + 10
            for i, name in enumerate(names):
                w = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0][0] + 32
                buttons.append((kind, i, name, (x, y1, x + w, y2)))
                x += w + 8
            x += 30  # a gap between the groups
    return buttons, labels


BUTTONS, LABELS = make_buttons()


def on_mouse(event, x, y, flags, param):
    if event != cv2.EVENT_LBUTTONDOWN:
        return
    for kind, i, _, (x1, y1, x2, y2) in BUTTONS:
        if x1 <= x <= x2 and y1 <= y <= y2:
            if kind == "camera" and i != state["camera"]:
                state["camera"], state["switch"] = i, True
            elif kind == "ai":
                state["ai"] = not state["ai"]
            elif kind == "challenge":
                next_challenge_step()
            else:  # a view or an object: choosing one also turns the AI on
                state[kind], state["ai"] = i, True


def draw_bar(canvas):
    canvas[H:] = (40, 40, 40)
    for text, (x, y) in LABELS:
        cv2.putText(canvas, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    x = max(b[3][2] for b in BUTTONS if b[0] == "challenge") + 30
    cv2.putText(canvas, f"AI runs on: {RUNNING_ON}", (x, H + 39), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    pose = VIEWS[state["view"]][0] == "Pose"
    for kind, i, name, (x1, y1, x2, y2) in BUTTONS:
        if kind == "ai":
            on = state["ai"]
            name = "AI: ON" if on else "AI: OFF"
            color = (0, 160, 0) if on else (90, 90, 90)
        elif kind == "challenge":
            on = state["challenge"] is not None
            name = {None: "Challenge", "count": "Show the AI", "reveal": "Back to live"}[state["challenge"]]
            color = (0, 120, 230) if on else (0, 90, 170)
        elif kind == "target" and pose:  # Pose finds people only
            on = TARGETS[i][0] == "People"
            color = (200, 120, 0) if on else (60, 60, 60)
        else:
            on = state[kind] == i
            color = (200, 120, 0) if on else (90, 90, 90)
        cv2.rectangle(canvas, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (255, 255, 255) if on else (150, 150, 150), 2)
        (tw, th), _ = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.putText(canvas, name, (x1 + (x2 - x1 - tw) // 2, y1 + (y2 - y1 + th) // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


# Human vs AI: which objects the class counts for each Find button
CHALLENGE = {"People": ("people", [0]), "Cars": ("cars", [2]), "Motorcycles": ("motorcycles", [3]),
             "All": ("people, cars, and motorcycles", [0, 2, 3])}


def next_challenge_step():
    """Challenge -> count (freeze, countdown) -> reveal (the AI's answer) -> back to live."""
    if state["challenge"] is None and state["frozen"] is not None:
        state["challenge"], state["started"] = "count", time.time()
    elif state["challenge"] == "count":
        what, classes = CHALLENGE[TARGETS[state["target"]][0]]
        imgsz = CAMERAS[state["camera"]][3]
        start = time.time()
        result = models[0](state["frozen"], classes=classes, imgsz=imgsz, device=DEVICE, verbose=False)[0]
        state["answer"] = (result, (time.time() - start) * 1000)
        state["challenge"] = "reveal"
    else:
        state["challenge"] = None
        buffer.clear()  # skip the frames that piled up meanwhile: back to live at once


def banner(picture, text, color=(255, 255, 255), bottom=False):
    """A dark strip with text, at the top of the picture (or at the bottom)."""
    y = H - 70 if bottom else 0
    cv2.rectangle(picture, (0, y), (W, y + 70), (0, 0, 0), -1)
    cv2.putText(picture, text, (15, y + 48), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)


def draw_challenge():
    """The frozen picture with a countdown, or with the AI's numbered answer."""
    frame = state["frozen"]
    what, _ = CHALLENGE[TARGETS[state["target"]][0]]
    if state["challenge"] == "count":
        picture = cv2.resize(frame, (W, H))
        left = COUNT_SECONDS - (time.time() - state["started"])
        if left > 0:
            banner(picture, f"Human vs AI: how many {what}? You have {COUNT_SECONDS} seconds!", (0, 220, 255))
            number = str(int(left) + 1)
            (tw, th), _ = cv2.getTextSize(number, cv2.FONT_HERSHEY_SIMPLEX, 8, 20)
            cv2.putText(picture, number, (W - tw - 40, th + 110), cv2.FONT_HERSHEY_SIMPLEX, 8, (0, 0, 0), 30)
            cv2.putText(picture, number, (W - tw - 40, th + 110), cv2.FONT_HERSHEY_SIMPLEX, 8, (0, 220, 255), 20)
        else:
            banner(picture, f"Time is up! How many {what} did you count?", (0, 220, 255))
            banner(picture, "Click 'Show the AI' (or press c)", bottom=True)
        return picture
    result, ms = state["answer"]
    picture = frame.copy()
    h, w = frame.shape[:2]
    scale = w / W  # draw at the frame's own size so the numbers stay sharp after resizing
    found = Counter()
    for k, (box, c) in enumerate(zip(result.boxes.xyxy.tolist(), result.boxes.cls.int().tolist())):
        x1, y1, x2, y2 = map(int, box)
        color = (0, 220, 255) if c == 0 else (255, 160, 0) if c == 2 else (255, 0, 255)
        cv2.rectangle(picture, (x1, y1), (x2, y2), color, max(2, int(3 * scale)))
        found[model_names[c]] += 1
        tag = str(found[model_names[c]])
        size = 0.9 * scale
        (tw, th), _ = cv2.getTextSize(tag, cv2.FONT_HERSHEY_SIMPLEX, size, max(2, int(2 * scale)))
        cv2.rectangle(picture, (x1, y1 - th - int(10 * scale)), (x1 + tw + int(10 * scale), y1), color, -1)
        cv2.putText(picture, tag, (x1 + int(5 * scale), y1 - int(5 * scale)), cv2.FONT_HERSHEY_SIMPLEX, size, (0, 0, 0),
                    max(2, int(2 * scale)))
    picture = cv2.resize(picture, (W, H))
    counts = ", ".join(f"{n} {k if n == 1 else PLURAL.get(k, k + 's')}" for k, n in found.most_common())
    banner(picture, f"AI: {counts or 'no ' + what}  in {ms:.0f} ms", (0, 255, 0))
    banner(picture, f"You: {COUNT_SECONDS} seconds = {COUNT_SECONDS * 1000} ms.  The AI was "
                    f"{COUNT_SECONDS * 1000 / max(ms, 1):,.0f} times faster.", (0, 220, 255), bottom=True)
    return picture


def draw_compare(frame, label, classes, imgsz):
    """Small vs Big: the same frame through the small and the big model, side by side."""
    picture = np.zeros((H, W, 3), np.uint8)
    banner(picture, f"Small AI vs Big AI: {label}")
    h, w = frame.shape[:2]
    for k, (name, model) in enumerate([("Small AI: yolo11n (6 MB)", models[0]), ("Big AI: yolo11x (110 MB)", models[3])]):
        result = model(frame, classes=classes, imgsz=imgsz, device=DEVICE, verbose=False)[0]
        found = Counter(model.names[int(c)] for c in result.boxes.cls)
        panel = cv2.resize(result.plot(labels=False, conf=False, line_width=max(2, w // 320)), (W // 2 - 10, (W // 2 - 10) * 9 // 16))
        x = k * (W // 2) + 5
        picture[170:170 + panel.shape[0], x:x + panel.shape[1]] = panel
        color = (0, 220, 255) if k == 0 else (0, 255, 0)
        cv2.putText(picture, name, (x, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        cv2.putText(picture, f"found {len(result.boxes)}  in {result.speed['inference']:.0f} ms", (x, 560),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 3)
        summary = ", ".join(f"{n} {c}" for c, n in found.most_common(4))
        cv2.putText(picture, summary, (x, 605), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
    cv2.putText(picture, "Same picture, two AIs: which finds more, and which is faster?", (15, H - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    return picture


canvas = np.zeros((H + BAR, W, 3), np.uint8)
cv2.namedWindow(TITLE)
cv2.setMouseCallback(TITLE, on_mouse)
readers = []

# 2. Process: show frames at the camera's rate; with the AI on, look at each frame
while True:
    if state["switch"]:  # start (or change) the camera
        state["switch"] = False
        state["challenge"], state["frozen"] = None, None
        for stop, _ in readers:
            stop.set()
        name, url, fps, imgsz = CAMERAS[state["camera"]]
        buffer, stop = deque(), threading.Event()
        reader = threading.Thread(target=read_frames, args=(url, buffer, stop))
        reader.start()
        readers.append((stop, reader))
        playing, next_time = False, time.time()
        canvas[:H] = 0
        cv2.putText(canvas, f"Connecting to {name}...", (360, 370),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 3)

    if state["challenge"]:  # Human vs AI: the video stays frozen
        canvas[:H] = draw_challenge()
        next_time = time.time()
    elif not playing and len(buffer) >= max(2, fps // 2):  # about 0.5 s collected
        playing, next_time = True, time.time()
    if playing and not state["challenge"] and buffer and time.time() >= next_time:
        frame = buffer.popleft()
        state["frozen"] = frame
        next_time += 1 / fps
        if time.time() - next_time > 0.5:  # fell far behind: restart the clock
            next_time = time.time()

        # 3. Output: the video, or what the AI sees, the counts, and the AI's speed
        if state["ai"]:
            view = VIEWS[state["view"]][0]
            model = models[state["view"]]
            label, classes = TARGETS[state["target"]]
            if view == "Pose":
                label, classes = "People", None  # the pose model knows people only
            if view == "Small vs Big":
                picture = draw_compare(frame, label, classes, imgsz)
            else:
                result = model(frame, classes=classes, imgsz=imgsz, device=DEVICE, verbose=False)[0]
                found = Counter(model.names[int(c)] for c in result.boxes.cls)
                drawn = draw_shapes(frame, result, model.names) if view == "Segment" else result.plot()
                picture = cv2.resize(drawn, (W, H))
                summary = "  ".join(f"{k}: {n}" for k, n in found.most_common(5))
                cv2.rectangle(picture, (0, 0), (W, 70), (0, 0, 0), -1)
                cv2.putText(picture, f"{view} {label} -> " + (summary or "none found"), (15, 48),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
                cv2.putText(picture, f"AI: {result.speed['inference']:.0f} ms per frame", (930, H - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        else:
            picture = cv2.resize(frame, (W, H))
        canvas[:H] = picture

    draw_bar(canvas)
    cv2.imshow(TITLE, canvas)
    key = cv2.waitKey(5)
    if key == ord("a"):
        state["ai"] = not state["ai"]
    elif key == ord("c"):
        next_challenge_step()
    elif key == ord("q"):
        break

for stop, reader in readers:  # let the readers close the cameras first
    stop.set()
for stop, reader in readers:
    reader.join(timeout=3)
cv2.destroyAllWindows()
