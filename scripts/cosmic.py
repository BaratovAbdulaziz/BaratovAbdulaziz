"""Shared pieces in the banner's style: deep-space backgrounds, the real logo
emblem, a typed tagline and a big stack grid. Used by gen_assets.py."""
import base64
import json
import os
import random
from xml.sax.saxutils import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__))
V1, V2, V3, V4 = "#8B5CF6", "#A78BFA", "#7C3AED", "#C4B5FD"
MONO = "'JetBrains Mono','SF Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Inter,Helvetica,Arial,sans-serif"


# ---- design tokens shared by every panel on the page -------------------------
# One charcoal base, one border colour, one radius. Light is strongest in the
# hero (the banner itself), faint in the middle sections (glow ~.4) and echoed
# a little brighter in the footer.
BASE_TOP, BASE_MID, BASE_END = "#15131b", "#0e0d12", "#121019"
BORDER = "#2b2638"
RADIUS = 16
GLOW_MID, GLOW_FOOTER = .4, .8


def bg_defs(p, glow=GLOW_MID):
    """Gradients/filters for space_bg; p is an id prefix so several can live in one file.
    glow scales the violet lighting: keep it low in reading areas."""
    return f'''
    <linearGradient id="{p}base" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BASE_TOP}"/><stop offset=".55" stop-color="{BASE_MID}"/><stop offset="1" stop-color="{BASE_END}"/></linearGradient>
    <radialGradient id="{p}neb1" cx=".12" cy="0" r=".9"><stop offset="0" stop-color="{V3}" stop-opacity="{.32*glow:.3f}"/><stop offset=".5" stop-color="{V3}" stop-opacity="{.06*glow:.3f}"/><stop offset="1" stop-color="{V3}" stop-opacity="0"/></radialGradient>
    <radialGradient id="{p}neb2" cx="1" cy="1" r=".8"><stop offset="0" stop-color="{V1}" stop-opacity="{.28*glow:.3f}"/><stop offset=".55" stop-color="{V1}" stop-opacity="{.04*glow:.3f}"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
    <linearGradient id="{p}streak" x1="0" x2="1"><stop offset="0" stop-color="{V1}" stop-opacity="0"/><stop offset=".55" stop-color="{V2}" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity=".2"/></linearGradient>
    <filter id="{p}blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>'''


def space_bg(p, w, h, seed=1, stars=22, streaks=("tl", "br")):
    """Background like the banner: violet nebula corners, light streaks, twinkling stars."""
    rnd = random.Random(seed)
    out = [f'<rect width="{w}" height="{h}" fill="url(#{p}base)"/>',
           f'<rect width="{w}" height="{h}" fill="url(#{p}neb1)"/>',
           f'<rect width="{w}" height="{h}" fill="url(#{p}neb2)"/>']
    paths = {"tl": (f"M-20,{h*.62:.0f} C{w*.12:.0f},{h*.35:.0f} {w*.22:.0f},{h*.12:.0f} {w*.34:.0f},-20", 7),
             "br": (f"M{w*.55:.0f},{h+20} C{w*.75:.0f},{h*.9:.0f} {w*.9:.0f},{h*.72:.0f} {w+20},{h*.42:.0f}", 9)}
    # sweeping light streaks in the chosen corners, each a glow, a crisp line and a moving comet
    if streaks:
        for d, dur in (paths[k] for k in streaks):
            out.append(f'<path d="{d}" fill="none" stroke="url(#{p}streak)" stroke-width="7" opacity=".35" filter="url(#{p}blur)"/>')
            out.append(f'<path d="{d}" fill="none" stroke="url(#{p}streak)" stroke-width="1" opacity=".55"/>')
            out.append(f'<path d="{d}" pathLength="1000" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="50 1100">'
                       f'<animate attributeName="stroke-dashoffset" values="50;-1000;-1000" keyTimes="0;.6;1" dur="{dur}s" begin="{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/></path>')
    for _ in range(stars):
        x, y = rnd.uniform(8, w - 8), rnd.uniform(8, h - 8)
        r, o = rnd.uniform(.5, 1.3), rnd.uniform(.25, .6)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#E9D5FF" opacity="{o*.4:.2f}">'
                   f'<animate attributeName="opacity" values="{o*.4:.2f};{o:.2f};{o*.4:.2f}" dur="{rnd.uniform(2.5, 6):.1f}s" '
                   f'begin="{rnd.uniform(0, 4):.1f}s" repeatCount="indefinite"/></circle>')
    return "\n  ".join(out)


# --------------------------------------------------------------------------- logo emblem
# Logo coordinates (assets/logo.jpg is 640x640), fitted against the image.
LOGO_VIEW = (180, 160, 290, 250)          # crop around the N, its brackets and orbit
L_CX, L_CY, L_RX, L_RY, L_ROT = 326, 298, 142, 27, -18.4
L_SX, L_SY = 433, 250


def logo_emblem(logo_path, x, y, width, p="em"):
    """The real logo N, black knocked out (screen blend + soft edge mask), with the
    orbit light and star flare animated on top. Placed at (x, y), `width` wide."""
    vx, vy, vw, vh = LOGO_VIEW
    height = width * vh / vw
    data = base64.b64encode(open(logo_path, "rb").read()).decode()
    orbit = f"M{L_CX-L_RX},{L_CY} a{L_RX},{L_RY} 0 1,0 {2*L_RX},0 a{L_RX},{L_RY} 0 1,0 {-2*L_RX},0"
    return f'''
  <svg x="{x}" y="{y}" width="{width}" height="{height:.0f}" viewBox="{vx} {vy} {vw} {vh}" overflow="visible">
    <defs>
      <radialGradient id="{p}fade" cx=".5" cy=".5" r=".55"><stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
      <mask id="{p}mask" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#{p}fade)"/></mask>
      <radialGradient id="{p}halo"><stop offset="0" stop-color="{V1}" stop-opacity=".45"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
      <radialGradient id="{p}flare"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".35" stop-color="{V2}" stop-opacity=".5"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
      <filter id="{p}glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter>
    </defs>
    <circle cx="{L_CX}" cy="{L_CY-8}" r="120" fill="url(#{p}halo)">
      <animate attributeName="opacity" values=".6;1;.6" dur="4s" repeatCount="indefinite"/>
    </circle>
    <image href="data:image/jpeg;base64,{data}" width="640" height="640" mask="url(#{p}mask)" style="mix-blend-mode:screen"/>
    <g transform="rotate({L_ROT} {L_CX} {L_CY})">
      <g>
        <animateMotion dur="6s" repeatCount="indefinite" path="{orbit}"/>
        <circle r="11" fill="{V2}" opacity=".6" filter="url(#{p}glow)"/>
        <circle r="2.6" fill="#fff"/>
        <animate attributeName="opacity" values="1;1;.1;.1;1" keyTimes="0;.42;.55;.92;1" dur="6s" repeatCount="indefinite"/>
      </g>
    </g>
    <circle cx="{L_SX}" cy="{L_SY}" r="20" fill="url(#{p}flare)">
      <animate attributeName="r" values="12;26;12" dur="3s" repeatCount="indefinite"/>
    </circle>
    <g stroke="#fff" stroke-linecap="round" stroke-width=".9">
      <line x1="{L_SX-28}" y1="{L_SY}" x2="{L_SX+28}" y2="{L_SY}"><animate attributeName="opacity" values=".1;.9;.1" dur="3s" repeatCount="indefinite"/></line>
      <line x1="{L_SX}" y1="{L_SY-28}" x2="{L_SX}" y2="{L_SY+28}"><animate attributeName="opacity" values=".1;.9;.1" dur="3s" repeatCount="indefinite"/></line>
    </g>
  </svg>'''


# --------------------------------------------------------------------------- stack grid
CORE_TOOLS = [("react", "React"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"),
              ("vite", "Vite"), ("python", "Python"), ("nodedotjs", "Node.js"),
              ("postgresql", "Postgres"), ("supabase", "Supabase"), ("docker", "Docker"),
              ("git", "Git"), ("figma", "Figma")]


# How each stack icon moves, in its own 24x24 icon space (centre 12,12).
# Each entry is a list of nested animateTransforms: (type, values, seconds).
ICON_MOTION = {
    "python":      [("translate", "0 0;0 -1.6;0 0", 3), ("rotate", "-6 12 12;6 12 12;-6 12 12", 6)],
    "typescript":  [("scale", "1;1.12;1", 2.4)],
    "javascript":  [("scale", "1;1.12;1", 2.4)],
    "react":       [("rotate", "0 12 12;360 12 12", 7)],
    "nodedotjs":   [("rotate", "0 12 12;-14 12 12;14 12 12;0 12 12", 4)],
    "tailwindcss": [("translate", "0 0;1.6 0;-1.6 0;0 0", 2.6)],
    "postgresql":  [("translate", "0 0;0 -1.4;0 0", 3.4), ("rotate", "4 12 12;-4 12 12;4 12 12", 3.4)],
    "supabase":    [("scale", "1;1;1.18;1;1.1;1;1", 2.2)],
    "docker":      [("translate", "0 0;0 -1.8;0 0", 2.8), ("rotate", "-5 12 12;5 12 12;-5 12 12", 5.6)],
    "vite":        [("scale", "1;1;1.2;.95;1;1", 2)],
    "figma":       [("rotate", "-8 12 12;8 12 12;-8 12 12", 3.2), ("scale", "1;1.08;1", 3.2)],
    "git":         [("rotate", "0 12 12;90 12 12;90 12 12;180 12 12;180 12 12", 5)],
}


def icon_motion(slug, inner):
    """Wrap an icon in nested groups, one animateTransform each. Scale animates
    about the icon's centre by shifting the origin there first."""
    for kind, values, dur in reversed(ICON_MOTION.get(slug, [])):
        a = f'<animateTransform attributeName="transform" type="{kind}" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'
        if kind == "scale":
            inner = f'<g transform="translate(12 12)"><g>{a}<g transform="translate(-12 -12)">{inner}</g></g></g>'
        else:
            inner = f'<g>{a}{inner}</g>'
    return inner


# --------------------------------------------------------------------------- info blocks
FACTS = [("LOCATION", "Samarkand, Uzbekistan"), ("TIMEZONE", "UTC+5"),
         ("ROLE", "Full-stack developer"), ("MAIN LANGUAGES", "TypeScript · Python")]


def facts_strip(w=840, h=74):
    """One glass panel of quick facts, split into cells, with a light running along its edge."""
    cw = w / len(FACTS)
    cells = []
    for i, (label, value) in enumerate(FACTS):
        cx = cw * i + cw / 2
        if i:
            cells.append(f'<line x1="{cw*i:.0f}" y1="20" x2="{cw*i:.0f}" y2="{h-20}" stroke="{BORDER}"/>')
        cells.append(
            f'<text x="{cx:.0f}" y="31" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="3" fill="{V2}">{label}</text>'
            f'<text x="{cx:.0f}" y="53" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="#F5F3FF">{esc(value)}</text>'
            '')
    edge = f"M16,1 H{w-16} A15,15 0 0 1 {w-1},16 V{h-16} A15,15 0 0 1 {w-16},{h-1} H16 A15,15 0 0 1 1,{h-16} V16 A15,15 0 0 1 16,1 Z"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {bg_defs("f")}
    <clipPath id="fr"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#fr)">{space_bg("f", w, h, seed=31, stars=14, streaks=())}</g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>
  <path d="{edge}" pathLength="1000" fill="none" stroke="{V4}" stroke-width="1.4" stroke-linecap="round" stroke-dasharray="70 930" opacity=".8">
    <animate attributeName="stroke-dashoffset" values="0;-1000" dur="9s" repeatCount="indefinite"/>
  </path>
  {"".join(cells)}
</svg>'''


FOCUS = [
    ("01", "Frontend", "Typed, responsive interfaces",
     ["React", "TypeScript", "Tailwind", "Vite"], "browser"),
    ("02", "Backend &amp; Realtime", "APIs, data and live connections",
     ["Python", "Node.js", "PostgreSQL", "Supabase", "WebSocket"], "db"),
    ("03", "AI &amp; Tooling", "Agents, automation and shipping",
     ["OpenRouter", "Docker", "Git", "Figma"], "spark"),
]


def _focus_icon(kind, x, y):
    s = f'fill="none" stroke="url(#fi)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "browser":
        return (f'<rect x="{x}" y="{y}" width="34" height="26" rx="4" {s}/><line x1="{x}" y1="{y+8}" x2="{x+34}" y2="{y+8}" {s}/>'
                f'<path d="M{x+10},{y+14} l-4,4 4,4 M{x+24},{y+14} l4,4 -4,4" {s}/>')
    if kind == "db":
        return (f'<ellipse cx="{x+17}" cy="{y+4}" rx="15" ry="5" {s}/>'
                f'<path d="M{x+2},{y+4} v18 a15,5 0 0 0 30,0 v-18 M{x+2},{y+13} a15,5 0 0 0 30,0" {s}/>')
    return (f'<path d="M{x+17},{y} Q{x+19},{y+11} {x+30},{y+13} Q{x+19},{y+15} {x+17},{y+26} '
            f'Q{x+15},{y+15} {x+4},{y+13} Q{x+15},{y+11} {x+17},{y}Z" {s}>'
            f'<animateTransform attributeName="transform" type="rotate" values="0 {x+17} {y+13};90 {x+17} {y+13};90 {x+17} {y+13}" keyTimes="0;.3;1" dur="4s" repeatCount="indefinite"/></path>')


def focus_cards(w=840, h=214):
    """Three 'what I build' cards, drawn from the stack and the featured projects."""
    gap = 18
    cw = (w - 2 * gap) / 3
    cards = []
    for i, (num, title, sub, tags, icon) in enumerate(FOCUS):
        x = i * (cw + gap)
        pills, px, py = [], 22, 150
        for t in tags:
            tw = len(t) * 6.9 + 18
            if px + tw > cw - 18:
                px, py = 22, py + 30
            pills.append(f'<rect x="{px:.0f}" y="{py}" width="{tw:.0f}" height="22" rx="11" fill="{V1}" fill-opacity=".12" stroke="{V1}" stroke-opacity=".4"/>'
                         f'<text x="{px+tw/2:.0f}" y="{py+15}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{V4}">{esc(t)}</text>')
            px += tw + 6
        cards.append(f'''
  <g transform="translate({x:.0f} 0)">
    <clipPath id="fc{i}"><rect x="1" y="1" width="{cw-2:.0f}" height="{h-2}" rx="16"/></clipPath>
    <g clip-path="url(#fc{i})">{space_bg(f"k{i}", cw, h, seed=40 + i, stars=10, streaks=())}</g>
    <rect x="1" y="1" width="{cw-2:.0f}" height="{h-2}" rx="{RADIUS}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="22" y="1" width="46" height="2" rx="1" fill="{V2}">
      <animate attributeName="width" values="46;{cw-44:.0f};46" dur="5s" begin="{i*.8:.1f}s" repeatCount="indefinite"/>
    </rect>
    {_focus_icon(icon, 22, 26)}
    <text x="{cw-22:.0f}" y="46" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{V2}" opacity=".7">{num}</text>
    <text x="22" y="92" font-family="{SANS}" font-size="18" font-weight="600" fill="#F5F3FF">{title}</text>
    <text x="22" y="116" font-family="{SANS}" font-size="12.5" fill="#a59ec2">{esc(sub)}</text>
    {"".join(pills)}
  </g>''')
    defs = "".join(bg_defs(f"k{i}") for i in range(3))
    top = 20  # built-in breathing room above the cards
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-top} {w} {h+top}" width="{w}" height="{h+top}">
  <defs>
    {defs}
    <linearGradient id="fb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{V2}" stop-opacity=".55"/><stop offset=".5" stop-color="#2a1f3d"/><stop offset="1" stop-color="{V1}" stop-opacity=".4"/></linearGradient>
    <linearGradient id="fi" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="{V2}"/></linearGradient>
  </defs>
  {"".join(cards)}
</svg>'''


# --------------------------------------------------------------------------- heading divider
def divider(light=False, w=840, h=26):
    """Thin rule that sits under each real README heading: fades out at both ends so
    it blends into the page, with a small star and a light pulse running outward."""
    line, dot, star = ((V3, V1, V3) if light else (V2, "#fff", V4))
    cx = w / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <linearGradient id="dl" x1="0" x2="1"><stop offset="0" stop-color="{line}" stop-opacity="0"/><stop offset=".5" stop-color="{line}" stop-opacity=".8"/><stop offset="1" stop-color="{line}" stop-opacity="0"/></linearGradient>
    <filter id="ds" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter>
  </defs>
  <rect x="{cx-260}" y="{h/2-.6}" width="520" height="1.2" fill="url(#dl)"/>
  <ellipse cy="{h/2}" rx="16" ry="1.8" fill="{dot}" filter="url(#ds)">
    <animate attributeName="cx" values="{cx-14};{cx-240}" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0" dur="3.2s" repeatCount="indefinite"/></ellipse>
  <ellipse cy="{h/2}" rx="16" ry="1.8" fill="{dot}" filter="url(#ds)">
    <animate attributeName="cx" values="{cx+14};{cx+240}" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0" dur="3.2s" repeatCount="indefinite"/></ellipse>
  <path d="M{cx},{h/2-6} Q{cx+1},{h/2-1} {cx+6},{h/2} Q{cx+1},{h/2+1} {cx},{h/2+6} Q{cx-1},{h/2+1} {cx-6},{h/2} Q{cx-1},{h/2-1} {cx},{h/2-6}Z" fill="{star}">
    <animate attributeName="opacity" values="1;.4;1" dur="2.4s" repeatCount="indefinite"/></path>
</svg>'''


# --------------------------------------------------------------------------- tagline
def tagline(phrases, light=False, w=840, h=48, size=18):
    """Typed, deleted and retyped phrases, centred, with a caret that follows the text.
    Monospace, so each phrase's width is known: len * size * 0.6. The light variant
    uses deep violet so it stays readable on GitHub's white theme."""
    g0, g1, g2, caret = (("#5B21B6", "#3B0764", "#6D28D9", V3) if light
                         else (V4, "#fff", V2, V2))
    cw = size * 0.6
    seg = 4.2
    total = seg * len(phrases)
    out = []
    for i, ph in enumerate(phrases):
        tw = len(ph) * cw
        x0 = w / 2 - tw / 2
        a, b = i * seg / total, (i + 1) * seg / total
        typed, hold = a + 1.4 / total, a + 3.4 / total
        kt = f"0;{a:.4f};{typed:.4f};{hold:.4f};{b - .0001:.4f};1"
        out.append(
            f'<clipPath id="tc{i}"><rect x="{x0-2:.1f}" y="0" height="{h}" width="0">'
            f'<animate attributeName="width" values="0;0;{tw+4:.1f};{tw+4:.1f};0;0" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="{x0:.1f}" y="{h/2+size*.35:.1f}" clip-path="url(#tc{i})" font-family="{MONO}" font-size="{size}" fill="url(#tg)" xml:space="preserve">{esc(ph)}</text>'
            f'<rect y="{h/2-size*.55:.1f}" width="2.5" height="{size*1.15:.1f}" fill="{caret}" opacity="0">'
            f'<animate attributeName="x" values="{x0:.1f};{x0:.1f};{x0+tw+3:.1f};{x0+tw+3:.1f};{x0:.1f};{x0:.1f}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;1;1;0" keyTimes="0;{a:.4f};{typed:.4f};{hold:.4f};{b-.0001:.4f};{b:.4f}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="{g0}"/><stop offset=".5" stop-color="{g1}"/><stop offset="1" stop-color="{g2}"/></linearGradient></defs>
  {"".join(out)}
</svg>'''


# --------------------------------------------------------------------------- core tools row
def tools_row(w=840, h=86):
    """Compact row of core tools: small animated brand icons with short labels."""
    icons = json.load(open(os.path.join(HERE, "icons.json")))
    n = len(CORE_TOOLS)
    pad = 18
    cell = (w - 2 * pad) / n
    items = []
    for i, (slug, name) in enumerate(CORE_TOOLS):
        cx = pad + cell * i + cell / 2
        items.append(f'''
  <g transform="translate({cx-13:.1f} 17) scale({26/24:.4f})">
    <path d="{icons[slug]}" fill="{V1}" filter="url(#iglow)" opacity="0">
      <animate attributeName="opacity" values="0;.8;0" dur="3s" begin="{i*.27:.2f}s" repeatCount="indefinite"/></path>
    {icon_motion(slug, f'<path d="{icons[slug]}" fill="url(#icon)"/>')}
  </g>
  <text x="{cx:.1f}" y="{h-16}" text-anchor="middle" font-family="{SANS}" font-size="11" font-weight="500" fill="#CFC8E6">{esc(name)}</text>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {bg_defs("t")}
    <clipPath id="fr"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}"/></clipPath>
    <linearGradient id="icon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="{V4}"/><stop offset="1" stop-color="{V1}"/></linearGradient>
    <filter id="iglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>
  </defs>
  <g clip-path="url(#fr)">{space_bg("t", w, h, seed=11, stars=12, streaks=())}</g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>
  {"".join(items)}
</svg>'''


# --------------------------------------------------------------------------- project card
def project_card(name, num, desc, tags, w=420, h=200, seed=0):
    """One project: number, name, a plain one-line description (wrapped to two lines),
    tags and an explicit repo path, on the shared charcoal panel."""
    pills, px = [], 24
    for t in tags:
        tw = len(t) * 7 + 20
        pills.append(f'<rect x="{px:.0f}" y="128" width="{tw:.0f}" height="22" rx="11" fill="{V1}" fill-opacity=".12" stroke="{V1}" stroke-opacity=".4"/>'
                     f'<text x="{px+tw/2:.0f}" y="143" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{V4}">{esc(t)}</text>')
        px += tw + 6
    orbit = "M300,34 a56,13 0 1,0 112,0 a56,13 0 1,0 -112,0"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {bg_defs("c")}
    <clipPath id="card"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}"/></clipPath>
    <linearGradient id="orb" x1="0" x2="1"><stop offset="0" stop-color="{V2}" stop-opacity=".05"/><stop offset=".7" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="{V2}" stop-opacity=".2"/></linearGradient>
  </defs>
  <g clip-path="url(#card)">
    {space_bg("c", w, h, seed=20 + seed, stars=12, streaks=())}
    <g transform="rotate(-14 356 34)">
      <path d="{orbit}" fill="none" stroke="url(#orb)" stroke-width="1.2"/>
      <circle r="2.4" fill="#fff"><animateMotion dur="{6 + seed*.7:.1f}s" repeatCount="indefinite" path="{orbit}"/></circle>
    </g>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>
  <rect x="24" y="1" width="44" height="2" rx="1" fill="{V2}"/>
  <text x="24" y="38" font-family="{MONO}" font-size="10.5" letter-spacing="3" fill="{V2}">{num}</text>
  <text x="24" y="68" font-family="{SANS}" font-size="20" font-weight="600" fill="#F5F3FF">{esc(name)}</text>
  <text font-family="{SANS}" font-size="13" fill="#B5AECB">
    <tspan x="24" y="94">{esc(desc[0])}</tspan><tspan x="24" y="112">{esc(desc[1])}</tspan>
  </text>
  {"".join(pills)}
  <line x1="24" y1="166" x2="{w-24}" y2="166" stroke="{BORDER}"/>
  <text x="24" y="186" font-family="{MONO}" font-size="10.5" fill="#8F88A8">BaratovAbdulaziz/<tspan fill="{V4}">{esc(name)}</tspan></text>
  <text x="{w-24}" y="186" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="600" fill="{V2}">Open repo ↗</text>
</svg>'''


# --------------------------------------------------------------------------- footer
def footer_panel(w=840, h=190):
    """Dark closing panel: the hero echoed softly. A violet glow and a faint diagonal
    light sweep sit behind the NOON2DEV wordmark."""
    cx = w / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {bg_defs("z", glow=GLOW_FOOTER)}
    <clipPath id="fr"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}"/></clipPath>
    <radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{V1}" stop-opacity=".38"/><stop offset=".6" stop-color="{V3}" stop-opacity=".08"/><stop offset="1" stop-color="{V3}" stop-opacity="0"/></radialGradient>
    <linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="{V4}" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  </defs>
  <g clip-path="url(#fr)">
    {space_bg("z", w, h, seed=77, stars=18, streaks=("tl", "br"))}
    <ellipse cx="{cx}" cy="{h/2}" rx="300" ry="90" fill="url(#halo)">
      <animate attributeName="opacity" values=".7;1;.7" dur="6s" repeatCount="indefinite"/>
    </ellipse>
    <rect x="-300" y="-40" width="180" height="{h+80}" fill="url(#sweep)" transform="skewX(-28)">
      <animate attributeName="x" values="-300;-300;{w+300}" keyTimes="0;.4;1" dur="9s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{RADIUS}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="{cx+5}" y="{h/2+6}" text-anchor="middle" font-family="{SANS}" font-size="26" letter-spacing="11"><tspan fill="#F5F3FF">NOON2</tspan><tspan fill="{V2}">DEV</tspan></text>
  <text x="{cx}" y="{h/2+34}" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#8F88A8">web apps · realtime systems · AI tools</text>
</svg>'''
