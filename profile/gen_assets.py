"""Static profile SVGs: section titles, about card and footer. Run: python profile/gen_assets.py"""
import os

from theme import (ACCENT, ACCENT2, BORDER, DIM, GREEN, MONO, MUTED, PANEL, PANEL2, SANS, TEXT, W,
                   chips, esc, panel, svg, text, write)

OUT = os.path.dirname(os.path.abspath(__file__))
CURSOR = '<animate attributeName="opacity" values="1;1;0;0" dur="1.1s" repeatCount="indefinite"/>'


def title(spec, label, ms):
    h = 46
    body = (
        panel(W, h, rx=10)
        + f'<rect x="16" y="12" width="52" height="22" rx="5" fill="{GREEN}"/>'
        + text(42, 27.5, "PASS", 12.5, "#062b1d", MONO, 800, "middle", 'letter-spacing="1"')
        + f'<text x="82" y="28.5" font-family="{MONO}" font-size="14"><tspan fill="{DIM}">profile/</tspan>'
        f'<tspan fill="{TEXT}" font-weight="700">{esc(spec)}</tspan><tspan fill="{DIM}">  ›  </tspan>'
        f'<tspan fill="{MUTED}">{esc(label)}</tspan></text>'
        + f'<text x="{W - 20}" y="28.5" text-anchor="end" font-family="{MONO}" font-size="12.5">'
        f'<tspan fill="{GREEN}">✓ passed</tspan><tspan fill="{DIM}">  {esc(ms)}</tspan></text>'
    )
    return svg(W, h, body, f"PASS {spec}: {label}")


def about():
    h = 336
    lines = [
        ("I'm a ", "full stack developer", " from São Paulo. I build web, mobile and desktop"),
        ("products, from the database to the interface.", "", ""),
        ("I started my career in software quality, so I'm also a ", "QA Engineer", ":"),
        ("I write the features and the tests that keep them working. Lately, I've been", "", ""),
        ("bringing ", "AI", " into real products with LLMs, RAG and agents."),
    ]
    body = [panel(W, h)]
    # corner marks
    for (x, y, dx, dy) in [(14, 14, 1, 1), (W - 14, 14, -1, 1), (14, h - 14, 1, -1), (W - 14, h - 14, -1, -1)]:
        body.append(f'<path d="M{x} {y + 12 * dy} V{y} H{x + 12 * dx}" fill="none" stroke="{DIM}" stroke-width="1.5"/>')
    y = 52
    for i, (a, b, c) in enumerate(lines):
        if i == 2:
            y += 12
        body.append(
            f'<text x="40" y="{y}" font-family="{SANS}" font-size="17" fill="{MUTED}">{esc(a)}'
            f'<tspan fill="{TEXT}" font-weight="700">{esc(b)}</tspan>{esc(c)}</text>'
        )
        y += 27
    body.append(f'<line x1="40" y1="{y}" x2="{W - 40}" y2="{y}" stroke="{BORDER}"/>')
    facts = [("LOCATION", "São Paulo, Brazil"), ("EDUCATION", "Computer Science · PUC-SP"),
             ("STUDYING", "Post Tech AI · FIAP"), ("PORTFOLIO", "joaomarcos.tech")]
    fx = 40
    col = (W - 80) / 4
    for k, v in facts:
        body.append(text(fx, y + 32, k, 10.5, ACCENT, MONO, 700, extra='letter-spacing="1.5"'))
        body.append(text(fx, y + 54, v, 13.5, TEXT, SANS, 600))
        fx += col
    body.append(chips(40, y + 82, ["FULL STACK", "QA ENGINEER", "APPLIED AI"], size=11.5))
    return svg(W, h, "".join(body), "About João Marcos")


def footer():
    h = 160
    rows = [("Tests:", [("5 passed", GREEN), (", 5 total", TEXT)]),
            ("Projects:", [("6 shipped", ACCENT), (", more on the way", TEXT)]),
            ("Time:", [("since 2022", TEXT)])]
    body = []
    y = 34
    for k, parts in rows:
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        body.append(f'<text x="{W / 2 - 150}" y="{y}" font-family="{MONO}" font-size="13.5">'
                    f'<tspan fill="{MUTED}" font-weight="700">{esc(k):<10}</tspan></text>')
        body.append(f'<text x="{W / 2 - 50}" y="{y}" font-family="{MONO}" font-size="13.5">{spans}</text>')
        y += 22
    body.append(f'<text x="{W / 2 - 150}" y="{y + 8}" font-family="{MONO}" font-size="13.5">'
                f'<tspan fill="{GREEN}">✓ all tests passed</tspan><tspan fill="{DIM}"> · thanks for visiting</tspan></text>')
    body.append(f'<rect x="{W / 2 + 182}" y="{y - 5}" width="8" height="16" fill="{ACCENT}">{CURSOR}</rect>')
    waves = (
        f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT2}"/>'
        f'<stop offset="1" stop-color="{ACCENT}"/></linearGradient></defs>'
        + f'<path fill="url(#g)" fill-opacity=".16"><animate attributeName="d" dur="9s" repeatCount="indefinite" values="'
        "M0 132 C 220 100, 440 160, 660 122 S 880 110, 880 118 V160 H0Z;"
        "M0 122 C 220 152, 440 105, 660 140 S 880 128, 880 132 V160 H0Z;"
        "M0 132 C 220 100, 440 160, 660 122 S 880 110, 880 118 V160 H0Z\"/></path>"
        + f'<path fill="url(#g)" fill-opacity=".42"><animate attributeName="d" dur="7s" repeatCount="indefinite" values="'
        "M0 145 C 200 130, 420 160, 640 140 S 880 136, 880 140 V160 H0Z;"
        "M0 140 C 200 156, 420 133, 640 150 S 880 146, 880 148 V160 H0Z;"
        "M0 145 C 200 130, 420 160, 640 140 S 880 136, 880 140 V160 H0Z\"/></path>"
    )
    return svg(W, h, waves + "".join(body), "Tests: 5 passed. All tests passed, thanks for visiting")


if __name__ == "__main__":
    for name, (spec, label, ms) in {
        "title-about": ("about.spec.ts", "who I am", "12ms"),
        "title-activity": ("github.spec.ts", "activity", "48ms"),
        "title-stack": ("stack.spec.ts", "tools I use", "21ms"),
        "title-projects": ("projects.spec.ts", "selected work", "96ms"),
        "title-contact": ("contact.spec.ts", "let's talk", "8ms"),
    }.items():
        write(os.path.join(OUT, f"{name}.svg"), title(spec, label, ms))
    write(os.path.join(OUT, "footer.svg"), footer())
    print("static assets ok")
