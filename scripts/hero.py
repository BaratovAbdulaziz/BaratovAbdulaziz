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


def build(banner_path):
    data = base64.b64encode(open(banner_path, "rb").read()).decode()
    uri = f"data:image/webp;base64,{data}"
    orbit = f"M{CX-RX},{CY} a{RX},{RY} 0 1,0 {2*RX},0 a{RX},{RY} 0 1,0 {-2*RX},0"

    rnd = random.Random(7)
    stars = []
    for _ in range(26):
        x = rnd.choice([rnd.randint(40, 700), rnd.randint(1300, 1960)])
        y, r = rnd.randint(30, 640), rnd.uniform(1.2, 2.6)
        o, d, b = rnd.uniform(.4, .9), rnd.uniform(3, 6), rnd.uniform(0, 5)
        stars.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#E9D5FF" opacity="0">'
                     f'<animate attributeName="opacity" values="0;{o:.2f};0" dur="{d:.1f}s" '
                     f'begin="{b:.1f}s" repeatCount="indefinite"/></circle>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 2000 667" width="2000" height="667">
  <defs>
    <filter id="hblur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="hsoft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="hglow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="10"/></filter>
    <image id="banner" width="2000" height="667" href="{uri}"/>
    <mask id="lum" maskUnits="userSpaceOnUse" x="0" y="0" width="2000" height="667"><use href="#banner" xlink:href="#banner"/></mask>
    <linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="round"><rect width="2000" height="667" rx="30"/></clipPath>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{V2}" stop-opacity=".7"/><stop offset=".5" stop-color="#2a1f3d"/><stop offset="1" stop-color="{V1}" stop-opacity=".6"/></linearGradient>
    <radialGradient id="star"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".35" stop-color="{V2}" stop-opacity=".45"/><stop offset="1" stop-color="{V1}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#round)">
  <use href="#banner" xlink:href="#banner"/>
  {"".join(stars)}
  <!-- streaks, logo and wordmark breathe with a violet glow; masked by the image's own
       brightness, so the glow always sits exactly on the banner's light -->
  <g mask="url(#lum)">
    <rect width="2000" height="667" fill="{V2}" opacity="0">
      <animate attributeName="opacity" values="0;.35;0" dur="5s" repeatCount="indefinite"/>
    </rect>
  </g>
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
  </g>
  <rect x="1.5" y="1.5" width="1997" height="664" rx="29" fill="none" stroke="url(#edge)" stroke-width="3"/>
</svg>
"""
