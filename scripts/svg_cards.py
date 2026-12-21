"""SVG generators for the profile README (banner, stats strip, project cards)."""
from xml.sax.saxutils import escape

LANG = {"C": "#555555", "Rust": "#dea584", "Python": "#3572A5", "JavaScript": "#f1e05a",
        "TypeScript": "#3178c6", "HTML": "#e34c26", "Shell": "#89e051"}
FONT = "font-family=\"'Segoe UI',Ubuntu,'DejaVu Sans',sans-serif\""


def wrap(text, width=46, lines=2):
    words, out, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1] + "…"
    return out


def card(name, desc, lang, stars, accent):
    lines = wrap(desc)
    desc_svg = "".join(f'<tspan x="24" dy="{0 if i == 0 else 20}">{escape(l)}</tspan>' for i, l in enumerate(lines))
    lang_svg = ""
    if lang:
        lang_svg = (f'<circle cx="30" cy="124" r="6" fill="{LANG.get(lang, "#8b949e")}"/>'
                    f'<text x="42" y="129" class="meta">{escape(lang)}</text>')
    star_svg = (f'<text x="376" y="129" class="meta" text-anchor="end">★ {stars}</text>' if stars else "")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="150" viewBox="0 0 400 150">
<style>
.t{{font:700 19px {FONT[13:-1]};fill:#e6edf3}}
.d{{font:400 13.5px {FONT[13:-1]};fill:#9da7b3}}
.meta{{font:500 13px {FONT[13:-1]};fill:#c9d1d9}}
.card{{animation:rise .6s ease-out both}}
@keyframes rise{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
</style>
<g class="card">
<rect x="1" y="1" width="398" height="148" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
<rect x="1" y="1" width="6" height="148" rx="3" fill="{accent}"/>
<text x="24" y="38" class="t">{escape(name)}</text>
<text x="24" y="68" class="d">{desc_svg}</text>
{lang_svg}{star_svg}
</g>
</svg>'''


def stats(projects, stars, languages, releases):
    items = [("◉", projects, "experiments"), ("★", stars, "stars"),
             ("&lt;/&gt;", languages, "languages"), ("▲", releases, "releases")]
    cells = []
    for i, (icon, value, label) in enumerate(items):
        x = 125 + i * 250
        cells.append(f'<g class="c" style="animation-delay:{i * 0.15}s">'
                     f'<text x="{x}" y="58" class="v" text-anchor="middle">{icon} {value}</text>'
                     f'<text x="{x}" y="86" class="l" text-anchor="middle">{label}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="110" viewBox="0 0 1000 110">
<style>
.v{{font:800 30px {FONT[13:-1]};fill:#e6edf3}}
.l{{font:500 14px {FONT[13:-1]};fill:#8b949e;letter-spacing:2px;text-transform:uppercase}}
.c{{animation:pop .7s ease-out both}}
@keyframes pop{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
</style>
<rect x="1" y="1" width="998" height="108" rx="16" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
{"".join(cells)}
</svg>'''
