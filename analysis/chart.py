# SPDX-License-Identifier: Apache-2.0
"""Generate the standalone read-budget comparison from the normalized results."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PANELS = {
    "EE": (
        "Both in E",
        "New region and years",
        "On this weighting the historical choice first improves on local reads at seven. Equal target-site weighting reverses its nine-read advantage.",
    ),
    "WW": (
        "Both in W",
        "Later years in the original region",
        "The historical choice takes two more reads to show an advantage than the hindsight benchmark. Some sites also appear in calibration.",
    ),
    "EW": (
        "Across E and W",
        "One site in each region",
        "The historical choice never improves on the local mean in this range. Hindsight first identifies an improvement at eleven reads.",
    ),
}
INTRO = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Where does reading a second site help?</title>
<style>
* {box-sizing:border-box}
body {margin:0 auto;max-width:54rem;padding:2rem 1.2rem 3rem;background:#fbfaf7;color:#132f39;font:1rem/1.52 system-ui,sans-serif}
p {max-width:72ch;margin:.55rem 0 .9rem}
h1,h2 {font-family:Georgia,serif;line-height:1.14;font-weight:500;letter-spacing:-.022em;margin:.42rem 0 .75rem}
h1 {font-size:clamp(2.1rem,5.3vw,3.35rem)}
h2 {font-size:clamp(1.45rem,3.3vw,2rem)}
.eyebrow {font:.775rem/1.4 system-ui;letter-spacing:.12em;text-transform:uppercase;font-weight:680;color:#086759}
fieldset {border:0;margin:1.5rem 0 0;padding:0;min-width:0}
legend {font-weight:650;margin:0 0 .38rem;padding:0}
input {width:1px; height:1px; position:absolute;opacity:0}
label {display:inline-block;cursor:pointer;border:1px solid #9ba9a9;border-radius:2rem;padding:.35rem .95rem;margin:.1rem .32rem .35rem 0;font-weight:560}
input:checked+label {background:#163d47;color:white;border-color:#163d47}
input:focus-visible+label {outline:3px solid #b64a02;outline-offset:2px}
section {display:none;margin-top:.95rem}
#EE:checked~#viewEE,#EW:checked~#viewEW,#WW:checked~#viewWW {display:block}
svg {display:block;width:100%;margin:.35rem auto .35rem}
svg text {font-size:15px;fill:#203f45;text-anchor:middle;font-variant-numeric:tabular-nums}
.key {display:flex;gap:.35rem 1.25rem;flex-wrap:wrap}
.key span {display:flex;align-items:center;gap:.48rem;font-size:.9rem}
.key span:before {display:block;content:'';width:2rem;border-top:4px solid #006359}
.key span+span:before {border-top:3px dashed #a04113}
details {margin:1rem 0}
summary {text-decoration:underline;cursor:pointer;color:#006359;font-weight:580}
table {border-collapse:collapse;line-height:1.45;font-variant-numeric:tabular-nums;width:100%;margin-top:.6rem;font-size:clamp(.75rem,2.65vw,.95rem)}
th,td {text-align:right;padding:.32rem .24rem;border-bottom:1px solid #dce3e0}
th:first-child{text-align:left}
tr.original {background:#dcece6}
footer {border-top:1px solid #cad5d0;padding-top:.65rem;margin-top:1.25rem;font-size:.88rem;color:#40565b}
a {color:#065c51}
@media (max-width:480px){body{padding:1.3rem .9rem} label {font-size:.83rem;padding:.35rem .52rem;margin-right:.1rem} svg text{font-size:23px}}
@media print {body{background:white} label,legend,input{display:none}section{display:block;break-inside:avoid}}
</style>
</head><body><main>
<div class="eyebrow">North American soybean trials · published means</div>
<h1>Where does reading a second site help?</h1>
<p>Hide one value after harvest. Compare the same number of reads against spending every read at that site. Positive values mean less squared error. The historical rule uses western pairs from 1989–2004. The hindsight benchmark uses each test panel's outcomes to choose the best fixed linear allocation in the study.</p>
<fieldset><legend>Choose a site pair in the later period</legend>
"""


def pct(v):
    return 100 * (1 - float(v))


def show(v):
    return "0.00%" if v == 0 else f"{v:+.2f}%".replace("-", "−")


def chart(region, rows):
    def x(k):
        return 62 + 52 * (k - 3)

    def y(v):
        return 182 - 32 * v

    def path(key):
        points = " ".join(f"{x(int(r['k']))},{y(pct(r[key])):.3f}" for r in rows)
        return f'points="{points}"'

    _, heading, caption = PANELS[region]
    xml = [
        f'<section id="view{region}"><h2>{heading}</h2><p>{caption}</p>',
        '<div class="key"><span>Historical decision</span><span>Best in hindsight</span></div>',
        f'<svg viewBox="0 0 712 381" role="img" aria-labelledby="title{region} description{region}">',
        f'<title id="title{region}">Percent reduction in mean squared error by reads. {heading}.</title>',
        f'<desc id="description{region}">{caption} A data table follows.</desc>',
    ]
    for v in (5, 4, 3, 2, 1, 0, -1, -2, -3, -4):
        mark = "#6b8183" if v == 0 else "#dde3df"
        label = f"{v:+d}%" if v else "0%"
        xml.append(f'<line x1="56" x2="692" y1="{y(v)}" y2="{y(v)}" stroke="{mark}"/>')
        xml.append(f'<text x="25" y="{y(v) + 6}">{label.replace("-", "−")}</text>')
    xml.append(
        f'<polyline {path("policy_ratio")} fill="none" stroke="#006359" stroke-width="4" stroke-linejoin="round"/>'
    )
    xml.append(
        f'<polyline {path("oracle_ratio")} fill="none" stroke="#a04113" stroke-width="3" stroke-linejoin="round" stroke-dasharray="8 6"/>'
    )
    table = []
    for r in rows:
        k = int(r["k"])
        gains = [pct(r[col]) for col in ("policy_ratio", "oracle_ratio", "mixed_ratio")]
        original = k in (3, 5, 9, 15)
        of = "original" if original else "added"
        bold = "bold" if original else "normal"
        radius = 5.5 if original else 3
        xml.append(f'<text x="{x(k)}" y="338" font-weight="{bold}">{k}</text>')
        xml.append(
            f'<circle cx="{x(k)}" cy="{y(gains[0]):.3f}" r="{radius}" fill="#006359"><title>{k} reads, historical decision {show(gains[0])}</title></circle>'
        )
        m = int(r["prior_remote_peers"])
        local, donor = (k - m - 1, m + 1) if m else (k, 0)
        values = "".join(f"<td>{show(g)}</td>" for g in gains)
        table.append(
            f'<tr class="{of}"><th scope="row">{k}</th><td>{local} + {donor}</td>{values}</tr>'
        )
    xml.append('<text x="370" y="371">Published means read</text></svg>')
    xml.append("<details><summary>View the values and the cost of forcing a mixed plan</summary>")
    xml.append(
        "<table><thead><tr><th>Reads</th><th>Local +<br>donor</th><th>Historical<br>choice</th><th>Best in<br>hindsight</th><th>Forced<br>mix</th></tr></thead><tbody>"
    )
    xml.extend(table)
    xml.append(
        "</tbody></table><p>Counts describe the historical decision. The last column forces its best historical mixed candidate even where the rule would choose local reads only.</p></details></section>"
    )
    return "\n".join(xml)


def render():
    with (ROOT / "frontier.csv").open() as f:
        rows = list(csv.DictReader(f))
    parts = [INTRO]
    for region, (name, _, _) in PANELS.items():
        default = " checked" if region == "EE" else ""
        parts.append(
            f'<input type="radio" name="pair" id="{region}"{default}><label for="{region}">{name}</label>'
        )
    for region in PANELS:
        sub = [r for r in rows if r["region"] == region]
        assert [int(r["k"]) for r in sub] == list(range(3, 16))
        assert all(-4 <= pct(r[key]) <= 5 for r in sub for key in ("policy_ratio", "oracle_ratio"))
        parts.append(chart(region, sub))
    parts.append("""</fieldset>
<p>Large dots mark the four planned budgets. The other counts were explored later. Each year has equal weight, then each eligible trial sheet and site pair. Both target directions have equal probability.</p>
<p>E covers five of the twelve administrative units. W covers the seven other represented states. The later period starts in 2005. E–E pairs first qualify in 2006. This is a table reconstruction exercise. No future yield, production cost or natural missingness is estimated.</p>
</main><footer>Ran Baixin with OpenAI Codex (GPT-6) · CC BY 4.0<br>Computed from SoyURT 1.0.0 by Krause and Beavis. See <a href="SOURCES.md">source notes</a>, <a href="FINDINGS.md">the analysis</a> and <a href="frontier.csv">the full table</a>.</footer>
</body></html>""")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    print(render(), end="")
