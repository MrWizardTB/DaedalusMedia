"""Daedalus banners: README, social and website banners built on the Labyrinth Tile.

Run:  media/brand/venv/bin/python media/brand/banners.py [--png]

Writes self-contained SVG (no fonts, no filters, every letter outlined) to brand/banners/:
  readme/<id>.svg       1280x320  repo README banners (14 editions, idea, hub, pad)
  github/<id>.svg       1280x640  GitHub social preview (per product + suite)
  og/<id>.svg           1200x630  Open Graph (per product + suite)
  hero/<id>.svg         1600x600  website product page hero (per product)
  social/x-header.svg   1500x500  X / Twitter header (suite)
  social/youtube.svg    2560x1440 YouTube channel art, key content inside the 1546x423 safe area
  social/discord.svg    960x540   Discord server banner
  social/avatar.svg     400x400   profile picture (circle-safe)
With --png every SVG is also rendered to banners/preview/ (cairosvg), plus safe-area debug
overlays in banners/preview/debug/. Those PNGs are the upload set for GitHub, X, YouTube, Discord.

Brand rules (kit/BRAND.md): the tile is flat (no shadow, outline or gradient), never rotated or
mirrored, keeps a quarter of its width clear on every side; names are Bricolage Grotesque 700 at
optical size 96, as outlines. Glows here are gradients in the background only.
"""
import csv, json, math, random, re, subprocess, sys
from html import escape
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).resolve().parent
KIT = HERE / "kit"
OUT = HERE / "banners"
ROOT = HERE.parent.parent  # DaedalusIDEs
FONT = ROOT / "media/5.0-beta2/src/fonts/fe68a48bcbeff111-s.p.1jake7ccbq8_p.woff2"  # same as build.py
EDITIONS = ROOT / "IDEs/DaedalusIDEA/packaging/editions.tsv"
PALETTE = json.load(open(KIT / "palette.json"))

NIGHT, INK, STONE, GOLD = PALETTE["night"], PALETTE["ink"], PALETTE["stone"], PALETTE["gold"]
MUTED = "#a3adbb"     # secondary text on night
TILE_D = "M68 16 H188 A52 52 0 0 1 240 68 V188 A52 52 0 0 1 188 240 H68 A52 52 0 0 1 16 188 V68 A52 52 0 0 1 68 16 Z"
MAZE_D = "M187 69 L187 187 L105 187 L105 105 L151 105 L151 151 L128 151 L119 151 L119 169 L169 169 L169 87 L87 87 L87 205 L205 205 L205 51 L51 51 L51 196 L51 205 L69 205 L69 69 Z"
MAZE_LINE = "60,196 60,60 196,60 196,196 96,196 96,96 160,96 160,160 128,160"  # the path's centre line
META = "Written in Rust · Works offline · Free and open source"


# ---------------------------------------------------------------- products
def products():
    """Every product with a banner: id, title (after 'Daedalus'), summary, accent, kit tile."""
    rows = [r for r in csv.reader(open(EDITIONS), delimiter="\t") if r and not r[0].startswith("#")]
    out = []
    for r in rows:
        slug, product, summary = r[1], r[2], r[7]
        name = product.removeprefix("Daedalus ")
        if slug == "cpp":                     # drop the run-key note in parentheses
            summary = re.sub(r"\s*\(.*\)", "", summary)
        if slug not in ("lite", "academy"):   # language lists read as "Native IDE for A, B and C"
            parts = [p.strip() for p in summary.split(", ")]
            if len(parts) > 1 and "&" not in parts[-1]:
                summary = ", ".join(parts[:-1]) + " and " + parts[-1]
            summary = "The native IDE for " + summary
        # palette.json is the official colour (editions.tsv has academy as #E8B04A; the kit uses #5FC9B9)
        out.append(dict(id=slug, name=name, summary=summary, accent=PALETTE["editions"][slug], tile=f"editions/{slug}.svg"))
    out += [
        dict(id="idea", name="IDEA", summary="The Daedalus platform: one codebase, every edition", accent=GOLD, tile="symbol-on-dark.svg"),
        dict(id="hub", name="HUB", summary="Install, launch and keep every Daedalus IDE up to date", accent=PALETTE["editions"]["hub"], tile="editions/hub.svg"),
        dict(id="pad", name="Pad", summary="A fast, lightweight editor", accent=PALETTE["editions"]["pad"], tile="editions/pad.svg"),
    ]
    return out


SUITE = dict(id="suite", name="", summary="Native IDEs for every family of languages", accent=GOLD, tile="symbol-on-dark.svg")


def tile_body(p):
    """The kit's tile artwork (inside a 256 box; the tile itself spans 16..240)."""
    s = (KIT / p["tile"]).read_text()
    return re.search(r"</title>(.*)</svg>", s, re.S).group(1)


# ---------------------------------------------------------------- type
class Face:
    """One instance of the variable Bricolage Grotesque, with GPOS pair kerning."""

    def __init__(self, wght, opsz):
        f = instantiateVariableFont(TTFont(FONT), {"wght": wght, "opsz": opsz, "wdth": 100})
        self.gs, self.cmap, self.upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
        self.cap = f["OS/2"].sCapHeight
        self.pairs, self.classed = {}, []
        gpos = f["GPOS"].table
        kern = {i for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == "kern" for i in fr.Feature.LookupListIndex}
        for i in sorted(kern):
            lk = gpos.LookupList.Lookup[i]
            for st in lk.SubTable:
                if lk.LookupType == 9:
                    st = st.ExtSubTable
                if getattr(st, "LookupType", 2) != 2:
                    continue
                if st.Format == 1:
                    for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                        for r in ps.PairValueRecord:
                            self.pairs.setdefault((g, r.SecondGlyph), getattr(r.Value1, "XAdvance", 0) or 0)
                else:
                    self.classed.append((set(st.Coverage.glyphs), st.ClassDef1.classDefs, st.ClassDef2.classDefs, st.Class1Record))

    def kern(self, a, b):
        if (a, b) in self.pairs:
            return self.pairs[(a, b)]
        for cov, c1, c2, rec in self.classed:
            if a in cov:
                v = rec[c1.get(a, 0)].Class2Record[c2.get(b, 0)].Value1
                return getattr(v, "XAdvance", 0) or 0 if v is not None else 0
        return 0

    def glyphs(self, text):
        miss = [c for c in text if ord(c) not in self.cmap]
        if miss:
            sys.exit(f"font has no glyph for {miss!r} in {text!r}: add a font that has it, don't fall back")
        return [self.cmap[ord(c)] for c in text]

    def width(self, text, size, track=0.0):
        g = self.glyphs(text); k = size / self.upm
        w = sum(self.gs[n].width for n in g) + sum(self.kern(a, b) for a, b in zip(g, g[1:]))
        return w * k + track * size * (len(g) - 1)

    def path(self, text, size, x, y, track=0.0):
        """Outlined text, baseline at y."""
        g = self.glyphs(text); k = size / self.upm
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for i, n in enumerate(g):
            self.gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.gs[n].width * k + track * size
            if i + 1 < len(g):
                x += self.kern(n, g[i + 1]) * k
        return pen.getCommands()

    def size_for_cap(self, cap_px):
        return cap_px * self.upm / self.cap


TITLE = Face(700, 96)     # the wordmark's cut
BODY = Face(450, 28)
LABEL = Face(600, 16)

# "Daedalus" itself is the kit's outlined wordmark, cap height 104 in its own units
_wm = (KIT / "wordmark-stone.svg").read_text()
WM_D = re.search(r' d="([^"]+)"', _wm).group(1)
WM_W = float(re.search(r'viewBox="0 0 ([\d.]+) 104"', _wm).group(1))


def title_width(p, cap):
    w = WM_W * cap / 104
    if p["name"]:
        s = TITLE.size_for_cap(cap)
        w += TITLE.width(" ", s) + TITLE.width(p["name"], s, -0.01)
    return w


def title_svg(p, cap, x, base):
    """'Daedalus' in Stone (kit wordmark) + the product name in its colour."""
    k = cap / 104
    out = f'<path fill="{STONE}" transform="translate({x:.1f} {base - cap:.1f}) scale({k:.4f})" d="{WM_D}"/>'
    if p["name"]:
        s = TITLE.size_for_cap(cap)
        nx = x + WM_W * k + TITLE.width(" ", s)
        out += f'<path fill="{p["accent"]}" d="{TITLE.path(p["name"], s, nx, base, -0.01)}"/>'
    return out


def wrap(face, text, size, maxw, lines=2):
    """One line if it fits, else the most even two-line break."""
    if face.width(text, size) <= maxw:
        return [text]
    words = text.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        w = max(face.width(a, size), face.width(b, size))
        if w <= maxw and (best is None or w < best[0]):
            best = (w, [a, b])
    if lines < 2 or best is None:
        sys.exit(f"summary does not fit in {lines} lines at {size}px: {text!r}")
    return best[1]


# ---------------------------------------------------------------- scene
def hexrgb(h):
    n = int(h[1:], 16); return n >> 16 & 255, n >> 8 & 255, n & 255


def lighten(h, t):
    r, g, b = hexrgb(h); return "#%02x%02x%02x" % tuple(round(c + (255 - c) * t) for c in (r, g, b))


def scene(W, H, accent, horizon, R=None, cx=None, stars=True, ghost=None, seed=0):
    """Deep space over a planet horizon lit in the product colour (the v2 'gold horizon').
    horizon: y of the planet's top; ghost: (x, y, size) of a faint outlined maze, or None."""
    R = R or W * 1.6; cx = W / 2 if cx is None else cx
    rim = lighten(accent, 0.35)
    u = f"s{seed}"
    d = f'''<defs>
<linearGradient id="{u}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060a14"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>
<radialGradient id="{u}blue" cx="0.08" cy="0" r="0.75"><stop offset="0" stop-color="#2b5797" stop-opacity="0.32"/><stop offset="1" stop-color="#2b5797" stop-opacity="0"/></radialGradient>
<radialGradient id="{u}halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{accent}" stop-opacity="0.30"/><stop offset="0.45" stop-color="{accent}" stop-opacity="0.10"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<radialGradient id="{u}ground" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{horizon:.0f}" r="{R:.0f}"><stop offset="0" stop-color="#18223a"/><stop offset="0.12" stop-color="#0a0f1a"/><stop offset="0.4" stop-color="#05080f"/></radialGradient>
<radialGradient id="{u}inner" cx="0.5" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity="0.26"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<pattern id="{u}maze" patternUnits="userSpaceOnUse" width="{H * 0.2:.1f}" height="{H * 0.2:.1f}" x="{cx:.0f}" y="{horizon:.0f}"><polyline transform="scale({H * 0.2 / 256:.4f})" points="{MAZE_LINE}" fill="none" stroke="{accent}" stroke-opacity="0.06" stroke-width="7"/></pattern>
<clipPath id="{u}planet"><circle cx="{cx:.1f}" cy="{horizon + R:.1f}" r="{R:.1f}"/></clipPath>
</defs>'''
    b = [d, f'<rect width="{W}" height="{H}" fill="url(#{u}sky)"/>', f'<rect width="{W}" height="{H}" fill="url(#{u}blue)"/>']
    if stars:
        r = random.Random(seed * 7919 + W * 3 + H)
        n = int(W * H / 7000)
        for _ in range(n):
            x, y = r.random() * W, r.random() * horizon * 0.98
            s = r.choice((0.6, 0.6, 0.8, 0.8, 1.1, 1.5)) * max(1, H / 640) ** 0.5
            b.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{s:.1f}" fill="#fff" opacity="{r.uniform(0.12, 0.6):.2f}"/>')
    if ghost:
        gx, gy, gs = ghost
        b.append(f'<path transform="translate({gx:.1f} {gy:.1f}) scale({gs / 256:.4f})" d="{MAZE_D}" fill="none" stroke="{accent}" stroke-opacity="0.16" stroke-width="{256 / gs * 1.4:.2f}"/>')
    # halo above the horizon, then the planet, its maze texture, its inner light and its rim
    b.append(f'<ellipse cx="{cx:.1f}" cy="{horizon:.1f}" rx="{W * 0.62:.0f}" ry="{H * 0.42:.0f}" fill="url(#{u}halo)"/>')
    b.append(f'<circle cx="{cx:.1f}" cy="{horizon + R:.1f}" r="{R:.1f}" fill="url(#{u}ground)"/>')
    b.append(f'<g clip-path="url(#{u}planet)"><rect width="{W}" height="{H}" fill="url(#{u}maze)"/>'
             f'<ellipse cx="{cx:.1f}" cy="{horizon:.1f}" rx="{W * 0.5:.0f}" ry="{H * 0.22:.0f}" fill="url(#{u}inner)"/></g>')
    for w, o in ((34, 0.035), (16, 0.07), (7, 0.16), (2.2, 0.9)):
        sw = w * max(1, H / 640) ** 0.5
        b.append(f'<circle cx="{cx:.1f}" cy="{horizon + R:.1f}" r="{R:.1f}" fill="none" stroke="{rim if w < 3 else accent}" stroke-opacity="{o}" stroke-width="{sw:.1f}"/>')
    return "\n".join(b)


def svg(W, H, label, body):
    label = escape(label)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">'
            f'<title>{label}</title>\n{body}\n</svg>\n')


# ---------------------------------------------------------------- layout
def lockup(p, T, cap, sum_px, meta_px, box, align="center", sum_lines=2, meta=True):
    if not p["name"]:
        cap = T * 104 / 224          # the brand lockup: cap height just under half the tile
    """Tile (inner size T) + a quarter-tile gap + title, summary and meta, centred on the tile.
    box = (x, y, w, h) the content must stay inside. Returns svg body and the group's bounds."""
    gap = T / 4
    bx, by, bw, bh = box
    textmax = bw - T - gap
    tw = title_width(p, cap)
    lines = wrap(BODY, p["summary"], sum_px, textmax, sum_lines)
    sw = max(BODY.width(l, sum_px) for l in lines)
    mtrack = 0.04
    mtext = META.upper() if meta else ""
    mw = LABEL.width(mtext, meta_px, mtrack) if meta else 0
    width = T + gap + max(tw, sw, mw)
    if width > bw + 0.5:
        sys.exit(f"{p['id']}: lockup {width:.0f}px wider than box {bw}px")
    lh = sum_px * 1.3
    g1 = cap * 0.62                  # title baseline to first summary baseline (plus summary ascent)
    gm = meta_px * 2.2 if meta else 0
    text_h = cap + g1 + sum_px * 0.72 + (len(lines) - 1) * lh + (gm + meta_px * 0.72 if meta else 0)
    x0 = bx + (bw - width) / 2 if align == "center" else bx
    cy = by + bh / 2
    ty = cy - T / 2
    s = T / 224
    out = [f'<g transform="translate({x0 - 16 * s:.2f} {ty - 16 * s:.2f}) scale({s:.4f})">{tile_body(p)}</g>']
    tx = x0 + T + gap
    top = cy - text_h / 2
    base = top + cap
    out.append(title_svg(p, cap, tx, base))
    y = base + g1 + sum_px * 0.72
    for l in lines:
        out.append(f'<path fill="{MUTED}" d="{BODY.path(l, sum_px, tx, y)}"/>')
        y += lh
    if meta:
        y += gm - lh + meta_px * 0.72
        out.append(f'<path fill="{lighten(p["accent"], 0.15)}" fill-opacity="0.9" d="{LABEL.path(mtext, meta_px, tx, y, mtrack)}"/>')
    return "\n".join(out), x0 + width + gap


def label(p):
    return f"Daedalus {p['name']}".strip() + (f": {p['summary']}" if p["summary"] else "")


def fit_cap(prods, cap, avail, T):
    """One title size per format, small enough for the longest product name."""
    worst = max(title_width(p, 100) for p in prods) / 100
    return min(cap, (avail - T - T / 4) / worst)


SIZES = {}


def ghost(right, W, y, size):
    """A big outlined maze at the right edge, only where it stays clear of the text."""
    x = max(right + 40, W - size * 0.55)
    return (x, y, size) if W - x >= 200 else None


def write(rel, text, W, H, debug=None):
    f = OUT / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
    SIZES[rel] = (W, H, debug)


def build():
    P = products(); ALL = P + [SUITE]
    seed = {p["id"]: i + 1 for i, p in enumerate(ALL)}

    # 1. README 1280x320: left-aligned lockup, horizon low on the right, ghost maze far right
    W, H, T = 1280, 320, 168
    cap = fit_cap(P, 60, W - 128, T)
    for p in P:
        body, right = lockup(p, T, cap, 28, 0, (64, 0, W - 128, H), align="left", sum_lines=2, meta=False)
        sc = scene(W, H, p["accent"], horizon=H * 0.80, R=W * 1.25, cx=W * 0.86, ghost=ghost(right, W, -40, 400), seed=seed[p["id"]])
        write(f"readme/{p['id']}.svg", svg(W, H, label(p), sc + "\n" + body), W, H)

    # 2a. GitHub social preview 1280x640 and Open Graph 1200x630: centred, horizon below
    for folder, W, H in (("github", 1280, 640), ("og", 1200, 630)):
        T = 200
        cap = fit_cap(ALL, 72, W - 160, T)
        for p in ALL:
            body, _ = lockup(p, T, cap, 30, 15, (80, 40, W - 160, H * 0.66), sum_lines=2)
            sc = scene(W, H, p["accent"], horizon=H * 0.76, seed=seed[p["id"]])
            write(f"{folder}/{p['id']}.svg", svg(W, H, label(p), sc + "\n" + body), W, H)

    # 2b. hero 1600x600 for the product pages
    W, H, T = 1600, 600, 220
    cap = fit_cap(P, 80, W - 240, T)
    for p in P:
        body, right = lockup(p, T, cap, 34, 16, (120, 30, W - 240, H * 0.70), align="left", sum_lines=2)
        sc = scene(W, H, p["accent"], horizon=H * 0.80, R=W * 1.4, ghost=ghost(right, W, -60, 520), seed=seed[p["id"]])
        write(f"hero/{p['id']}.svg", svg(W, H, label(p), sc + "\n" + body), W, H)

    s = SUITE
    # X header 1500x500: the avatar covers the bottom left; some clients crop top and bottom
    W, H, T = 1500, 500, 190
    body, _ = lockup(s, T, 84, 34, 15, (300, 60, 1100, 300))
    write("social/x-header.svg", svg(W, H, label(s), scene(W, H, GOLD, horizon=H * 0.80, R=W * 1.3, cx=W * 0.6, seed=91) + "\n" + body), W, H,
          debug=[("rect", 0, 380, 260, 120), ("rect", 0, 60, W, 380)])

    # YouTube 2560x1440: key content inside the 1546x423 centre (safe on every device)
    W, H = 2560, 1440
    sx, sy, sw, sh = (W - 1546) / 2, (H - 423) / 2, 1546, 423
    T = 250
    body, _ = lockup(s, T, 112, 44, 20, (sx + 10, sy + 10, sw - 20, sh - 20))
    write("social/youtube.svg", svg(W, H, label(s), scene(W, H, GOLD, horizon=sy + sh + 120, R=W * 1.2, seed=92) + "\n" + body), W, H,
          debug=[("rect", sx, sy, sw, sh), ("rect", (W - 1855) / 2, sy, 1855, sh)])

    # Discord server banner 960x540
    W, H, T = 960, 540, 150
    body, _ = lockup(s, T, 58, 24, 11, (60, 40, W - 120, 330))
    write("social/discord.svg", svg(W, H, label(s), scene(W, H, GOLD, horizon=H * 0.74, seed=93) + "\n" + body), W, H)

    # Avatar 400x400: the mark alone, centred, inside the circle crop
    W = H = 400; T = 168
    s_ = T / 224; x = (W - T) / 2; y = (H - T) / 2 - 18
    av = (scene(W, H, GOLD, horizon=H * 0.74, R=W * 1.1, seed=94) +
          f'\n<g transform="translate({x - 16 * s_:.2f} {y - 16 * s_:.2f}) scale({s_:.4f})">{tile_body(s)}</g>')
    write("social/avatar.svg", svg(W, H, "Daedalus", av), W, H, debug=[("circle", 200, 200, 200)])


def render():
    import shutil
    cairo = shutil.which("cairosvg") or str(Path.home() / ".local/bin/cairosvg")
    prev = OUT / "preview"
    for rel, (W, H, debug) in SIZES.items():
        src = OUT / rel
        png = prev / rel.replace(".svg", ".png")
        png.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([cairo, str(src), "-o", str(png)], check=True)
        if debug:
            marks = []
            for d in debug:
                if d[0] == "rect":
                    marks.append(f'<rect x="{d[1]}" y="{d[2]}" width="{d[3]}" height="{d[4]}" fill="none" stroke="#ff2d55" stroke-width="3" stroke-dasharray="12 8"/>')
                else:
                    marks.append(f'<circle cx="{d[1]}" cy="{d[2]}" r="{d[3]}" fill="none" stroke="#ff2d55" stroke-width="3"/>')
            dbg = prev / "debug" / Path(rel).name
            dbg.parent.mkdir(parents=True, exist_ok=True)
            dbg.write_text(src.read_text().replace("\n</svg>", "\n" + "".join(marks) + "\n</svg>"))
            subprocess.run([cairo, str(dbg), "-o", str(dbg.with_suffix(".png"))], check=True)
            dbg.unlink()


if __name__ == "__main__":
    build()
    print("wrote", len(SIZES), "svg files to", OUT)
    if "--png" in sys.argv:
        render()
        print("rendered previews to", OUT / "preview")
