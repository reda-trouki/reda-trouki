#!/usr/bin/env python3
"""Generates every SVG in ../assets.  Edit DATA below, then run:  python3 scripts/build_assets.py"""
import math
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

# ------------------------------------------------------------------ DATA
NAME = "REDA TROUKI"
ROLE = "FULL STACK DEVELOPER"
HOME = "MOROCCO"
EMAIL = "trouki.reda@gmail.com"
BIO = "I build web and mobile products end to end, and I'm always learning the next tool."
LEARNING = ["Angular", "React Native", "Docker"]

# layers, top of the exploded view first: (label, colour, items)
LAYERS = [
    ("CLIENT", "#5CC8FF", ["React", "Next.js", "Vue", "Angular", "Tailwind", "Bootstrap", "Material UI",
                           "Chakra UI", "Redux", "Storybook", "React Native", "Electron"]),
    ("API", "#8CF0B4", ["Node.js", "Express", "NestJS", "Spring Boot", "Flask", "Laravel", "GraphQL",
                        "Socket.IO", "Prisma"]),
    ("DATA", "#B9A7FF", ["MongoDB", "PostgreSQL", "MySQL", "SQLite", "CouchDB"]),
    ("INFRA + TOOLS", "#FF8A7A", ["Docker", "Git", "GitHub", "Jest", "ESLint", "Jira", "Notion", "IntelliJ",
                                  "VS Code", "npm", "Yarn", "LaTeX"]),
    ("LANGUAGES", "#EAF4FF", ["JavaScript", "TypeScript", "Python", "Java", "C#", "C", "PHP", "HTML", "CSS"]),
]

# ------------------------------------------------------------------ PALETTE
BG1, BG2 = "#0B2D58", "#061A36"
NODE = "#0D3563"
LINE = "#CFE6FF"
DIM = "#86AEDD"
WHITE = "#EAF4FF"
AMBER = "#FFB020"
GREEN = "#6EE7A0"
CYAN = "#5CC8FF"

W = 900
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "'Helvetica Neue',Helvetica,Arial,'Segoe UI',sans-serif"

CSS = f"""
.m{{font-family:{MONO}}} .s{{font-family:{SANS}}}
.w{{fill:{WHITE}}} .d{{fill:{DIM}}} .a{{fill:{AMBER}}} .g{{fill:{GREEN}}} .c{{fill:{CYAN}}} .n{{fill:{BG2}}}
"""


def svg(w, h, body, defs="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(title)}"><title>{escape(title)}</title><style>{CSS}</style>'
            f'<defs>{defs}</defs>{body}</svg>')


def sheet(w, h, label):
    """Blueprint paper: gradient, minor/major grid, border, corner ticks and a sheet label."""
    defs = f"""
    <radialGradient id="bgg" cx=".3" cy=".2" r="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></radialGradient>
    <pattern id="mi" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#7DB7FF" stroke-opacity=".09"/></pattern>
    <pattern id="ma" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M100 0H0V100" fill="none" stroke="#7DB7FF" stroke-opacity=".17"/></pattern>
    <clipPath id="cl"><rect width="{w}" height="{h}" rx="12"/></clipPath>
    <marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0L7 4L0 8Z" fill="{LINE}"/></marker>"""
    b = (f'<g clip-path="url(#cl)"><rect width="{w}" height="{h}" fill="url(#bgg)"/><rect width="{w}" height="{h}" fill="url(#mi)"/>'
         f'<rect width="{w}" height="{h}" fill="url(#ma)"/></g>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="none" stroke="{LINE}" stroke-opacity=".55" stroke-width="2"/>'
         f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="6" fill="none" stroke="{LINE}" stroke-opacity=".18"/>'
         f'<text x="30" y="34" font-size="11" letter-spacing="3" class="m d">{escape(label)}</text>')
    return defs, b


def fade(inner, begin, dur=0.5):
    return (f'<g opacity="0">{inner}<animate attributeName="opacity" from="0" to="1" dur="{dur}s" '
            f'begin="{begin:.2f}s" fill="freeze"/></g>')


def mix(hex_, f):
    """Blend a colour towards the dark paper colour (f=0 same, f=1 paper)."""
    a = [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(BG2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * (1 - f) + y * f):02x}" for x, y in zip(a, b))


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


def packet(path, label, fill, a, b, dur=6):
    """A labelled packet that travels along `path` during the [a,b] fraction of a looping cycle."""
    kt = f"0;{a};{b};1"
    op_kt = f"0;{a};{a + .015};{b - .015};{b};1"
    return (f'<g opacity="0"><rect x="-34" y="-11" width="68" height="22" rx="11" fill="{fill}"/>'
            f'<text y="4.5" font-size="11.5" font-weight="700" text-anchor="middle" class="m n">{label}</text>'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" keyTimes="{kt}" calcMode="linear"/>'
            f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="{op_kt}"/></g>')


def node(x, y, w, h, title, lines, color=CYAN):
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{NODE}" stroke="{LINE}" stroke-width="1.6"/>'
           f'<path d="M{x} {y + 34}H{x + w}" stroke="{LINE}" stroke-opacity=".35"/>'
           f'<rect x="{x + 14}" y="{y + 12}" width="10" height="10" fill="{color}"/>'
           f'<text x="{x + 32}" y="{y + 22}" font-size="13" font-weight="700" letter-spacing="3" class="m w">{title}</text>')
    yy = y + 60
    for ln in lines:
        out += f'<text x="{x + 16}" y="{yy}" font-size="14.5" class="m w">{ln}</text>'
        yy += 25
    return out


def hl(*parts):
    """Build tspans: item names in LEARNING are amber."""
    out = []
    for i, p in enumerate(parts):
        c = "a" if p in LEARNING else "w"
        if i:
            out.append('<tspan class="d"> · </tspan>')
        out.append(f'<tspan class="{c}">{escape(p)}</tspan>')
    return "".join(out)


# ------------------------------------------------------------------ HEADER
def header():
    H = 450
    defs, b = sheet(W, H, "SHEET 01  /  SYSTEM OVERVIEW")
    b = [b]
    b.append(f'<text x="30" y="84" font-size="46" font-weight="800" letter-spacing="3" class="s w">{NAME}</text>')
    b.append(f'<text x="32" y="112" font-size="15" letter-spacing="6" class="m c">{ROLE}</text>')
    b.append(f'<text x="32" y="140" font-size="15" class="s d">{escape(BIO)}</text>')
    # status chip
    b.append(f'<rect x="652" y="52" width="218" height="34" rx="17" fill="{NODE}" stroke="{LINE}" stroke-opacity=".6"/>'
             f'<circle cx="674" cy="69" r="5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>'
             f'<text x="690" y="74" font-size="12.5" letter-spacing="1.5" class="m w">ONLINE · {HOME}</text>')
    D = 34  # diagram y offset
    # docker boundary
    b.append(f'<rect x="318" y="{150 + D}" width="548" height="198" rx="14" fill="none" stroke="{AMBER}" stroke-width="1.8" stroke-dasharray="7 6"/>')
    b.append(f'<rect x="336" y="{138 + D}" width="196" height="24" rx="12" fill="{BG2}" stroke="{AMBER}" stroke-width="1.5"/>'
             f'<circle cx="352" cy="{150 + D}" r="4" fill="{AMBER}"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>'
             f'<text x="364" y="{154 + D}" font-size="12" font-weight="700" letter-spacing="1.5" class="m a">docker · learning</text>')
    # nodes
    ny = 176 + D
    b.append(node(36, ny, 210, 152, "CLIENT", [hl("React", "Next.js"), hl("Vue", "Angular"), hl("React Native"), hl("Tailwind", "Redux")], CYAN))
    b.append(node(366, ny, 210, 152, "API", [hl("Node", "Express"), hl("NestJS", "GraphQL"), hl("Spring Boot"), hl("Flask", "Laravel")], "#8CF0B4"))
    b.append(node(654, ny, 190, 152, "DATA", [hl("MongoDB"), hl("PostgreSQL"), hl("MySQL"), hl("SQLite", "Prisma")], "#B9A7FF"))
    # connectors
    y1, y2 = 232 + D, 300 + D
    for (xa, xb, ya) in [(246, 366, y1), (366, 246, y2), (576, 654, y1), (654, 576, y2)]:
        b.append(f'<path d="M{xa} {ya}H{xb}" stroke="{LINE}" stroke-opacity=".65" stroke-width="1.6" stroke-dasharray="3 5" marker-end="url(#ar)"/>')
    # packets (6s loop, four hops)
    b.append(packet(f"M246,{y1} H366", "GET /dev", AMBER, 0.02, 0.17))
    b.append(packet(f"M576,{y1} H654", "query", AMBER, 0.19, 0.34))
    b.append(packet(f"M654,{y2} H576", "rows", GREEN, 0.36, 0.51))
    b.append(packet(f"M366,{y2} H246", "200 OK", GREEN, 0.53, 0.68))
    # dimension line
    dy = H - 40
    b.append(f'<path d="M36 {dy}H864" stroke="{LINE}" stroke-opacity=".5"/><path d="M36 {dy - 7}V{dy + 7}M864 {dy - 7}V{dy + 7}" stroke="{LINE}" stroke-opacity=".7"/>'
             f'<rect x="346" y="{dy - 10}" width="208" height="20" fill="{BG1}"/>'
             f'<text x="450" y="{dy + 4}" font-size="11.5" letter-spacing="3" text-anchor="middle" class="m d">FULL STACK · END TO END</text>')
    return svg(W, H, "".join(b), defs, f"{NAME.title()}, {ROLE.title()} in {HOME.title()}: an animated system diagram of a request travelling from client to API to database inside a Docker container")


# ------------------------------------------------------------------ STACK (isometric exploded layers)
def iso(ox, oy, x, y, z=0):
    return ox + (x - y) * 0.866, oy + (x + y) * 0.5 - z


def poly(pts, fill, stroke=None, sw=1.2):
    s = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{s}" fill="{fill}"{st}/>'


def wrap(items, width):
    lines, cur, n = [], [], 0
    for it in items:
        add = len(it) + (3 if cur else 0)
        if cur and n + add > width:
            lines.append(cur)
            cur, n = [], 0
            add = len(it)
        cur.append(it)
        n += add
    if cur:
        lines.append(cur)
    return lines


def stack():
    c, cols = 27, 4
    gap = 100
    top = 150
    H = top + gap * (len(LAYERS) - 1) + 130
    defs, b = sheet(W, H, "SHEET 02  /  STACK, EXPLODED VIEW")
    out = [b, f'<text x="30" y="72" font-size="30" font-weight="800" letter-spacing="2" class="s w">THE STACK</text>',
           f'<text x="32" y="96" font-size="13" class="m d">every cube is a tool · amber = learning now</text>']
    cx = 230
    out.append(f'<path d="M{cx} 110V{H - 40}" stroke="{LINE}" stroke-opacity=".35" stroke-dasharray="2 7" stroke-width="1.6">'
               f'<animate attributeName="stroke-dashoffset" from="0" to="-18" dur="1.2s" repeatCount="indefinite"/></path>')
    for k, (label, colr, items) in enumerate(LAYERS):
        rows = math.ceil(len(items) / cols)
        LA, LB = cols * c, rows * c
        ox = cx - (LA - LB) / 2 * 0.866
        oy = top + k * gap
        th = 10
        g = []
        P = lambda x, y, z=0: iso(ox, oy, x, y, z)
        g.append(poly([P(0, LB, 0), P(LA, LB, 0), P(LA, LB, -th), P(0, LB, -th)], mix(colr, .62), colr, 1))
        g.append(poly([P(LA, 0, 0), P(LA, LB, 0), P(LA, LB, -th), P(LA, 0, -th)], mix(colr, .78), colr, 1))
        g.append(poly([P(0, 0), P(LA, 0), P(LA, LB), P(0, LB)], mix(colr, .86), colr, 1.6))
        # cubes, drawn back to front
        order = sorted(range(len(items)), key=lambda i: (i % cols) + (i // cols))
        for i in order:
            name = items[i]
            col, row = i % cols, i // cols
            x0, y0, s, hc = col * c + 4, row * c + 4, c - 8, 13
            learn = name in LEARNING
            cc = AMBER if learn else colr
            lift = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="1.8s" repeatCount="indefinite"/>' if learn else "")
            cube = (poly([P(x0, y0 + s, 0), P(x0 + s, y0 + s, 0), P(x0 + s, y0 + s, hc), P(x0, y0 + s, hc)], mix(cc, .28), BG2, 1)
                    + poly([P(x0 + s, y0, 0), P(x0 + s, y0 + s, 0), P(x0 + s, y0 + s, hc), P(x0 + s, y0, hc)], mix(cc, .5), BG2, 1)
                    + poly([P(x0, y0, hc), P(x0 + s, y0, hc), P(x0 + s, y0 + s, hc), P(x0, y0 + s, hc)], cc, BG2, 1))
            g.append(f'<g>{cube}{lift}</g>')
        bob = f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="5s" begin="-{k * 0.9:.1f}s" repeatCount="indefinite"/>'
        out.append(fade(f'<g>{"".join(g)}{bob}</g>', 0.15 + k * 0.2, 0.6))
        # label + names
        rx, ry = P(LA, 0)
        tx = 470
        out.append(f'<path d="M{rx + 8:.0f} {ry:.0f}H{tx - 14}" stroke="{colr}" stroke-opacity=".55" stroke-dasharray="2 5"/>'
                   f'<circle cx="{tx - 14}" cy="{ry:.0f}" r="3" fill="{colr}"/>')
        txt = f'<text x="{tx}" y="{ry - 6:.0f}" font-size="14" font-weight="800" letter-spacing="3.5" fill="{colr}" class="m">{label}</text>'
        yy = ry + 18
        for ln in wrap(items, 46):
            txt += f'<text x="{tx}" y="{yy:.0f}" font-size="14.5" class="m">{hl(*ln)}</text>'
            yy += 21
        out.append(fade(txt, 0.4 + k * 0.2, 0.6))
    return svg(W, H, "".join(out), defs, "Tech stack as an exploded isometric diagram. " + " ".join(f"{l}: {', '.join(i)}." for l, _, i in LAYERS))


# ------------------------------------------------------------------ NOW (CI pipeline)
def spinner(cx, cy, color=AMBER):
    return (f'<g transform="translate({cx} {cy})"><circle r="11" fill="none" stroke="{color}" stroke-opacity=".25" stroke-width="3"/>'
            f'<circle r="11" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="17 52">'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="1s" repeatCount="indefinite"/></circle></g>')


def now():
    H = 330
    defs, b = sheet(W, H, "SHEET 03  /  BUILD PIPELINE")
    o = [b, f'<text x="30" y="72" font-size="30" font-weight="800" letter-spacing="2" class="s w">NOW BUILDING</text>']
    o.append(spinner(690, 62) + f'<text x="710" y="67" font-size="13" letter-spacing="1.5" class="m a">3 JOBS RUNNING</text>')
    ys = [112, 178, 244]
    cy_mid = ys[1] + 26
    # connectors
    for y in ys:
        o.append(f'<path d="M236 {cy_mid}C283 {cy_mid} 283 {y + 26} 330 {y + 26}" fill="none" stroke="{AMBER}" stroke-width="2" stroke-dasharray="5 6">'
                 f'<animate attributeName="stroke-dashoffset" from="0" to="-22" dur="1s" repeatCount="indefinite"/></path>')
        o.append(f'<path d="M570 {y + 26}C617 {y + 26} 617 {cy_mid} 664 {cy_mid}" fill="none" stroke="{LINE}" stroke-opacity=".3" stroke-width="2" stroke-dasharray="3 6"/>')
    # stage A
    o.append(f'<rect x="36" y="{cy_mid - 30}" width="200" height="60" rx="10" fill="{NODE}" stroke="{GREEN}" stroke-width="1.8"/>'
             f'<circle cx="64" cy="{cy_mid}" r="12" fill="{GREEN}"/><path d="M58 {cy_mid}L63 {cy_mid + 5}L71 {cy_mid - 5}" fill="none" stroke="{BG2}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text x="86" y="{cy_mid - 3}" font-size="15" font-weight="700" class="m w">full-stack</text>'
             f'<text x="86" y="{cy_mid + 16}" font-size="12" class="m g">passing</text>')
    # stage B (parallel running jobs)
    for y, name in zip(ys, LEARNING):
        o.append(fade(f'<rect x="330" y="{y}" width="240" height="52" rx="10" fill="{NODE}" stroke="{AMBER}" stroke-width="1.8"/>'
                      + spinner(362, y + 26) +
                      f'<text x="388" y="{y + 23}" font-size="15" font-weight="700" class="m w">{name.lower().replace(" ", "-")}</text>'
                      f'<text x="388" y="{y + 41}" font-size="12" class="m a">running</text>', 0.2 + ys.index(y) * 0.2))
    # stage C (queued)
    o.append(f'<rect x="664" y="{cy_mid - 30}" width="200" height="60" rx="10" fill="{NODE}" stroke="{LINE}" stroke-opacity=".5" stroke-dasharray="6 5" stroke-width="1.6"/>'
             f'<circle cx="692" cy="{cy_mid}" r="11" fill="none" stroke="{DIM}" stroke-width="2.2" stroke-dasharray="3 4"/>'
             f'<text x="714" y="{cy_mid - 3}" font-size="15" font-weight="700" class="m w">next-project</text>'
             f'<text x="714" y="{cy_mid + 16}" font-size="12" class="m d">queued</text>')
    return svg(W, H, "".join(o), defs, "Build pipeline: full-stack passing, Angular, React Native and Docker running in parallel, next project queued")


# ------------------------------------------------------------------ ACTIVITY heading
def heading():
    H = 120
    defs, b = sheet(W, H, "SHEET 04  /  ACTIVITY")
    t = (f'<text x="30" y="86" font-size="30" font-weight="800" letter-spacing="2" class="s w">COMMIT HISTORY, IN 3D</text>'
         f'<text x="870" y="84" font-size="12" letter-spacing="2" text-anchor="end" class="m d">AUTO-GENERATED DAILY</text>')
    return svg(W, H, b + t, defs, "Commit history in 3D")


# ------------------------------------------------------------------ BUTTONS
def button(label, filled=False):
    w, h = 200, 60
    fill, txt, arrow = (AMBER, BG2, BG2) if filled else (BG2, WHITE, AMBER)
    body = (f'<rect x="7" y="7" width="188" height="48" rx="3" fill="none" stroke="{LINE}" stroke-opacity=".45"/>'
            f'<rect x="1.5" y="1.5" width="188" height="48" rx="3" fill="{fill}" stroke="{LINE}" stroke-width="1.8"/>'
            f'<path d="M1.5 12V1.5H12M177 1.5H189.5V12M189.5 39V49.5H178M12 49.5H1.5V39" fill="none" stroke="{AMBER if not filled else BG2}" stroke-width="2.4"/>'
            f'<text x="22" y="32" font-size="15" font-weight="800" letter-spacing="3" font-family="{MONO}" fill="{txt}">{label}</text>'
            f'<path d="M150 35L166 19M155 19H166V30" fill="none" stroke="{arrow}" stroke-width="2.6" stroke-linecap="square"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{label}"><title>{label}</title>{body}</svg>')


# ------------------------------------------------------------------ FOOTER (drawing title block)
def footer():
    H = 250
    defs, b = sheet(W, H, "SHEET 05  /  TITLE BLOCK")
    o = [b, f'<text x="30" y="92" font-size="36" font-weight="800" class="s w">Have an idea? Let\'s build it.</text>',
         f'<text x="32" y="120" font-size="14" class="m d">Open to collaborations, projects and good conversations about code.</text>']
    # stamp
    o.append(f'<g transform="rotate(-8 770 64)"><rect x="690" y="40" width="160" height="46" rx="6" fill="none" stroke="{AMBER}" stroke-width="3"/>'
             f'<rect x="696" y="46" width="148" height="34" rx="3" fill="none" stroke="{AMBER}" stroke-width="1"/>'
             f'<text x="770" y="70" font-size="16" font-weight="800" letter-spacing="3" text-anchor="middle" class="m a">LET\'S BUILD</text>'
             f'<animate attributeName="opacity" values="1;.55;1" dur="3s" repeatCount="indefinite"/></g>')
    # title block table
    x0, y0, cw, rh = 30, 146, 280, 44
    cells = [("DRAWN BY", "Reda Trouki"), ("ROLE", "Full Stack Developer"), ("LOCATION", "Morocco"),
             ("CONTACT", EMAIL), ("LEARNING", "Angular · React Native · Docker"), ("REV / SHEET", "2026 · 1 of 1")]
    o.append(f'<rect x="{x0}" y="{y0}" width="{cw * 3}" height="{rh * 2}" fill="{NODE}" fill-opacity=".8" stroke="{LINE}" stroke-width="1.6"/>'
             f'<path d="M{x0} {y0 + rh}H{x0 + cw * 3}M{x0 + cw} {y0}V{y0 + rh * 2}M{x0 + cw * 2} {y0}V{y0 + rh * 2}" stroke="{LINE}" stroke-opacity=".6"/>')
    for i, (k, v) in enumerate(cells):
        cx, cy = x0 + (i % 3) * cw, y0 + (i // 3) * rh
        fs = 14 if len(v) < 24 else 12.5
        o.append(f'<text x="{cx + 12}" y="{cy + 15}" font-size="9.5" letter-spacing="2.5" class="m d">{k}</text>'
                 f'<text x="{cx + 12}" y="{cy + 34}" font-size="{fs}" font-weight="700" class="m w">{escape(v)}</text>')
    return svg(W, H, "".join(o), defs, f"Let's build it together. Contact {EMAIL}")


if __name__ == "__main__":
    write("header.svg", header())
    write("stack.svg", stack())
    write("now.svg", now())
    write("heading-activity.svg", heading())
    write("btn-linkedin.svg", button("LINKEDIN"))
    write("btn-github.svg", button("GITHUB"))
    write("btn-email.svg", button("EMAIL", True))
    write("footer.svg", footer())
