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


def bg_defs(p):
    """Gradients/filters for space_bg; p is an id prefix so several can live in one file."""
    return f'''
    <linearGradient id="{p}base" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f0820"/><stop offset=".55" stop-color="#07040d"/><stop offset="1" stop-color="#0d0619"/></linearGradient>
    <radialGradient id="{p}neb1" cx=".12" cy="0" r=".9"><stop offset="0" stop-color="{V3}" stop-opacity=".32"/><stop offset=".5" stop-color="{V3}" stop-opacity=".06"/><stop offset="1" stop-color="{V3}" stop-opacity="0"/></radialGradient>
    <radialGradient id="{p}neb2" cx="1" cy="1" r=".8"><stop offset="0" stop-color="{V1}" stop-opacity=".28"/><stop offset=".55" stop-color="{V1}" stop-opacity=".04"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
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
        r, o = rnd.uniform(.5, 1.4), rnd.uniform(.35, .9)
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


# --------------------------------------------------------------------------- tagline
def tagline(phrases, w=840, h=56, size=19):
    """Typed, deleted and retyped phrases, centred, with a caret that follows the text.
    Monospace, so each phrase's width is known: len * size * 0.6."""
    cw = size * 0.6
    n = len(phrases)
    seg = 4.2                     # seconds per phrase: type, hold, delete
    total = seg * n
    out = []
    for i, ph in enumerate(phrases):
        tw = len(ph) * cw
        x0 = w / 2 - tw / 2
        a, b = i * seg / total, (i + 1) * seg / total
        t_typed = a + (1.4 / total)
        t_hold = a + (3.4 / total)
        kt = f"0;{a:.4f};{t_typed:.4f};{t_hold:.4f};{b - .0001:.4f};1"
        out.append(
            f'<clipPath id="tc{i}"><rect x="{x0-2:.1f}" y="0" height="{h}" width="0">'
            f'<animate attributeName="width" values="0;0;{tw+4:.1f};{tw+4:.1f};0;0" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="{x0:.1f}" y="{h/2+size*.35:.1f}" clip-path="url(#tc{i})" font-family="{MONO}" font-size="{size}" fill="url(#tg)" xml:space="preserve">{esc(ph)}</text>'
            f'<rect y="{h/2-size*.55:.1f}" width="2.5" height="{size*1.15:.1f}" fill="{V2}" opacity="0">'
            f'<animate attributeName="x" values="{x0:.1f};{x0:.1f};{x0+tw+3:.1f};{x0+tw+3:.1f};{x0:.1f};{x0:.1f}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;1;1;0" keyTimes="0;{a:.4f};{t_typed:.4f};{t_hold:.4f};{b-.0001:.4f};{b:.4f}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="{V4}"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="{V2}"/></linearGradient></defs>
  {"".join(out)}
</svg>'''


# --------------------------------------------------------------------------- stack grid
STACK = [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
         ("react", "React"), ("nodedotjs", "Node.js"), ("tailwindcss", "Tailwind"),
         ("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("docker", "Docker"),
         ("vite", "Vite"), ("figma", "Figma"), ("git", "Git")]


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


def stack_grid():
    """Big tiles: brand icon + name, with a wave of light rolling across the grid.
    Icons are Simple Icons paths (CC0), stored in scripts/icons.json."""
    icons = json.load(open(os.path.join(HERE, "icons.json")))
    cols, tw, th, gap, pad = 6, 124, 118, 12, 18
    w = pad * 2 + cols * tw + (cols - 1) * gap
    rows = (len(STACK) + cols - 1) // cols
    h = pad * 2 + rows * th + (rows - 1) * gap
    tiles = []
    for i, (slug, name) in enumerate(STACK):
        c, r = i % cols, i // cols
        x, y = pad + c * (tw + gap), pad + r * (th + gap)
        delay = (c + r) * .18
        tiles.append(f'''
  <g transform="translate({x} {y})">
    <rect width="{tw}" height="{th}" rx="16" fill="url(#tile)" stroke="url(#tileb)" stroke-width="1.2"/>
    <rect width="{tw}" height="{th}" rx="16" fill="url(#tglow)" opacity="0">
      <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.1;.2;.34;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>
    </rect>
    <rect x="{tw/2-14}" y="0" width="28" height="2" rx="1" fill="{V2}" opacity=".8"/>
    <g transform="translate({tw/2-20} 22) scale({40/24:.4f})">
      <path d="{icons[slug]}" fill="{V1}" filter="url(#iglow)" opacity=".0">
        <animate attributeName="opacity" values="0;.9;0" dur="3s" begin="{i*.25:.2f}s" repeatCount="indefinite"/></path>
      {icon_motion(slug, f'<path d="{icons[slug]}" fill="url(#icon)"/>')}
    </g>
    <text x="{tw/2}" y="{th-22}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="600" letter-spacing="1" fill="#EDE9FE">{esc(name)}</text>
  </g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {bg_defs("s")}
    <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1030" stop-opacity=".9"/><stop offset="1" stop-color="#0c0716" stop-opacity=".9"/></linearGradient>
    <linearGradient id="tileb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{V2}" stop-opacity=".55"/><stop offset=".5" stop-color="#2a1f3d"/><stop offset="1" stop-color="{V1}" stop-opacity=".35"/></linearGradient>
    <radialGradient id="tglow" cx=".5" cy="0" r="1"><stop offset="0" stop-color="{V1}" stop-opacity=".45"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
    <linearGradient id="icon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="{V4}"/><stop offset="1" stop-color="{V1}"/></linearGradient>
    <clipPath id="frame"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>
    <filter id="iglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>
  </defs>
  <g clip-path="url(#frame)">
  {space_bg("s", w, h, seed=11, stars=30)}
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="none" stroke="#2a1f3d" stroke-width="1.4"/>
  {"".join(tiles)}
</svg>'''
