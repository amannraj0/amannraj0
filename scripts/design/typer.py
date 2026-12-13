import sys
THEME = sys.argv[1] if len(sys.argv) > 1 else "dark"
sys.path.insert(0, "/tmp/pf/gen")
from fonts import face

LINES = [
    "I build systems that stay correct under load: Raft, 5,000-user ticket rushes.",
    "I ship AI that cites its sources and reviews pull requests.",
    "I take ML from notebook to monitored production, then make it 5x faster.",
    "Preparing for SDE, ML and AI engineering roles. Let's talk.",
]
W, H, SIZE = 1200, 56, 22
CW = SIZE * 0.6  # JetBrains Mono advance = 0.6em; textLength pins it exactly
SLOT, TYPE, HOLD = 6.0, 2.6, 2.4  # seconds per line: type, hold, erase
T = SLOT * len(LINES)
fonts = face("Mono", "".join(LINES) + "▌", "Mono")
css = [fonts, f".t{{font:500 {SIZE}px Mono;fill:{'#c9d3ff' if THEME == 'dark' else '#2b3566'}}}", "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"]
body = []
for i, line in enumerate(LINES):
    n = len(line)
    width = n * CW
    x0 = (W - width) / 2
    s0 = i * SLOT / T * 100
    s_typed = (i * SLOT + TYPE) / T * 100
    s_hold = (i * SLOT + TYPE + HOLD) / T * 100
    s_end = (i * SLOT + SLOT - 0.15) / T * 100
    # visibility of the whole line group
    css.append(f"@keyframes v{i}{{0%,{max(s0-0.01,0):.3f}%{{opacity:0}}{s0:.3f}%,{s_end:.3f}%{{opacity:1}}{s_end+0.01:.3f}%,100%{{opacity:0}}}}")
    css.append(f".g{i}{{opacity:0;animation:v{i} {T}s linear infinite}}")
    # clip width: type (steps), hold, erase (steps)
    css.append(f"@keyframes w{i}{{0%,{s0:.3f}%{{width:0}}{s_typed:.3f}%,{s_hold:.3f}%{{width:{width:.1f}px}}{s_end:.3f}%,100%{{width:0}}}}")
    css.append(f".c{i}{{animation:w{i} {T}s steps({n},end) infinite}}")
    # caret follows the clip edge
    css.append(f"@keyframes k{i}{{0%,{s0:.3f}%{{transform:translateX(0)}}{s_typed:.3f}%,{s_hold:.3f}%{{transform:translateX({width:.1f}px)}}{s_end:.3f}%,100%{{transform:translateX(0)}}}}")
    css.append(f".k{i}{{animation:k{i} {T}s steps({n},end) infinite}}")
    body.append(
        f'<g class="g{i}"><clipPath id="cp{i}"><rect class="c{i}" x="{x0:.1f}" y="0" width="0" height="{H}"/></clipPath>'
        f'<text class="t" x="{x0:.1f}" y="{H/2 + SIZE*0.36:.1f}" textLength="{width:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#cp{i})">{line}</text>'
        f'<rect class="k{i}" x="{x0 + 2:.1f}" y="{H/2 - SIZE*0.55:.1f}" width="3" height="{SIZE*1.1:.1f}" fill="{'#43e5a0' if THEME == 'dark' else '#0f9f6e'}"/></g>'
    )
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{' '.join(LINES)}">
<style>{"".join(css)}</style>{"".join(body)}</svg>'''
open(f"/home/claude/amannraj0/assets/typing-{THEME}.svg", "w").write(svg)
print(len(svg)//1024, "KB")
