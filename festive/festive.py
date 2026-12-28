"""Shows a Christmas or New Year banner in the profile README, by date.

Run by .github/workflows/festive.yml. Usage: festive.py [auto|christmas|new-year|none]
"""
import datetime
import math
import pathlib
import random
import sys

# ---- Settings: (month, day), both ends included ----
CHRISTMAS = ((12, 1), (12, 26))
NEW_YEAR = ((12, 27), (1, 7))

LINK = "https://ebnyame.github.io/EBNyame/christmas/"  # opened when the banner is clicked

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
START, END = "<!-- festive:start -->", "<!-- festive:end -->"
W, H = 1000, 400
COLORS = ["#ffd166", "#ff5d73", "#4cc9f0", "#c77dff", "#3ddc97", "#ffffff"]


def within(day, span):
    start, end = span
    d = (day.month, day.day)
    return start <= d <= end if start <= end else d >= start or d <= end


def season(day):
    if within(day, CHRISTMAS):
        return "christmas"
    if within(day, NEW_YEAR):
        return "new-year"
    return "none"


def page(label, css, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<title>{label}</title>
<defs>
<radialGradient id="sky" cx="50%" cy="55%" r="75%"><stop offset="0" stop-color="#12294a"/><stop offset="1" stop-color="#040814"/></radialGradient>
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace;font-weight:700}}
.snow{{animation:fall linear infinite}}
@keyframes fall{{from{{transform:translate(0,-420px)}}to{{transform:translate(24px,420px)}}}}
.tw{{animation:tw 2s ease-in-out infinite}}
@keyframes tw{{50%{{opacity:.25}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{body}
</g>
</svg>
"""


def christmas(year):
    r = random.Random(25)
    snow = "".join(
        f'<circle class="snow" cx="{r.randint(0, W)}" cy="{r.randint(0, H)}" r="{r.uniform(1.2, 3.6):.1f}" '
        f'fill="#fff" opacity="{r.uniform(.35, .9):.2f}" '
        f'style="animation-duration:{r.uniform(9, 20):.1f}s;animation-delay:-{r.uniform(0, 20):.1f}s"/>'
        for _ in range(80)
    )
    cx = 770
    right = [(0, 62), (48, 134), (26, 134), (76, 212), (46, 212), (108, 312), (0, 312)]
    pts = right + [(-x, y) for x, y in reversed(right[1:-1])]
    path = "M" + "L".join(f"{cx + x} {y}" for x, y in pts) + "Z"
    baubles = [(0, 108), (-18, 128), (20, 146), (-6, 162), (-34, 188), (34, 196), (6, 206), (-16, 226),
               (32, 238), (-52, 262), (10, 254), (58, 278), (-20, 280), (-74, 296), (26, 296), (84, 299)]
    lights = "".join(
        f'<g class="pop" style="animation-delay:{1.2 + i * .12:.2f}s"><circle class="tw" cx="{cx + x}" cy="{y}" r="6" '
        f'fill="{COLORS[i % 5]}" style="animation-delay:-{i * .37 % 2:.2f}s"/></g>'
        for i, (x, y) in enumerate(baubles)
    )
    star = " ".join(
        f"{cx + rad * math.sin(k * math.pi / 5):.1f},{48 - rad * math.cos(k * math.pi / 5):.1f}"
        for k, rad in ((k, 24 if k % 2 == 0 else 10) for k in range(10))
    )
    css = """.draw{stroke-dasharray:1;animation:draw 3s ease-in-out backwards}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
.pop{animation:pop .5s ease-out backwards}
@keyframes pop{from{opacity:0}}"""
    body = f"""{snow}
<rect x="{cx - 15}" y="314" width="30" height="40" fill="#a5673f"/>
<path d="{path}" fill="#3ddc97" fill-opacity=".09" stroke="#25e08a" stroke-width="5" stroke-linejoin="round" pathLength="1" class="draw" filter="url(#glow)"/>
{lights}
<g class="pop" style="animation-delay:2.8s"><polygon points="{star}" fill="#ffd166" filter="url(#glow)" class="tw"/></g>
<g fill="#ffd166" filter="url(#glow)">
<text x="70" y="180" font-size="88" textLength="264" lengthAdjust="spacingAndGlyphs">MERRY</text>
<text x="70" y="276" font-size="88" textLength="476" lengthAdjust="spacingAndGlyphs">CHRISTMAS</text>
</g>"""
    return page("Merry Christmas", css, body)


def new_year(year):
    r = random.Random(1)
    stars = "".join(
        f'<circle class="tw" cx="{r.randint(0, W)}" cy="{r.randint(0, H)}" r="{r.uniform(.8, 1.9):.1f}" fill="#fff" '
        f'opacity=".6" style="animation-delay:-{r.uniform(0, 2):.1f}s"/>' for _ in range(45)
    )
    shows = [(150, 120, 105, 0), (850, 110, 110, .9), (330, 80, 75, 1.9), (690, 75, 75, 2.7),
             (95, 285, 80, 3.4), (905, 290, 85, 4.1), (500, 70, 70, 4.8)]
    fire = ""
    for i, (x, y, size, delay) in enumerate(shows):
        color, second = COLORS[i % 5], COLORS[(i + 2) % 5]
        sparks = ""
        for ring, count in ((1, 20), (.62, 13), (.3, 7)):
            for k in range(count):
                a = 2 * math.pi * k / count + ring
                d = size * ring * r.uniform(.92, 1.08)
                sparks += (f'<circle cx="{d * math.cos(a):.0f}" cy="{d * math.sin(a):.0f}" '
                           f'r="{r.uniform(2.2, 3.6):.1f}" fill="{second if ring == .62 else color}"/>')
        at = f'style="animation-delay:{delay}s"'
        fire += (f'<g transform="translate({x} {y})"><rect class="rise" {at} x="-2" y="0" width="4" height="22" rx="2" '
                 f'fill="{color}"/><g class="burst" {at}>{sparks}</g></g>\n')
    css = """.burst{animation:burst 5.6s cubic-bezier(.1,.7,.3,1) infinite backwards}
@keyframes burst{0%,14%{transform:scale(.02);opacity:0;animation-timing-function:cubic-bezier(.1,.7,.3,1)}15%{transform:scale(.05);opacity:1}38%{transform:scale(1);opacity:1;animation-timing-function:ease-in}62%,100%{transform:translate(0,26px) scale(1.06);opacity:0}}
.rise{opacity:0;animation:rise 5.6s ease-out infinite backwards}
@keyframes rise{0%{transform:translate(0,330px);opacity:0}2%{opacity:1}13%{opacity:1}15%,100%{transform:translate(0,0);opacity:0}}
@media (prefers-reduced-motion:reduce){.burst{opacity:.75}}"""
    body = f"""{stars}
{fire}<g fill="#ffd166" text-anchor="middle" filter="url(#glow)">
<text x="500" y="178" font-size="50" textLength="430" lengthAdjust="spacingAndGlyphs">HAPPY NEW YEAR</text>
<text x="500" y="322" font-size="164" textLength="400" lengthAdjust="spacingAndGlyphs">{year}</text>
</g>"""
    return page(f"Happy New Year {year}", css, body)


def set_readme(block):
    found = [p for p in ROOT.iterdir() if p.name.lower() == "readme.md"]
    readme = found[0] if found else ROOT / "README.md"
    text = readme.read_bytes().decode("utf-8") if found else ""
    if START in text and END in text.split(START, 1)[1]:
        before, rest = text.split(START, 1)
        after = rest.split(END, 1)[1]
    else:
        before, after = "", "\n\n" + text
    readme.write_bytes(f"{before}{START}\n{block}{END}{after}".encode("utf-8"))


def main():
    today = datetime.datetime.now(datetime.timezone.utc).date()
    pick = sys.argv[1] if len(sys.argv) > 1 else "auto"
    if len(sys.argv) > 2:  # for testing: festive.py auto 2027-12-05
        today = datetime.date.fromisoformat(sys.argv[2])
    if pick == "auto":
        pick = season(today)
    year = today.year + (today.month > 6)  # in December, greet the coming year

    if pick == "none":
        block = ""
    else:
        draw, alt = {"christmas": (christmas, "Merry Christmas"),
                     "new-year": (new_year, f"Happy New Year {year}")}[pick]
        (HERE / f"{pick}.svg").write_text(draw(year), encoding="utf-8")
        block = f'<p align="center"><a href="{LINK}"><img src="festive/{pick}.svg" alt="{alt}" width="100%"></a></p>\n'
    set_readme(block)
    # Changes once a month. GitHub switches off daily runs in a public repo after
    # 60 days without activity, so this small commit keeps them going all year.
    (HERE / "last-check.txt").write_text(f"{today:%Y-%m}\n")
    print(f"{today}: showing {pick}")


if __name__ == "__main__":
    main()
