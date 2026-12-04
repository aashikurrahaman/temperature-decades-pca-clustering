"""Draw the README's four figures from the CSV files written by analysis/reanalysis.R.

Run from the repository root, after the R script:   python analysis/make_figures.py
Standard library only. Writes figures/*.svg."""
import csv
import os

SURFACE, INK, INK2, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE = "#257de0"
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
LABEL = {m: m.capitalize() for m in MONTHS}


# ----------------------------------------------------------------------------- colour
def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    c = min(1.0, max(0.0, c))
    return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))


def _cbrt(x):
    return x ** (1 / 3) if x >= 0 else -((-x) ** (1 / 3))


def to_oklab(h):
    r, g, b = (_lin(int(h[i:i + 2], 16)) for i in (1, 3, 5))
    l = _cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = _cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = _cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def _rgb(L, a, b):
    l, m, s = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
               (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def to_hex(lab):
    return "#%02x%02x%02x" % tuple(_gam(c) for c in _rgb(*lab))


def mix(h1, h2, t):
    a, b = to_oklab(h1), to_oklab(h2)
    return to_hex(tuple(x + (y - x) * t for x, y in zip(a, b)))


def red_like(blue_hex, red_hex="#ec4647"):
    """The palette's red hue at the lightness of the blue pole, so both arms of the scale match."""
    L = to_oklab(blue_hex)[0]
    _, a, b = to_oklab(red_hex)
    k = 1.0
    while min(_rgb(L, a * k, b * k)) < 0 or max(_rgb(L, a * k, b * k)) > 1:
        k -= 0.01
    return to_hex((L, a * k, b * k))


MID = "#efefef"                      # neutral midpoint of the diverging scale
COLD = "#1757ac"                     # blue 600
WARM = red_like(COLD)
SPAN = 2.5                           # °C at the ends of the scale


def diverging(v):
    t = max(-1.0, min(1.0, v / SPAN))
    return mix(MID, COLD, -t) if t < 0 else mix(MID, WARM, t)


GROUP = {"cool": mix(MID, COLD, 0.78), "middle": "#d2d2d2", "warm": mix(MID, WARM, 0.78)}


# ----------------------------------------------------------------------------- SVG
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(w, h, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="12">',
            f'<title>{esc(title)}</title>', f'<rect width="{w}" height="{h}" fill="{SURFACE}"/>']


def text(x, y, s, size=12, color=INK2, anchor="start", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{w}{extra}>{esc(s)}</text>'


def line(x1, y1, x2, y2, color=GRID, width=1, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"{extra}/>'


def bar(x, base, end, w, color, tip, r=4):
    """A bar from the baseline to `end`, rounded only at its data end."""
    r = min(r, abs(end - base), w / 2)
    if end <= base:   # grows upwards
        d = f"M{x:.1f},{base:.1f} L{x:.1f},{end + r:.1f} Q{x:.1f},{end:.1f} {x + r:.1f},{end:.1f} " \
            f"L{x + w - r:.1f},{end:.1f} Q{x + w:.1f},{end:.1f} {x + w:.1f},{end + r:.1f} L{x + w:.1f},{base:.1f} Z"
    else:             # grows downwards
        d = f"M{x:.1f},{base:.1f} L{x:.1f},{end - r:.1f} Q{x:.1f},{end:.1f} {x + r:.1f},{end:.1f} " \
            f"L{x + w - r:.1f},{end:.1f} Q{x + w:.1f},{end:.1f} {x + w:.1f},{end - r:.1f} L{x + w:.1f},{base:.1f} Z"
    return f'<path d="{d}" fill="{color}"><title>{esc(tip)}</title></path>'


def save(out, path):
    out.append("</svg>")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("wrote", path)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dash(s):
    return s.replace("-", "–")


# ----------------------------------------------------------------------------- figure 1
def decade_svg(res, path):
    W, H, ml, mr, mt, mb = 960, 430, 64, 190, 96, 52
    pw, ph = W - ml - mr, H - mt - mb
    x0, x1, y0, y1 = 1780, 2010, 5.5, 7.75

    def X(v):
        return ml + (v - x0) / (x1 - x0) * pw

    def Y(v):
        return mt + (y1 - v) / (y1 - y0) * ph

    pts = [(int(r["decade"][:4]) + 4.5, float(r["annual_mean"]), r["decade"]) for r in res]
    base = sum(t for m, t, _ in pts if 1850 < m < 1900) / 5
    out = svg_open(W, H, "Mean temperature of each decade from 1781 to 2010, with the 1851-1900 average for reference")
    out.append(text(30, 32, "Mean temperature of each decade, 1781–2010", 16, INK, weight=600))
    out.append(text(30, 54, "Average of the twelve monthly means; one point per decade, drawn at its middle year.", 13))
    for v in (5.5, 6.0, 6.5, 7.0, 7.5):
        out.append(line(ml, Y(v), ml + pw, Y(v)))
        out.append(text(ml - 8, Y(v) + 4, f"{v:.1f}", 11, anchor="end"))
    out.append(text(ml - 8, mt - 14, "°C", 11, anchor="end"))
    out.append(line(ml, mt + ph, ml + pw, mt + ph, AXIS))
    for v in range(1800, 2001, 50):
        out.append(line(X(v), mt + ph, X(v), mt + ph + 5, AXIS))
        out.append(text(X(v), mt + ph + 20, v, 11, anchor="middle"))
    out.append(line(ml, Y(base), ml + pw, Y(base), INK2, 1.5, ' stroke-dasharray="5 4"'))
    out.append(text(ml + pw + 10, Y(base) + 4, f"1851–1900 average, {base:.2f} °C", 12, INK2))
    poly = " ".join(f"{X(m):.1f},{Y(t):.1f}" for m, t, _ in pts)
    out.append(f'<polyline points="{poly}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/>')
    for m, t, d in pts:
        out.append(f'<circle cx="{X(m):.1f}" cy="{Y(t):.1f}" r="4.5" fill="{BLUE}" stroke="{SURFACE}" stroke-width="2">'
                   f'<title>{dash(d)}: {t:.2f} °C</title></circle>')
    last = pts[-1]
    out.append(text(X(last[0]) + 12, Y(last[1]) + 4, f"2001–2010: {last[1]:.2f} °C", 12, INK, weight=600))
    out.append(text(X(last[0]) + 12, Y(last[1]) + 20, f"{last[1] - base:+.2f} °C on 1851–1900", 12, INK2))
    early = pts[1:3]
    ex, ey = (X(early[0][0]) + X(early[1][0])) / 2, Y(max(e[1] for e in early))
    out.append(text(ex, ey - 14, "1791–1810: about 6.9 °C", 12, INK, anchor="middle"))
    save(out, path)


# ----------------------------------------------------------------------------- figure 2
def months_svg(months, eig, path):
    W, H = 960, 400
    mt, ph, pw, gap, ml = 132, 210, 400, 70, 60
    out = svg_open(W, H, "Correlation of each month with the first two principal components")
    out.append(text(30, 32, "What the first two principal components measure", 16, INK, weight=600))
    out.append(text(30, 54, "Correlation of each month with the component. PCA of the 23 decades × 12 months, every month standardised.", 13))
    notes = [("All twelve months are positive: a high score means a warm decade.", "dim1"),
             ("Winter months on one side, summer months on the other.", "dim2")]
    for p, (note, key) in enumerate(notes):
        px = ml + p * (pw + gap)
        pct = float(eig[p]["percent"])
        out.append(text(px, 92, f"Dim {p + 1} · {pct:.1f} % of the variance", 13, INK, weight=600))
        out.append(text(px, 110, note, 12))

        def Y(v):
            return mt + (1 - v) / 2 * ph

        for v in (-1, -0.5, 0.5, 1):
            out.append(line(px, Y(v), px + pw, Y(v)))
            out.append(text(px - 8, Y(v) + 4, f"{v:+.1f}".replace("+1.0", "1.0").replace("-1.0", "−1.0").replace("-0.5", "−0.5"), 11, anchor="end"))
        out.append(text(px - 8, Y(0) + 4, "0", 11, anchor="end"))
        slot = pw / 12
        vals = {r["month"]: float(r[key]) for r in months}
        for i, m in enumerate(MONTHS):
            x = px + i * slot + slot * 0.2
            out.append(bar(x, Y(0), Y(vals[m]), slot * 0.6, BLUE, f"{LABEL[m]}: {vals[m]:+.2f}"))
            out.append(text(px + (i + 0.5) * slot, mt + ph + 20, LABEL[m], 11, anchor="middle"))
        out.append(line(px, Y(0), px + pw, Y(0), AXIS))
        hi = max(vals, key=vals.get)
        lo = min(vals, key=vals.get)
        for m in (hi, lo):
            i = MONTHS.index(m)
            v = vals[m]
            y = Y(v) - 7 if v >= 0 else Y(v) + 16
            out.append(text(px + (i + 0.5) * slot, y, f"{v:+.2f}".replace("-", "−"), 11, INK, anchor="middle"))
    save(out, path)


# ----------------------------------------------------------------------------- figure 3
def heatmap_svg(anoms, res, path):
    cw, ch, g = 38, 16, 2
    x0, y0 = 104, 128
    yx = x0 + 12 * (cw + g) + 14                  # the "Year" column
    W = 960
    H = y0 + 23 * (ch + g) + 46
    out = svg_open(W, H, "Heatmap of how much warmer or colder each month of each decade was than its 1781-2010 average")
    out.append(text(30, 32, "Each decade's months compared with their 1781–2010 average", 16, INK, weight=600))
    out.append(text(30, 54, "Red: warmer than usual for that month; blue: colder. The seasonal cycle is taken out, so decades can be compared.", 13))
    for j, m in enumerate(MONTHS):
        out.append(text(x0 + j * (cw + g) + cw / 2, y0 - 10, LABEL[m], 11, anchor="middle"))
    out.append(text(yx + cw / 2, y0 - 10, "Year", 11, INK, anchor="middle", weight=600))
    annual = {r["decade"]: float(r["anomaly"]) for r in res}
    for i, r in enumerate(anoms):
        y = y0 + i * (ch + g)
        out.append(text(x0 - 10, y + ch - 4, dash(r["decade"]), 11, anchor="end"))
        for j, m in enumerate(MONTHS):
            v = float(r[m])
            out.append(f'<rect x="{x0 + j * (cw + g)}" y="{y}" width="{cw}" height="{ch}" fill="{diverging(v)}">'
                       f'<title>{dash(r["decade"])} {LABEL[m]}: {v:+.2f} °C</title></rect>')
        v = annual[r["decade"]]
        out.append(f'<rect x="{yx}" y="{y}" width="{cw}" height="{ch}" fill="{diverging(v)}">'
                   f'<title>{dash(r["decade"])} whole year: {v:+.2f} °C</title></rect>')
    # colour key
    kx, ky, kh = yx + cw + 70, y0, 230
    stops = "".join(f'<stop offset="{k / 20:.2f}" stop-color="{diverging(SPAN - k * SPAN / 10)}"/>' for k in range(21))
    out.append(f'<defs><linearGradient id="key" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient></defs>')
    out.append(text(kx, ky - 10, "°C from the month's average", 11, INK2))
    out.append(f'<rect x="{kx}" y="{ky}" width="16" height="{kh}" fill="url(#key)"/>')
    for v in (2, 1, 0, -1, -2):
        y = ky + (SPAN - v) / (2 * SPAN) * kh
        out.append(line(kx + 16, y, kx + 21, y, AXIS))
        out.append(text(kx + 26, y + 4, f"{v:+d}".replace("+0", "0").replace("-", "−"), 11, anchor="start"))
    out.append(text(kx, ky + kh + 26, "Values beyond ±2.5 °C would", 11))
    out.append(text(kx, ky + kh + 41, "take the end colours; the", 11))
    out.append(text(kx, ky + kh + 56, f"largest here is {max(abs(float(r[m])) for r in anoms for m in MONTHS):.2f} °C.", 11))
    out.append(text(kx, ky + kh + 84, "“Year” is the decade's mean", 11))
    out.append(text(kx, ky + kh + 99, "minus the 230-year mean.", 11))
    save(out, path)


# ----------------------------------------------------------------------------- figure 4
def clusters_svg(res, path):
    rows = [("In the deck", None, None),
            ("Story on the results slide", "slide 37: pre-1950, 1950–1990, post-1990", "story_slide37"),
            ("Dendrogram", "slide 35 · complete linkage · year included", "deck_dendrogram"),
            ("Colours on the decade map", "slide 33 · k-means, one start · year included", "deck_pca_plot"),
            ("Cluster plot", "slide 34 · k-means · year included", "deck_cluster_plot"),
            ("Re-run on the twelve months only", None, None),
            ("Complete linkage", "same method as the deck's dendrogram", "complete_months"),
            ("Ward linkage", "the method on the deck's method slide", "ward_months"),
            ("k-means", "best of 50 random starts", "kmeans_months")]
    cx, pitch, cell_w, cell_h = 330, 26, 24, 24
    W = 960
    y = 116
    out = svg_open(W, 10, "")  # height patched below
    out.append(text(30, 32, "Which decades land in the warm group? Seven ways of splitting the decades into three", 16, INK, weight=600))
    out.append(text(30, 54, "Each row splits the 23 decades into three groups, coloured by the group's mean temperature.", 13))
    lx = 30
    for name, label in (("cool", "coolest group"), ("middle", "middle group"), ("warm", "warmest group")):
        out.append(f'<rect x="{lx}" y="70" width="14" height="14" rx="2" fill="{GROUP[name]}"/>')
        out.append(text(lx + 20, 81, label, 12, INK))
        lx += 130
    for name, sub, key in rows:
        if key is None:
            y += 14
            out.append(text(30, y + 12, name, 13, INK, weight=600))
            out.append(line(30, y + 20, cx + 23 * pitch - 2, y + 20, GRID))
            y += 30
            continue
        out.append(text(30, y + 10, name, 12, INK))
        out.append(text(30, y + 24, sub, 11))
        for i, r in enumerate(res):
            out.append(f'<rect x="{cx + i * pitch}" y="{y}" width="{cell_w}" height="{cell_h}" rx="2" fill="{GROUP[r[key]]}">'
                       f'<title>{dash(r["decade"])}: {r[key]} group</title></rect>')
        y += cell_h + 12
    always = [i for i, r in enumerate(res) if all(r[k] == "warm" for k in ("complete_months", "ward_months", "kmeans_months"))]
    for i, r in enumerate(res):
        bold = i in always
        out.append(text(cx + i * pitch + cell_w / 2 + 4, y + 2, r["decade"][:4], 10, INK if bold else INK2, anchor="end",
                        weight=600 if bold else None, extra=f' transform="rotate(-60 {cx + i * pitch + cell_w / 2 + 4:.1f} {y + 2:.1f})"'))
    y += 44
    for i in always:
        x = cx + i * pitch + cell_w / 2
        out.append(f'<path d="M{x - 5:.1f},{y + 6:.1f} L{x + 5:.1f},{y + 6:.1f} L{x:.1f},{y - 2:.1f} Z" fill="{INK}"/>')
    out.append(text(30, y + 6, "▲ warm in all three re-runs (first year of each decade shown)", 11))
    H = y + 26
    out[0] = out[0].replace('viewBox="0 0 960 10"', f'viewBox="0 0 960 {H}"')
    out[2] = f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>'
    out[1] = "<title>The decades placed in the coolest, middle and warmest group by the story on the results slide, three clusterings in the deck and three re-runs without the year</title>"
    save(out, path)


def main():
    os.makedirs("figures", exist_ok=True)
    res = read("data/decade_results.csv")
    decade_svg(res, "figures/decade_temperature.svg")
    months_svg(read("data/pca_months.csv"), read("data/pca_eigenvalues.csv"), "figures/pca_months.svg")
    heatmap_svg(read("data/decade_anomalies.csv"), res, "figures/anomaly_heatmap.svg")
    clusters_svg(res, "figures/cluster_comparison.svg")
    print("diverging poles:", COLD, MID, WARM, "| group colours:", GROUP)


if __name__ == "__main__":
    main()
