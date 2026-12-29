#!/usr/bin/env python3
"""Build the meeting page from content.json.

usage: build_page.py content.json --out index.html [--kiln <kiln-brand skill dir> | --skin skin.css --fonts <google fonts url>]
With neither option it uses the bundled default skin. Tasks never go in the page: they are seeded into its database.
"""
import argparse, html, json, pathlib, re

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
DEFAULT_FONTS = "https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,600;1,400&family=Fragment+Mono&display=swap"
KILN_FONTS = "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT@0,9..144,400..700,30..100;1,9..144,400..700,30..100&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap"
UNDERLINE = '<svg viewBox="0 0 200 12" preserveAspectRatio="none" aria-hidden="true"><path d="M3 8 C 40 3, 92 10, 132 6 S 186 4, 197 7" fill="none" stroke="var(--kiln-accent)" stroke-width="4" stroke-linecap="round"/></svg>'

parser = argparse.ArgumentParser()
parser.add_argument("content")
parser.add_argument("--out", required=True)
parser.add_argument("--kiln")
parser.add_argument("--skin")
parser.add_argument("--fonts", default=DEFAULT_FONTS)
args = parser.parse_args()
data = json.loads(pathlib.Path(args.content).read_text())
esc = lambda value: html.escape(str(value or ""), quote=True)
recording = data.get("recording_url") or ""
recording = recording if recording.startswith("https://") else ""


def seconds(stamp):
    total = 0
    for part in stamp.split(":"):
        total = total * 60 + int(part)
    return total


def time_cell(stamp):
    if not re.fullmatch(r"\d+(:\d{2}){1,2}", stamp or ""):
        return '<span class="time"></span>'
    if not recording:
        return f'<span class="time">{esc(stamp)}</span>'
    return f'<a class="time" href="{esc(recording)}?timestamp={seconds(stamp)}" target="_blank" rel="noopener">{esc(stamp)}</a>'


title, phrase = data["title"], data["date"]
brand_top = logo = ""
if args.kiln:
    kiln = pathlib.Path(args.kiln).expanduser()
    starter = (kiln / "references/starter.html").read_text()
    brand_top = re.search(r'<div class="kiln-glaze".*?</svg>\s*</div>', starter, re.S).group(0)
    logo = f'<img class="kiln-logo" alt="The Kiln" src="{(kiln / "assets/embeds/lockup.txt").read_text().strip()}">'
    skin = (kiln / "references/tokens.css").read_text() + (ASSETS / "kiln-skin.css").read_text()
    fonts, mark = KILN_FONTS, f'<span class="kiln-marked"><em>{esc(phrase)}</em>{UNDERLINE}</span>'
else:
    skin = pathlib.Path(args.skin).read_text() if args.skin else (ASSETS / "default-skin.css").read_text()
    fonts, mark = args.fonts, f"<em>{esc(phrase)}</em>"

points = "".join(
    f'<li>{time_cell(p.get("timestamp"))}<div><span class="label">{esc(p["type"])}</span><h3>{esc(p["headline"])}</h3><p class="muted">{esc(p["detail"])}</p></div></li>'
    for p in sorted(data["key_points"], key=lambda p: seconds(p.get("timestamp") or "0")))
kicker = f'<span class="label">{esc(data.get("kicker"))}</span>'
if recording:
    text = " · ".join(filter(None, [esc(data.get("kicker")), "Recording"]))
    kicker = f'<a class="label" href="{esc(recording)}" target="_blank" rel="noopener">{text}</a>'
values = {
    "PAGE_TITLE": esc(f"{title}, {phrase}"), "FONTS": esc(fonts), "SKIN": skin, "BRAND_TOP": brand_top, "LOGO": logo,
    "KICKER": kicker, "HEADLINE": f"{esc(title)}, {mark}", "TLDR": esc(data["tldr"]),
    "CONTEXT": esc(data["context"]), "ATTENDEES": esc(", ".join(data.get("attendees", []))),
    "KEY_POINTS": points, "FOOTER": esc(data.get("footer")),
}
page = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values[m.group(1)], (ASSETS / "page.html").read_text())
pathlib.Path(args.out).write_text(page)
print(f"wrote {args.out} ({len(page) // 1024} KB, {'kiln' if args.kiln else 'default'} style)")
