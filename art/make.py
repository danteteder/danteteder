"""Draws the profile's pictures. Run: uv run --with fonttools --with brotli art/make.py <host-grotesk.woff2>"""
import math, random, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONT = {w: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": w}) for w in (400, 500)}

def text(words, size, x, y, weight=400, track=-0.045, anchor="start"):
    f = FONT[weight]; glyphs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    names = [cmap[ord(c)] for c in words]
    wide = sum(glyphs[n].width * k + track * size for n in names) - track * size
    x = min(max(x - wide / 2, 4), 1196 - wide) if anchor == "middle" else x
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += glyphs[n].width * k + track * size
    return pen.getCommands()

STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"

def name(theme):
    """The name, with strands running inside the letters."""
    W, H = 1200, 300
    base, pinks = {"light": ("#0c0508", ["#5a0a30", "#a3104f", "#e0127a", "#ff2d95", "#ff8fc6"]), "dark": ("#d3127a", ["#ff8fc6", "#ff5fae", "#ffd0e6", "#8a0a4c", "#ff2d95"])}[theme]
    rnd = random.Random(7); css, strands = [], []
    # Bundles of near-parallel hairs, like combed strands; each bundle drifts at its own pace.
    for i in range(11):
        wave = rnd.choice([600, 1200, 1200]); amp = rnd.uniform(40, 95); mid = 20 + i * 26; turn = rnd.uniform(0, 6.28); hairs = []
        for j in range(12):
            a, t, m = amp * (1 + j * .035), turn + j * .035, mid + j * 4.4
            d = "".join(f"{'L' if x else 'M'}{x} {m + a * math.sin(2 * math.pi * x / wave + t) + a * .35 * math.sin(4 * math.pi * x / wave + t * 2):.0f}" for x in range(0, W + wave + 1, 50))
            hairs.append(f'<path d="{d}" stroke="{pinks[(i + j // 4) % 5]}" stroke-width="{rnd.choice([1, 1.4, 2])}" opacity="{rnd.uniform(.35, .95):.2f}"/>')
        strands.append(f'<g class="s{wave}" style="animation-duration:{rnd.uniform(22, 46):.0f}s">{"".join(hairs)}</g>')
    for wave in (600, 1200): css.append(f"@keyframes k{wave}{{to{{transform:translateX(-{wave}px)}}}}.s{wave}{{animation:k{wave} 20s linear infinite}}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Dante Teder"><style>{"".join(css)}{STILL}</style><clipPath id="n"><path d="{text("Dante Teder", 238, -10, 220, 500, -.065)}"/></clipPath><g clip-path="url(#n)"><path fill="{base}" d="M-10 0h1220v{H}H-10z"/><g fill="none" stroke-linejoin="round">{"".join(strands)}</g></g></svg>'''

STOPS = ["Systems architecture", "Product and money", "Technology at scale", "AI that does the work"]

def ruler(theme):
    """Hairlines under a bell that moves from one thing to the next."""
    W, H, N, PER = 1200, 330, 61, 16
    ink, hot = {"light": ("#0c0508", "#e0127a"), "dark": ("#fff", "#ff2d95")}[theme]
    first = (N - 1) // 2 - PER * (len(STOPS) - 1) // 2
    css, lines, words = [], [], []
    share = 100 / len(STOPS)
    for i in range(N):
        tall = [.10 + .52 * math.exp(-(((i - first - PER * s) / 6.5) ** 2)) for s in range(len(STOPS))]
        own = (i - first) / PER; stop = int(own) if own in range(len(STOPS)) else None
        if stop is not None: tall[stop] = 1
        keys = "".join(f"{s * share:.0f}%,{s * share + share * .72:.0f}%{{transform:scaleY({t:.2f});opacity:{min(1, .12 + t):.2f}}}" for s, t in enumerate(tall))
        css.append(f"@keyframes l{i}{{{keys}100%{{transform:scaleY({tall[0]:.2f});opacity:{min(1, .12 + tall[0]):.2f}}}}}#l{i}{{animation:l{i} 16s cubic-bezier(.5,0,.1,1) infinite;transform:scaleY({tall[0]:.2f})}}")
        x = 6 + i * (W - 12) / (N - 1)
        lines.append(f'<path id="l{i}" d="M{x:.1f} {H}V130" stroke="{hot if stop is not None else ink}" stroke-width="{2 if stop is not None else 1}"/>')
    for s, w in enumerate(STOPS):
        a = s * share
        before = "" if s == 0 else f"0%,{a - 3:.0f}%{{opacity:0}}"
        after = f"{a + share * .72:.0f}%{{opacity:1}}{a + share * .72 + 5:.0f}%" + (",100%{opacity:0}" if s else ",96%{opacity:0}100%{opacity:1}")
        css.append(f"@keyframes w{s}{{{before}{a + (2 if s else 0):.0f}%{{opacity:1}}{after}}}#w{s}{{animation:w{s} 16s linear infinite;opacity:{int(s == 0)}}}")
        x = 6 + (first + PER * s) * (W - 12) / (N - 1)
        words.append(f'<path id="w{s}" fill="{ink}" d="{text(w, 44, x, 92, 400, -.045, "middle")}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{", ".join(STOPS)}"><style>path{{transform-origin:0 {H}px}}{"".join(css)}{STILL}</style>{"".join(lines)}{"".join(words)}</svg>'''

for theme in ("light", "dark"):
    open(f"art/name-{theme}.svg", "w").write(name(theme)); open(f"art/ruler-{theme}.svg", "w").write(ruler(theme))
