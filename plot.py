"""A stand-alone SVG figure for the change in category shares in Table A1."""

from html import escape


def draw_shifts(composition):
    x0, scale = 595, 100
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 626" '
        'width="980" height="626" role="img" aria-labelledby="title desc">',
        '<title id="title">Changes in the share of each category</title>',
        '<desc id="desc">Current share minus earlier share in percentage points. '
        'Both panels use the same scale. Total variation uses unrounded shares.</desc>',
        '<rect width="980" height="626" fill="#fff"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#173547">',
    ]

    def text(x, y, label, size=16, weight=400, anchor="start", color="#173547"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'text-anchor="{anchor}" fill="{color}">{escape(label)}</text>')

    def line(x, y, x2, y2, color):
        parts.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}"/>')

    text(30, 40, "Changes in category shares", 27, 700)
    text(30, 69, "Current display minus earlier display, in percentage points", 17)
    for i in range(-3, 4):
        x = x0 + scale * i
        text(x, 103, f"{i:+d}" if i else "0", 15, anchor="middle", color="#4A6576")
    line(30, 114, 950, 114, "#B8CBD2")

    y = 145
    for name, title in (("region", "Sampling region"), ("host", "Host or source")):
        panel = composition[name]
        rows = panel["change_pp"]
        text(30, y, title, 19, 700)
        text(950, y, f'Total variation  {panel["tv_pct"]:.2f}%', 17, 700, "end")
        for i in range(-3, 4):
            x = x0 + scale * i
            line(x, y + 12, x, y + 32 * len(rows) + 13,
                 "#94AAB1" if i == 0 else "#E0E9ED")
        for label, value in rows.items():
            y += 32
            text(30, y + 5, label)
            color = "#006C68" if value >= 0 else "#9E442B"
            end = x0 + scale * value
            parts.append(f'<rect x="{min(x0, end):.3f}" y="{y-7}" '
                         f'width="{abs(end-x0):.3f}" height="14" fill="{color}"/>')
            number = f"{value:+.2f}" if abs(value) >= .01 else "<0.01"
            text(950, y + 5, number, 16, 700, "end", color)
        y += 52

    line(30, 577, 950, 577, "#B8CBD2")
    text(30, 606, "Table A1   /   Bars show percentage-point changes. Values under 0.01 are shown in absolute terms.",
         15, color="#4A6576")
    return "\n".join(parts + ["</g>", "</svg>", ""])
