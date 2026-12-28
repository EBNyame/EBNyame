"""Draws every graphic in the profile README from live GitHub data.

Run by .github/workflows/profile.yml. Usage: build.py OUTPUT_DIR [data.json]
"""
import json
import os
import pathlib
import sys
import urllib.request
from collections import Counter

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

# ---- Edit these ----
USER = "EBNyame"
NAME = ["Exodus Blessed", "Nyame"]
ROLE = "Data science and machine learning, from Accra"
TYPED = ["I predict machine failures from sensor data.",
         "I find out why customers leave.",
         "I'm learning to join maps with models."]
BUTTONS = {"portfolio": "Portfolio", "linkedin": "LinkedIn", "email": "Email me"}

INK, CREAM = "#11151c", "#f7ecd4"
GOLD, GREEN, RED, BLUE = "#f2b01e", "#1f9d61", "#dc4a30", "#3a66d9"
THEMES = {"dark": dict(text="#f0f3f6", soft="#9aa4af", gold=GOLD),
          "light": dict(text="#1b2027", soft="#59636e", gold="#c98500")}
FONTS = pathlib.Path("node_modules/@fontsource/bricolage-grotesque/files")
FACES = {w: TTFont(FONTS / f"bricolage-grotesque-latin-{w}-normal.woff") for w in (500, 800)}


def text(s, x, y, size, fill, weight=500, anchor="start"):
    """Text as outlines, so it looks the same on every device. Returns (svg, width)."""
    font = FACES[weight]
    glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width for n in names) * scale
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyphs[n].width * scale
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', width


def svg(w, h, label, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{label}</title><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"
            f"</style>{body}</svg>")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


def block(x, y, w, h, kind):
    """One woven block of cloth: warp stripes, a stepped diamond, or weft bands."""
    if kind == 0:
        cols = [GOLD, GREEN, GOLD, RED, GOLD, INK, GOLD, RED, GOLD, GREEN, GOLD]
        return "".join(rect(x + i * w / 11, y, w / 11 + .3, h, c) for i, c in enumerate(cols))
    if kind == 1:
        out = rect(x, y, w, h, GREEN)
        for c, steps in ((INK, [(1, .14), (.72, .42), (.44, .7), (.2, 1)]), (GOLD, [(.72, .14), (.44, .42), (.2, .7)])):
            for fw, fh in steps:
                out += rect(x + w * (1 - fw) / 2, y + h * (1 - fh) / 2, w * fw, h * fh, c)
        return out + rect(x + w * .4, y + h * .43, w * .2, h * .14, RED)
    cols = [RED, GOLD, INK, GOLD, BLUE, GOLD, INK, GOLD, RED]
    return "".join(rect(x, y + i * h / 9, w, h / 9 + .3, c) for i, c in enumerate(cols))


def hero():
    w, h, x0, sw, bh, rows = 1000, 400, 640, 60, 50, 6
    cloth = "".join(rect(x0 + i * sw / 6 + 4, 0, 2, h, [GOLD, CREAM, RED][i % 3], 'opacity=".45"') for i in range(36))
    for s in range(6):
        for r in range(rows):
            kind = 0 if (s + r) % 2 else 1 + (s // 2 + r // 2) % 2
            cloth += (f'<g class="w" style="animation-delay:{r * .35 + (s if r % 2 == 0 else 5 - s) * .06:.2f}s">'
                      f"{block(x0 + s * sw, r * bh, sw, bh, kind)}</g>")
        cloth += rect(x0 + s * sw - .75, 0, 1.5, rows * bh, INK)
    edge = rows * bh
    cloth += (rect(x0, edge, 360, 3, CREAM) + f'<g class="s"><path d="M{x0 + 6} {edge + 17}l16-9h56l16 9-16 9h-56z" '
              f'fill="{CREAM}"/>{rect(x0 + 32, edge + 14, 36, 6, RED)}</g>')
    size, left = 69, ""
    for i, line in enumerate(NAME):
        left += text(line, 48, 116 + i * 74, size, CREAM, 800)[0]
    left += text(ROLE, 48, 252, 25, CREAM)[0]
    slot, total, css = 5, 5 * len(TYPED), ""
    for i, line in enumerate(TYPED):
        path, width = text(line, 48, 318, 25, GOLD)
        a, z = 100 * i / len(TYPED), 100 * (i + 1) / len(TYPED)
        typed, show = a + (z - a) * .4, f"animation:o{i} {total}s step-end infinite"
        left += (f'<g style="opacity:{int(i == 0)};{show}">{path}'
                 + rect(46, 292, width + 6, 38, INK, f'style="transform-origin:{width + 52:.0f}px 0;transform:scaleX(0);animation:c{i} {total}s infinite"')
                 + rect(50, 296, 3, 27, CREAM, f'style="transform:translateX({width:.0f}px);animation:k{i} {total}s infinite"') + "</g>")
        css += (f"@keyframes o{i}{{0%{{opacity:{int(i == 0)}}}{a:.2f}%{{opacity:1}}{z:.2f}%{{opacity:0}}}}"
                f"@keyframes c{i}{{0%,{a:.2f}%{{transform:scaleX(1);animation-timing-function:steps({len(line)})}}{typed:.2f}%,100%{{transform:scaleX(0)}}}}"
                f"@keyframes k{i}{{0%,{a:.2f}%{{transform:translateX(0);animation-timing-function:steps({len(line)})}}{typed:.2f}%,100%{{transform:translateX({width:.0f}px)}}}}")
    css += (".w{transform-box:fill-box;transform-origin:top;animation:w .5s ease-out backwards}@keyframes w{from{transform:scaleY(0)}}"
            ".s{animation:s 7s ease-in-out infinite alternate}@keyframes s{to{transform:translateX(260px)}}")
    body = (f'<clipPath id="r"><rect width="{w}" height="{h}" rx="16"/></clipPath><g clip-path="url(#r)">'
            f"{rect(0, 0, w, h, INK)}{cloth}{left}</g>")
    return svg(w, h, f"{' '.join(NAME)}. {ROLE}.", body, css)


def failures():
    """Held-out test results of the mining project: 51 caught, 17 missed, 5 false alarms."""
    w, h = 1000, 300
    body = rect(0, 0, w, h, INK, 'rx="16"') + text("51 of 68", 48, 118, 84, GOLD, 800)[0]
    body += text("machine failures caught", 48, 164, 32, CREAM, 800)[0]
    body += text("Tested on 2,000 records the model", 48, 218, 22, CREAM)[0]
    body += text("had never seen, with 5 false alarms.", 48, 248, 22, CREAM)[0]
    for i in range(68):
        x, y = 512 + i % 17 * 26, 62 + i // 17 * 32
        body += f'<g class="p" style="animation-delay:{i * .025:.2f}s">'
        if i < 51:
            body += rect(x, y, 20, 24, GOLD) + rect(x, y + 6, 20, 3, INK) + rect(x, y + 15, 20, 3, INK)
        else:
            body += rect(x + 1, y + 1, 18, 22, "none", f'stroke="{CREAM}" stroke-width="2" opacity=".55"')
        body += "</g>"
    x = 512
    for fill, label in ((GOLD, "Caught"), (None, "Missed")):
        body += rect(x, 222, 16, 18, fill) if fill else rect(x + 1, 223, 14, 16, "none", f'stroke="{CREAM}" stroke-width="2" opacity=".55"')
        path, width = text(label, x + 26, 238, 21, CREAM)
        body, x = body + path, x + width + 60
    return svg(w, h, "The model caught 51 of 68 machine failures in 2,000 unseen records, with 5 false alarms", body,
               ".p{animation:p .3s ease-out backwards}@keyframes p{from{opacity:0}}")


def thread(x, y, count):
    """One day of cloth. The colour and pattern change with the number of contributions."""
    if count == 1:
        return rect(x, y, 16, 16, GREEN) + rect(x, y + 6, 16, 4, GOLD)
    if count <= 3:
        return rect(x, y, 16, 16, BLUE) + rect(x, y + 3, 16, 3, GOLD) + rect(x, y + 10, 16, 3, GOLD)
    if count <= 6:
        return rect(x, y, 16, 16, RED) + "".join(rect(x + dx, y, 2, 16, c) for dx, c in ((2, GOLD), (7, INK), (12, GOLD)))
    return (rect(x, y, 16, 16, GOLD) + rect(x + 2, y + 5, 12, 6, INK) + rect(x + 5, y + 2, 6, 12, INK)
            + rect(x + 5, y + 5, 6, 6, RED))


def cloth(data, t):
    """The last year of contributions, woven. Bare threads are quiet days."""
    weeks, pitch, top = data["weeks"], 18, 34
    x0, body = (1000 - len(weeks) * pitch) / 2, ""
    months = [w[0]["date"][5:7] for w in weeks]
    for i, week in enumerate(weeks):
        x = x0 + i * pitch
        if months[i:i + 3] == [months[i]] * 3 and (i == 0 or months[i - 1] != months[i]):
            name = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(months[i]) - 1]
            body += text(name, x, 20, 17, t["soft"])[0]
        for k, c in enumerate((t["gold"], GREEN, RED)):
            body += rect(x + 2.5 + k * 5, top, 1.5, 7 * pitch + 10, c, 'opacity=".4"')
        for d in week:
            if d["count"]:
                body += f'<g class="d" style="animation-delay:{i * .03:.2f}s">{thread(x, top + 4 + d["day"] * pitch, d["count"])}</g>'
    x, y = x0, top + 7 * pitch + 30
    for count, label in ((1, "1 contribution"), (2, "2 to 3"), (4, "4 to 6"), (7, "7 or more in a day")):
        path, width = text(label, x + 24, y + 14, 18, t["soft"])
        body, x = body + thread(x, y, count) + path, x + width + 56
    return svg(1000, y + 24, f'{data["total"]} contributions in the last year, drawn as woven cloth', body,
               ".d{animation:d .5s ease-out backwards}@keyframes d{from{opacity:0;transform:translateX(-14px)}}")


def stats(data, t):
    days = [d for w in data["weeks"] for d in w]
    best = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        best = max(best, run)
    figures = [(data["total"], "contributions in a year"), (sum(d["count"] > 0 for d in days), "active days"),
               (best, "day best streak"), (data["repos"], "public repositories")]
    if run >= 7:  # a current streak is shown only once it is worth showing
        figures[1] = (run, "day current streak")
    body = ""
    for i, (n, label) in enumerate(figures):
        x = [0, 290, 500, 745][i]
        body += text(f"{n:,}", x, 62, 64, t["text"], 800)[0] + text(label, x, 94, 21, t["soft"])[0]
    merged = Counter()
    for lang, n in data["languages"].items():
        merged[{"Jupyter Notebook": "Python", "HTML": "HTML and CSS", "CSS": "HTML and CSS"}.get(lang, lang)] += n
    top = merged.most_common(5)
    total = sum(n for _, n in top)
    x, lx, colors = 0, 0, [t["gold"], GREEN, RED, BLUE, t["soft"]]
    for (lang, n), c in zip(top, colors):
        w = 1000 * n / total
        body += rect(x, 136, w - 4, 30, c) + "".join(rect(x, 136 + dy, w - 4, 2, "#000", 'opacity=".22"') for dy in (7, 14, 21))
        body += rect(lx, 194, 16, 16, c)
        path, width = text(f"{lang} {n}", lx + 24, 209, 21, t["text"])
        body, x, lx = body + path, x + w, lx + width + 56
    label = ", ".join(f"{n} {what}" for n, what in figures) + ". Repositories by main language: " + ", ".join(f"{a} {n}" for a, n in top)
    return svg(1000, 220, label, body)


def button(label, primary):
    path, width = text(label, 24, 33, 21, INK if primary else CREAM, 800)
    w = round(width + 48)
    return svg(w, 50, label, rect(0, 0, w, 50, GOLD if primary else INK, 'rx="8"') + path)


def band():
    return svg(1000, 30, "", "".join(block(i * 40, 0, 40, 30, i % 2 * (1 + i // 2 % 2)) for i in range(25)))


def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions
      weeks{contributionDays{date weekday contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{primaryLanguage{name}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": {"u": USER}}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    user = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    cal, repos = user["contributionsCollection"]["contributionCalendar"], user["repositories"]
    return {"total": cal["totalContributions"], "repos": repos["totalCount"],
            "languages": Counter(n["primaryLanguage"]["name"] for n in repos["nodes"] if n["primaryLanguage"]),
            "weeks": [[{"date": d["date"], "day": d["weekday"], "count": d["contributionCount"]} for d in w["contributionDays"]] for w in cal["weeks"]]}


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    data = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else fetch()
    files = {"hero": hero(), "failures": failures(), "band": band()}
    files |= {f"button-{k}": button(v, i == 0) for i, (k, v) in enumerate(BUTTONS.items())}
    for theme, t in THEMES.items():
        files |= {f"cloth-{theme}": cloth(data, t), f"stats-{theme}": stats(data, t)}
    for name, content in files.items():
        (out / f"{name}.svg").write_text(content, encoding="utf-8")
    print(f"Wrote {len(files)} graphics")


if __name__ == "__main__":
    main()
