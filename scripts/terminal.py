#!/usr/bin/env python3
"""Generate assets/terminal.svg: an animated terminal that types out a short intro.

Uses SMIL animation (not CSS) because it works everywhere GitHub renders an
SVG through <img>, including Safari. Run from the repo root:

    python3 scripts/terminal.py
"""

from html import escape
from pathlib import Path

PROMPT = "harry@london ~ $ "

# Each entry is a command followed by its output lines. Output lines are lists
# of (class, text) spans. Classes: f=foreground, d=dim, p=green, l=blue, b=bold.
SCRIPT = [
    ("whoami", [
        [("f b", "Harry Roscoe"), ("d", " · "), ("f", "Senior Haskell Engineer @ Artificial Labs, London")],
    ]),
    ("cat about.txt", [
        [("f", "Founding engineer at Unlikely AI (2018–2025), from day one to 60+ people.")],
        [("f", "Into functional programming, distributed systems and things that are fun to use.")],
    ]),
    ("ls projects/", [
        [("l", "musicleaguebot/"), ("f", "  "), ("l", "glurve/"), ("f", "  "), ("l", "hurve/"), ("f", "  "), ("l", "crossword-solver/")],
    ]),
    ("cat stack.txt", [
        [("p", "Haskell"), ("d", " · "), ("f", "Gleam"), ("d", " · "), ("f", "Erlang"), ("d", " · "),
         ("f", "TypeScript"), ("d", " · "), ("f", "Python"), ("d", " · "), ("f", "Nix"), ("d", " · "), ("f", "Helix")],
    ]),
    ("open https://h22roscoe.github.io", [
        [("d", "→ the full interactive version lives there")],
    ]),
]

WIDTH = 860
PAD_X = 24
TITLE_H = 36
LINE_H = 24
FONT = 15
CHAR_W = 9.05  # monospace advance at 15px (~0.6em)

START = 0.8  # seconds before the first command
TYPE = 0.065  # per character
AFTER_TYPE = 0.3  # pause before output appears
PER_OUTPUT = 0.12
AFTER_OUTPUT = 0.6

COLOURS = {
    "bg": "#0d1117",
    "border": "#30363d",
    "f": "#c9d1d9",
    "d": "#6e7681",
    "p": "#7ee787",
    "l": "#79c0ff",
}


def spans(parts):
    out = []
    for cls, text in parts:
        out.append(f'<tspan class="{cls}">{escape(text)}</tspan>')
    return "".join(out)


def main():
    els = []
    defs = []
    t = START
    y = TITLE_H + 28
    prompt_w = len(PROMPT) * CHAR_W

    for i, (cmd, outputs) in enumerate(SCRIPT):
        x0 = PAD_X + prompt_w
        n = len(cmd)
        type_dur = n * TYPE
        # Prompt appears instantly
        els.append(
            f'<text x="{PAD_X}" y="{y}" class="p" opacity="0">{escape(PROMPT)}'
            f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
        )
        # Command is revealed one character at a time through a growing clip
        widths = ";".join(f"{k * CHAR_W:.1f}" for k in range(n + 1))
        xs = ";".join(f"{x0 + k * CHAR_W:.1f}" for k in range(n + 1))
        key_times = ";".join(f"{k / n:.4f}" for k in range(n + 1))
        defs.append(
            f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="{y - 17}" height="{LINE_H}" width="0">'
            f'<animate attributeName="width" values="{widths}" keyTimes="{key_times}" calcMode="discrete" '
            f'begin="{t + 0.25:.2f}s" dur="{type_dur:.2f}s" fill="freeze"/></rect></clipPath>'
        )
        els.append(f'<text x="{x0:.1f}" y="{y}" class="f" clip-path="url(#c{i})">{escape(cmd)}</text>')
        # Block cursor that follows the typing, then disappears
        els.append(
            f'<rect x="{x0:.1f}" y="{y - 14}" width="{CHAR_W:.1f}" height="18" class="cur" opacity="0">'
            f'<set attributeName="opacity" to="1" begin="{t:.2f}s"/>'
            f'<animate attributeName="x" values="{xs}" keyTimes="{key_times}" calcMode="discrete" '
            f'begin="{t + 0.25:.2f}s" dur="{type_dur:.2f}s" fill="freeze"/>'
            f'<set attributeName="opacity" to="0" begin="{t + 0.25 + type_dur + AFTER_TYPE:.2f}s" fill="freeze"/></rect>'
        )
        t += 0.25 + type_dur + AFTER_TYPE
        y += LINE_H
        for parts in outputs:
            els.append(
                f'<text x="{PAD_X}" y="{y}" opacity="0">{spans(parts)}'
                f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
            )
            t += PER_OUTPUT
            y += LINE_H
        t += AFTER_OUTPUT
        y += 10

    # Final prompt with a blinking cursor
    els.append(
        f'<text x="{PAD_X}" y="{y}" class="p" opacity="0">{escape(PROMPT)}'
        f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
    )
    els.append(
        f'<rect x="{PAD_X + prompt_w:.1f}" y="{y - 14}" width="{CHAR_W:.1f}" height="18" class="cur" opacity="0">'
        f'<animate attributeName="opacity" values="1;0" dur="1.1s" calcMode="discrete" '
        f'begin="{t:.2f}s" repeatCount="indefinite"/></rect>'
    )
    height = y + 24

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">
<title id="title">harry@london terminal</title>
<desc id="desc">Harry Roscoe, Senior Haskell Engineer at Artificial Labs in London. Founding engineer at Unlikely AI. Projects: musicleaguebot, glurve, hurve, crossword-solver. Site: h22roscoe.github.io</desc>
<style>
text {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; font-size: {FONT}px; white-space: pre; }}
.f {{ fill: {COLOURS['f']}; }} .d {{ fill: {COLOURS['d']}; }} .p {{ fill: {COLOURS['p']}; }} .l {{ fill: {COLOURS['l']}; }}
.b {{ font-weight: 700; }} .cur {{ fill: {COLOURS['f']}; }}
.title {{ fill: {COLOURS['d']}; font-size: 13px; }}
</style>
<defs>{"".join(defs)}</defs>
<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="{COLOURS['bg']}" stroke="{COLOURS['border']}"/>
<line x1="0.5" y1="{TITLE_H}" x2="{WIDTH - 0.5}" y2="{TITLE_H}" stroke="{COLOURS['border']}"/>
<circle cx="20" cy="18" r="6" fill="#ff5f56"/><circle cx="40" cy="18" r="6" fill="#ffbd2e"/><circle cx="60" cy="18" r="6" fill="#27c93f"/>
<text x="{WIDTH / 2}" y="23" text-anchor="middle" class="title">harry@london: ~</text>
{chr(10).join(els)}
</svg>
"""
    out = Path("assets/terminal.svg")
    out.parent.mkdir(exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"wrote {out} ({len(svg)} bytes, {height}px tall, {t:.1f}s animation)")


def button(name, label, accent):
    """A small terminal-style link button, e.g. assets/btn-site.svg."""
    w = round(len(label) * 8.4 + 52)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="34" viewBox="0 0 {w} 34" role="img" aria-label="{escape(label)}">
<style>text {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; font-size: 14px; }}</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="33" rx="7" fill="{COLOURS['bg']}" stroke="{COLOURS['border']}"/>
<text x="16" y="22" fill="{COLOURS['p']}">$</text>
<text x="32" y="22" fill="{accent}">{escape(label)}</text>
</svg>
"""
    Path(f"assets/btn-{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
    button("site", "open h22roscoe.github.io", COLOURS["l"])
    button("cv", "open cv.pdf", COLOURS["l"])
    button("linkedin", "open linkedin", COLOURS["l"])
