"""Palette and helpers shared by the profile SVG generators (matches joaomarcos.tech)."""
from html import escape

BG = "#09090b"
PANEL = "#0f0f12"
PANEL2 = "#141418"
BORDER = "#27272a"
TEXT = "#ededef"
MUTED = "#a1a1aa"
DIM = "#71717a"
ACCENT = "#00bfff"
ACCENT2 = "#0077b6"
GREEN = "#34d399"

SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"
W = 880


def esc(s) -> str:
    return escape(str(s), quote=True)


def svg(w, h, body, title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"<title>{esc(title)}</title>\n{body}\n</svg>\n"
    )


def text(x, y, s, size=16, fill=TEXT, font=SANS, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def panel(w, h, x=0.5, y=0.5, rx=14):
    return f'<rect x="{x}" y="{y}" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{PANEL}" stroke="{BORDER}"/>'


def chip(x, y, label, color=ACCENT, size=12):
    w = int(len(label) * size * 0.62) + 22
    body = (
        f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{color}" fill-opacity=".10" '
        f'stroke="{color}" stroke-opacity=".45"/>'
        + text(x + w / 2, y + 17.5, label, size, color, MONO, 600, "middle")
    )
    return body, w


def chips(x, y, labels, color=ACCENT, gap=8, size=12):
    out = []
    for lab in labels:
        b, w = chip(x, y, lab, color, size)
        out.append(b)
        x += w + gap
    return "".join(out)


def write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
