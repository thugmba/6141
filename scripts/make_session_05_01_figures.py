#!/usr/bin/env python3
"""Draw the Session 5.1 figures into assets/session_05_01_fig_*.png.

Every detection picture runs the same YOLO model as the code in 6141.md on the saved
camera frame data/session_05_01_frame.jpg, so the counts match the text (11 cars at the
default confidence, 7 at 0.5, 2 at 0.75; 2 scooters). The pictures show the
original frame's detections drawn on a 2x enlarged copy, so labels stay sharp.
Needs: python -m pip install ultralytics matplotlib (run it inside the .venv that has YOLO).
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


# 3. Step 3 output: boxes and the count
def counted():
    small, large = count([2])
    save_png(label(large.plot(line_width=3, font_size=22), f"Cars: {len(small.boxes)}"), "count")


# 4. Exercise 1 output: cars and scooters (COCO class 3, "motorcycle")
def scooters():
    small, large = count([2, 3])
    cars, motos = int((small.boxes.cls == 2).sum()), int((small.boxes.cls == 3).sum())
    save_png(label(large.plot(line_width=3, font_size=22), f"Cars: {cars}  Scooters: {motos}", scale=3, thick=7), "scooters")


# 5. What one detection contains
def one_box():
    small, _ = count([2])
    i = int(small.boxes.conf.argmax())
    x1, y1, x2, y2 = [int(v) for v in small.boxes.xyxy[i].tolist()]
    conf = float(small.boxes.conf[i])
    pad = 30
    crop = rgb(frame[max(0, y1 - pad):y2 + pad, max(0, x1 - pad):x2 + pad])
    fig, ax = plt.subplots(figsize=(14.5, 4.6))
    ax.set_xlim(0, 14.5); ax.set_ylim(0, 4.6); ax.axis("off")
    h = 4.2; w = h * crop.shape[1] / crop.shape[0]
    ax.set_xlim(0, w + 9.7)
    ax.imshow(crop, extent=(0.1, 0.1 + w, 0.2, 0.2 + h))
    sx, sy = w / crop.shape[1], h / crop.shape[0]
    bx, by = 0.1 + pad * sx, 0.2 + pad * sy
    bw, bh = (x2 - x1) * sx, (y2 - y1) * sy
    ax.add_patch(plt.Rectangle((bx, by), bw, bh, fill=False, ec=BLUE, lw=3))
    rows = [("1. Box", f"where: from pixel ({x1}, {y1}) to ({x2}, {y2})"),
            ("2. Class", "what: car (class number 2 of 80)"),
            ("3. Confidence", f"how sure: {conf:.2f} (0 to 1)")]
    for k, (head, text) in enumerate(rows):
        y = 3.4 - k * 1.25
        box(ax, 0.6 + w, y, 8.9, 1.0, "", "#F8FAFC", MUTED)
        ax.text(0.85 + w, y + 0.5, head, ha="left", va="center", fontsize=20, weight="bold", color=RED)
        ax.text(3.15 + w, y + 0.5, text, ha="left", va="center", fontsize=18, color=INK)
    save(fig, "one_box")


# 6. The loop: frame -> YOLO -> boxes -> count -> window, about 4 times a second
def pipeline():
    small, large = count([2])
    thumb = rgb(cv2.resize(frame, (320, 180)))
    marked = rgb(cv2.resize(label(large.plot(line_width=3, font_size=22), f"Cars: {len(small.boxes)}"), (320, 180)))
    fig, ax = plt.subplots(figsize=(14, 4.2))
    ax.set_xlim(0, 14); ax.set_ylim(0.75, 4.95); ax.axis("off")
    ax.imshow(thumb, extent=(0.1, 3.1, 1.6, 3.3875))
    ax.text(1.6, 1.25, "1. read one frame\n(camera.read())", ha="center", va="center", fontsize=16, linespacing=1.3)
    arrow(ax, 3.2, 2.5, 4.0, 2.5)
    box(ax, 4.05, 1.65, 2.6, 1.7, "YOLO\nlooks once", "#EFF6FF", BLUE, size=20, weight="bold")
    ax.text(5.35, 1.25, "2. find the objects\n(model(frame))", ha="center", va="center", fontsize=16, linespacing=1.3)
    arrow(ax, 6.7, 2.5, 7.5, 2.5)
    box(ax, 7.55, 1.65, 2.6, 1.7, f"{len(small.boxes)} boxes\n= {len(small.boxes)} cars", "#DCFCE7", GREEN, size=20, weight="bold")
    ax.text(8.85, 1.25, "3. count the boxes\n(len(result.boxes))", ha="center", va="center", fontsize=16, linespacing=1.3)
    arrow(ax, 10.2, 2.5, 10.9, 2.5)
    ax.imshow(marked, extent=(10.95, 13.95, 1.6, 3.3875))
    ax.text(12.45, 1.25, "4. draw and show\n(cv2.imshow())", ha="center", va="center", fontsize=16, linespacing=1.3)
    ax.add_patch(FancyArrowPatch((12.45, 3.5), (1.6, 3.5), connectionstyle="arc3,rad=0.12", arrowstyle="-|>",
                                 mutation_scale=22, lw=2.2, color=RED))
    ax.text(7.0, 4.75, "repeat for the next frame: 2 to 4 frames a second from this camera",
            ha="center", va="center", fontsize=17, color=RED, weight="bold")
    save(fig, "pipeline")


# 7. The confidence threshold: fewer boxes as it rises
def confidence():
    fig, axes = plt.subplots(1, 3, figsize=(15, 3.6))
    for ax, c in zip(axes, [0.25, 0.5, 0.75]):
        small, large = count([2], conf=c)
        ax.imshow(rgb(large.plot(line_width=3, font_size=22)))
        ax.set_title(f"conf={c}: {len(small.boxes)} cars" + (" (default)" if c == 0.25 else ""), fontsize=19,
                     weight="bold", color=RED if c == 0.75 else INK)
        ax.axis("off")
    fig.tight_layout(w_pad=1.2)
    save(fig, "confidence")


if __name__ == "__main__":
    problem(); detected(); counted(); scooters(); one_box(); pipeline(); confidence()
    print("Wrote", len(list(OUT.glob("session_05_01_fig_*.png"))), "figures to assets/")
