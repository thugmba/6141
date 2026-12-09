# Session 5.1 opening demo (instructor only): YOLO finds objects in a live camera.
# Needs: python3 -m pip install ultralytics   (Windows: python -m pip install ultralytics)
# Run: python3 demo_live.py   (Windows: python demo_live.py); yolo11n.pt downloads on the first run.
#
# Click the buttons under the video:
#   Camera:  Tunghai main gate (1920 x 1080, about 20 frames/s)
#            Taichung Taiwan Blvd / Liming Rd (640 x 360, about 4 frames/s; the camera of Steps 1 to 3)
#   AI:      on / off  (the a key does the same)
#   Find:    People, Cars, Motorcycles, or All (all 80 kinds of objects)
# Press q to stop.
#
# The campus camera's address is not stored in this file (the repository is public).
# On the first run, paste it when asked; it is saved next to this script in
# campus_camera_url.txt, which git ignores, and read from there afterwards.
#
# Camera servers send frames in bursts. To play smoothly, a background thread
# keeps reading frames into a buffer, and the main loop shows them at the
# camera's own frame rate.

# 1. Input: the cameras, the object choices, and the YOLO model
import os, time, threading, certifi
from pathlib import Path
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = f"ca_file;{certifi.where()}"
import cv2
import numpy as np
from collections import Counter, deque
from ultralytics import YOLO

URL_FILE = Path(__file__).with_name("campus_camera_url.txt")  # local only, never in the repository
if URL_FILE.exists():
    CAMPUS_URL = URL_FILE.read_text().strip()
else:
    CAMPUS_URL = input("Paste the campus main-gate camera URL: ").strip()
    URL_FILE.write_text(CAMPUS_URL + "\n")

CAMERAS = [  # name, stream URL, frames per second
    ("Tunghai main gate", CAMPUS_URL, 20),
    ("Taichung Taiwan Blvd", "https://tcnvr5.taichung.gov.tw/dc887d45", 4),
]
TARGETS = [  # button label, YOLO class numbers (None = all 80 kinds)
    ("People", [0]),
    ("Cars", [2]),
    ("Motorcycles", [3]),
    ("All", None),
]
W, H, BAR = 1280, 720, 70  # video size and the height of the button bar
TITLE = "What does the AI see?"
MAX_BUFFER = 40  # if more frames wait than this, skip the oldest ones

model = YOLO("yolo11n.pt")
state = {"camera": 0, "target": 3, "ai": False, "switch": True}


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
    """Button rectangles (x1, y1, x2, y2) in the bar under the video, sized to their labels."""
    buttons, x = [], 10
    y1, y2 = H + 12, H + BAR - 12
    groups = [("camera", [c[0] for c in CAMERAS]), ("ai", ["AI: OFF"]), ("target", [t[0] for t in TARGETS])]
    for kind, names in groups:
        for i, name in enumerate(names):
            w = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0][0] + 32
            buttons.append((kind, i, name, (x, y1, x + w, y2)))
            x += w + 8
        x += 28  # a gap between the groups
    return buttons


BUTTONS = make_buttons()


def on_mouse(event, x, y, flags, param):
    if event != cv2.EVENT_LBUTTONDOWN:
        return
    for kind, i, _, (x1, y1, x2, y2) in BUTTONS:
        if x1 <= x <= x2 and y1 <= y <= y2:
            if kind == "camera" and i != state["camera"]:
                state["camera"], state["switch"] = i, True
            elif kind == "ai":
                state["ai"] = not state["ai"]
            elif kind == "target":
                state["target"], state["ai"] = i, True  # choosing an object turns the AI on


def draw_bar(canvas):
    canvas[H:] = (40, 40, 40)
    for kind, i, name, (x1, y1, x2, y2) in BUTTONS:
        if kind == "ai":
            on = state["ai"]
            name = "AI: ON" if on else "AI: OFF"
            color = (0, 160, 0) if on else (90, 90, 90)
        else:
            on = state[kind] == i
            color = (200, 120, 0) if on else (90, 90, 90)
        cv2.rectangle(canvas, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (255, 255, 255) if on else (150, 150, 150), 2)
        (tw, th), _ = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.putText(canvas, name, (x1 + (x2 - x1 - tw) // 2, y1 + (y2 - y1 + th) // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


canvas = np.zeros((H + BAR, W, 3), np.uint8)
cv2.namedWindow(TITLE)
cv2.setMouseCallback(TITLE, on_mouse)
readers = []

# 2. Process: show frames at the camera's rate; with the AI on, find the chosen objects
while True:
    if state["switch"]:  # start (or change) the camera
        state["switch"] = False
        for stop, _ in readers:
            stop.set()
        name, url, fps = CAMERAS[state["camera"]]
        buffer, stop = deque(), threading.Event()
        reader = threading.Thread(target=read_frames, args=(url, buffer, stop))
        reader.start()
        readers.append((stop, reader))
        playing, next_time = False, time.time()
        canvas[:H] = 0
        cv2.putText(canvas, f"Connecting to {name}...", (360, 370),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 3)

    if not playing and len(buffer) >= max(2, fps // 2):  # about 0.5 s collected
        playing, next_time = True, time.time()
    if playing and buffer and time.time() >= next_time:
        frame = buffer.popleft()
        next_time += 1 / fps
        if time.time() - next_time > 0.5:  # fell far behind: restart the clock
            next_time = time.time()

        # 3. Output: the video, or the boxes, the counts, and the AI's speed
        if state["ai"]:
            label, classes = TARGETS[state["target"]]
            result = model(frame, classes=classes, verbose=False)[0]
            found = Counter(model.names[int(c)] for c in result.boxes.cls)
            picture = cv2.resize(result.plot(), (W, H))
            summary = "  ".join(f"{k}: {n}" for k, n in found.most_common(5))
            cv2.rectangle(picture, (0, 0), (W, 70), (0, 0, 0), -1)
            cv2.putText(picture, f"{label} -> " + (summary or "none found"), (15, 48),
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
    elif key == ord("q"):
        break

for stop, reader in readers:  # let the readers close the cameras first
    stop.set()
for stop, reader in readers:
    reader.join(timeout=3)
cv2.destroyAllWindows()
