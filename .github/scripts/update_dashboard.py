#!/usr/bin/env python3
"""Builds SVG cards in assets/ and refreshes the dashboard block in README.md.

Real mode : counts unique problems in src/<topic>/**/*.java (LC<n>_Name.java / ST_Name.java)
            and reads the '// Difficulty: X' tag.
            ST file with '// LeetCode: <n>' (or LC file with '// Striver: yes') = one problem on both lists.
Demo mode : python3 update_dashboard.py --demo   (fake numbers, for previewing the design)
"""
import colorsys, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CFG = json.loads((Path(__file__).parent / "topics.json").read_text(encoding="utf-8"))
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
START, END = "<!-- DASHBOARD:START -->", "<!-- DASHBOARD:END -->"
TAG = re.compile(r"difficulty\s*:\s*(easy|medium|hard)", re.I)
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
ACCENT, ACCENT2 = "#ff1a3c", "#ff5a1f"   # neon red -> ember
INK, MUTED, LINE, PANEL = "#f6eaec", "#8c7f84", "#331019", "#08080b"
DIFF = {  # ash / ember / neon red
    "Easy":   "#9aa7b4",
    "Medium": "#ff7a1a",
    "Hard":   "#ff1a3c",
}

DEMO_TOPIC = dict(basics=38, sorting=4, arrays=17, hashing=3, binary_search=9, strings=6, recursion=0,
                  linked_list=5, bit_manipulation=2, greedy=0, sliding_window=4, stack_queue=1,
                  binary_trees=0, bst=0, heaps=0, graphs=0, dp=0, tries=0, advanced_strings=0, maths=14)
DEMO_DIFF = dict(Easy=71, Medium=24, Hard=3)
DEMO_KINDS = {"LC": 41, "ST": 62}


NAME = re.compile(r"^(LC\d+|ST)_(.+)\.java$")


LC_TAG = re.compile(r"leetcode\s*:\s*(\d+)", re.I)       # in an ST_ file: "// LeetCode: 1"  -> same problem as LC1
ST_TAG = re.compile(r"striver\s*:\s*(yes|true)", re.I)    # in an LC_ file: "// Striver: yes" -> also on Striver's sheet


def key_of(fname, head):
    """-> (key, is_leetcode, is_striver) or None for a bad file name.
    LC7_ReverseInteger.java            -> ('LC7', True, False)
    ST_LargestElement.java             -> ('ST_largestelement', False, True)
    ST_TwoSum.java  + '// LeetCode: 1' -> ('LC1', True, True)      (merged with LC1_TwoSum.java)
    LC1_TwoSum.java + '// Striver: yes'-> ('LC1', True, True)
    """
    m = NAME.match(fname)
    if not m:
        return None
    if m.group(1).startswith("LC"):
        return m.group(1), True, bool(ST_TAG.search(head))
    lc = LC_TAG.search(head)
    if lc:
        return "LC" + lc.group(1), True, True
    return "ST_" + m.group(2).lower(), False, True


def scan():
    """Counts UNIQUE problems. The same problem is never counted twice: files with the same key are merged,
    even across topic folders. First topic (in topics.json order) wins. Banner LC/ST counts may overlap."""
    per = {}
    diff = dict.fromkeys(DIFF, 0)
    seen, flags = {}, {}
    known = {t["folder"] for t in CFG["topics"]}
    src = ROOT / "src"
    for d in sorted(src.iterdir()) if src.exists() else []:
        if d.is_dir() and d.name not in known:
            print(f"Unknown folder (not in topics.json, NOT counted): src/{d.name}")
    for f in sorted(src.glob("*.java")) if src.exists() else []:
        print(f"Java file directly under src/ (put it in a topic folder, NOT counted): src/{f.name}")
    for t in CFG["topics"]:
        d = ROOT / "src" / t["folder"]
        n = 0
        for f in sorted(d.rglob("*.java") if d.exists() else []):
            rel = f.relative_to(ROOT)
            head = "".join(f.read_text(encoding="utf-8", errors="ignore").splitlines(True)[:15])
            r = key_of(f.name, head)
            if not r:
                print(f"Ignored (name must be LC<number>_Name.java or ST_Name.java): {rel}")
                continue
            k, is_lc, is_st = r
            old = flags.setdefault(k, [False, False])
            old[0] |= is_lc
            old[1] |= is_st
            if k in seen:
                print(f"Merged with {seen[k]} (counted once): {rel}")
                continue
            seen[k] = rel
            n += 1
            m = TAG.search(head)
            if m:
                diff[m.group(1).capitalize()] += 1
            else:
                print(f"Missing '// Difficulty:' tag: {rel}")
        per[t["folder"]] = n
    known = {t["folder"] for t in CFG["topics"]}
    src = ROOT / "src"
    for f in sorted(src.rglob("*.java") if src.exists() else []):
        top = f.relative_to(src).parts[0]
        if top not in known or len(f.relative_to(src).parts) == 1:
            print(f"Not counted (not inside a listed topic folder): {f.relative_to(ROOT)}")
    kinds = {"LC": sum(v[0] for v in flags.values()), "ST": sum(v[1] for v in flags.values())}
    return per, diff, kinds


PALETTE = [  # "dark side" theme: neon / blood / magenta reds with a few ash and violet accents
    "#ff1a3c", "#9aa7b4", "#e0153a", "#ff4d5e", "#8b5cf6",
    "#ff2d6f", "#ff5a1f", "#d02a45", "#e01e5a", "#c7ced6",
    "#ff3b30", "#7a3fd1", "#d62a58", "#ff6b81", "#ff0f50",
    "#c8354d", "#ff7a59", "#c2185b", "#b9a6ff", "#ff5964",
]


def topic_colors(i, n):
    c = PALETTE[i % len(PALETTE)].lstrip("#")
    r, g, b = (int(c[k:k + 2], 16) for k in (0, 2, 4))
    lighter = "#%02x%02x%02x" % tuple(min(255, round(v + (255 - v) * 0.18)) for v in (r, g, b))
    return "#" + c, lighter


GLOW = ('<filter id="glow" x="-30%" y="-80%" width="160%" height="260%">'
        '<feGaussianBlur stdDeviation="2.4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def cut(w, h, c=10):
    """Angular panel: top-right and bottom-left corners are chamfered."""
    return f"M0,0 H{w-c} L{w},{c} V{h} H{c} L0,{h-c} Z"


def bar(x, y, w, h, frac, c1, c2=None):
    c2 = c2 or c1
    fw = round(w * max(0.0, min(1.0, frac)), 1)
    anim = (f'<animate attributeName="width" from="0" to="{fw}" dur="1.1s" fill="freeze" '
            f'calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/>') if fw else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" fill-opacity="0.06"/>'
            f'<rect x="{x}" y="{y}" width="{fw}" height="{h}" fill="url(#g)" filter="url(#glow)">{anim}</rect>')


def card(label, solved, total, c1, c2=None, sub=None, dot=False, w=230, h=104):
    c2 = c2 or c1
    frac = solved / total if total else 0
    done = bool(total) and solved >= total
    right = "COMPLETE" if done else (f"{round(frac * 100)}%" if solved else "--")
    right_col = c1 if (solved or done) else MUTED
    stroke, sw = (c1, "1.6") if done else (LINE, "1")
    lx = 30 if dot else 18
    dot_el = f'<path d="M14,18 h8 l-4,8 z" fill="{c1}"/>' if dot else ""
    sub_el = f'<text x="18" y="{h-12}" font-size="10" fill="{MUTED}">{sub}</text>' if sub else ""
    flt = ' filter="url(#glow)"' if done else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>{GLOW}</defs>
<path d="{cut(w, h)}" fill="{PANEL}" stroke="{stroke}" stroke-width="{sw}"{flt}/>
<path d="M0,0 H44 L38,3 H0 Z" fill="{c1}"/>
{dot_el}<text x="{lx}" y="28" font-size="11" font-weight="600" letter-spacing="1.4" fill="{c1}">{label}</text>
<text x="18" y="63" font-size="26" font-weight="700" fill="{INK}">{solved}<tspan font-size="13" font-weight="400" fill="{MUTED}"> / {total}</tspan></text>
<text x="{w-22}" y="63" text-anchor="end" font-size="11" letter-spacing="1" fill="{right_col}">{right}</text>
{bar(18, 76, w-40, 4, frac, c1, c2)}{sub_el}
</svg>'''


def banner(solved, total, kinds, w=940, h=112):
    frac = solved / total if total else 0
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#08080b"/><stop offset="1" stop-color="#1a0509"/></linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT2}"/></linearGradient>{GLOW}
</defs>
<path d="{cut(w, h, 18)}" fill="url(#bg)" stroke="{LINE}"/>
<path d="M0,0 H120 L108,5 H0 Z" fill="{ACCENT}" filter="url(#glow)"/>
<text x="28" y="34" font-size="11" letter-spacing="2.4" fill="{MUTED}">// SYSTEM STATUS : DSA PROGRESS</text>
<text x="28" y="76" font-size="38" font-weight="700" fill="{INK}">{solved}<tspan font-size="15" font-weight="400" fill="{MUTED}"> / {total} roadmap problems</tspan></text>
<text x="{w-34}" y="34" text-anchor="end" font-size="12" letter-spacing="1" fill="{MUTED}">LC <tspan fill="{ACCENT}">{kinds["LC"]}</tspan>   ST <tspan fill="{ACCENT}">{kinds["ST"]}</tspan></text>
{bar(28, 92, w-62, 4, frac, ACCENT, ACCENT2)}
</svg>'''


W = 940


def hero(w=W, h=160):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#050507"/><stop offset="0.7" stop-color="#0c0508"/><stop offset="1" stop-color="#220610"/></linearGradient>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<path d="{cut(w, h, 22)}" fill="url(#bg)" stroke="{LINE}"/>
<path d="M0,0 H150 L138,6 H0 Z" fill="{ACCENT}" filter="url(#glow)"/>
<text x="38" y="58" font-size="11" letter-spacing="4" fill="{ACCENT}">DATA STRUCTURES &amp; ALGORITHMS</text>
<text x="38" y="102" font-size="38" font-weight="700" letter-spacing="2" fill="{INK}">LEETCODE <tspan fill="{ACCENT}">SOLUTIONS</tspan></text>
<text x="38" y="132" font-size="12" letter-spacing="1.2" fill="{MUTED}">JAVA  //  STRIVER'S A2Z  //  LEETCODE  //  TOPIC BY TOPIC</text>
<text x="{w-48}" y="{h//2+22}" text-anchor="end" font-size="64" font-weight="700" fill="{ACCENT}" filter="url(#glow)">&lt;/&gt;</text>
</svg>'''


def section(title, hint="", w=W, h=34):
    hint_el = f'<text x="{w-2}" y="22" text-anchor="end" font-size="10" letter-spacing="1.2" fill="{MUTED}">{hint}</text>' if hint else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<defs><linearGradient id="gd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>{GLOW}</defs>
<text x="0" y="19" font-size="15" font-weight="700" letter-spacing="3" fill="{ACCENT}" filter="url(#glow)">//  {title}</text>
{hint_el}
<rect x="0" y="28" width="{w}" height="1.5" fill="url(#gd)"/>
</svg>'''


def divider(w=W, h=8):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="gd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset="0.5" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient></defs>
<rect x="0" y="3" width="{w}" height="1.5" fill="url(#gd)"/>
<path d="M{w//2-18},0 h36 l-6,8 h-24 z" fill="{ACCENT}"/></svg>'''


def img_src(name):
    h = hashlib.sha1((ASSETS / name).read_bytes()).hexdigest()[:8]
    return f"assets/{name}?v={h}"


def build(demo=False):
    per, diff, kinds = (DEMO_TOPIC, DEMO_DIFF, DEMO_KINDS) if demo else scan()
    ASSETS.mkdir(exist_ok=True)
    tot_solved = tot_all = 0
    for i, t in enumerate(CFG["topics"], 1):
        s = per.get(t["folder"], 0)
        tot_solved += s; tot_all += t["total"]
        c1, c2 = topic_colors(i - 1, len(CFG["topics"]))
        (ASSETS / f"topic_{t['folder']}.svg").write_text(
            card(f"{i:02d}  {t['name'].upper()}", s, t["total"], c1, c2, dot=True), encoding="utf-8")
    goals = CFG["difficulty_goals"]
    for k, c in DIFF.items():
        (ASSETS / f"diff_{k.lower()}.svg").write_text(
            card(k.upper(), diff[k], goals[k], c, sub=f"goal: {goals[k]} problems", dot=True, w=300), encoding="utf-8")
    (ASSETS / "banner.svg").write_text(banner(tot_solved, tot_all, kinds), encoding="utf-8")
    (ASSETS / "hero.svg").write_text(hero(), encoding="utf-8")
    (ASSETS / "divider.svg").write_text(divider(), encoding="utf-8")
    (ASSETS / "section_progress.svg").write_text(section("PROGRESS"), encoding="utf-8")
    (ASSETS / "section_topics.svg").write_text(section("TOPICS", "CLICK A CARD TO OPEN ITS FOLDER"), encoding="utf-8")
    (ASSETS / "section_difficulty.svg").write_text(section("DIFFICULTY"), encoding="utf-8")

    cols = 4
    cells = []
    for t in CFG["topics"]:
        src = img_src(f"topic_{t['folder']}.svg")
        cells.append(f'<td align="center"><a href="src/{t["folder"]}"><img src="{src}" alt="{t["name"]}"></a></td>')
    rows = ["<tr>" + "".join(cells[i:i+cols]) + "</tr>" for i in range(0, len(cells), cols)]
    drow = "<tr>" + "".join(
        f'<td align="center"><img src="{img_src("diff_" + k.lower() + ".svg")}" alt="{k}"></td>' for k in DIFF) + "</tr>"
    return "\n".join([
        '<p align="center"><img src="assets/section_progress.svg" alt="Progress"></p>', "",
        f'<p align="center"><img src="{img_src("banner.svg")}" alt="Overall progress"></p>', "",
        '<p align="center"><img src="assets/section_topics.svg" alt="Topics"></p>', "",
        '<table align="center">', *rows, "</table>", "",
        '<p align="center"><img src="assets/section_difficulty.svg" alt="Difficulty"></p>', "",
        '<table align="center">', drow, "</table>",
    ])


def main():
    demo = "--demo" in sys.argv
    block = build(demo)
    text = README.read_text(encoding="utf-8")
    pre, rest = text.split(START, 1)
    _, post = rest.split(END, 1)
    README.write_text(f"{pre}{START}\n{block}\n{END}{post}", encoding="utf-8")


if __name__ == "__main__":
    main()
