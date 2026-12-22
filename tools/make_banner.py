"""Generate the profile banner: a LiDAR sweep that reveals a name as a point cloud.

Usage: python tools/make_banner.py  ->  assets/banner-dark.svg, assets/banner-light.svg
Pure SVG + CSS keyframes, so GitHub can show it as an image with no scripts.
"""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, LOOP, GROUPS = 1200, 420, 16.0, 60
SX, SY = 600, 366                      # sensor position
SWEEP = (0.5, 3.7)                     # first beam pass, in seconds
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ASK, YES, DONE = "job's done. may I ship it?", "yes", "✓ shipped, with permission"
random.seed(8)

THEMES = {
    "dark":  dict(ramp=["#4493f8", "#39a9f5", "#4fd1e8", "#8af0cf"], back="#1d4f8f", ground="#4a6b96", beam="#7ee7c7", box="#ffb454",
                  car="#c297ff", ped="#ff8fa3", text="#e6edf3", dim="#8b949e", ok="#3fb950"),
    "light": dict(ramp=["#0b3d91", "#0a5cc4", "#0a7ea4", "#0f8f7a"], back="#a9c4e6", ground="#9db4cf", beam="#0f8f7a", box="#c2570c",
                  car="#7d3fd1", ped="#cf2f55", text="#1f2328", dim="#59636e", ok="#1a7f37"),
}

pct = lambda t: f"{t / LOOP * 100:.2f}%"
path = lambda pts: "".join(f"M{x:.0f} {y:.1f}h0" for x, y in pts)
jit = lambda a: random.uniform(-a, a)

# ---------- point clouds ----------
def name_points():
    f = ImageFont.truetype(FONT, 120)
    img = Image.new("L", (W, 200))
    ImageDraw.Draw(img).text((W / 2, 100), "RAMEZ ALHINN", font=f, fill=255, anchor="mm")
    inside = lambda x, y: 0 <= x < W and 0 <= y < 200 and img.getpixel((int(x), int(y))) > 128
    front, back = [], []
    for y in range(0, 200, 5):                       # horizontal scan lines, like laser channels
        for x in range(0, W, 4):
            jx, jy = x + jit(1), y + jit(.7)
            if inside(jx, jy) and random.random() > .04: front.append((jx, jy + 62))
            if inside(jx, jy) and not inside(jx + 9, jy - 7): back.append((jx + 9, jy + 55))   # extruded edge
    return front, back, img.getbbox()

def ground_points():
    pts = []
    for i in range(9):                               # rings on the road, flattened by perspective
        r = 95 + i * 62
        for k in range(int(r * .55)):
            a = math.pi * k / (r * .55)
            x, y = SX - r * math.cos(a) * 1.12, SY - r * math.sin(a) * .235
            if 20 < x < W - 20 and y > 234 and random.random() > .12: pts.append((x + jit(1), y + jit(.8)))
    return pts

S = 30                                               # pixels per metre for the road users
iso = lambda x, y, z: (S * (x + .42 * z), -S * (y + .30 * z))

def car_points():
    side = lambda x, y: (.28 < y < .82 + .06 * (x > .7) and .05 < x < 4.35) or (.8 <= y < 1.42 and 1.0 + (y - .8) * .95 < x < 3.75 - (y - .8) * .75)
    wheel = lambda x, y: any(.2 < math.hypot(x - c, y - .33) < .36 for c in (.9, 3.45))
    pts = []
    for j in range(24):
        for i in range(64):
            x, y = i * .07, .03 + j * .062
            if wheel(x, y) or (side(x, y) and not any(math.hypot(x - c, y - .33) < .4 for c in (.9, 3.45))
                               and not (.92 < y < 1.3 and 1.45 + (y - .9) * .8 < x < 3.35 - (y - .9) * .6 and abs(x - 2.4) > .07)):
                pts.append(iso(x + jit(.01), y, 0))
    for z in (.3, .6, .9, 1.2, 1.5, 1.75):           # roof, bonnet and boot surfaces
        pts += [iso(1.6 + i * .1, 1.42, z) for i in range(17)] + [iso(.1 + i * .1, .84, z) for i in range(9)] + [iso(3.75 + i * .1, .86, z) for i in range(6)]
    return pts

def ped_points():
    pts = []
    for j in range(29):
        y = .02 + j * .062
        for i in range(-7, 8):
            x = i * .055
            leg = y < .85 and min(abs(x - .20 * (1 - y / .85)), abs(x + .20 * (1 - y / .85))) < .065
            if leg or (.85 <= y < 1.42 and abs(x) < .17 + .05 * (y > 1.2)) or math.hypot(x, y - 1.62) < .14: pts.append(iso(x, y, 0))
    return pts

def box3d(x0, x1, h, d):
    p = lambda *a: "{:.0f} {:.0f}".format(*iso(*a))
    f = f"M{p(x0,0,0)}L{p(x1,0,0)}L{p(x1,h,0)}L{p(x0,h,0)}Z"
    return f + f"M{p(x0,h,0)}L{p(x0,h,d)}L{p(x1,h,d)}L{p(x1,0,d)}L{p(x1,0,0)}M{p(x1,h,0)}L{p(x1,h,d)}"

def group(x, y):                                     # azimuth seen from the sensor, left to right
    return min(GROUPS - 1, max(0, int(math.atan2(SY + 6 - y, SX - x) / math.pi * GROUPS)))

# ---------- drawing ----------
def build(theme):
    c, (name, back, bb), ground = THEMES[theme], name_points(), ground_points()
    y0, y1 = bb[1] + 62, bb[3] + 62
    x0, x1, a, b, L = bb[0] - 24, bb[2] + 30, y0 - 24, y1 + 16, 28
    end = pct(LOOP - .9)
    css, layers = [], {"ground": [], "back": [], "front": []}
    for g in range(GROUPS):
        t = SWEEP[0] + (g + .5) / GROUPS * (SWEEP[1] - SWEEP[0])
        t2 = 9.6 + (g + .5) / GROUPS * 3.2           # second, quieter pass keeps the scene alive
        css.append(f"@keyframes g{g}{{0%,{pct(t)}{{opacity:.2;transform:translateY(5px)}}{pct(t+.1)}{{opacity:1;transform:translateY(-5px)}}{pct(t+.55)},{pct(t2)}{{opacity:1;transform:none}}"
                   f"{pct(t2+.12)}{{opacity:1;transform:translateY(-3px)}}{pct(t2+.5)},{end}{{opacity:1;transform:none}}100%{{opacity:.2;transform:translateY(5px)}}}}.g{g}{{animation-name:g{g}}}")
        mine = lambda pts: [p for p in pts if group(*p) == g]
        def add(layer, pts, col, w):
            if pts: layers[layer].append(f'<path class="p g{g}" d="{path(pts)}" stroke="{col}" stroke-width="{w}"/>')
        add("ground", mine(ground), c["ground"], 2.6)
        add("back", mine(back), c["back"], 3.2)
        for k, col in enumerate(c["ramp"]):          # colour by height
            add("front", [p for p in mine(name) if min(3, int((p[1] - y0) / (y1 - y0 + .1) * 4)) == 3 - k], col, 3.7)
    show = lambda n, t, prop="opacity": css.append(f"@keyframes {n}{{0%,{pct(t)}{{{prop}:0}}{pct(t+.12)},{end}{{{prop}:1}}100%{{{prop}:0}}}}.{n}{{animation-name:{n}}}")
    show("lock", 3.9); show("road", 4.3); show("who", 5.0); show("done", 8.7)
    typed = []
    for i, ch in enumerate(ASK):                     # one keyframe per character: a typing effect without scripts
        show(f"c{i}", 5.4 + i * .06, "fill-opacity"); typed.append(f'<tspan class="f c{i}">{ch}</tspan>')
    show("yes", 7.9, "fill-opacity")
    corners = f"M{x0} {a+L}V{a}H{x0+L}M{x1-L} {a}H{x1}V{a+L}M{x1} {b-L}V{b}H{x1-L}M{x0+L} {b}H{x0}V{b-L}"
    beam = lambda n, s, e, o: f"@keyframes {n}{{0%,{pct(s)}{{transform:rotate(-90deg);opacity:0}}{pct(s+.1)},{pct(e-.1)}{{opacity:{o}}}{pct(e)},100%{{transform:rotate(90deg);opacity:0}}}}"
    css += [beam("b1", *SWEEP, 1), beam("b2", 9.6, 12.8, .45),
            f"@keyframes snap{{0%,{pct(3.85)}{{transform:scale(1.09)}}{pct(4.2)},100%{{transform:scale(1)}}}}",
            f"@keyframes drive{{0%,{pct(4)}{{transform:translateX(-190px)}}{pct(14.2)},100%{{transform:translateX(1230px)}}}}",
            f"@keyframes walk{{0%,{pct(4)}{{transform:translateX(1040px)}}100%{{transform:translateX(925px)}}}}",
            f"@keyframes sway{{0%,100%{{transform:translateX(-4px)}}50%{{transform:translateX(5px)}}}}",
            "@keyframes ping{0%{r:8px;opacity:.7}100%{r:34px;opacity:0}}"]
    label = lambda x, y, col, s: f'<text class="s" x="{x}" y="{y}" fill="{col}">{s}</text>'
    base = H - 14
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Ramez Alhinn, AI Engineer</title>
<desc id="d">A LiDAR beam sweeps a road scene and reveals the name Ramez Alhinn as a point cloud. Tracking boxes follow the name, a passing car and a pedestrian. An agent asks: job's done, may I ship it? The answer is yes, and it ships with permission.</desc>
<defs><linearGradient id="b" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c["beam"]}" stop-opacity=".85"/><stop offset="1" stop-color="{c["beam"]}" stop-opacity="0"/></linearGradient>
<linearGradient id="w" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c["beam"]}" stop-opacity=".3"/><stop offset=".8" stop-color="{c["beam"]}" stop-opacity="0"/></linearGradient></defs>
<style>.p,.f{{animation:{LOOP:g}s linear infinite}}path{{fill:none;stroke-linecap:round;stroke-linejoin:round}}text{{font:600 20px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}}.s{{font-size:15px}}
.beam{{transform-origin:{SX}px {SY}px;opacity:0;animation:b1 {LOOP:g}s linear infinite}}.two{{animation-name:b2}}.snap{{animation:snap {LOOP:g}s ease-out infinite;transform-origin:{(x0+x1)/2}px {(a+b)/2}px}}
.car{{transform:translateX(235px);animation:drive {LOOP:g}s linear infinite}}.ped{{transform:translateX(985px);animation:walk {LOOP:g}s linear infinite}}.back{{animation:sway 8s ease-in-out infinite}}.ping{{animation:ping 2s ease-out infinite}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ping{{opacity:0}}}}</style>
{"".join(layers["ground"])}<g class="back">{"".join(layers["back"])}</g>{"".join(layers["front"])}
<g class="f road"><g class="car"><g transform="translate(0 318)"><path d="M-14 -4H-150" stroke="{c["car"]}" stroke-width="2.5" stroke-dasharray="1 9" opacity=".8"/><path d="{path(car_points())}" stroke="{c["car"]}" stroke-width="2"/><path d="{box3d(-.12, 4.5, 1.55, 1.9)}" stroke="{c["box"]}" stroke-width="1.6"/>{label(20, -73, c["box"], "02 car")}</g></g>
<g class="ped"><g transform="translate(0 352)"><path d="{path(ped_points())}" stroke="{c["ped"]}" stroke-width="2"/><path d="{box3d(-.45, .45, 1.9, .6)}" stroke="{c["box"]}" stroke-width="1.6"/>{label(-14, -71, c["box"], "03 pedestrian")}</g></g></g>
<path class="beam" d="M{SX} {SY}L{SX-95} {SY-640}H{SX+30}Z" style="fill:url(#w)"/><path class="beam" d="M{SX} {SY}L{SX-13} {SY-640}H{SX+13}Z" style="fill:url(#b)"/><path class="beam two" d="M{SX} {SY}L{SX-13} {SY-640}H{SX+13}Z" style="fill:url(#b)"/>
<circle class="ping" cx="{SX}" cy="{SY}" r="8" fill="none" stroke="{c["beam"]}" stroke-width="2"/><circle cx="{SX}" cy="{SY}" r="7" fill="{c["beam"]}"/>
<g class="f lock"><g class="snap"><path d="{corners}" stroke="{c["box"]}" stroke-width="3.5"/><text x="{x0}" y="{a-13}" fill="{c["box"]}">01 AI engineer</text></g></g>
<text x="{x0}" y="{base}" fill="{c["text"]}"><tspan class="f c0" fill="{c["dim"]}">agent › </tspan>{"".join(typed)}<tspan class="f yes" fill="{c["ok"]}"> {YES}</tspan></text>
<g class="f done"><text x="{x1}" y="{base}" text-anchor="end" fill="{c["ok"]}">{DONE}</text></g>
</svg>'''

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    for t in THEMES:
        random.seed(8)
        (out / f"banner-{t}.svg").write_text(build(t), encoding="utf-8")
