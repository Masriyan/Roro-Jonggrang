#!/usr/bin/env python3
"""Draw assets/banner.svg: 1,000 small temples, 999 built and one left open."""
from pathlib import Path

COLS, ROWS, STEP_X, STEP_Y = 50, 20, 14, 15
X0, Y0 = 546, 34
temple = "M0 11V8h1V6h1V4h1V2h1V0h1v2h1v2h1v2h1v2h1v3z"
marks = []
for i in range(COLS * ROWS):
    x, y = X0 + (i % COLS) * STEP_X, Y0 + (i // COLS) * STEP_Y
    last = i == COLS * ROWS - 1
    marks.append(f'<use href="#{"open" if last else "t"}" x="{x}" y="{y}"/>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 360" role="img" aria-labelledby="t1 t2">
<title id="t1">Roro Jonggrang</title>
<desc id="t2">One thousand small temples in a grid. 999 are built and the last one is only an outline.</desc>
<defs><path id="t" d="{temple}" fill="#b9a58a"/><path id="open" d="{temple}" fill="none" stroke="#ff8a4c" stroke-width="1.4"/></defs>
<rect width="1280" height="360" fill="#1d2421"/>
{"".join(marks)}
<g fill="#f3ede2" font-family="Georgia, 'Times New Roman', serif">
<text x="48" y="138" font-size="58">Roro Jonggrang</text>
<text x="50" y="190" font-size="25" fill="#cfc4b2">999 is not 1,000.</text>
</g>
<g fill="#cfc4b2" font-family="Verdana, 'DejaVu Sans', sans-serif" font-size="17">
<text x="50" y="268">QA, QC, audit and security review</text>
<text x="50" y="294">skills for AI coding agents</text>
</g>
</svg>
'''
out = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
out.write_text(svg, encoding="utf-8")
print(f"wrote {out.name}: {len(marks)} temples")
