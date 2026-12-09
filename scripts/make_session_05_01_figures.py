#!/usr/bin/env python3
"""Draw the Session 5.1 figures into assets/session_05_01_fig_*.png.

Every detection picture runs the same YOLO model as the code in 6141.md on the saved
camera frame data/session_05_01_frame.jpg, so the counts match the text (11 cars). The pictures show the
original frame's detections drawn on a 2x enlarged copy, so labels stay sharp.
Needs: python -m pip install ultralytics matplotlib.
The pixels figure also reads data/session_05_01_sequence.jpg: three live frames from the same camera, side by side.
Usage: python scripts/make_session_05_01_figures.py [path/to/yolo11n.pt]
"""
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from ultralytics import YOLO
from ultralytics.engine.results import Results

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
model = YOLO(sys.argv[1] if len(sys.argv) > 1 else "yolo11n.pt")
frame = cv2.imread(str(ROOT / "data" / "session_05_01_frame.jpg"))
big = cv2.resize(frame, (frame.shape[1] * 2, frame.shape[0] * 2), interpolation=cv2.INTER_CUBIC)

RED, BLUE, GREEN, AMBER, INK, MUTED = "#991B1B", "#2563EB", "#16A34A", "#F59E0B", "#1F2937", "#64748B"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 15, "figure.facecolor": "white",
                     "axes.facecolor": "white", "savefig.facecolor": "white"})


def detect(img, **kw):
    return model(img, verbose=False, **kw)[0]


def count(classes, conf=0.25):
    """Detect on the original frame (what students run) and draw those same boxes on the 2x copy."""
    small = detect(frame, classes=classes, conf=conf)
    data = small.boxes.data.clone()
    data[:, :4] *= 2
    large = Results(orig_img=big, path=small.path, names=small.names, boxes=data)
    return small, large


def rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def save_png(img, name):
    cv2.imwrite(str(OUT / f"session_05_01_fig_{name}.png"), img)


def save(fig, name):
    fig.savefig(OUT / f"session_05_01_fig_{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def box(ax, x, y, w, h, text, fc, ec, size=15, weight="normal", color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, weight=weight,
            color=color, linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, color=MUTED):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=22, lw=2.2, color=color))


def label(img, text, scale=4, thick=8):
    """The same cv2.putText call as Step 3, scaled for the 2x frame."""
    cv2.putText(img, text, (40, 120), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 255), thick)
    return img


# 1. The problem: many cameras, nobody counting
def problem():
    wall = rgb(cv2.imread(str(ROOT / "data" / "session_05_01_camera_wall.jpg")))
    fig = plt.figure(figsize=(14, 6.4))
    ax = fig.add_axes([0, 0.28, 1, 0.72]); ax.imshow(wall); ax.axis("off")
    b = fig.add_axes([0, 0, 1, 0.26]); b.set_xlim(0, 14); b.set_ylim(0, 2); b.axis("off")
    b.add_patch(plt.Circle((0.75, 1.35), 0.28, fc="#E2E8F0", ec=MUTED, lw=2))
    b.add_patch(FancyBboxPatch((0.33, 0.35), 0.84, 0.6, boxstyle="round,pad=0.02,rounding_size=0.25",
                               fc="#E2E8F0", ec=MUTED, lw=2))
    box(b, 1.6, 0.3, 4.6, 1.4, "8 of Taichung's 300+ traffic cameras,\nlive right now", "#F8FAFC", MUTED, size=19)
    box(b, 6.7, 0.3, 7.2, 1.4, "\"How many cars are on Taiwan Boulevard\nright now? Nobody can count them all day.\"",
        "#FEF2F2", RED, size=19, weight="bold", color=RED)
    save(fig, "problem")


# 2. Step 2 output: a box around each car
def detected():
    _, large = count([2])
    save_png(large.plot(line_width=3, font_size=22), "detect")


# 3. Exercise 1 output: boxes and the count
def counted():
    small, large = count([2])
    save_png(label(large.plot(line_width=3, font_size=22), f"Cars: {len(small.boxes)}"), "count")


# 4. Step 3 output: a frame number written on the picture
def frame_number():
    _, large = count([2])
    save_png(label(large.plot(line_width=3, font_size=22), "Frame: 15"), "frame_number")


# 5. Exercise 2 output: a busy alert (8 or more cars = BUSY, in red)
def busy():
    small, large = count([2])
    cars = len(small.boxes)
    status, color = ("BUSY", (0, 0, 255)) if cars >= 8 else ("OK", (0, 255, 0))
    img = large.plot(line_width=3, font_size=22)
    cv2.putText(img, f"{status}: {cars} cars", (40, 120), cv2.FONT_HERSHEY_SIMPLEX, 4, color, 8)
    save_png(img, "busy")


# 6. What YOLO gives back for one car
def one_box():
    small, _ = count([2])
    i = int(small.boxes.conf.argmax())
    x1, y1, x2, y2 = [int(v) for v in small.boxes.xyxy[i].tolist()]
    conf = float(small.boxes.conf[i])
    pad = 30
    crop = rgb(frame[max(0, y1 - pad):y2 + pad, max(0, x1 - pad):x2 + pad])
    fig, ax = plt.subplots(figsize=(14.5, 4.6))
    ax.set_ylim(0, 4.6); ax.axis("off")
    h = 4.2; w = h * crop.shape[1] / crop.shape[0]
    ax.set_xlim(0, w + 9.7)
    ax.imshow(crop, extent=(0.1, 0.1 + w, 0.2, 0.2 + h))
    sx, sy = w / crop.shape[1], h / crop.shape[0]
    ax.add_patch(plt.Rectangle((0.1 + pad * sx, 0.2 + pad * sy), (x2 - x1) * sx, (y2 - y1) * sy, fill=False, ec=BLUE, lw=3))
    rows = [("1. Box", f"where: from pixel ({x1}, {y1}) to ({x2}, {y2})"),
            ("2. Name", "what: car"),
            ("3. Confidence", f"how sure: {conf:.2f} (0 to 1)")]
    for k, (head, text) in enumerate(rows):
        y = 3.4 - k * 1.25
        box(ax, 0.6 + w, y, 8.9, 1.0, "", "#F8FAFC", MUTED)
        ax.text(0.85 + w, y + 0.5, head, ha="left", va="center", fontsize=20, weight="bold", color=RED)
        ax.text(3.15 + w, y + 0.5, text, ha="left", va="center", fontsize=18, color=INK)
    save(fig, "one_box")


# 7. From the problem to tasks, each with its package and its command
def tasks():
    fig, ax = plt.subplots(figsize=(14, 5.6))
    ax.set_xlim(0, 14); ax.set_ylim(0, 5.6); ax.axis("off")
    box(ax, 2.5, 4.55, 9.0, 0.9, "Problem: show how many cars the camera sees, live", "#FEF2F2", RED, size=20, weight="bold", color=RED)
    steps = [("1. Get the video", "OpenCV (cv2)", "cv2.VideoCapture()\ncamera.read()"),
             ("2. Find the cars", "Ultralytics YOLO", "YOLO(\"yolo11n.pt\")\nmodel(frame)"),
             ("3. Write a number", "OpenCV (cv2)", "cv2.putText()"),
             ("4. Show it, again\nand again", "OpenCV (cv2)\n+ while loop", "cv2.imshow()\nwhile True:")]
    for i, (task, pkg, cmd) in enumerate(steps):
        x = 0.1 + i * 3.5
        box(ax, x, 2.9, 3.0, 1.0, task, "#EFF6FF", BLUE, size=18, weight="bold")
        box(ax, x, 1.65, 3.0, 0.95, pkg, "#FEF3C7", AMBER, size=17)
        box(ax, x, 0.1, 3.0, 1.25, cmd, "#F8FAFC", MUTED, size=15)
        if i < 3:
            arrow(ax, x + 3.02, 3.4, x + 3.48, 3.4)
    ax.text(0.1, 4.25, "tasks, in order:", ha="left", va="center", fontsize=15, color=BLUE, style="italic")
    save(fig, "tasks")


# 8. The loop: read, find, write a number, show; repeat
def pipeline():
    _, large = count([2])
    thumb = rgb(cv2.resize(frame, (320, 180)))
    marked = rgb(cv2.resize(label(large.plot(line_width=3, font_size=22), "Frame: 15"), (320, 180)))
    fig, ax = plt.subplots(figsize=(14, 4.2))
    ax.set_xlim(0, 14); ax.set_ylim(0.75, 4.95); ax.axis("off")
    ax.imshow(thumb, extent=(0.1, 3.1, 1.6, 3.3875))
    ax.text(1.6, 1.25, "1. read one frame\n(camera.read())", ha="center", va="center", fontsize=16, linespacing=1.3)
    arrow(ax, 3.2, 2.5, 4.0, 2.5)
    box(ax, 4.05, 1.65, 2.6, 1.7, "YOLO\nfinds the cars", "#EFF6FF", BLUE, size=19, weight="bold")
    ax.text(5.35, 1.25, "2. find the cars\n(model(frame))", ha="center", va="center", fontsize=16, linespacing=1.3)
    arrow(ax, 6.7, 2.5, 7.5, 2.5)
    box(ax, 7.55, 1.65, 2.6, 1.7, "count = count + 1\n\"Frame: 15\"", "#DCFCE7", GREEN, size=18, weight="bold")
    ax.text(8.85, 1.25, "3. write a number\n(cv2.putText())", ha="center", va="center", fontsize=16, linespacing=1.3)
    arrow(ax, 10.2, 2.5, 10.9, 2.5)
    ax.imshow(marked, extent=(10.95, 13.95, 1.6, 3.3875))
    ax.text(12.45, 1.25, "4. show it\n(cv2.imshow())", ha="center", va="center", fontsize=16, linespacing=1.3)
    ax.add_patch(FancyArrowPatch((12.45, 3.5), (1.6, 3.5), connectionstyle="arc3,rad=0.12", arrowstyle="-|>",
                                 mutation_scale=22, lw=2.2, color=RED))
    ax.text(7.0, 4.75, "while True: repeat for the next frame (2 to 4 frames a second)",
            ha="center", va="center", fontsize=17, color=RED, weight="bold")
    save(fig, "pipeline")


# 9 to 11. Basics: a video is frames, a frame is pixels, a pixel has an address (x, y)
seq = cv2.imread(str(ROOT / "data" / "session_05_01_sequence.jpg"))
frames = [seq[:, i * 640:(i + 1) * 640] for i in range(3)]
LAB = dict(fc="white", ec="none", pad=2)


def video_frames():
    fig, ax = plt.subplots(figsize=(15, 5.2))
    ax.set_xlim(0, 15); ax.set_ylim(0, 5.2); ax.axis("off")
    for k, f in enumerate(frames):
        x = 0.2 + k * 5.0
        ax.imshow(rgb(f), extent=(x, x + 4.6, 1.3, 1.3 + 2.5875))
        ax.add_patch(plt.Rectangle((x, 1.3), 4.6, 2.5875, fill=False, ec=INK, lw=1.5))
        ax.text(x + 2.3, 4.3, f"Frame {k + 1}", ha="center", fontsize=22, weight="bold", color=BLUE)
        ax.text(x + 2.3, 0.95, f"time: {k * 0.6:.1f} seconds", ha="center", fontsize=17, color=MUTED)
    arrow(ax, 0.3, 0.35, 14.7, 0.35, RED)
    ax.text(7.5, 4.95, "the white car moves a little from frame to frame", ha="center", fontsize=19, color=RED, weight="bold")
    save(fig, "video_frames")


def pixel_grid():
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.4), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.08})
    x0, y0, w, h = 118, 8, 14, 9
    ax = axes[0]
    ax.imshow(rgb(frames[2]), extent=(0, 640, 360, 0)); ax.axis("off")
    ax.add_patch(plt.Rectangle((x0 - 4, y0 - 4), w + 8, h + 8, fill=False, ec=BLUE, lw=4))
    ax.annotate("zoom in", xy=(x0 + w + 6, y0 + 10), xytext=(300, 150), fontsize=20, weight="bold", color=BLUE,
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=3, mutation_scale=24), bbox=LAB)
    ax.set_title("one frame: 640 x 360 = 230,400 pixels", fontsize=20, weight="bold", color=INK)
    ax = axes[1]
    crop = frames[2][y0:y0 + h, x0:x0 + w]
    ax.imshow(rgb(crop), interpolation="nearest", extent=(0, w, h, 0))
    for i in range(w + 1):
        ax.plot([i, i], [0, h], color="white", lw=1.3)
    for j in range(h + 1):
        ax.plot([0, w], [j, j], color="white", lw=1.3)
    px, py = 3, 2
    ax.add_patch(plt.Rectangle((px, py), 1, 1, fill=False, ec=BLUE, lw=4))
    b, g, r = [int(v) for v in crop[py, px]]
    ax.set_xlim(-0.2, w + 0.2); ax.set_ylim(h + 2.6, -0.2); ax.axis("off")
    ax.text(w / 2, h + 0.5, f"one pixel = one color: (Blue, Green, Red) = ({b}, {g}, {r})", ha="center", va="top",
            fontsize=18, color=BLUE, weight="bold")
    ax.set_title(f"zoomed: {w} x {h} pixels of the shop sign", fontsize=20, weight="bold", color=INK)
    save(fig, "pixel_grid")


def pixel_xy():
    fig, ax = plt.subplots(figsize=(13, 7.6))
    ax.imshow(rgb(frame), extent=(0, 640, 360, 0))
    ax.set_xlim(0, 640); ax.set_ylim(360, 0)
    ax.xaxis.tick_top(); ax.set_xticks([0, 160, 320, 480, 640]); ax.set_yticks([0, 90, 180, 270, 360])
    ax.tick_params(labelsize=21)
    ax.set_xlabel("x: pixels from the left edge", fontsize=24, weight="bold", color=RED, labelpad=12); ax.xaxis.set_label_position("top")
    ax.set_ylabel("y: pixels from the top edge", fontsize=24, weight="bold", color=RED, labelpad=10)
    ax.add_patch(plt.Rectangle((188, 113), 86, 59, fill=False, ec=BLUE, lw=3))
    ax.plot([188, 274], [113, 172], "o", color=BLUE, ms=10, ls="none")
    ax.text(196, 96, "(188, 113): box top-left", fontsize=24, weight="bold", color=BLUE, va="center", bbox=LAB)
    ax.text(282, 192, "(274, 172): box bottom-right", fontsize=24, weight="bold", color=BLUE, va="center", bbox=LAB)
    ax.plot(20, 60, "o", color=RED, ms=11)
    ax.text(30, 42, "(20, 60): where putText writes", fontsize=24, weight="bold", color=RED, va="center", bbox=LAB)
    ax.plot(0, 0, "o", color=RED, ms=14, clip_on=False)
    ax.annotate("", xy=(220, 335), xytext=(15, 335), arrowprops=dict(arrowstyle="-|>", color=RED, lw=3.5, mutation_scale=26))
    ax.text(230, 333, "x grows to the right", color=RED, fontsize=24, weight="bold", va="center", bbox=LAB)
    ax.annotate("", xy=(618, 320), xytext=(618, 120), arrowprops=dict(arrowstyle="-|>", color=RED, lw=3.5, mutation_scale=26))
    ax.text(600, 220, "y grows\ndown", color=RED, fontsize=24, weight="bold", ha="right", va="center", bbox=LAB)
    save(fig, "pixel_xy")


# 12. OpenCV: the toolbox for video and pictures
def opencv_tools():
    _, large = count([2])
    raw = rgb(cv2.resize(frame, (320, 180)))
    txt = rgb(cv2.resize(label(big.copy(), "Frame: 15"), (320, 180)))
    fig, ax = plt.subplots(figsize=(16, 5.3))
    ax.set_xlim(0, 16); ax.set_ylim(0, 5.3); ax.axis("off")
    box(ax, 0.1, 2.3, 2.6, 1.9, "camera URL\nvideo file\nwebcam", "#F8FAFC", MUTED, size=22)
    arrow(ax, 2.75, 3.25, 3.7, 3.25)
    ax.text(3.22, 4.7, "cv2.VideoCapture()\ncamera.read()", ha="center", fontsize=19, family="DejaVu Sans Mono", color=BLUE, weight="bold")
    ax.imshow(raw, extent=(3.8, 7.0, 2.35, 4.15))
    ax.text(5.4, 1.85, "a frame (numbers)", ha="center", fontsize=20)
    arrow(ax, 7.05, 3.25, 8.1, 3.25)
    ax.text(7.6, 4.7, "cv2.putText()", ha="center", fontsize=19, family="DejaVu Sans Mono", color=BLUE, weight="bold")
    ax.imshow(txt, extent=(8.15, 11.35, 2.35, 4.15))
    ax.text(9.75, 1.85, "text drawn on it", ha="center", fontsize=20)
    arrow(ax, 11.4, 3.25, 12.4, 3.25)
    ax.text(11.9, 4.7, "cv2.imshow()", ha="center", fontsize=19, family="DejaVu Sans Mono", color=BLUE, weight="bold")
    ax.add_patch(plt.Rectangle((12.45, 2.15), 3.45, 2.45, fc="#E2E8F0", ec=INK, lw=1.5, zorder=0.5))
    ax.text(12.6, 4.38, "Taichung traffic camera", fontsize=14, va="center")
    ax.imshow(txt, extent=(12.55, 15.8, 2.25, 4.13), zorder=1)
    ax.text(14.17, 1.85, "a window on screen", ha="center", fontsize=20)
    box(ax, 2.2, 0.15, 11.6, 1.0, "also:  cv2.imread(\"photo.jpg\") reads a picture file;  cv2.imwrite(\"out.jpg\", picture) saves one",
        "#FEF3C7", AMBER, size=20)
    save(fig, "opencv")


# 13. YOLO: picture in, list of boxes out
def yolo_tool():
    small, large = count([2])
    raw = rgb(cv2.resize(frame, (320, 180)))
    out = rgb(cv2.resize(large.plot(line_width=3, font_size=26), (640, 360)))
    order = small.boxes.conf.argsort(descending=True)[:3]
    fig, ax = plt.subplots(figsize=(16.5, 5.2))
    ax.set_xlim(0, 16.5); ax.set_ylim(0, 5.2); ax.axis("off")
    ax.imshow(raw, extent=(0.1, 3.5, 2.3, 4.2125))
    ax.text(1.8, 1.9, "in: one frame", ha="center", fontsize=22)
    arrow(ax, 3.55, 3.25, 4.4, 3.25)
    box(ax, 4.45, 2.5, 3.1, 1.6, "YOLO model\nyolo11n.pt", "#EFF6FF", BLUE, size=25, weight="bold")
    ax.text(6.0, 2.35, "already trained by others\non many labeled photos;\nknows 80 kinds of objects", ha="center", va="top", fontsize=19, color=MUTED, linespacing=1.25)
    arrow(ax, 7.6, 3.25, 8.45, 3.25)
    ax.imshow(out, extent=(8.5, 12.1, 2.25, 4.275))
    ax.text(10.3, 1.9, "out: the boxes", ha="center", fontsize=22)
    lines = [f"car {float(small.boxes.conf[i]):.2f} at {tuple(int(v) for v in small.boxes.xyxy[i][:2].tolist())}" for i in order]
    box(ax, 12.3, 1.6, 4.1, 3.3, "", "#F8FAFC", MUTED)
    ax.text(12.5, 4.6, f"{len(small.boxes)} answers, e.g.:", fontsize=20, weight="bold", color=RED, va="center")
    for k, t in enumerate(lines):
        ax.text(12.45, 4.0 - k * 0.6, t, fontsize=17, family="DejaVu Sans Mono", va="center")
    ax.text(12.5, 2.2, "...", fontsize=22, va="center")
    box(ax, 2.2, 0.1, 11.6, 0.85, "model(frame, classes=[2]): ask for cars only (class 2 = car)", "#FEF3C7", AMBER, size=20)
    save(fig, "yolo")


# 14. Opening demo: every kind of object, with a count for each
def demo_all():
    from collections import Counter
    small, large = count(None)
    found = Counter(small.names[int(c)] for c in small.boxes.cls)
    img = large.plot(line_width=3, font_size=22)
    cv2.rectangle(img, (0, 0), (img.shape[1], 110), (0, 0, 0), -1)
    cv2.putText(img, "  ".join(f"{k}: {v}" for k, v in found.most_common(5)), (25, 78), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (255, 255, 255), 5)
    save_png(img, "demo_all")


if __name__ == "__main__":
    for old in ["scooters", "confidence", "pixels"]:
        (OUT / f"session_05_01_fig_{old}.png").unlink(missing_ok=True)
    problem(); detected(); counted(); frame_number(); busy(); one_box(); tasks(); pipeline()
    video_frames(); pixel_grid(); pixel_xy(); opencv_tools(); yolo_tool(); demo_all()
    print("Wrote", len(list(OUT.glob("session_05_01_fig_*.png"))), "figures to assets/")
