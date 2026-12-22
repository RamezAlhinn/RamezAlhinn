"""Generate the profile banner: a LiDAR sweep that reveals a name as a point cloud.

Usage: python tools/make_banner.py  ->  assets/banner-dark.svg, assets/banner-light.svg
Pure SVG + CSS keyframes, so GitHub can show it as an image with no scripts.
"""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, LOOP, GROUPS = 1200, 400, 14.0, 60
SX, SY = 600, 352                      # sensor position
SWEEP = (0.6, 4.0)                     # beam start / end in seconds
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
random.seed(8)

THEMES = {
    "dark":  dict(ramp=["#4493f8", "#39a9f5", "#4fd1e8", "#7ee7c7"], ground="#4a6b96", beam="#7ee7c7", box="#ffb454", text="#e6edf3", dim="#8b949e", ok="#3fb950"),
    "light": dict(ramp=["#0b3d91", "#0a5cc4", "#0a7ea4", "#0f8f7a"], ground="#9db4cf", beam="#0f8f7a", box="#c2570c", text="#1f2328", dim="#59636e", ok="#1a7f37"),
}

def name_points():
    f = ImageFont.truetype(FONT, 118)
    img = Image.new("L", (W, 200)); d = ImageDraw.Draw(img)
    d.text((W / 2, 100), "RAMEZ ALHINN", font=f, fill=255, anchor="mm")
    pts = []
    for row in range(0, 200, 5):                     # horizontal scan lines, like laser channels
        for x in range(0, W, 4):
            jx, jy = x + random.uniform(-1, 1), row + random.uniform(-.7, .7)
            if 0 <= jx < W and 0 <= jy < 200 and img.getpixel((int(jx), int(jy))) > 128 and random.random() > .05:
                pts.append((jx, jy + 58))
    return pts, img.getbbox()

def ground_points():
    pts = []
    for i in range(9):                               # rings on the road, flattened by perspective
        r = 95 + i * 62
        for k in range(int(r * .55)):
            a = math.pi * k / (r * .55)
            x, y = SX - r * math.cos(a) * 1.12, SY - r * math.sin(a) * .24
            if 20 < x < W - 20 and y > 222 and random.random() > .12:
                pts.append((x + random.uniform(-1, 1), y + random.uniform(-.8, .8)))
    return pts

def group(x, y):                                     # azimuth seen from the sensor, left to right
    a = math.atan2(SY + 6 - y, SX - x)
    return min(GROUPS - 1, max(0, int(a / math.pi * GROUPS)))

pct = lambda t: f"{t / LOOP * 100:.2f}%"
path = lambda pts: "".join(f"M{x:.0f} {y:.1f}h0" for x, y in pts)

def build(theme):
    c, (name, bb), ground = THEMES[theme], name_points(), ground_points()
    y0, y1 = bb[1] + 58, bb[3] + 58
    css, body = [], []
    for g in range(GROUPS):
        t = SWEEP[0] + (g + .5) / GROUPS * (SWEEP[1] - SWEEP[0])
        css.append(f"@keyframes g{g}{{0%,{pct(t)}{{opacity:.2}}{pct(t + .12)}{{opacity:1}}{pct(t + 1)},{pct(LOOP - 1)}{{opacity:1}}100%{{opacity:.2}}}}.g{g}{{animation-name:g{g}}}")
        body.append(f'<g class="p g{g}">')
        gp = [p for p in ground if group(*p) == g]
        if gp: body.append(f'<path d="{path(gp)}" stroke="{c["ground"]}" stroke-width="2.6"/>')
        for k, col in enumerate(c["ramp"]):          # colour by height
            band = [p for p in name if group(*p) == g and min(3, int((p[1] - y0) / (y1 - y0 + .1) * 4)) == 3 - k]
            if band: body.append(f'<path d="{path(band)}" stroke="{col}" stroke-width="3.7"/>')
        body.append("</g>")
    x0, x1, a, b, L = bb[0] - 22, bb[2] + 22, y0 - 20, y1 + 18, 26
    corners = f"M{x0} {a+L}V{a}H{x0+L}M{x1-L} {a}H{x1}V{a+L}M{x1} {b-L}V{b}H{x1-L}M{x0+L} {b}H{x0}V{b-L}"
    show = lambda n, t: f"@keyframes {n}{{0%,{pct(t)}{{opacity:0}}{pct(t + .15)},{pct(LOOP - 1)}{{opacity:1}}100%{{opacity:0}}}}.{n}{{animation-name:{n}}}"
    css += [show("lock", 4.3), show("ask", 5.3), show("yes", 7.2), show("done", 7.9),
            f"@keyframes snap{{0%,{pct(4.25)}{{transform:scale(1.07)}}{pct(4.6)},100%{{transform:scale(1)}}}}",
            f"@keyframes beam{{0%,{pct(SWEEP[0])}{{transform:rotate(-90deg);opacity:0}}{pct(SWEEP[0] + .1)}{{opacity:.9}}{pct(SWEEP[1] - .1)}{{opacity:.9}}{pct(SWEEP[1])},100%{{transform:rotate(90deg);opacity:0}}}}",
            "@keyframes blink{50%{opacity:0}}"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Ramez Alhinn, AI Engineer</title>
<desc id="d">A LiDAR beam sweeps across the scene and reveals the name Ramez Alhinn as a point cloud. A tracking box locks on, then an agent asks for approval before it writes.</desc>
<defs><linearGradient id="b" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c["beam"]}" stop-opacity=".75"/><stop offset="1" stop-color="{c["beam"]}" stop-opacity="0"/></linearGradient></defs>
<style>.p,.f{{animation:{LOOP}s linear infinite}}path{{fill:none;stroke-linecap:round}}text{{font:600 19px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.beam{{animation:beam {LOOP}s linear infinite;transform-origin:{SX}px {SY}px;opacity:0}}.snap{{animation:snap {LOOP}s ease-out infinite;transform-origin:{(x0+x1)/2}px {(a+b)/2}px}}.cur{{animation:blink 1s steps(1) infinite}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
{"".join(body)}
<path class="beam" d="M{SX} {SY}L{SX-16} {SY-640}H{SX+16}Z" style="fill:url(#b)"/>
<circle cx="{SX}" cy="{SY}" r="7" fill="{c["beam"]}"/><circle cx="{SX}" cy="{SY}" r="13" fill="none" stroke="{c["beam"]}" stroke-opacity=".45" stroke-width="2"/>
<g class="f lock"><g class="snap"><path d="{corners}" stroke="{c["box"]}" stroke-width="3.5"/><text x="{x0}" y="{a-13}" fill="{c["box"]}">track 01 · AI engineer</text></g></g>
<g class="f ask"><text x="{x0}" y="{H-13}" fill="{c["dim"]}">agent <tspan fill="{c["text"]}">wants to write README.md. Approve? <tspan class="f yes" fill="{c["ok"]}">y</tspan></tspan></text></g>
<g class="f done"><text x="{x1}" y="{H-13}" text-anchor="end" fill="{c["ok"]}">✓ approved and written</text></g>
</svg>'''

out = Path(__file__).resolve().parent.parent / "assets"
for t in THEMES:
    (out / f"banner-{t}.svg").write_text(build(t), encoding="utf-8")
