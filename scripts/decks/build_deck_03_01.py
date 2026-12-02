"""Hand-built story-order deck for Session 3.1: problem and result first, then how ML got there."""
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
head = head.replace("<title>Session 3.1 Lecture</title>", "<title>Session 3.1 Lecture</title>")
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
.stack { height: 100%; }
.figbox { flex: 1 1 0; min-height: 0; display: flex; align-items: center; justify-content: center; }
.figbox img { max-width: 100%; max-height: 100%; object-fit: contain; display: block; }
.figrow { display: grid; gap: .22in; width: 100%; min-height: 0; }
.figrow > .figbox { height: 100%; }
.figrow > .card { align-self: center; }
.matrix { display:grid; grid-template-columns: 1.1in 1fr 1fr; grid-template-rows: .55in 2.05in 2.05in; gap: .1in; width:100%; }
.matrix .axis { display:flex; align-items:center; justify-content:center; text-align:center; font-size:20pt; font-weight:bold; color:#475569; }
.matrix .cell { border:2px solid #CBD5E1; border-radius:10px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; font-size:21pt; line-height:1.25; }
.matrix .correct { background:#DCFCE7; border-color:#86B99D; }
.matrix .error { background:#FEF2F2; border-color:#E6A1A1; }
.matrix .count { font-size:42pt; font-weight:bold; }
.matrix.compact { grid-template-columns: .8in 1fr 1fr; grid-template-rows: .5in 1.8in 1.8in; }
.matrix.compact .axis { font-size:16pt; }
.matrix.compact .cell { font-size:17pt; }
.matrix.compact .count { font-size:32pt; }
.metrics p { font-size:19pt; line-height:1.28; margin:.08in 0 .18in; }
.mini-matrix { display:grid; grid-template-columns: 1.05in 1fr 1fr; grid-template-rows: .48in 1.15in 1.15in; gap:.07in; }
.mini-matrix .axis { display:flex; align-items:center; justify-content:center; text-align:center; font-size:15pt; font-weight:bold; color:#475569; }
.mini-matrix .cell { display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; border:1px solid #CBD5E1; border-radius:8px; background:#F8FAFC; color:#64748B; font-size:18pt; }
.mini-matrix .selected { background:#DBEAFE; border:2px solid #2563EB; color:#172554; }
.mini-matrix .numerator { background:#DCFCE7; border:2px solid #15803D; color:#14532D; }
.mini-matrix b { font-size:30pt; }
.flowsteps { display:flex; align-items:stretch; gap:.1in; flex:1; min-height:0; }
.flowstep { flex:1; border:1px solid #CBD5E1; border-radius:10px; padding:.18in; display:flex; flex-direction:column; justify-content:center; text-align:center; font-size:20pt; line-height:1.25; }
.flowstep b { color:#991B1B; font-size:23pt; }
.flowarrow { align-self:center; font-size:30pt; color:#64748B; }
.email-grid { display:grid; grid-template-columns:repeat(10, 1fr); gap:5px; width:3.6in; }
.email-grid span { aspect-ratio:1; border-radius:3px; background:#BBF7D0; border:1px solid #86B99D; }
.email-grid span.spam { background:#FECACA; border-color:#DC7D7D; }
.barrow { display:flex; align-items:center; gap:.15in; margin:.18in 0; font-size:19pt; }
.barlabel { width:1.3in; flex-shrink:0; font-weight:bold; }
.bartrack { width:7in; height:.46in; background:#F1F5F9; display:flex; border-radius:4px; overflow:hidden; }
.barseg { display:flex; align-items:center; justify-content:center; font-size:16pt; font-weight:bold; white-space:nowrap; }
"""
md = (ROOT / "6141.md").read_text()
sec = md[md.index('<a id="session-03-01"></a>'): md.index('<a id="session-03-02"></a>')]
codes = [re.sub(r"(?m)^    ", "", c) for c in re.findall(r"```python\n(.*?)```", sec, re.S)]
outs = [re.sub(r"(?m)^    ", "", c) for c in re.findall(r"```text\n(.*?)```", sec, re.S) if not c.lstrip().startswith("course-folder/")]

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
    return f'<div class="figbox"><img src="../assets/session_03_01_fig_{name}.png" alt="{e(alt)}"></div>'


def slide(kicker, title, body, cls="body"):
    slides.append((kicker, title, body, cls))


# Opening discussion
slide("Opening Question", "",
      '<div style="flex:1; display:flex; align-items:center; justify-content:center; text-align:center; font-size:54pt; font-weight:bold; line-height:1.2; color:#991B1B;">What are the signs<br>of a spam email?</div>')

# 1. The problem, as a picture
slide("The Problem", "Session 3.1: Can a Spam Filter Learn a Better Rule?",
      '<div class="stack">' + fig("rule_problem", "The filter's makers write the rule 3 or more links means spam; the filter sends a flight confirmation to the spam folder and lets a bank scam into the inbox")
      + '<div class="check"><b>Today\'s question:</b> the filter only follows the rule its makers wrote. '
        'Can the computer <b>learn a better number</b> from past emails?</div></div>')

# 1b. The result, as a picture
slide("The Result", "The Result: Let the Past Emails Pick the Number",
      '<div class="stack">' + fig("rule_learned", "Python tries 1 to 6 links on 20 past emails; 4 links gives the fewest wrong; with the learned rule the flight confirmation reaches the inbox and the bank scam is still missed")
      + '<div class="check"><b>The difference is the data, not who picks:</b> the 4 comes from checking past emails, not from a guess. '
        'A person could check 20 emails by hand; <b>machine learning</b> does the same search automatically, for millions of emails and many clues.</div></div>')

# 2. AI ML DL
slide("Key Ideas", "AI, ML, and DL: Three Nested Ideas",
      '<div class="stack">' + fig("ai_ml_dl", "AI, ML, and DL nested; rule-based system compared with machine learning")
      + '<div class="check"><b>Today: supervised learning.</b> The computer learns a rule from examples with known answers. Other kinds of machine learning can learn without known answers.</div></div>')

# 3. Four cases and accuracy
slide("Key Ideas", "How to Judge a Rule: Four Cases and Accuracy",
      '<div class="figrow" style="grid-template-columns: 1.55fr 1fr;">' + fig("four_cases", "The four cases of the old rule on 20 past emails")
      + '<div class="card fitbox" data-start="22"><div class="tag">ONE EMAIL IN EACH BOX</div>'
      + ul(["**20 past emails:** 9 spam and 11 real; the four examples below are part of this set.",
            "**Threshold** = the cut-off value: 3 or more links → spam folder",
            "\"You won a free iPhone!\" (`5` links): spam caught",
            "\"Lunch on Friday?\" (`0`): real email delivered",
            "\"Weekly news from the campus\" (`3`): **false alarm**",
            "\"Verify your bank account now\" (`2`): **missed spam**"])
      + "</div></div>")

# Confusion matrix: same 20 emails and the old 3-link rule as the previous slide.
slide("Key Ideas", "Confusion Matrix: See Both Kinds of Mistakes",
      '<div class="stack"><div class="tag">OLD RULE: 3 OR MORE LINKS GO TO SPAM | 20 PAST EMAILS</div>'
      '<div class="grid2"><div class="matrix compact"><div class="axis">Actual<br>↓</div><div class="axis">Predicted spam</div><div class="axis">Predicted real</div>'
      '<div class="axis">Spam</div><div class="cell correct"><span class="count">8</span>True positive (TP)<br>Spam caught</div><div class="cell error"><span class="count">1</span>False negative (FN)<br>Missed spam</div>'
      '<div class="axis">Real email</div><div class="cell error"><span class="count">3</span>False positive (FP)<br>False alarm</div><div class="cell correct"><span class="count">8</span>True negative (TN)<br>Real email delivered</div></div>'
      '<div class="card metrics fitbox" data-start="21"><div class="tag">PERFORMANCE MEASURES</div>'
      '<p><b>Accuracy:</b> correct / all<br>(TP + TN) / 20 = <b>80%</b></p>'
      '<p><b>Precision:</b> spam among flagged<br>TP / (TP + FP) = 8 / 11 = <b>72.7%</b></p>'
      '<p><b>Recall:</b> spam caught / actual spam<br>TP / (TP + FN) = 8 / 9 = <b>88.9%</b></p>'
      '<p><b>F1:</b> balance of precision and recall<br>2TP / (2TP + FP + FN) = <b>80%</b></p></div></div>'
      '<div class="check"><b>Read it:</b> rows are actual answers; columns are predictions. Positive means spam. Green = correct; red = mistake.</div></div>')

def denominator_matrix(highlight):
    labels = [("8", "TP"), ("1", "FN"), ("3", "FP"), ("8", "TN")]
    cells = []
    for i, (count, name) in enumerate(labels):
        cls = "numerator" if i == 0 else "selected" if i == highlight else ""
        cells.append(f'<div class="cell {cls}"><b>{count}</b>{name}</div>')
    return ('<div class="mini-matrix"><div class="axis">Actual ↓</div><div class="axis">Predicted<br>spam</div><div class="axis">Predicted<br>real</div>'
            '<div class="axis">Spam</div>' + cells[0] + cells[1] + '<div class="axis">Real</div>' + cells[2] + cells[3] + '</div>')

slide("Key Ideas", "Precision and Recall: Different Denominators",
      '<div class="stack"><div class="grid2"><div class="card"><div class="tag">PRECISION: PREDICTED SPAM COLUMN</div>'
      + denominator_matrix(2)
      + '<p><b>8 / (8 + 3) = 72.7%</b><br>Of 11 flagged emails, 8 were spam.</p></div>'
      + '<div class="card"><div class="tag">RECALL: ACTUAL SPAM ROW</div>'
      + denominator_matrix(1)
      + '<p><b>8 / (8 + 1) = 88.9%</b><br>Of 9 actual spam emails, 8 were caught.</p></div></div>'
      + '<div class="check"><b>Green:</b> spam caught (numerator). <b>Green + blue:</b> the group being measured (denominator).</div></div>')

slide("Key Ideas", "Why One Score Is Not Enough",
      '<div class="stack"><div class="grid2"><div class="card"><div class="tag">100 EMAILS: SEND ALL TO INBOX</div>'
      '<div class="email-grid" aria-label="90 real emails correctly delivered and 10 spam emails missed">'
      + ''.join('<span class="spam"></span>' if i < 10 else '<span></span>' for i in range(100))
      + '</div><p><b>Green:</b> 90 real emails delivered<br><b>Red:</b> 10 spam emails missed</p></div>'
      + '<div class="card fitbox" data-start="22"><div class="tag">THE SAME FILTER, DIFFERENT SCORES</div>'
      + ul(["**Accuracy: 90%** - 90 of 100 decisions are correct.",
            "**Recall: 0%** - none of the 10 spam emails is caught.",
            "**Precision: undefined** - no emails were flagged as spam.",
            "A high accuracy can hide a complete failure to catch spam."])
      + '</div></div><div class="check"><b>Compare measures and mistakes together.</b> Class balance and the cost of each error matter.</div></div>')

slide("Practice 1", "Practice: Calculate the Scores",
      '<div class="stack"><div class="card fitbox" data-start="24"><div class="tag">100 EMAILS: 10 SPAM AND 90 REAL</div>'
      + ul(["A filter catches **8 spam** emails and misses **2**.",
            "It flags **4 real emails** as spam and delivers **86** real emails.",
            "Fill in TP, FP, FN, and TN. Then calculate **accuracy, precision, recall, and F1**.",
            "Which score answers: of the emails flagged as spam, how many really were spam?"])
      + '</div><div class="check"><b>Self-check:</b> TP = 8, FP = 4, FN = 2, TN = 86. Accuracy = 94%; precision = 66.7%; recall = 80%; F1 = 72.7%. The question asks for precision.</div></div>')

slide("Practice 2", "Practice: Choose a Filter",
      '<div class="stack"><div class="card fitbox" data-start="23"><div class="tag">100 EMAILS: 10 SPAM AND 90 REAL</div>'
      + table([["Filter", "Spam caught", "Real emails flagged"], ["A", "10 of 10", "30 of 90"], ["B", "8 of 10", "2 of 90"]])
      + ul(["Calculate **precision and recall** for both filters.",
            "Which filter would you choose if missing a scam is especially costly? Which if hiding real mail is especially costly? Explain your choices."])
      + '</div><div class="check"><b>Discuss:</b> calculate first, then compare your reasoning with the next slide.</div></div>')

slide("Practice 2", "Filter Comparison: What Each Filter Misses",
      '<div class="stack"><div class="card"><div class="tag">SAME 100 EMAILS: 10 SPAM AND 90 REAL</div>'
      '<div class="barrow"><span class="barlabel">A: spam</span><div class="bartrack"><span class="barseg" style="width:100%;background:#86EFAC;">10 caught, 0 missed</span></div><span>10 total</span></div>'
      '<div class="barrow"><span class="barlabel">B: spam</span><div class="bartrack"><span class="barseg" style="width:80%;background:#86EFAC;">8 caught</span><span class="barseg" style="width:20%;background:#FCA5A5;">2 missed</span></div><span>10 total</span></div>'
      '<div class="barrow"><span class="barlabel">A: real</span><div class="bartrack"><span class="barseg" style="width:33.333%;background:#FCA5A5;">30 flagged</span><span class="barseg" style="width:66.667%;background:#86EFAC;">60 delivered</span></div><span>90 total</span></div>'
      '<div class="barrow"><span class="barlabel">B: real</span><div class="bartrack"><span class="barseg" style="width:2.222%;background:#EF4444;"></span><span class="barseg" style="width:97.778%;background:#86EFAC;">88 delivered; 2 flagged</span></div><span>90 total</span></div>'
      '<p><b>Precision / recall:</b> A = 25% / 100%; B = 80% / 80%.</p></div>'
      '<div class="check"><b>Trade-off:</b> A misses no spam but hides 30 real emails. B misses 2 spam emails but hides only 2 real emails.</div></div>')

# 4. Data
slide("The Data", "Three Small Files (Fictional Teaching Data)",
      '<div class="stack"><div class="card fitbox" data-start="24">'
      + ul(["`session_03_01_dataset.csv`: **20 past emails** (9 spam), for Steps 1-3. Columns: `Message_ID`, `Subject`, `Link_Count`, `Is_Spam_Binary`",
            "`session_03_01_new_messages.csv`: **10 emails from next month**, the same 4 columns. Step 3 uses them as \"the future\"",
            "`session_03_01_churn.csv`: **16 music app users** (7 cancelled), for Exercises 2-3. Columns: `User_ID`, `Weeks_Inactive_Count`, `Cancelled_Binary`"])
      + '</div><div class="check"><code>Is_Spam_Binary</code>: <code>1</code> = spam, <code>0</code> = real email. These known answers are what the computer learns from.</div></div>')


def code_slide(kicker, title, fname, code, how, out, check, start="21", width="w55"):
    slide(kicker, title,
          f'<div class="code-panel {width} fitbox" data-start="{start}" data-floor="13"><div class="code-header">'
          '<span class="dot" style="background:#EF4444"></span><span class="dot" style="background:#F59E0B"></span>'
          f'<span class="dot" style="background:#22C55E"></span>&nbsp;{fname}<span class="ipo">Input &#8594; Process &#8594; Output</span></div>'
          f"<pre>{code_html(code)}</pre></div>"
          '<div class="notes"><div class="card fitbox how" data-start="21"><div class="tag">HOW IT WORKS</div>' + ul(how) + "</div>"
          f'<div class="card fitbox out" data-start="21"><div class="tag">OUTPUT</div><div class="outbox">{e(out.rstrip())}</div></div>'
          f'<div class="check fitbox" data-start="20"><p><b>Quick Check:</b> {inline(check)}</p></div></div>')


code_slide("Step 1", "Step 1: Count the Old Rule's Mistakes", "YourName_S31_step_1.py", codes[0],
           ["`>= 3` applies the rule to all 20 emails at once: `True` = spam folder",
            "`== 1` turns the answer `1` / `0` into `True` / `False`",
            "`!=` marks a mistake: the rule and the real answer disagree",
            "`.sum()` counts the `True` values"],
           outs[0], "add `df[\"Flagged\"].mean()`: the share sent to spam is `0.55`")

slide("Step 1", "How the Code Marks Each Email",
      '<div class="stack"><div class="card fitbox" data-start="22"><div class="tag">FOUR ROWS FROM THE PAST EMAIL DATA | OLD RULE: 3 OR MORE LINKS</div>'
      + table([["Email", "Links", "Actual spam?", "Flagged: links ≥ 3", "Is_Mistake: disagrees?"],
               ["MSG-101", "0", "False (0)", "False", "False"],
               ["MSG-102", "5", "True (1)", "True", "False"],
               ["MSG-104", "3", "False (0)", "True", "True"],
               ["MSG-105", "2", "True (1)", "False", "True"]])
      + '</div><div class="card fitbox" data-start="22">'
      + ul(["First compare **every link count** with 3 to make `Flagged`.",
            "Then compare `Flagged` with the actual answer: different values make `Is_Mistake` true.",
            "For example, `MSG-104`: 3 links → flagged, but it is real → mistake."])
      + '</div><div class="check"><b>Remember:</b> pandas applies each comparison to each row; <code>.sum()</code> counts the true mistakes.</div></div>')

slide("Step 1", "Step 1: What the Mistakes Tell Us",
      '<div class="stack">' + fig("old_rule_line", "The 20 past emails by link count with the old rule's threshold and its 4 mistakes ringed")
      + '<div class="check"><b>False alarms:</b> 3 real emails with exactly 3 links (newsletter, photos, booking). <b>Missed spam:</b> "Verify your bank account now" (2 links). 4 of 20 wrong = <b>80%</b>.</div></div>')

code_slide("Step 2", "Step 2: Let the Data Choose the Threshold", "YourName_S31_step_2.py", codes[1],
           ["`count_mistakes()` packs Step 1 into a function (Session 2.4)",
            "The `for` loop tries each threshold and prints its mistakes",
            "Trying rules and keeping the best is the \"learning\" in machine learning"],
           outs[1], "use `range(1, 10, 2)`: the best of `1, 3, 5, 7, 9` is `5`; the step skipped `4`")

slide("Step 2", "Step 2: Why 4 Links Is the Best Balance",
      '<div class="figrow" style="grid-template-columns: 1.6fr 1fr;">' + fig("mistakes_by_threshold", "False alarms and missed spam for thresholds 1 to 6")
      + '<div class="card fitbox" data-start="22">'
      + ul(["**Too low** (1 or 2 links): many real emails go to spam (blue)",
            "**Too high** (5 or 6 links): spam gets through (red)",
            "**4 links** has the fewest mistakes: `1`",
            "The computer does not \"understand\" spam; it finds the rule that best matches the known answers"])
      + "</div></div>")

slide("Step 2", "Step 2: Move the Line from 3 to 4 Links",
      '<div class="stack">' + fig("learned_rule_line", "The learned rule at 4 links on the 20 past emails, with its 1 mistake ringed")
      + '<div class="check">Compare with Step 1: one step to the right, the three real emails with 3 links return to the inbox, and the same spam is still caught. Only the 2-link scam is left.</div></div>')

code_slide("Step 3", "Step 3: Test Both Rules on New Emails", "YourName_S31_step_3.py", codes[2],
           ["The function takes the table too, so one function scores past and new emails",
            "`==` marks correct decisions; `.mean()` turns them into accuracy",
            "`:.0%` prints `0.95` as `95%`"],
           outs[2], "add `(\"Strict rule\", 6)`: past `80%`, new `80%`")

slide("Step 3", "Choose a Rule First, Then Test It",
      '<div class="stack"><div class="flowsteps">'
      '<div class="flowstep"><b>1. Past emails</b><p>20 labeled emails</p><p>Try thresholds 1 to 6.</p></div><div class="flowarrow">→</div>'
      '<div class="flowstep"><b>2. Choose</b><p>4 or more links</p><p>Fewest past mistakes: 1.</p></div><div class="flowarrow">→</div>'
      '<div class="flowstep"><b>3. Keep fixed</b><p>Do not choose the threshold using the test emails.</p></div><div class="flowarrow">→</div>'
      '<div class="flowstep"><b>4. New emails</b><p>10 held-out emails</p><p>8 correct: 80%.</p></div></div>'
      '<div class="check"><b>If you use the test results to choose or revise a rule,</b> evaluate the chosen rule on another held-out set. Ten emails give only a small test.</div></div>')

slide("Step 3", "Step 3: Why the Score Drops on New Emails",
      '<div class="figrow" style="grid-template-columns: 1.75fr 1fr;">' + fig("past_vs_new", "Accuracy on past and new emails for both rules")
      + '<div class="card fitbox" data-start="22"><div class="tag">WHY TEST ON NEW EMAILS?</div>'
      + ul(["The 4-link rule was chosen to fit the **20 past emails**: 95% correct.",
            "New emails can differ: the same rule gets **8 of 10** right (80%).",
            "A real newsletter with 4 links is flagged; a scam with 2 links is missed.",
            "Links alone cannot catch every scam; real filters use many clues."])
      + '<p><b>Takeaway:</b> Test on emails not used to choose the rule to see how well it works on new cases.</p></div></div>')

slide("Summary", "What Machine Learning Did",
      '<div class="stack">' + fig("ml_steps", "Collect examples, search for the best rule, test on new data")
      + '<div class="card fitbox" data-start="22">'
      + ul(["Later in Module 3: music app users (3.2) and used phone sales (3.3) as examples",
            "Scikit-Learn's `.fit()` does the search for you (3.3); the train/test split keeps new data aside (3.2)"])
      + '</div><div class="check"><b>Remember:</b> try many rules on past examples, keep the one with the fewest mistakes, then judge it only on new examples.</div></div>')

slide("Summary", "When Is a Written Rule Enough?",
      '<div class="stack"><div class="card fitbox" data-start="24">'
      + table([["Decision", "Rule or ML?", "Why"],
               ["Student discount with a valid student ID", "rule", "the policy is clear and never guesses"],
               ["Free delivery for orders over $30", "rule", "a fixed, written shop policy"],
               ["Which emails are spam?", "ML", "spammers keep changing their tricks"],
               ["Which songs will you like next?", "ML", "many signals combine in ways no one can write down"],
               ["Unlocking a phone with your face", "ML (deep learning)", "images need many-layered models"]])
      + "</div></div>")


def ex_slide(n, level, title, goal, file, steps, check):
    slide(f"Exercise {n}: {level}", f"Exercise {n}: {title}",
          '<div class="stack"><div class="card fitbox" data-start="24">'
          f'<p><b>Goal:</b> {inline(goal)}</p><p><b>Script:</b> <code>{file}</code></p>' + ul(steps)
          + f'</div><div class="check"><b>Check:</b> {inline(check)}</div></div>')


slide("Exercise 1: Guided", "Exercise 1: Missed Spam or False Alarm?",
      '<div class="code-panel w55 fitbox" data-start="21" data-floor="13"><div class="code-header">'
      '<span class="dot" style="background:#EF4444"></span><span class="dot" style="background:#F59E0B"></span>'
      '<span class="dot" style="background:#22C55E"></span>&nbsp;YourName_S31_mistakes.py<span class="ipo">Input &#8594; Process &#8594; Output</span></div>'
      f"<pre>{code_html(codes[3])}</pre></div>"
      '<div class="notes"><div class="card fitbox how" data-start="21"><div class="tag">TYPE, RUN, INTERPRET</div>'
      + ul(["`(flagged == False) & is_spam` = spam that reached the inbox",
            "`df.loc[missed, \"Subject\"]` lists those emails",
            "In two comment lines: which mistake did the learned rule remove? Why does catching the 2-link scam also increase false alarms?"])
      + '</div><div class="check fitbox" data-start="20"><p><b>Check:</b> old rule: missed spam <code>1</code>, false alarms <code>3</code>; learned rule: missed spam <code>1</code>, false alarms <code>0</code></p></div></div>')
ex_slide(2, "Applied", "Who Will Cancel the Music App?",
         "the app sends a \"come back\" discount to users inactive for `2`+ weeks. Is there a better threshold?",
         "YourName_S31_cancel.py",
         ["Load `data/session_03_01_churn.csv`; print the cancel share with `.mean()`",
          "Write `count_mistakes(threshold)` on `Weeks_Inactive_Count`, as in Step 2",
          "Try `range(1, 7)` and print the accuracy of the best threshold and of `2` weeks"],
         "best `3` weeks: accuracy `0.875` vs `0.8125`")
ex_slide(3, "Advanced", "Let the Computer Search",
         "write `find_best_threshold(data, feature, target)` that tries every value in a column and keeps the best",
         "YourName_S31_search.py",
         ["Run it on the emails and on the music app users",
          "Apply the best email threshold to the 10 new emails",
          "Requirements and hints: section 13 of the reading"],
         "emails: best `4` links, `1` mistake (`20` tried); users: best `3` weeks (`16` tried); new emails: `8` of `10` correct")

N = len(slides)
parts = []
for i, (kicker, title, body, cls) in enumerate(slides, 1):
    parts.append(f'<section class="slide">\n  <div><span class="eyebrow">MODULE 3</span><span class="kicker">{e(kicker)}</span></div>\n'
                 f'  <div class="title">{e(title)}</div><div class="rule"></div>\n  <div class="{cls}">{body}</div>\n'
                 f'  <div class="footer"><span>Business Analytics &amp; AI Application | Course 6141</span><span>Slide {i} / {N}</span></div>\n</section>\n')
out = head + EXTRA + "</style>\n</head>\n<body>\n" + "\n".join(parts) + "\n" + script
(ROOT / "slides_src" / "session_03_01.html").write_text(out)
print("slides:", N)
