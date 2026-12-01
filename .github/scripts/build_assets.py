"""builds the profile's static SVGs in assets/: the section headers and the featured project cards,
each in a light and a dark version. run by hand after changing the content below
(needs fontTools, for measuring the proportional body font): python .github/scripts/build_assets.py"""
import pathlib
from fontTools.ttLib import TTFont

from seed_svg import THEMES, HERE, box, esc, mono_w, svg, wrap_mono

ASSETS = HERE.parent.parent / "assets"

# ---------- section headers: the site's  ~/projects/ ........ 08  bar, as tall as a markdown heading

HEADERS = {
    "stack": ("01", "~/stack/", "22"),
    "projects": ("02", "~/projects/", "08"),
}


def header(t, num, path, count):
    w, h = 860, 40
    body = (f'<line x1="0" y1=".5" x2="{w}" y2=".5" stroke="{t["line"]}"/>'
            f'<line x1="0" y1="{h-.5}" x2="{w}" y2="{h-.5}" stroke="{t["line"]}"/>'
            f'<rect x="0" y="12" width="3" height="16" fill="{t["acc"]}"/>'
            f'<text x="14" y="25" class="n" fill="{t["acc"]}">{num}</text>'
            f'<text x="42" y="25" class="p" fill="{t["dim"]}">{esc(path)}</text>'
            f'<text x="{w-2}" y="25" text-anchor="end" class="p" fill="{t["dim"]}">{count}</text>')
    css = ".n{font:700 15px 'Ubuntu Mono',monospace}.p{font:400 15px 'Ubuntu Mono',monospace;letter-spacing:.02em}"
    return svg(w, h, t, body, ["mono", "mono7"], css, f"{num} {path}", bg=False)


# ---------- featured project cards, in the shape of the site's README box

CARDS = [
    dict(slug="kitako", num="01", name="KitaKo", when="MAY 2026", tag="RESEARCH",
         sub="UNDERGRADUATE THESIS",
         what="Search the photos on your phone by describing them in English, Filipino or Taglish. SigLIP-2 runs fully on the device, so no photo leaves it.",
         stack=["Flutter", "Dart", "ONNX Runtime", "SigLIP-2", "IVF-PQ"],
         commits=(22, 27), link="GET + REPO"),
    dict(slug="homestead", num="02", name="Homestead", when="NOV 2026", tag="GAME",
         sub="CORE & NETWORK · TEAM OF 6",
         what="A co-op space-mission game for NASA Space Apps 2026. Scavenge parts, build a rocket, fly it as a crew and land to do Mission Control's job.",
         stack=["TypeScript", "Canvas 2D", "PeerJS", "WebRTC", "Web Audio"],
         commits=(81, 181), link="PLAY + REPO"),
    dict(slug="cc-fluidity", num="07", name="cc-fluidity", when="JUN 2026", tag="TOOL",
         sub="SOLO · VS CODE EXTENSION",
         what="Claude Code's 5-hour and 7-day rate limits as two tubes of liquid in VS Code, drawn by a custom fluid renderer from live usage.",
         stack=["TypeScript", "VS Code API", "React", "Canvas"],
         role="solo, released as a .vsix", link="REPO"),
    dict(slug="kislap", num="03", name="Kislap", when="OCT 2026", tag="EDTECH",
         sub="APPBUILDERSPH 2026 · LOCAL AI",
         what="A reading game for Filipino kids in Grades 1 to 3. A speech model in the browser listens as the child reads aloud and checks each word.",
         stack=["TypeScript", "Whisper", "PWA"],
         commits=(56, 210), link="PLAY + REPO"),
]

_outfit = TTFont(HERE / "fonts" / "outfit-400.woff")
_cmap, _hmtx, _upm = _outfit.getBestCmap(), _outfit["hmtx"], _outfit["head"].unitsPerEm


def outfit_w(text, size):
    return sum(_hmtx[_cmap.get(ord(c), _cmap[32])][0] for c in text) * size / _upm


def wrap_outfit(text, size, width):
    lines, cur = [], ""
    for word in text.split():
        nxt = (cur + " " + word).strip()
        if outfit_w(nxt, size) <= width:
            cur = nxt
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def card(t, c):
    W, H, X, Y = 420, 262, 8, 10
    bw, bh = W - 2 * X, H - 2 * Y
    L, R = X + 20, X + bw - 20
    s = [box(t, X, Y, bw, bh, f"{c['num']} :: {c['slug']}", c["when"], f"ricbarrios.dev/projects/{c['slug']}", "[ OPEN ↗ ]")]
    # name, tag chip, subtitle
    s.append(f'<text x="{L}" y="{Y+52}" class="nm" fill="{t["ink"]}">{esc(c["name"])}</text>')
    tag = f"[ {c['tag']} ]"
    s.append(f'<text x="{R}" y="{Y+44}" text-anchor="end" class="tg" fill="{t["acc"]}">{tag}</text>')
    s.append(f'<text x="{L}" y="{Y+72}" class="sb" fill="{t["dim"]}">{esc(c["sub"])}</text>')
    s.append(f'<line x1="{L}" y1="{Y+86}" x2="{R}" y2="{Y+86}" stroke="{t["line"]}" stroke-dasharray="2 3"/>')
    # rows: label ..... value, like the site's README box
    lx, vx, y = L, L + 64, Y + 110

    def lab(name, yy):
        s.append(f'<text x="{lx}" y="{yy}" class="lb" fill="{t["ter"]}">{name} {"." * (8 - len(name))}</text>')

    lab("what", y)
    for i, line in enumerate(wrap_outfit(c["what"], 13, R - vx)[:3]):
        s.append(f'<text x="{vx}" y="{y + i*18}" class="bd" fill="{t["ink"]}">{esc(line)}</text>')
    y += 3 * 18 + 10
    lab("stack", y)
    cx, cy = vx, y
    for item in c["stack"]:
        chip = f"[ {item} ]"
        cw = mono_w(chip, 11)
        if cx + cw > R:
            cx, cy = vx, cy + 17
        s.append(f'<text x="{cx}" y="{cy}" class="ch" fill="{t["dim"]}">{esc(chip)}</text>')
        cx += cw + 8
    y = cy + 26
    lab("role", y)
    if "commits" in c:
        mine, total = c["commits"]
        cells, on = 18, round(18 * mine / total)
        for i in range(cells):
            s.append(f'<rect x="{vx + i*7}" y="{y-9}" width="6" height="10" fill="{t["acc"] if i < on else t["line"]}"/>')
        s.append(f'<text x="{vx + cells*7 + 8}" y="{y}" class="ch" fill="{t["dim"]}">{mine}/{total} commits · {round(100*mine/total)}%</text>')
    else:
        s.append(f'<text x="{vx}" y="{y}" class="ch" fill="{t["dim"]}">{esc(c["role"])}</text>')
    css = (".nm{font:800 30px 'Smooch Sans',sans-serif}.tg{font:700 11px 'Ubuntu Mono',monospace;letter-spacing:.08em}"
           ".sb{font:400 11px 'Ubuntu Mono',monospace;letter-spacing:.1em}.bd{font:400 13px 'Outfit',sans-serif}"
           ".ch{font:400 11px 'Ubuntu Mono',monospace}")
    return svg(W, H, t, "".join(s), ["smooch", "outfit", "mono", "mono7"], css,
               f"{c['name']}: {c['what']}")


# ---------- the rest of the portfolio, as compact boxes in the same frame

MORE = [
    dict(slug="contextify", num="04", name="Contextify", when="JUL 2026", tag="AI",
         what="Retrieves the right reasoning framework for a problem, not documents that look like it."),
    dict(slug="doodle-fight", num="05", name="Doodle Fight", when="AUG 2026", tag="GAME",
         what="A real-time drawing race for 2 to 8 players, judged by a model. Built in one night."),
    dict(slug="cha-tsing", num="06", name="Cha-Tsing", when="MAY 2026", tag="FINANCE",
         what="Budgeting for people who hate spreadsheets: feed your expenses to Chico the monkey."),
    dict(slug="sawa", num="08", name="Sawa", when="MAR 2026", tag="LANGUAGE",
         what="A programming language written in Filipino that compiles to readable Python, with its own IDE."),
]


def mini(t, c):
    W, H, X, Y = 420, 132, 8, 10
    bw, bh = W - 2 * X, H - 2 * Y
    L, R = X + 20, X + bw - 20
    s = [box(t, X, Y, bw, bh, f"{c['num']} :: {c['slug']}", c["when"], "", "[ OPEN ↗ ]")]
    s.append(f'<text x="{L}" y="{Y+44}" class="nm" fill="{t["ink"]}">{esc(c["name"])}</text>')
    s.append(f'<text x="{R}" y="{Y+38}" text-anchor="end" class="tg" fill="{t["acc"]}">[ {c["tag"]} ]</text>')
    for i, line in enumerate(wrap_outfit(c["what"], 13, R - L)[:2]):
        s.append(f'<text x="{L}" y="{Y+70 + i*18}" class="bd" fill="{t["dim"]}">{esc(line)}</text>')
    css = (".nm{font:800 24px 'Smooch Sans',sans-serif}.tg{font:700 11px 'Ubuntu Mono',monospace;letter-spacing:.08em}"
           ".bd{font:400 13px 'Outfit',sans-serif}")
    return svg(W, H, t, "".join(s), ["smooch", "outfit", "mono", "mono7"], css, f"{c['name']}: {c['what']}")


def main():
    for name, t in THEMES.items():
        for key, (num, path, count) in HEADERS.items():
            (ASSETS / f"h-{key}-{name}.svg").write_text(header(t, num, path, count), encoding="utf-8")
        for c in CARDS:
            (ASSETS / f"card-{c['slug']}-{name}.svg").write_text(card(t, c), encoding="utf-8")
        for c in MORE:
            (ASSETS / f"mini-{c['slug']}-{name}.svg").write_text(mini(t, c), encoding="utf-8")
    print("built", len(THEMES) * (len(HEADERS) + len(CARDS) + len(MORE)), "files")


if __name__ == "__main__":
    main()
