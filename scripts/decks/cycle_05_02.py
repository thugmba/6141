"""Session 5.2 framework: Deming's PDCA cycle for applying AI, an inline SVG for slide 2.

Four boxes in a square, clockwise: Plan (top left), Do (top right), Check (bottom right), Act (bottom left).
Straight orthogonal arrows join them; Check is the one focal (accent) box.
"""
from html import escape

INK, MUTED, ACCENT, TINT, PAPER = "#18181B", "#475569", "#991B1B", "#FEF2F2", "#FFFFFF"
W, H = 1460, 600
BW, BH = 640, 250
COLS, ROWS = (0, W - BW), (0, H - BH)
SANS = 'font-family="Arial, Liberation Sans, sans-serif"'

PDCA = [  # letter, name, question, [(term, text)], focal
    ("P", "Plan", "What will we decide with AI?",
     [("Problem:", "who decides what?"),
      ("Model:", "knows our objects? speed, accuracy, cost"),
      ("Success level:", "set it before testing")], False),
    ("D", "Do", "Try it on a small scale",
     [("Data:", "the same as the real situation?"),
      ("Decision rule:", "turn the AI's output into an action")], False),
    ("C", "Check", "Is it good enough to decide?",
     [("Compare:", "the AI's answer with a person's"),
      ("Error types:", "missed, or wrongly found"),
      ("Error cost:", "which mistake costs more?")], True),
    ("A", "Act", "Use it, or fix it?",
     [("Good enough:", "use it, and keep watching"),
      ("Not yet:", "change the data, settings, or model")], False),
]
POS = [(COLS[0], ROWS[0]), (COLS[1], ROWS[0]), (COLS[1], ROWS[1]), (COLS[0], ROWS[1])]


def svg():
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="pdca52-title pdca52-desc" '
           'xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%">',
           "<title id=\"pdca52-title\">Deming's PDCA cycle for applying AI</title>",
           '<desc id="pdca52-desc">Plan, Do, Check, and Act, with what to consider at each step when a business '
           'applies AI: the problem, model, and success level; the data and decision rule; comparing with a '
           'person, error types, and error cost; then use the AI or change it.</desc>',
           f'<defs><marker id="pdca-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="8" markerHeight="8" '
           f'orient="auto"><polygon points="0,1 8,5 0,9" fill="{MUTED}"/></marker></defs>']
    # arrows first: Plan -> Do -> Check -> Act -> Plan (gaps between the boxes)
    gx1, gx2 = BW + 12, W - BW - 14
    gy1, gy2 = BH + 12, H - BH - 14
    mid_l, mid_r = BW / 2, W - BW / 2
    top_y, bot_y = BH / 2, H - BH / 2
    for d in (f"M {gx1} {top_y} L {gx2} {top_y}", f"M {mid_r} {gy1} L {mid_r} {gy2}",
              f"M {W - gx1} {bot_y} L {W - gx2} {bot_y}", f"M {mid_l} {H - gy1} L {mid_l} {H - gy2}"):
        out.append(f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="3" marker-end="url(#pdca-arrow)"/>')
    # the center label
    out.append(f'<circle cx="{W / 2}" cy="{H / 2}" r="62" fill="{PAPER}" stroke="{MUTED}" stroke-width="1.6"/>')
    out.append(f'<text x="{W / 2}" y="{H / 2 + 2}" text-anchor="middle" {SANS} font-weight="700" font-size="26" '
               f'fill="{INK}">PDCA</text>')
    out.append(f'<text x="{W / 2}" y="{H / 2 + 28}" text-anchor="middle" font-family="Georgia, serif" '
               f'font-style="italic" font-size="19" fill="{MUTED}">Deming</text>')
    for (x, y), (letter, name, question, lines, focal) in zip(POS, PDCA):
        stroke, fill, title_fill = (ACCENT, TINT, ACCENT) if focal else (INK, PAPER, INK)
        out.append(f'<rect x="{x + 1}" y="{y + 1}" width="{BW - 2}" height="{BH - 2}" rx="8" fill="{fill}" '
                   f'stroke="{stroke}" stroke-width="{2.6 if focal else 1.6}"/>')
        out.append(f'<rect x="{x + 22}" y="{y + 20}" width="44" height="44" rx="3" fill="{stroke}"/>'
                   f'<text x="{x + 44}" y="{y + 52}" text-anchor="middle" {SANS} font-weight="700" font-size="28" '
                   f'fill="{PAPER}">{letter}</text>')
        out.append(f'<text x="{x + 82}" y="{y + 52}" {SANS} font-weight="700" font-size="30" fill="{title_fill}">'
                   f'{name}<tspan font-weight="400" font-family="Georgia, serif" font-style="italic" font-size="24" '
                   f'fill="{MUTED}" dx="16">{escape(question)}</tspan></text>')
        for i, (term, text) in enumerate(lines):
            ty = y + 112 + i * 46
            out.append(f'<circle cx="{x + 32}" cy="{ty - 8}" r="4" fill="{stroke}"/>'
                       f'<text x="{x + 48}" y="{ty}" {SANS} font-size="24" fill="{INK}">'
                       f'<tspan font-weight="700">{escape(term)}</tspan> {escape(text)}</text>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    # Writes slides_src/fig_05_02_pdca.html; scripts/render_figure_html.js turns it into
    # assets/session_05_02_fig_pdca.png for 6141.md (section 4).
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#fff}'
            '#fig{width:1600px;height:658px;padding:24px;box-sizing:content-box}</style></head>'
            f'<body><div id="fig">{svg()}</div></body></html>')
    (root / "slides_src" / "fig_05_02_pdca.html").write_text(page)
    print("wrote slides_src/fig_05_02_pdca.html")
