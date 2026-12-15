#!/usr/bin/env python3
"""Generate the Noon2Dev-branded animated SVGs for the GitHub profile README.

usage: python3 scripts/gen_assets.py            (writes into ./assets)

Page rhythm: the strongest light lives in the hero (hero.py), the middle
sections use one quiet charcoal panel style (cosmic.py tokens), and the footer
echoes the hero softly. Headings are real README text; the SVG dividers under
them come in dark and light variants for GitHub's two themes.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cosmic    # noqa: E402
import hero      # noqa: E402
import terminal  # noqa: E402
from cosmic import V1, V2, V3, MONO, SANS, BORDER  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
for d in ("projects", "contact"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)


def write(path, s):
    with open(f"{OUT}/{path}", "w") as f:
        f.write(s.strip() + "\n")


# ---------------------------------------------------------------- hero + intro
write("hero.svg", hero.build(f"{OUT}/banner.webp"))
PHRASES = ["I build web apps", "I build realtime systems", "I build AI tools"]
write("tagline.svg", cosmic.tagline(PHRASES))
write("tagline-light.svg", cosmic.tagline(PHRASES, light=True))
write("facts.svg", cosmic.facts_strip())

# ---------------------------------------------------------------- heading divider
write("divider.svg", cosmic.divider())
write("divider-light.svg", cosmic.divider(light=True))

# ---------------------------------------------------------------- whoami (looping terminal)
write("whoami.svg", terminal.build(f"{OUT}/logo.jpg"))

# ---------------------------------------------------------------- projects
# Descriptions checked against each repo's code / README; no invented features.
PROJECTS = [
    ("ridges", "01 · AI",
     ("AI coding agent that localizes bugs and writes", "git patches, using OpenRouter models."),
     ["Python", "OpenRouter", "AI agent"]),
    ("emotion-link-signaling", "02 · REALTIME",
     ("WebSocket server that pairs WebRTC peers in rooms,", "relaying offers, answers and ICE candidates."),
     ["Node.js", "WebSocket", "WebRTC"]),
    ("no-borders", "03 · NETWORKING",
     ("Control several computers with one keyboard", "and mouse over your local network."),
     ["Python", "Networking", "Cross-platform"]),
    ("split-evenly", "04 · FULL-STACK",
     ("Web app for splitting shared expenses", "equally between group members."),
     ["React", "TypeScript", "Supabase", "Tailwind"]),
]
for k, (name, num, desc, tags) in enumerate(PROJECTS):
    write(f"projects/{name}.svg", cosmic.project_card(name, num, desc, tags, seed=k))

# ---------------------------------------------------------------- stack
write("tools.svg", cosmic.tools_row())
write("focus.svg", cosmic.focus_cards())

# ---------------------------------------------------------------- contact buttons
# Dark pills with a violet edge: readable on both GitHub themes.
ICONS = {
    "email": '<rect x="26" y="22" width="24" height="18" rx="3" fill="none" stroke="#C4B5FD" stroke-width="2"/>'
             '<path d="M27 24 l11 9 l11 -9" fill="none" stroke="#C4B5FD" stroke-width="2" stroke-linejoin="round"/>',
    "telegram": '<path d="M25 31 L50 21 L45 43 L37 37 L33 42 L33 35 L45 25 L31 34 Z" fill="#C4B5FD"/>',
}
for slug, label, sub in [("email", "Email", "abdulazizbaratov12@gmail.com"),
                         ("telegram", "Telegram", "t.me/Pathfi1nder")]:
    write(f"contact/{slug}.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 64" width="300" height="64">
  <defs>
    <linearGradient id="f" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1724"/><stop offset="1" stop-color="#0f0e14"/></linearGradient>
    <linearGradient id="e" x1="0" x2="1"><stop offset="0" stop-color="{V2}" stop-opacity=".8"/><stop offset="1" stop-color="{V3}" stop-opacity=".5"/></linearGradient>
    <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect x="2" y="4" width="296" height="56" rx="28"/></clipPath>
  </defs>
  <rect x="2" y="4" width="296" height="56" rx="28" fill="url(#f)"/>
  <g clip-path="url(#c)">
    <rect x="-120" y="0" width="70" height="64" fill="url(#sh)" transform="skewX(-20)">
      <animate attributeName="x" values="-120;-120;380" keyTimes="0;.6;1" dur="5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="2.5" y="4.5" width="295" height="55" rx="27.5" fill="none" stroke="url(#e)" stroke-width="1.3"/>
  {ICONS[slug]}
  <text x="66" y="30" font-family="{SANS}" font-size="15" font-weight="600" fill="#F5F3FF">{label}</text>
  <text x="66" y="47" font-family="{MONO}" font-size="10.5" fill="#B5AECB">{sub}</text>
  <text x="272" y="39" font-family="{SANS}" font-size="17" fill="{V2}" text-anchor="middle">↗</text>
</svg>''')

# ---------------------------------------------------------------- footer
write("footer.svg", cosmic.footer_panel())
print("ok")
