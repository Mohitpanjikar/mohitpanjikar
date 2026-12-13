#!/usr/bin/env python3
"""Generates the animated SVG assets for the GitHub profile README.

Run:  python3 generate.py      -> writes ./assets/*.svg
Style: monochrome dark "bento" (#0f0f0f cards, 30px radius, gradient sheen, dashed pills).
"""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

BASE_CSS = f"""
.sans{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes fadeUp{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes twinkle{{0%,100%{{opacity:.08}}50%{{opacity:.7}}}}
@keyframes pulse{{0%{{r:4;opacity:.9}}100%{{r:14;opacity:0}}}}
@keyframes comet{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-1000}}}}
.draw{{stroke-dasharray:1;animation:draw 2s cubic-bezier(.6,0,.2,1) backwards}}
.fu{{animation:fadeUp .9s cubic-bezier(.2,.7,.2,1) backwards}}
.fd{{animation:fade 1.2s ease backwards}}
.blink{{animation:blink 1s steps(1) infinite}}
.comet{{stroke-dasharray:70 930;animation:comet 7s linear infinite}}
"""
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

STAR = "M0,-12 C1.6,-2.2 2.2,-1.6 12,0 C2.2,1.6 1.6,2.2 0,12 C-1.6,2.2 -2.2,1.6 -12,0 C-2.2,-1.6 -1.6,-2.2 0,-12Z"
HEX = "M0,-80 L69.3,-40 L69.3,40 L0,80 L-69.3,40 L-69.3,-40Z"
MP = "M-42,38 V-34 L-14,4 L14,-34 V38 M14,-34 H30 A20,20 0 0 1 30,6 H14"


def svg(w, h, body, css="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<style>{BASE_CSS}{css}{REDUCED}</style>{body}</svg>')


def card_defs(uid, w, h, r=30):
    return f"""
<linearGradient id="sheen{uid}" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".6" stop-color="#fff" stop-opacity=".01"/>
</linearGradient>
<linearGradient id="edge{uid}" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/>
  <stop offset="1" stop-color="#fff" stop-opacity=".18"/>
</linearGradient>
<pattern id="grid{uid}" width="40" height="40" patternUnits="userSpaceOnUse">
  <path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity=".035"/>
</pattern>
<radialGradient id="fadeMask{uid}" cx=".3" cy=".4" r=".8">
  <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
</radialGradient>
<mask id="gm{uid}"><rect width="{w}" height="{h}" fill="url(#fadeMask{uid})"/></mask>
<clipPath id="clip{uid}"><rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}"/></clipPath>
<filter id="glow{uid}" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>"""


def card_shell(uid, w, h, r=30, comet=True):
    s = f"""
<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}" fill="#0f0f0f"/>
<g clip-path="url(#clip{uid})">
  <rect width="{w}" height="{h}" fill="url(#grid{uid})" mask="url(#gm{uid})"/>
  <rect width="{w}" height="{h}" fill="url(#sheen{uid})"/>
</g>
<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}" fill="none" stroke="url(#edge{uid})" stroke-width="1.2"/>"""
    if comet:
        s += (f'<rect class="comet" pathLength="1000" x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}" '
              f'fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.6" stroke-linecap="round" filter="url(#glow{uid})"/>')
    return s


def mono_w(text, size, ls=0.0):
    return len(text) * (size * 0.6 + ls)


def pill(x, y, text, size=13, h=30, dashed=True, color="#d8d8d8", cls="", style=""):
    w = mono_w(text, size) + 28
    dash = 'stroke-dasharray="4 3"' if dashed else ""
    return (f'<g class="{cls}" style="{style}"><rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" '
            f'fill="#fff" fill-opacity=".05" stroke="#989898" stroke-opacity=".5" {dash}/>'
            f'<text class="mono" x="{x + w/2:.1f}" y="{y + h/2 + size*0.36:.1f}" text-anchor="middle" '
            f'font-size="{size}" fill="{color}">{escape(text)}</text></g>'), w


def sparkle(x, y, scale=1.0, dur=3, delay=0):
    return f"""<g transform="translate({x},{y}) scale({scale})"><g>
<animateTransform attributeName="transform" type="scale" values="1;1.35;1" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>
<path d="{STAR}" fill="#fff"><animateTransform attributeName="transform" type="rotate" values="0;90" dur="{dur*2}s" repeatCount="indefinite"/></path>
</g></g>"""


def logo(cx, cy, s=1.0, uid="", animate=True):
    d1 = 'class="draw" style="animation-delay:.2s"' if animate else ""
    d2 = 'class="draw" style="animation-delay:1s;animation-duration:2.2s"' if animate else ""
    return f"""
<g transform="translate({cx},{cy}) scale({s})">
  <circle r="122" fill="none" stroke="#fff" stroke-opacity=".14" stroke-dasharray="2 9">
    <animateTransform attributeName="transform" type="rotate" values="0;360" dur="40s" repeatCount="indefinite"/></circle>
  <circle r="104" fill="none" stroke="#fff" stroke-opacity=".07"/>
  <g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="9s" repeatCount="indefinite"/>
    <circle cx="104" r="3.5" fill="#fff" filter="url(#glow{uid})"/></g>
  <g><animateTransform attributeName="transform" type="rotate" values="360;0" dur="14s" repeatCount="indefinite"/>
    <circle cx="-122" r="2.2" fill="#bcbcbc"/></g>
  <path d="{HEX}" fill="#151515" class="fd" style="animation-delay:.6s"/>
  <path d="{HEX}" fill="url(#sheen{uid})"/>
  <path d="{HEX}" pathLength="1" fill="none" stroke="#fff" stroke-width="2.5" stroke-linejoin="round" {d1}/>
  <path d="{MP}" pathLength="1" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" {d2}/>
  {sparkle(60, -62, 1.0, 3)}
</g>"""


def stars(points, uid):
    out = []
    for i, (x, y, r) in enumerate(points):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" style="animation:twinkle {2.5 + (i % 4)}s ease-in-out {i*0.37:.2f}s infinite"/>')
    return "".join(out)



def photo_frame(x, y, size, uid):
    """Square, rounded frame holding assets/photo.jpg with a slow zoom, sheen, scan line and sparkle."""
    import base64
    with open(os.path.join(OUT, "photo.jpg"), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    r = 26
    return f"""
<defs>
  <clipPath id="pf{uid}"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}"/></clipPath>
  <linearGradient id="pfv{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset=".55" stop-color="#0f0f0f" stop-opacity="0"/><stop offset="1" stop-color="#0f0f0f" stop-opacity=".75"/></linearGradient>
  <linearGradient id="pfs{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".13"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<style>
@keyframes kb{{0%,100%{{transform:scale(1.06) translate(0,0)}}50%{{transform:scale(1.16) translate(-8px,6px)}}}}
@keyframes pscan{{from{{transform:translateY(-90px)}}to{{transform:translateY({size + 90}px)}}}}
.kb{{transform-box:fill-box;transform-origin:center;animation:kb 16s ease-in-out infinite}}
.pscan{{animation:pscan 5s linear infinite}}
</style>
<rect x="{x - 10}" y="{y - 10}" width="{size + 20}" height="{size + 20}" rx="{r + 8}" fill="none"
      stroke="#fff" stroke-opacity=".22" stroke-dasharray="4 5"/>
<g clip-path="url(#pf{uid})" class="fd" style="animation-delay:.2s">
  <image class="kb" href="data:image/jpeg;base64,{data}" x="{x}" y="{y}" width="{size}" height="{size}"
         preserveAspectRatio="xMidYMid slice"/>
  <rect x="{x}" y="{y}" width="{size}" height="{size}" fill="url(#pfv{uid})"/>
  <rect x="{x}" y="{y}" width="{size}" height="{size}" fill="url(#sheen{uid})"/>
  <rect class="pscan" x="{x}" y="{y}" width="{size}" height="80" fill="url(#pfs{uid})"/>
</g>
<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="none" stroke="url(#edge{uid})" stroke-width="1.5"/>
<circle cx="{x + 22}" cy="{y + size - 22}" r="4" fill="#fff"/>
<circle cx="{x + 22}" cy="{y + size - 22}" r="4" fill="none" stroke="#fff" style="animation:pulse 1.6s ease-out infinite"/>
<text class="mono" x="{x + 34}" y="{y + size - 18}" font-size="12" fill="#e8e8e8" letter-spacing="1">3:07 AM · STILL SHIPPING</text>
{sparkle(x + size - 6, y + 6, 1.1, 2.8)}
"""

# ─────────────────────────── HEADER ───────────────────────────
def header():
    W, H, u = 1200, 440, "h"
    roles = ["AI Engineer",
             "Building in the AI domain with LLMs",
             "Java · Spring Boot · React",
             "Mentor to 500+ DSA students"]
    n = len(roles)
    css = f"""
@keyframes role{{0%{{opacity:0;transform:translateY(16px)}}4%,21%{{opacity:1;transform:none}}25%,100%{{opacity:0;transform:translateY(-16px)}}}}
.role{{opacity:0;animation:role {n*3}s cubic-bezier(.2,.7,.2,1) infinite}}
@keyframes type{{0%{{width:0}}35%,85%{{width:560px}}100%{{width:0}}}}
.typer{{animation:type 9s steps(32) infinite}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(60px,-20px)}}}}
.drift{{animation:drift 12s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{.role.r0{{opacity:1}}}}
"""
    tx = 390
    body = f"<defs>{card_defs(u, W, H)}"
    body += f"""
<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0">
  <stop offset="0" stop-color="#d6d6d6"/><stop offset=".42" stop-color="#d6d6d6"/><stop offset=".5" stop-color="#fff"/>
  <stop offset=".58" stop-color="#d6d6d6"/><stop offset="1" stop-color="#d6d6d6"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-500 0;1300 0" dur="4.5s" repeatCount="indefinite"/>
</linearGradient>
<radialGradient id="spot"><stop offset="0" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<clipPath id="typeclip"><rect class="typer" x="{tx}" y="100" width="560" height="40"/></clipPath>
</defs>"""
    body += card_shell(u, W, H)
    body += f'<g clip-path="url(#clip{u})"><ellipse class="drift" cx="210" cy="220" rx="260" ry="200" fill="url(#spot)"/></g>'
    body += stars([(60, 60, 1.2), (330, 40, 1), (1120, 70, 1.4), (1160, 380, 1), (620, 30, .9), (980, 410, 1.2),
                   (90, 390, 1), (300, 400, 1.3), (1060, 210, .9), (760, 420, 1)], u)
    body += photo_frame(40, 66, 310, u)

    # status pill
    body += f"""<g class="fu" style="animation-delay:.3s">
<rect x="{tx}" y="48" width="238" height="30" rx="15" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".35" stroke-dasharray="4 3"/>
<circle cx="{tx+18}" cy="63" r="4" fill="#fff"/><circle cx="{tx+18}" cy="63" r="4" fill="none" stroke="#fff" style="animation:pulse 1.6s ease-out infinite"/>
<text class="mono" x="{tx+32}" y="67.5" font-size="12" fill="#bcbcbc" letter-spacing="1">OPEN TO OPPORTUNITIES</text></g>
<defs><clipPath id="ccclip"><rect x="{tx+250}" y="48" width="186" height="30" rx="15"/></clipPath>
<linearGradient id="ccglint" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<g class="fu" style="animation-delay:.45s">
<rect x="{tx+250}" y="48" width="186" height="30" rx="15" fill="#f2f2f2"/>
<g clip-path="url(#ccclip)"><rect x="{tx+170}" y="44" width="60" height="38" fill="url(#ccglint)" transform="skewX(-20)">
<animate attributeName="x" values="{tx+170};{tx+470};{tx+470}" keyTimes="0;.35;1" dur="3.5s" repeatCount="indefinite"/></rect></g>
<g transform="translate({tx+268},63) scale(.55)"><path d="{STAR}" fill="#0f0f0f"><animateTransform attributeName="transform" type="rotate" values="0;90" dur="3s" repeatCount="indefinite"/></path></g>
<text class="mono" x="{tx+282}" y="67.5" font-size="12" font-weight="700" fill="#0f0f0f" letter-spacing="1">CLAUDE CERTIFIED</text></g>
<text class="mono fu" style="animation-delay:.4s" x="1160" y="67.5" text-anchor="end" font-size="12" fill="#676767" letter-spacing="1">mohit-dev.tech ↗</text>"""

    # eyebrow typed
    body += f"""<g clip-path="url(#typeclip)"><text class="mono" x="{tx}" y="126" font-size="14" fill="#8a8a8a" letter-spacing="3"
 textLength="345">AI ENGINEER · JAVA · SPRING BOOT</text></g>"""

    # name
    body += f"""<text class="sans fu" style="animation-delay:.5s" x="{tx-4}" y="204" font-size="72" font-weight="700"
 fill="url(#shine)" textLength="520" lengthAdjust="spacingAndGlyphs">Mohit Panjikar</text>"""
    body += sparkle(tx + 548, 160, 1.3, 2.5, .5)

    # roles
    for i, r in enumerate(roles):
        body += (f'<text class="sans role r{i}" style="animation-delay:{i*3}s" x="{tx}" y="252" font-size="26" '
                 f'fill="#bcbcbc"><tspan fill="#676767">→ </tspan>{escape(r)}</text>')

    body += (f'<text class="sans fu" style="animation-delay:.8s" x="{tx}" y="292" font-size="15.5" fill="#7c7c7c">'
             f'Building AI-powered systems, backed by Java Spring Boot and a lot of late nights.</text>')

    # pills
    x = tx
    for i, t in enumerate(["Java", "Spring Boot", "LLMs", "Claude", "React", "Oracle", "Redis", "Docker"]):
        p, w = pill(x, 316, t, 12.5, 30, cls="fu", style=f"animation-delay:{1 + i*0.08:.2f}s")
        body += p
        x += w + 9

    # terminal line
    cmd = 'git commit -m "ship it" && git push'
    body += f"""<defs><clipPath id="cmdclip"><rect x="{tx+92}" y="368" height="30" width="0">
<animate attributeName="width" values="0;0;{mono_w(cmd,13)+2:.0f};{mono_w(cmd,13)+2:.0f};0" keyTimes="0;.1;.45;.9;1" dur="8s" repeatCount="indefinite"/></rect></clipPath></defs>
<text class="mono" x="{tx}" y="390" font-size="13" fill="#676767">~/mohit <tspan fill="#fff">❯</tspan></text>
<text class="mono" clip-path="url(#cmdclip)" x="{tx+92}" y="390" font-size="13" fill="#d8d8d8">{escape(cmd)}</text>
<rect class="blink" x="{tx+92}" y="378" width="8" height="15" fill="#fff">
<animate attributeName="x" values="{tx+92};{tx+92};{tx+94+mono_w(cmd,13):.0f};{tx+94+mono_w(cmd,13):.0f};{tx+92}" keyTimes="0;.1;.45;.9;1" dur="8s" repeatCount="indefinite"/></rect>"""
    return svg(W, H, body, css, "Mohit Panjikar — AI Engineer, Claude Certified")


# ─────────────────────── SECTION HEADERS ───────────────────────
def section(eyebrow, head, tail, idx):
    W, H, u = 1200, 132, f"s{idx}"
    body = f"""<defs>
<linearGradient id="ln{u}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="sh{u}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="220" y2="0">
  <stop offset="0" stop-color="#e2e2e2"/><stop offset=".42" stop-color="#e2e2e2"/><stop offset=".5" stop-color="#fff"/><stop offset=".58" stop-color="#e2e2e2"/><stop offset="1" stop-color="#e2e2e2"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-400 0;1000 0" dur="5s" begin="{idx*0.4}s" repeatCount="indefinite"/>
</linearGradient></defs>"""
    p, _ = pill(64, 14, eyebrow, 12, 28, color="#bcbcbc", cls="fu")
    body += p
    body += sparkle(32, 88, 1.15, 3, idx * 0.3)
    body += (f'<text class="sans fu" style="animation-delay:.15s" x="62" y="106" font-size="50" font-weight="600" '
             f'fill="url(#sh{u})">{escape(head)}<tspan fill="#676767"> {escape(tail)}</tspan></text>')
    body += (f'<path d="M0 129 H1200" pathLength="1" stroke="url(#ln{u})" stroke-width="1.2" class="draw" '
             f'style="animation-delay:.3s;animation-duration:2.6s"/>')
    return svg(W, H, body, "", f"{eyebrow} — {head} {tail}")


# ─────────────────────────── MARQUEE ───────────────────────────
def marquee():
    W, H = 1200, 128
    rows = [
        ["C++", "Java", "Python", "SQL", "LLMs", "Claude", "Generative AI", "React.js", "Node.js", "Express.js", "Spring Boot", "Next.js", "REST APIs", "Bootstrap"],
        ["Oracle DB", "MySQL", "MongoDB", "Redis", "Docker", "AWS", "GCP", "Vercel", "Git", "GitHub", "Postman", "DSA", "OOP", "DBMS", "OS", "CN"],
    ]
    css = "@keyframes mq{from{transform:translateX(0)}to{transform:translateX(var(--d))}}"
    body = """<defs><linearGradient id="edgeFade" x1="0" x2="1">
<stop offset="0" stop-color="#000"/><stop offset=".1" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
</linearGradient><mask id="mqm"><rect width="1200" height="128" fill="url(#edgeFade)"/></mask></defs><g mask="url(#mqm)">"""
    for ri, row in enumerate(rows):
        y = 14 + ri * 56
        seg, x = "", 0.0
        for t in row:
            p, w = pill(x, y, t, 13.5, 38, color="#e8e8e8" if ri == 0 else "#bcbcbc")
            seg += p
            seg += f'<g transform="translate({x + w + 16:.1f},{y+19}) scale(.5)"><path d="{STAR}" fill="#676767"/></g>'
            x += w + 32
        total = x
        direction = -total if ri == 0 else total
        start = 0 if ri == 0 else -total
        dur = total / 45
        body += (f'<g transform="translate({start:.1f},0)"><g style="--d:{direction:.1f}px;animation:mq {dur:.1f}s linear infinite">'
                 f'{seg}<g transform="translate({total:.1f},0)">{seg}</g><g transform="translate({2*total:.1f},0)">{seg}</g></g></g>')
    body += "</g>"
    return svg(W, H, body, css, "Tech stack")


# ─────────────────────────── PROJECT CARDS ───────────────────────────
def seq_keyframes(name, start_pct, end_pct=93, kind="pop"):
    if kind == "pop":
        return (f"@keyframes {name}{{0%,{start_pct}%{{opacity:0;transform:scale(.2)}}"
                f"{start_pct+4}%,{end_pct}%{{opacity:1;transform:scale(1)}}100%{{opacity:0;transform:scale(1)}}}}")
    if kind == "slide":
        return (f"@keyframes {name}{{0%,{start_pct}%{{opacity:0;transform:translateX(24px)}}"
                f"{start_pct+5}%,{end_pct}%{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}}}")
    if kind == "draw":
        return (f"@keyframes {name}{{0%,{start_pct}%{{stroke-dashoffset:1}}"
                f"{start_pct+8}%,{end_pct}%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1}}}}")


def text_block(x, y, lines, size=14, color="#9a9a9a", lh=21):
    return "".join(f'<text class="sans" x="{x}" y="{y + i*lh}" font-size="{size}" fill="{color}">{escape(l)}</text>'
                   for i, l in enumerate(lines))


def project_card(uid, eyebrow, title, desc, tags, link_label, visual, extra_css=""):
    W, H = 600, 340
    css = ".pp{transform-box:fill-box;transform-origin:center}" + extra_css
    body = f"<defs>{card_defs(uid, W, H)}</defs>" + card_shell(uid, W, H)
    p, _ = pill(28, 28, eyebrow, 11, 26, color="#bcbcbc")
    body += p
    body += f'<text class="sans" x="28" y="98" font-size="34" font-weight="700" fill="#fff">{escape(title)}</text>'
    body += sparkle(W - 40, 40, .8, 3)
    body += text_block(28, 132, desc)
    x, y = 28, 132 + len(desc) * 21 + 14
    for t in tags:
        pp, w = pill(x, y, t, 11, 24, color="#d0d0d0")
        if x + w > 300:
            x, y = 28, y + 32
            pp, w = pill(x, y, t, 11, 24, color="#d0d0d0")
        body += pp
        x += w + 7
    body += f"""<g><rect x="28" y="290" width="150" height="34" rx="17" fill="#fff"/>
<text class="sans" x="103" y="312" text-anchor="middle" font-size="13.5" font-weight="600" fill="#0f0f0f">{escape(link_label)}</text></g>"""
    body += visual
    return svg(W, H, body, css, title)


def linkfolio():
    css = ""
    links = ["Portfolio", "GitHub", "LinkedIn", "Instagram", "YouTube"]
    v = """<g transform="translate(372,26)">
<rect width="186" height="290" rx="30" fill="#141414" stroke="#fff" stroke-opacity=".25"/>
<rect x="8" y="8" width="170" height="274" rx="23" fill="#0b0b0b"/>
<rect x="68" y="16" width="50" height="10" rx="5" fill="#1d1d1d"/>
<circle cx="93" cy="62" r="20" fill="#1f1f1f" stroke="#fff" stroke-opacity=".6"/>
<text class="sans" x="93" y="67" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">MP</text>
<text class="sans" x="93" y="100" text-anchor="middle" font-size="12" font-weight="600" fill="#e8e8e8">@mohitpanjikar</text>"""
    for i, l in enumerate(links):
        css += seq_keyframes(f"lf{i}", 6 + i * 7, kind="slide")
        y = 116 + i * 31
        v += (f'<g style="animation:lf{i} 9s cubic-bezier(.2,.7,.2,1) infinite">'
              f'<rect x="22" y="{y}" width="142" height="24" rx="12" fill="#fff" fill-opacity=".06" stroke="#9a9a9a" stroke-opacity=".5" stroke-dasharray="3 3"/>'
              f'<text class="mono" x="93" y="{y+16}" text-anchor="middle" font-size="10.5" fill="#d8d8d8">{l}</text></g>')
    css += "@keyframes tap{0%,55%{opacity:0}60%{opacity:1}70%,100%{opacity:0}}"
    v += """<circle cx="93" cy="159" r="6" fill="#fff" style="animation:tap 9s infinite"/>
<circle cx="93" cy="159" r="6" fill="none" stroke="#fff" opacity="0">
  <animate attributeName="r" values="6;6;30" keyTimes="0;.6;.72" dur="9s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="0;0;.8;0;0" keyTimes="0;.6;.61;.72;1" dur="9s" repeatCount="indefinite"/></circle>
</g>"""
    return project_card("lf", "LINK-IN-BIO PLATFORM", "LinkFolio",
                        ["Linktree-inspired MERN + Next.js app —", "one customizable page for all your",
                         "links, with JWT auth, dashboards", "and social sharing."],
                        ["MongoDB", "Express", "React", "Node", "Next.js", "JWT"],
                        "↗  Live Project", v, css)


def commitchain():
    css = ""
    nodes = [  # (x, y, label, branch)
        (360, 56, "a1f3c9  init repo", 0),
        (360, 104, "7b2e10  vcs core", 0),
        (420, 150, "c94d02  task tracker", 1),
        (420, 198, "e51a7f  collab tools", 1),
        (360, 246, "f00d42  merge ✓", 0),
        (360, 294, "HEAD → main", 0),
    ]
    v = ""
    css += seq_keyframes("main", 2, kind="draw") + seq_keyframes("feat", 20, kind="draw")
    v += ('<path d="M360 56 V294" pathLength="1" stroke="#fff" stroke-opacity=".7" stroke-width="2.5" fill="none" '
          'style="stroke-dasharray:1;animation:main 10s linear infinite"/>')
    v += ('<path d="M360 104 C360 130 420 120 420 150 V198 C420 226 360 220 360 246" pathLength="1" stroke="#bcbcbc" '
          'stroke-dasharray="1" stroke-width="2.5" fill="none" style="animation:feat 10s linear infinite"/>')
    for i, (x, y, label, br) in enumerate(nodes):
        css += seq_keyframes(f"cn{i}", 4 + i * 10) + seq_keyframes(f"ct{i}", 5 + i * 10, kind="slide")
        fill = "#fff" if br == 0 else "#0f0f0f"
        lx = x + 18 if br == 1 else x + 18
        v += (f'<g style="animation:cn{i} 10s cubic-bezier(.2,.7,.2,1.3) infinite" class="pp">'
              f'<circle cx="{x}" cy="{y}" r="8" fill="{fill}" stroke="#fff" stroke-width="2.5"/></g>'
              f'<text class="mono" style="animation:ct{i} 10s ease infinite" x="{lx}" y="{y+4}" font-size="11" '
              f'fill="{"#fff" if i == 5 else "#a8a8a8"}">{escape(label)}</text>')
    v += ('<text class="mono" x="342" y="40" font-size="10" fill="#676767" letter-spacing="1">main</text>'
          '<text class="mono" x="436" y="128" font-size="10" fill="#676767" letter-spacing="1">feature</text>')
    return project_card("cc", "VERSION CONTROL SYSTEM", "CommitChain",
                        ["A modular version control system:", "project init, change tracking, task",
                         "management and built-in team", "collaboration."],
                        ["JavaScript", "Node", "Git", "CLI"],
                        "↗  View Repo", v, css)


# ─────────────────────────── FOOTER ───────────────────────────
def footer():
    """Footer built around assets/hands.png: hands drift together, a spark pulses between the fingertips."""
    import base64
    with open(os.path.join(OUT, "hands.png"), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    W, H = 1200, 545
    iw, ih, ix, iy = 860, 484, 170, 0          # image box (source is 736x414)
    gx, gy = ix + 380 * iw / 736, iy + 207 * iw / 736   # gap between fingertips
    img_def = f'<image id="hands" href="data:image/png;base64,{data}" x="{ix}" y="{iy}" width="{iw}" height="{ih}"/>'
    img = '<use href="#hands"/>'
    css = """
@keyframes reachL{0%,100%{transform:translateX(0)}50%{transform:translateX(9px)}}
@keyframes reachR{0%,100%{transform:translateX(0)}50%{transform:translateX(-9px)}}
@keyframes scan{from{transform:translateY(-120px)}to{transform:translateY(560px)}}
@keyframes spark{0%,100%{opacity:.55;transform:scale(.7)}50%{opacity:1;transform:scale(1.25)}}
@keyframes ray{0%,100%{opacity:.15}50%{opacity:.9}}
@keyframes rise{0%{opacity:0;transform:translate(0,0)}20%{opacity:.9}100%{opacity:0;transform:translate(var(--dx),-70px)}}
.L{animation:reachL 4s ease-in-out infinite}
.R{animation:reachR 4s ease-in-out infinite}
.scan{animation:scan 6s linear infinite}
.sp{transform-box:fill-box;transform-origin:center;animation:spark 4s ease-in-out infinite}
.ray{animation:ray 4s ease-in-out infinite}
"""
    body = f"""<defs>{img_def}
<linearGradient id="vig" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#000"/><stop offset=".14" stop-color="#fff"/><stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="vfade" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#000"/><stop offset=".16" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="edge"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="url(#vig)"/></mask>
<mask id="edge2"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="url(#vfade)"/></mask>
<clipPath id="cl"><rect x="0" y="0" width="{gx:.0f}" height="{H}"/></clipPath>
<clipPath id="cr"><rect x="{gx:.0f}" y="0" width="{W}" height="{H}"/></clipPath>
<radialGradient id="glow"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".25" stop-color="#fff" stop-opacity=".55"/>
  <stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="band" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="fglow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>
<g mask="url(#edge)"><g mask="url(#edge2)">
  <g clip-path="url(#cl)"><g class="L">{img}</g></g>
  <g clip-path="url(#cr)"><g class="R">{img}</g></g>
  <rect class="scan" x="{ix}" y="0" width="{iw}" height="110" fill="url(#band)"/>
</g></g>
<g transform="translate({gx:.1f},{gy:.1f})">
  <circle r="50" fill="url(#glow)" opacity=".22" class="sp"/>
  <g class="ray" stroke="#fff" stroke-linecap="round" filter="url(#fglow)">
    <path d="M-34 0H34" stroke-width="2"/><path d="M0 -20V20" stroke-width="1.5"/></g>
  <g class="ray" stroke="#fff" stroke-linecap="round" opacity=".8">
    <path d="M-26 0H26" stroke-width="1.2"/><path d="M0 -14V14" stroke-width="1"/></g>
  <circle r="7" fill="#fff" filter="url(#fglow)" class="sp"/>
  <circle r="3.2" fill="#fff"/>
"""
    for i, (dx, delay) in enumerate([(-18, 0), (14, .7), (-6, 1.4), (22, 2.1), (-24, 2.8), (6, 3.5)]):
        body += (f'<circle r="{1.4 + (i % 3) * .5}" fill="#fff" '
                 f'style="--dx:{dx}px;animation:rise 4.2s ease-out {delay}s infinite;opacity:0"/>')
    body += "</g>"
    body += stars([(90, 120, 1.1), (260, 430, 1), (1110, 90, 1.3), (1000, 430, 1), (60, 330, .9), (1150, 300, 1.1)], "f")
    body += (f'<text class="mono" x="{W/2}" y="{H-14}" text-anchor="middle" font-size="13" fill="#676767" '
             f'letter-spacing="3.5">THANKS FOR SCROLLING ✦ SEE YOU IN THE COMMITS</text>')
    return svg(W, H, body, css, "Two hands reaching — thanks for scrolling")


FILES = {
    "hero.svg": header(),
    "stack-marquee.svg": marquee(),
    "linkfolio.svg": linkfolio(),
    "commitchain.svg": commitchain(),
    "footer.svg": footer(),
}
SECTIONS = [
    ("about", "ABOUT ME", "The", "Story."),
    ("experience", "EXPERIENCE", "The", "Career."),
    ("projects", "CREATIONS", "The", "Craft."),
    ("stack", "TOOLKIT", "The", "Stack."),
    ("activity", "ACTIVITY", "The", "Numbers."),
    ("connect", "CONNECT", "Let's work", "together."),
]
for i, (name, eb, h, t) in enumerate(SECTIONS):
    FILES[f"section-{name}.svg"] = section(eb, h, t, i)

for name, content in FILES.items():
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name, f"{len(content)/1024:.1f} KB")
