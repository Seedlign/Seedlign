"""shared pieces for the profile's SVGs: the SEED palette, the site's fonts embedded as data URIs
(an SVG shown through <img> can't load outside fonts) and the frame drawing every box uses.
stdlib only, so the metrics workflow can import it without installing anything"""
import base64
import pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent

THEMES = {
    "light": dict(bg="#E9E7E0", well="#E1DED6", ink="#0F0F0E", line="#C9C6BD", frame="#B5B2A9",
                  dim="#5C5B56", ter="#8C8B85", acc="#4E7A12"),
    "dark": dict(bg="#0A0A0A", well="#111110", ink="#EDEDE6", line="#2A2A27", frame="#3A3A37",
                 dim="#8C8B85", ter="#5C5B56", acc="#B8E63C"),
}

FONTS = {  # css family -> (file, weight)
    "smooch": ("Smooch Sans", "smooch-800.woff", 800),
    "outfit": ("Outfit", "outfit-400.woff", 400),
    "outfit5": ("Outfit", "outfit-500.woff", 500),
    "mono": ("Ubuntu Mono", "mono-400.woff", 400),
    "mono7": ("Ubuntu Mono", "mono-700.woff", 700),
}

# Ubuntu Mono's advance is half an em, which is all the measuring mono text needs
MONO_EM = 0.5


def font_css(*keys):
    out = []
    for k in keys:
        fam, file, w = FONTS[k]
        data = base64.b64encode((HERE / "fonts" / file).read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff;base64,{data}) format('woff')}}")
    return "".join(out)


def esc(s):
    return escape(str(s))


def mono_w(text, size):
    return len(text) * size * MONO_EM


def wrap_mono(text, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        nxt = (cur + " " + w).strip()
        if mono_w(nxt, size) <= width:
            cur = nxt
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def box(t, x, y, w, h, title_left="", title_right="", foot_left="", foot_right="", marks=True):
    """the site's README frame: a hairline box with labels set into the top and bottom borders"""
    s = [f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" fill="{t["well"]}" stroke="{t["frame"]}"/>']

    def label(text, lx, ly, anchor, fill, cls="lb"):
        if not text:
            return
        tw = mono_w(text, 11) + 12
        rx = lx - 6 if anchor == "start" else lx - tw + 6
        s.append(f'<rect x="{rx}" y="{ly-8}" width="{tw}" height="14" fill="{t["well"]}"/>')
        s.append(f'<text x="{lx}" y="{ly+3.5}" text-anchor="{anchor}" class="{cls}" fill="{fill}">{text}</text>')

    label(title_left, x + 18, y, "start", t["acc"])
    label(title_right, x + w - 18, y, "end", t["dim"])
    label(foot_left, x + 18, y + h, "start", t["dim"])
    label(foot_right, x + w - 18, y + h, "end", t["ink"], "lbb")
    if marks:
        for mx, my in ((x - 4, y - 4), (x + w - 4, y - 4), (x - 4, y + h + 6), (x + w - 4, y + h + 6)):
            s.append(f'<text x="{mx}" y="{my}" class="mk" fill="{t["acc"]}">+</text>')
    return "".join(s)


BASE_CSS = (".lb{font:400 11px 'Ubuntu Mono',monospace;letter-spacing:.06em}"
            ".lbb{font:700 11px 'Ubuntu Mono',monospace;letter-spacing:.06em}"
            ".mk{font:400 10px 'Ubuntu Mono',monospace}")


def svg(w, h, t, body, fonts, css="", label="", bg=True):
    back = f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">'
            f'<style>{font_css(*fonts)}{BASE_CSS}{css}</style>{back}{body}</svg>')
