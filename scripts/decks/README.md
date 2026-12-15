# Hand-built lecture decks (Sessions 3.1 to 5.2)

Each `build_deck_MM_SS.py` writes `slides_src/session_MM_SS.html` (16 slides) from the
code blocks and outputs in `6141.md`, the figures in `assets/session_MM_SS_fig_*.png`,
and `deck_template.html` (shared styles and the text-fitting script).

Rebuild one deck:

```text
python3 scripts/make_session_03_03_figures.py        # only if the data or figures changed
python3 scripts/decks/build_deck_03_03.py
node scripts/render_with_playwright.js 03_03        # PDF and PNG previews
```

Do not rebuild these sessions with `scripts/build_deck_from_md.py`: it would replace the
hand-built decks with generic ones.

Session 5.1's figures run YOLO on the saved camera frame, so they need the YOLO packages:

```text
python -m pip install ultralytics matplotlib
python scripts/make_session_05_01_figures.py path/to/yolo11n.pt
```

Session 5.2's figures run the code of Steps 1 to 3 on the photos in `data/session_05_02_*.jpg`
(the script checks that the counts still match the text: 13 people, 12 scooters, 6 / 5 / 2 fruit, 9 crowded scooters):

```text
python scripts/make_session_05_02_figures.py path/to/yolo11n.pt
```
