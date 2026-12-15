#!/usr/bin/env python3
"""Generate Noon2Dev-branded animated SVGs for the GitHub profile README."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cosmic  # noqa: E402
from xml.sax.saxutils import escape as esc

# usage: python3 scripts/gen_assets.py assets
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(f"{OUT}/projects", exist_ok=True)
os.makedirs(f"{OUT}/sections", exist_ok=True)
os.makedirs(f"{OUT}/contact", exist_ok=True)

MONO = "'JetBrains Mono','SF Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
V1, V2, V3, V4 = "#8B5CF6", "#A78BFA", "#7C3AED", "#C4B5FD"
BG1, BG2 = "#120b1f", "#08050e"


def write(path, s):
    with open(f"{OUT}/{path}", "w") as f:
        f.write(s.strip() + "\n")


def sparkle(cx, cy, r, color="#fff", dur="3s", begin="0s"):
    p = (f"M{cx},{cy-r} Q{cx+r*.18},{cy-r*.18} {cx+r},{cy} "
         f"Q{cx+r*.18},{cy+r*.18} {cx},{cy+r} Q{cx-r*.18},{cy+r*.18} {cx-r},{cy} "
         f"Q{cx-r*.18},{cy-r*.18} {cx},{cy-r}Z")
    return f'''<path d="{p}" fill="{color}" filter="url(#soft)">
    <animate attributeName="opacity" values="1;.35;1" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>
  </path>'''


SOFT = '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="0.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
GLOW = '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'


# ---------------------------------------------------------------- sections
def section(slug, label, light=False):
    # light variant: darker violet text/lines so it reads on GitHub's white theme
    txt, line, dot, spk, suffix = (("#3B0764", V3, V1, V3, "-light") if light
                                   else ("#EDE9FE", V2, "#fff", V4, ""))
    w, cx = 840, 420
    tw = len(label) * 19
    l2, r1 = cx - tw / 2 - 30, cx + tw / 2 + 30
    s = f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 118" width="{w}" height="118">
  <!-- 54px of top padding gives each section room to breathe -->
  <defs>
    {SOFT}{GLOW}
    <linearGradient id="ll" x1="0" x2="1"><stop offset="0" stop-color="{V1}" stop-opacity="0"/><stop offset="1" stop-color="{line}"/></linearGradient>
    <linearGradient id="rl" x1="0" x2="1"><stop offset="0" stop-color="{line}"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></linearGradient>
  </defs>
  <g transform="translate(0 54)">
  <rect x="120" y="31" width="{l2-120:.0f}" height="1.5" fill="url(#ll)"/>
  <rect x="{r1:.0f}" y="31" width="{720-r1:.0f}" height="1.5" fill="url(#rl)"/>
  <ellipse cy="31.75" rx="14" ry="2" fill="{dot}" filter="url(#soft)">
    <animate attributeName="cx" values="{l2:.0f};140" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0" dur="2.6s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cy="31.75" rx="14" ry="2" fill="{dot}" filter="url(#soft)">
    <animate attributeName="cx" values="{r1:.0f};700" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0" dur="2.6s" repeatCount="indefinite"/>
  </ellipse>
  <text x="{cx+3.5}" y="38" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="500" letter-spacing="7" fill="{txt}">{esc(label)}</text>
  {sparkle(cx + tw/2 + 12, 18, 5, spk, "2.4s")}
  </g>
</svg>'''
    write(f"sections/{slug}{suffix}.svg", s)


for slug, label in [("about", "WHOAMI"), ("stack", "STACK"), ("projects", "PROJECTS"),
                    ("stats", "ACTIVITY"), ("contact", "CONTACT")]:
    section(slug, label)
    section(slug, label, light=True)


# ---------------------------------------------------------------- whoami (looping terminal)
import terminal  # noqa: E402
write("whoami.svg", terminal.build(f"{OUT}/logo.jpg"))


# ---------------------------------------------------------------- project cards
projects = [
    ("emotion-link-signaling", "01", V2,
     ["WebSocket signaling server for WebRTC", "peer connections with room management."],
     ["Node.js", "WebSocket", "WebRTC"]),
    ("no-borders", "02", V1,
     ["Cross-platform KVM switch — control", "many computers with one keyboard & mouse."],
     ["Python", "Networking"]),
    ("ridges", "03", "#C084FC",
     ["AI coding agent powered by OpenRouter.", "Bug localization and git-aware repair."],
     ["Python", "OpenRouter", "AI"]),
    ("split-evenly", "04", "#9F7AEA",
     ["Full-stack expense splitting app —", "React + TS frontend, Supabase backend."],
     ["React", "TypeScript", "Supabase", "Tailwind"]),
]
for k, (name, num, ac, desc, tags) in enumerate(projects):
    pills, px = [], 28
    for tag in tags:
        w = len(tag) * 7.3 + 22
        pills.append(f'<rect x="{px}" y="160" width="{w:.0f}" height="24" rx="12" fill="{ac}" fill-opacity=".12" stroke="{ac}" stroke-opacity=".45"/>'
                     f'<text x="{px + w/2:.0f}" y="176" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{V4}">{esc(tag)}</text>')
        px += w + 8
    orbit = "M292,32 a60,14 0 1,0 120,0 a60,14 0 1,0 -120,0"
    d1, d2 = 5 + k * .7, 7 + k * .9
    card = f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 214" width="420" height="214">
  <defs>
    {SOFT}
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
    <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ac}" stop-opacity=".25"/><stop offset=".6" stop-color="#2a1f3d"/><stop offset="1" stop-color="{ac}" stop-opacity=".7"/></linearGradient>
    <radialGradient id="glow" cx="1" cy="0" r="1"><stop offset="0" stop-color="{ac}" stop-opacity=".28"/><stop offset=".6" stop-color="{ac}" stop-opacity="0"/></radialGradient>
    <linearGradient id="orb" x1="0" x2="1"><stop offset="0" stop-color="{ac}" stop-opacity=".1"/><stop offset=".7" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="{ac}" stop-opacity=".3"/></linearGradient>
    <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="card"><rect x="1" y="1" width="418" height="212" rx="14"/></clipPath>
    {cosmic.bg_defs("c")}
  </defs>
  <g clip-path="url(#card)">
    {cosmic.space_bg("c", 420, 214, seed=20 + k, stars=18, streaks=("br",))}
    <rect width="420" height="214" fill="url(#glow)"/>
    <g transform="rotate(-14 352 32)">
      <path d="{orbit}" fill="none" stroke="url(#orb)" stroke-width="1.3"/>
      <circle r="2.6" fill="#fff" filter="url(#soft)"><animateMotion dur="{d1:.1f}s" repeatCount="indefinite" path="{orbit}"/></circle>
    </g>
    <rect x="-200" y="-20" width="120" height="260" fill="url(#sh)" transform="skewX(-20)">
      <animate attributeName="x" values="-200;-200;640" keyTimes="0;.55;1" dur="{d2:.1f}s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="1" y="1" width="418" height="212" rx="14" fill="none" stroke="url(#bd)" stroke-width="1.4"/>
  <rect x="28" y="1" width="60" height="2" rx="1" fill="{ac}">
    <animate attributeName="width" values="60;120;60" dur="4s" repeatCount="indefinite"/>
  </rect>
  {sparkle(404, 26, 6, "#fff", "2.6s", f"{k*.4:.1f}s")}
  <text x="28" y="40" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{ac}">PROJECT {num}</text>
  <text x="28" y="76" font-family="{SANS}" font-size="22" font-weight="600" fill="#F5F3FF">{esc(name)}</text>
  <text font-family="{SANS}" font-size="13.5" fill="#a59ec2">
    <tspan x="28" y="108">{esc(desc[0])}</tspan><tspan x="28" y="128">{esc(desc[1])}</tspan>
  </text>
  {"".join(pills)}
  <g font-family="{MONO}" font-size="11.5" fill="{V2}">
    <text x="392" y="200" text-anchor="end">view repo</text>
    <text x="396" y="200">→<animateTransform attributeName="transform" type="translate" values="0,0;4,0;0,0" dur="1.6s" repeatCount="indefinite"/></text>
  </g>
</svg>'''
    write(f"projects/{name}.svg", card)


# ---------------------------------------------------------------- contact buttons
icons = {
    "email": '<rect x="30" y="22" width="24" height="18" rx="3" fill="none" stroke="#fff" stroke-width="2"/><path d="M31 24 l11 9 l11 -9" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>',
    "telegram": '<path d="M29 31 L54 21 L49 43 L41 37 L37 42 L37 35 L49 25 L35 34 Z" fill="#fff"/>',
}
for slug, label, sub in [("email", "EMAIL", "abdulazizbaratov12"), ("telegram", "TELEGRAM", "message me")]:
    btn = f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 64" width="260" height="64">
  <defs>
    <linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="{V3}"/><stop offset="1" stop-color="{V2}"/></linearGradient>
    <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect x="2" y="4" width="256" height="56" rx="28"/></clipPath>
  </defs>
  <rect x="2" y="4" width="256" height="56" rx="28" fill="url(#f)"/>
  <g clip-path="url(#c)">
    <rect x="-120" y="0" width="70" height="64" fill="url(#sh)" transform="skewX(-20)">
      <animate attributeName="x" values="-120;-120;340" keyTimes="0;.6;1" dur="4s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="2.5" y="4.5" width="255" height="55" rx="27.5" fill="none" stroke="#fff" stroke-opacity=".25"/>
  {icons[slug]}
  <text x="72" y="31" font-family="{SANS}" font-size="15" font-weight="600" letter-spacing="3" fill="#fff">{label}</text>
  <text x="72" y="47" font-family="{MONO}" font-size="10.5" fill="#EDE9FE" fill-opacity=".85">{sub}</text>
  <text x="232" y="38" font-family="{SANS}" font-size="18" fill="#fff" text-anchor="middle">↗</text>
</svg>'''
    write(f"contact/{slug}.svg", btn)


# ---------------------------------------------------------------- footer
def footer(light=False):
    head, tail, tag, spk, op, suffix = (("#2E1065", V3, "#6B5B95", V1, ".3", "-light") if light
                                        else ("#F5F3FF", V2, "#7d76a0", "#fff", ".55", ""))
    s = f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 150" width="840" height="150">
  <defs>
    {SOFT}{GLOW}
    <linearGradient id="w1" x1="0" x2="1"><stop offset="0" stop-color="{V1}" stop-opacity="0"/><stop offset=".5" stop-color="{V2}"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></linearGradient>
  </defs>
  <path d="M0,120 C220,60 420,150 840,40" fill="none" stroke="url(#w1)" stroke-width="6" filter="url(#glow)" opacity="{op}"/>
  <path d="M0,120 C220,60 420,150 840,40" fill="none" stroke="url(#w1)" stroke-width="1.4" stroke-dasharray="180 420">
    <animate attributeName="stroke-dashoffset" values="600;0" dur="6s" repeatCount="indefinite"/>
  </path>
  <path d="M0,70 C260,140 560,30 840,118" fill="none" stroke="url(#w1)" stroke-width="1" opacity=".7" stroke-dasharray="140 360">
    <animate attributeName="stroke-dashoffset" values="0;500" dur="8s" repeatCount="indefinite"/>
  </path>
  <text x="424" y="86" text-anchor="middle" font-family="{SANS}" font-size="20" letter-spacing="9"><tspan fill="{head}">NOON2</tspan><tspan fill="{tail}">DEV</tspan></text>
  <text x="420" y="110" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{tag}" letter-spacing="1">React + TypeScript on the front · Python + Node.js on the back</text>
  {sparkle(530, 62, 6, spk, "2.6s")}
</svg>'''
    write(f"footer{suffix}.svg", s)


footer()
footer(light=True)

# ---------------------------------------------------------------- hero (animated banner)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hero  # noqa: E402
write("hero.svg", hero.build(f"{OUT}/banner.webp"))

# ---------------------------------------------------------------- tagline + stack grid
write("tagline.svg", cosmic.tagline(["Full-stack developer from Samarkand",
                                     "Python · TypeScript · React · PostgreSQL",
                                     "From concept to ship ✦"]))
write("stack.svg", cosmic.stack_grid())
write("facts.svg", cosmic.facts_strip())
write("focus.svg", cosmic.focus_cards())
print("ok")
