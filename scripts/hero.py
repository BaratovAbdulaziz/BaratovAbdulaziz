"""Animated hero: motion layered over assets/banner.webp.

The banner is embedded as a data URI because GitHub shows README SVGs as <img>,
and an <img> SVG can't load external files. All coordinates are in the
banner's own 2000x667 pixel space and were fitted against the image.
"""
import base64
import random

V1, V2 = "#8B5CF6", "#A78BFA"

# orbit ring around the N
CX, CY, RX, RY, ROT = 1011, 282, 224, 44, -19
# the 4-point star at the end of the orbit
SX, SY = 1178, 206
# (path, duration, delay) along the corner light streaks
STREAKS = [
    ("M0,330 C140,240 290,120 420,0", 5.5, 0),
    ("M0,215 C180,170 330,110 560,0", 7, 2.2),
    ("M1250,667 C1550,640 1850,520 2000,300", 6, 1),
    ("M1060,667 C1400,600 1700,520 2000,300", 8, 3.5),
]
# lines beside the NOON2DEV wordmark: pulses travel outward
WORDMARK_LINES = [(655, 505), (1325, 1475)]
WORDMARK_Y = 469


def build(banner_path):
    data = base64.b64encode(open(banner_path, "rb").read()).decode()
    uri = f"data:image/webp;base64,{data}"
    orbit = f"M{CX-RX},{CY} a{RX},{RY} 0 1,0 {2*RX},0 a{RX},{RY} 0 1,0 {-2*RX},0"

    comets = []
    for d, dur, dl in STREAKS:
        for color, width, dash, filt in (("#C4B5FD", 9, 70, ' filter="url(#hblur)"'),
                                         ("#fff", 2.2, 40, "")):
            comets.append(
                f'<path d="{d}" pathLength="1000" fill="none" stroke="{color}" stroke-width="{width}" '
                f'stroke-linecap="round" stroke-dasharray="{dash} 1100"{filt}>'
                f'<animate attributeName="stroke-dashoffset" values="{dash};-1000;-1000" keyTimes="0;.7;1" '
                f'dur="{dur}s" begin="{dl}s" repeatCount="indefinite"/></path>')

    rnd = random.Random(7)
    stars = []
    for _ in range(26):
        x = rnd.choice([rnd.randint(40, 700), rnd.randint(1300, 1960)])
        y, r = rnd.randint(30, 640), rnd.uniform(1.2, 2.6)
        o, d, b = rnd.uniform(.4, .9), rnd.uniform(3, 6), rnd.uniform(0, 5)
        stars.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#E9D5FF" opacity="0">'
                     f'<animate attributeName="opacity" values="0;{o:.2f};0" dur="{d:.1f}s" '
                     f'begin="{b:.1f}s" repeatCount="indefinite"/></circle>')

    pulses = [f'<ellipse cy="{WORDMARK_Y}" rx="26" ry="2.5" fill="#fff" filter="url(#hsoft)">'
              f'<animate attributeName="cx" values="{a};{b}" dur="2.8s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="1;0" dur="2.8s" repeatCount="indefinite"/></ellipse>'
              for a, b in WORDMARK_LINES]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 2000 667" width="2000" height="667">
  <defs>
    <filter id="hblur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="hsoft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="hglow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="10"/></filter>
    <image id="banner" width="2000" height="667" href="{uri}"/>
    <mask id="lum" maskUnits="userSpaceOnUse" x="0" y="0" width="2000" height="667"><use href="#banner" xlink:href="#banner"/></mask>
    <linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <radialGradient id="star"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".35" stop-color="{V2}" stop-opacity=".45"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
  </defs>
  <use href="#banner" xlink:href="#banner"/>
  {"".join(stars)}
  {"".join(comets)}
  {"".join(pulses)}
  <!-- light sweep that only lights the bright parts of the banner (logo, wordmark, streaks) -->
  <g mask="url(#lum)">
    <rect x="-500" y="-100" width="300" height="900" fill="url(#band)" transform="skewX(-22)">
      <animate attributeName="x" values="-500;2600;2600" keyTimes="0;.55;1" dur="8s" repeatCount="indefinite"/>
    </rect>
  </g>
  <!-- light orbiting the N: bright on the front arc, dim behind it -->
  <g transform="rotate({ROT} {CX} {CY})">
    <g>
      <animateMotion dur="6s" repeatCount="indefinite" path="{orbit}"/>
      <circle r="22" fill="{V2}" opacity=".55" filter="url(#hglow)"/>
      <circle r="5" fill="#fff" filter="url(#hsoft)"/>
      <animate attributeName="opacity" values="1;1;.12;.12;1" keyTimes="0;.42;.55;.92;1" dur="6s" repeatCount="indefinite"/>
    </g>
  </g>
  <!-- star flare -->
  <circle cx="{SX}" cy="{SY}" r="46" fill="url(#star)">
    <animate attributeName="r" values="30;58;30" dur="3s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".55;1;.55" dur="3s" repeatCount="indefinite"/>
  </circle>
  <g stroke="#fff" stroke-linecap="round">
    <line x1="{SX-60}" y1="{SY}" x2="{SX+60}" y2="{SY}" stroke-width="1.6">
      <animate attributeName="opacity" values=".1;.9;.1" dur="3s" repeatCount="indefinite"/></line>
    <line x1="{SX}" y1="{SY-60}" x2="{SX}" y2="{SY+60}" stroke-width="1.6">
      <animate attributeName="opacity" values=".1;.9;.1" dur="3s" repeatCount="indefinite"/></line>
  </g>
</svg>
"""
