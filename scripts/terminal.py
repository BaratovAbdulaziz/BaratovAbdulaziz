"""Looping terminal card: three scenes, each a typed command on the left and a
matching animated visual on the right.

  1. whoami            -> the Noon2Dev logo with its orbit light
  2. cat profile.json  -> a tech orbit: stack icons circling a glowing core
  3. ping samarkand    -> a turning globe with a pulsing Samarkand pin

Everything runs on one shared clock of T seconds, so each animation is written
as (time, value) points on that clock.
"""
import json
import math
import os
from xml.sax.saxutils import escape as esc

import cosmic
from cosmic import V1, V2, V3, V4, MONO, SANS

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 840, 380
T = 27.0                       # one full loop
SCENES = [(0, 8.5), (8.5, 18), (18, 27)]
X0, Y0, LH = 40, 96, 26        # text origin and line height
CW = 8.7                       # monospace char width at 14.5px
PANEL_CX, PANEL_CY = 692, 212  # centre of the right-hand visual

DISC = ' calcMode="discrete"'
P, WH, G, S, K = V2, "#F5F3FF", "#8b84a6", "#C4B5FD", "#E9D5FF"


def track(points):
    """[(t, v), ...] on the shared clock -> (values, keyTimes) strings."""
    pts = sorted((min(max(t, 0), T), v) for t, v in points)
    if pts[0][0] > 0:
        pts.insert(0, (0, pts[0][1]))
    if pts[-1][0] < T:
        pts.append((T, pts[-1][1]))
    vals = ";".join(str(v) for _, v in pts)
    kts = ";".join(f"{t / T:.4f}" for t, _ in pts)
    return vals, kts


def anim(attr, points, extra=""):
    v, k = track(points)
    return f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" dur="{T}s" repeatCount="indefinite"{extra}/>'


def scene_fade(a, b, f=.45):
    return anim("opacity", [(a, 0), (a + f, 1), (b - f, 1), (b, 0)] if a > 0
                else [(0, 1), (b - f, 1), (b, 0), (T - f, 0), (T, 1)])


# --------------------------------------------------------------------------- left: typed lines
SCRIPT = [
    [("cmd", [("❯ ", P), ("whoami", WH)]),
     ("out", [("Abdulaziz Baratov", WH), ("  ·  aka ", G), ("noon2dev", P)]),
     ("out", [("Full-stack developer", S), (" · ", G), ("Samarkand, UZ", S)]),
     ("gap", []),
     ("cmd", [("❯ ", P), ("echo ", WH), ("$MOTTO", K)]),
     ("out", [('"from concept to ship ✦"', S)])],
    [("cmd", [("❯ ", P), ("cat ", WH), ("profile.json", S)]),
     ("out", [("{", G)]),
     ("out", [('  "role"', K), (":  ", G), ('"Full-Stack Developer"', S), (",", G)]),
     ("out", [('  "front"', K), (": ", G), ('["React", "TypeScript", "Tailwind"]', S), (",", G)]),
     ("out", [('  "back"', K), (":  ", G), ('["Python", "Node.js", "PostgreSQL"]', S), (",", G)]),
     ("out", [('  "tools"', K), (": ", G), ('["Docker", "Supabase", "Figma"]', S)]),
     ("out", [("}", G)])],
    [("cmd", [("❯ ", P), ("ls ", WH), ("~/projects", S)]),
     ("out", [("▸ emotion-link-signaling", K), ("   ▸ no-borders", K)]),
     ("out", [("▸ ridges", K), ("                   ▸ split-evenly", K)]),
     ("gap", []),
     ("cmd", [("❯ ", P), ("ping ", WH), ("samarkand.uz", S)]),
     ("out", [("64 bytes from ", G), ("39.65°N 66.96°E", S), (": time=UTC+5", G)]),
     ("out", [("✓ ", "#86EFAC"), ("online, building things", WH)])],
]


def left_side():
    clips, texts, cursors = [], [], []
    n = 0
    for si, lines in enumerate(SCRIPT):
        a, b = SCENES[si]
        t = a + .5
        y = Y0
        for kind, segs in lines:
            if kind == "gap":
                y += LH * .5
                continue
            chars = sum(len(s) for s, _ in segs)
            width = chars * CW + 14
            dur = chars * .055 if kind == "cmd" else .08
            start = t + (.0 if kind == "out" else .15)
            clips.append(f'<clipPath id="tl{n}"><rect x="{X0-4}" y="{y-18}" height="24" width="0">'
                         + anim("width", [(start, 0), (start + dur, round(width)), (b - .3, round(width)), (b - .29, 0)])
                         + '</rect></clipPath>')
            spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in segs)
            texts.append(f'<text x="{X0}" y="{y}" clip-path="url(#tl{n})" xml:space="preserve">{spans}</text>')
            t = start + dur + (.55 if kind == "cmd" else .12)
            y += LH
            n += 1
        # prompt + blinking cursor once the scene's output is done
        cursors.append(
            f'<g opacity="0">{anim("opacity", [(t, 0), (t + .01, 1), (b - .3, 1), (b - .29, 0)], DISC)}'
            f'<text x="{X0}" y="{y}" fill="{P}">❯</text>'
            f'<rect x="{X0+18}" y="{y-14}" width="9" height="18" fill="{V2}">'
            f'<animate attributeName="fill-opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect></g>')
    return "".join(clips), "\n    ".join(texts + cursors)


# --------------------------------------------------------------------------- right: three visuals
def scene_logo(logo_path):
    return cosmic.logo_emblem(logo_path, PANEL_CX - 136, PANEL_CY - 120, 272, p="lg")


def scene_orbit():
    icons = json.load(open(os.path.join(HERE, "icons.json")))
    cx, cy = PANEL_CX, PANEL_CY + 4

    def ring(r, slugs, dur, reverse=False, phase=0):
        sign = -1 if reverse else 1
        items = []
        for i, slug in enumerate(slugs):
            ang = math.radians(phase + 360 * i / len(slugs))
            x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
            items.append(f'''
      <g transform="translate({x:.1f} {y:.1f})">
        <g><animateTransform attributeName="transform" type="rotate" from="0" to="{-sign*360}" dur="{dur}s" repeatCount="indefinite"/>
          <circle r="19" fill="#120a22" stroke="url(#orbB)" stroke-width="1.2"/>
          <g transform="translate(-10 -10) scale({20/24:.4f})"><path d="{icons[slug]}" fill="url(#orbI)"/></g>
        </g>
      </g>''')
        return f'''
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{V1}" stroke-opacity=".35" stroke-dasharray="2 6"/>
    <g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{sign*360} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>{"".join(items)}
    </g>'''

    return f'''
    <circle cx="{cx}" cy="{cy}" r="46" fill="url(#core)">
      <animate attributeName="r" values="40;50;40" dur="3s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx}" cy="{cy}" r="15" fill="#fff" opacity=".9" filter="url(#tblur)"/>
    <text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="700" fill="#2e1065">&lt;/&gt;</text>
    {ring(62, ["react", "typescript", "tailwindcss"], 14)}
    {ring(110, ["python", "nodedotjs", "postgresql", "docker", "supabase", "figma"], 24, reverse=True, phase=20)}'''


def scene_globe():
    cx, cy, r = PANEL_CX, PANEL_CY - 6, 92
    parts = [f'<circle cx="{cx}" cy="{cy}" r="{r+30}" fill="url(#gHalo)"/>',
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gFill)" stroke="{V2}" stroke-opacity=".6" stroke-width="1.2"/>']
    for lat in (-60, -30, 0, 30, 60):
        y = cy - r * math.sin(math.radians(lat))
        rx = r * math.cos(math.radians(lat))
        parts.append(f'<ellipse cx="{cx}" cy="{y:.1f}" rx="{rx:.1f}" ry="{rx*.16:.1f}" fill="none" stroke="{V1}" stroke-opacity=".35"/>')
    # meridians: rx follows |cos| of a turning angle, so the globe appears to spin
    steps = 24
    for m in range(6):
        vals = ";".join(f"{abs(r*math.cos(math.radians(m*30 + 360*i/steps))):.1f}" for i in range(steps + 1))
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r}" fill="none" stroke="{V2}" stroke-opacity=".45">'
                     f'<animate attributeName="rx" values="{vals}" dur="12s" repeatCount="indefinite"/></ellipse>')
    px, py = cx + 26, cy - 34          # Samarkand pin (stylised position)
    parts.append(f'''
    <circle cx="{px}" cy="{py}" r="4" fill="none" stroke="#fff" stroke-width="1.5">
      <animate attributeName="r" values="4;26" dur="2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{px}" cy="{py}" r="4" fill="none" stroke="{V4}" stroke-width="1.2">
      <animate attributeName="r" values="4;26" dur="2s" begin="1s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="1;0" dur="2s" begin="1s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{px}" cy="{py}" r="12" fill="{V2}" opacity=".6" filter="url(#tblur)"/>
    <circle cx="{px}" cy="{py}" r="4.5" fill="#fff"/>
    <path d="M{px-5},{py-4} L{px-34},{py-34} H{px-62}" fill="none" stroke="#fff" stroke-opacity=".6"/>
    <text x="{px-34}" y="{py-40}" text-anchor="end" font-family="{SANS}" font-size="11" font-weight="600" letter-spacing="2.5" fill="#fff">SAMARKAND</text>
    <text x="{cx}" y="{cy+r+34}" text-anchor="middle" font-family="{MONO}" font-size="11.5" letter-spacing="1" fill="{V4}">39.65°N · 66.96°E · UTC+5</text>''')
    return "\n    ".join(parts)


def build(logo_path):
    clips, lines = left_side()
    (a1, b1), (a2, b2), (a3, b3) = SCENES
    tabs = "".join(
        f'<g>{anim("opacity", [(a, .35), (a + .01, 1), (b - .01, 1), (b, .35)], DISC) if a else anim("opacity", [(0, 1), (b, 1), (b + .01, .35), (T - .01, .35), (T, 1)], DISC)}'
        f'<text x="{x}" y="33" font-family="{MONO}" font-size="11.5" fill="{V4}">{name}</text></g>'
        for (a, b), x, name in zip(SCENES, (590, 668, 746), ("whoami", "profile", "status")))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    {cosmic.bg_defs("w")}
    <clipPath id="frame"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath>
    <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{V2}" stop-opacity=".65"/><stop offset=".5" stop-color="#2a1f3d"/><stop offset="1" stop-color="{V1}" stop-opacity=".5"/></linearGradient>
    <linearGradient id="prog" x1="0" x2="1"><stop offset="0" stop-color="{V3}" stop-opacity="0"/><stop offset="1" stop-color="{V4}"/></linearGradient>
    <radialGradient id="core"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".3" stop-color="{V2}" stop-opacity=".6"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
    <linearGradient id="orbB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{V4}" stop-opacity=".8"/><stop offset="1" stop-color="{V3}" stop-opacity=".4"/></linearGradient>
    <linearGradient id="orbI" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="{V2}"/></linearGradient>
    <radialGradient id="gFill" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="{V3}" stop-opacity=".35"/><stop offset="1" stop-color="#0b0614" stop-opacity=".9"/></radialGradient>
    <radialGradient id="gHalo"><stop offset=".6" stop-color="{V1}" stop-opacity=".25"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
    <filter id="tblur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter>
    {clips}
  </defs>
  <g clip-path="url(#frame)">
  {cosmic.space_bg("w", W, H, seed=3, stars=34, streaks=())}
  <rect width="{W}" height="51" fill="#0b0614" opacity=".55"/>
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="none" stroke="url(#bd)" stroke-width="1.5"/>
  <circle cx="30" cy="28" r="5.5" fill="{V3}"/><circle cx="48" cy="28" r="5.5" fill="{V1}"/><circle cx="66" cy="28" r="5.5" fill="{V4}"/>
  <text x="96" y="33" font-family="{MONO}" font-size="12" fill="#6f6890" letter-spacing="1">noon2dev@samarkand: ~</text>
  {tabs}
  <rect x="1" y="51" width="{W-2}" height="1" fill="#241a36"/>
  <rect x="1" y="51" height="2" fill="url(#prog)" width="0">
    {anim("width", sum(([(a, 0), (b - .02, W - 2), (b, 0)] for a, b in SCENES), []))}
  </rect>
  <line x1="548" y1="76" x2="548" y2="{H-30}" stroke="#2a1f3d"/>
  <g font-family="{MONO}" font-size="14.5">
    {lines}
  </g>
  <g opacity="0">{scene_fade(a1, b1)}{scene_logo(logo_path)}</g>
  <g opacity="0">{scene_fade(a2, b2)}{scene_orbit()}</g>
  <g opacity="0">{scene_fade(a3, b3)}{scene_globe()}</g>
</svg>'''
