#!/usr/bin/env python3
"""Draw the Session 5.2 figures into assets/session_05_02_fig_*.png.

Every detection picture runs the same YOLO model and the same code as Steps 1 to 3 in
6141.md on the session photos in data/, so the counts match the text
(13 people, 12 scooters, 6 apples / 5 oranges / 2 bananas, 9 scooters in the crowded photo).
Needs: python -m pip install ultralytics matplotlib.
Usage: python scripts/make_session_05_02_figures.py [path/to/yolo11n.pt]
"""
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
DATA = ROOT / "data"
model = YOLO(sys.argv[1] if len(sys.argv) > 1 else "yolo11n.pt")

RED, BLUE, GREEN, AMBER, INK, MUTED = "#991B1B", "#2563EB", "#16A34A", "#F59E0B", "#1F2937", "#64748B"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 15, "figure.facecolor": "white",
                     "axes.facecolor": "white", "savefig.facecolor": "white"})


def photo(name):
    return cv2.imread(str(DATA / f"session_05_02_{name}.jpg"))


def rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def save_png(img, name):
    cv2.imwrite(str(OUT / f"session_05_02_fig_{name}.png"), img)


def save(fig, name):
    fig.savefig(OUT / f"session_05_02_fig_{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def box(ax, x, y, w, h, text, fc, ec, size=15, weight="normal", color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, weight=weight,
            color=color, linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, color=MUTED):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=22, lw=2.2, color=color))


def write(picture, text):
    """The same cv2.putText call as Steps 1 to 3."""
    cv2.putText(picture, text, (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
    return picture


# The three Steps, exactly as in 6141.md
def step_1():
    result = model(photo("queue"), classes=[0], verbose=False)[0]
    people = len(result.boxes)
    wait = people * 0.5
    assert people == 13, people
    picture = write(result.plot(), f"Wait: about {wait} min")
    cv2.putText(picture, "YourName", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
    return picture


def step_2():
    result = model(photo("scooters"), classes=[3], verbose=False)[0]
    scooters = len(result.boxes)
    assert scooters == 12, scooters
    return write(result.plot(), f"Free spaces: {20 - scooters}")


def step_3():
    result = model(photo("fruit"), classes=[46, 47, 49], verbose=False)[0]
    names = [model.names[int(c)] for c in result.boxes.cls]
    counts = {f: names.count(f) for f in ["apple", "orange", "banana"]}
    assert counts == {"apple": 6, "orange": 5, "banana": 2}, counts
    restock = [f + "s" for f in ["apple", "orange", "banana"] if counts[f] < 3]
    return write(result.plot(), "Restock: " + ", ".join(restock)), result


def crowded():
    result = model(photo("scooter_sea"), classes=[3], verbose=False)[0]
    assert len(result.boxes) == 9, len(result.boxes)
    return write(result.plot(), f"Scooters: {len(result.boxes)}")


# 1. The problem: three businesses, three questions
def problem():
    scenes = [("queue", "Restaurant", "\"How long will a new\ncustomer wait?\""),
              ("scooters", "Scooter parking (20 spaces)", "\"How many spaces\nare free?\""),
              ("fruit", "Fruit shop", "\"Which fruit is\nrunning out?\"")]
    fig = plt.figure(figsize=(15, 6.2))
    for i, (name, who, question) in enumerate(scenes):
        ax = fig.add_axes([i / 3 + 0.005, 0.3, 1 / 3 - 0.01, 0.62]); ax.imshow(rgb(photo(name))); ax.axis("off")
        ax.set_title(who, fontsize=21, weight="bold", color=INK, pad=8)
        b = fig.add_axes([i / 3 + 0.005, 0.0, 1 / 3 - 0.01, 0.27]); b.set_xlim(0, 10); b.set_ylim(0, 3); b.axis("off")
        box(b, 0.4, 0.25, 9.2, 2.5, question, "#FEF2F2", RED, size=21, weight="bold", color=RED)
    save(fig, "problem")


# 2. The result: the three answers on the photos
def results():
    pics = [step_1(), step_2(), step_3()[0]]
    titles = ["Restaurant: 13 people", "Scooter parking: 12 scooters", "Fruit shop: 6 apples, 5 oranges, 2 bananas"]
    fig = plt.figure(figsize=(15, 4.6))
    for i, (pic, t) in enumerate(zip(pics, titles)):
        ax = fig.add_axes([i / 3 + 0.005, 0.0, 1 / 3 - 0.01, 0.9]); ax.imshow(rgb(pic)); ax.axis("off")
        ax.set_title(t, fontsize=19, weight="bold", color=INK, pad=8)
    save(fig, "results")


# 3. The step outputs, one by one
def steps():
    save_png(step_1(), "queue")
    save_png(step_2(), "scooters")
    save_png(step_3()[0], "fruit")
    save_png(crowded(), "scooter_sea")


# 4. One program, three changes
def three_changes():
    fig, ax = plt.subplots(figsize=(15, 6.4)); ax.set_xlim(0, 15); ax.set_ylim(0, 6.4); ax.axis("off")
    ax.text(7.5, 6.05, "The same program; change only the three red parts", ha="center", fontsize=23, weight="bold", color=INK)
    stages = [("Read the photo", "cv2.imread(...)", "1. The photo", "queue.jpg\nscooters.jpg\nfruit.jpg"),
              ("Find and count", "model(photo, classes=[...])\nlen(result.boxes)", "2. What to count", "[0] people\n[3] scooters\n[46, 47, 49] fruit"),
              ("Apply the rule", "a calculation or an if", "3. The business rule", "people x 0.5 min\n20 - scooters\nfewer than 3: restock"),
              ("Write and save", "cv2.putText(...)\ncv2.imwrite(...)", None, None)]
    w, gap, x0 = 3.15, 0.55, 0.35
    for i, (job, code, change, examples) in enumerate(stages):
        x = x0 + i * (w + gap)
        box(ax, x, 3.35, w, 2.1, f"{job}\n\n{code}", "#F8FAFC", MUTED, size=16)
        if i < 3:
            arrow(ax, x + w + 0.05, 4.4, x + w + gap - 0.05, 4.4)
        if change:
            arrow(ax, x + w / 2, 2.75, x + w / 2, 3.3, RED)
            box(ax, x, 0.25, w, 2.45, f"{change}\n\n{examples}", "#FEF2F2", RED, size=16, color=RED)
        else:
            box(ax, x, 0.25, w, 2.45, "stays the same\n\nthe answer is\nwritten on the picture", "#F0FDF4", GREEN, size=16, color=GREEN)
    save(fig, "three_changes")


# 5. Can we trust the count? Crowded scooters, and the extra apple box
def trust():
    sea = crowded()
    fruit, result = step_3()
    # the extra box: the apple box that is much wider than the others
    boxes = [(b, int(c)) for b, c in zip(result.boxes.xyxy.tolist(), result.boxes.cls)]
    apples = [b for b, c in boxes if model.names[c] == "apple"]
    wide = max(apples, key=lambda b: b[2] - b[0])
    top, bottom = int(wide[1]) - 60, int(wide[3]) + 260  # the apple row and the oranges below it
    crop = fruit[max(0, top):bottom, :]
    fig = plt.figure(figsize=(15, 5.6))
    a = fig.add_axes([0.0, 0.17, 0.52, 0.73]); a.imshow(rgb(sea)); a.axis("off")
    a.set_title("Packed, small, far away: counted badly", fontsize=20, weight="bold", color=RED, pad=8)
    b = fig.add_axes([0.54, 0.17, 0.46, 0.73]); b.imshow(rgb(crop)); b.axis("off")
    b.add_patch(Rectangle((wide[0], wide[1] - max(0, top)), wide[2] - wide[0], wide[3] - wide[1], fill=False, ec="#DC2626", lw=4, ls="--"))
    b.set_title("One extra box around the whole row", fontsize=20, weight="bold", color=RED, pad=8)
    t = fig.add_axes([0, 0, 1, 0.15]); t.set_xlim(0, 15); t.set_ylim(0, 1); t.axis("off")
    t.text(3.9, 0.5, "AI: 9 scooters. Real: more than 100.", ha="center", va="center", fontsize=19, color=INK)
    t.text(11.2, 0.5, "AI: 6 apples. Real: 5.", ha="center", va="center", fontsize=19, color=INK)
    save(fig, "trust")


if __name__ == "__main__":
    for make in [problem, results, steps, three_changes, trust]:
        make()
        print("drew", make.__name__)
