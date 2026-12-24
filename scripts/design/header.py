import math, sys
sys.path.insert(0, "/tmp/pf/gen")
from fonts import face

W, H = 1200, 360
# palette
INK, PANEL, LINE, TEXT, MUTED = "#0a0f1f", "#111833", "#2a3566", "#e8ecff", "#8b96c4"
MINT, VIOLET, AMBER, CORAL, SKY = "#43e5a0", "#9b8cff", "#ffbf4d", "#ff6f91", "#5cc8ff"

nodes = {  # project: (x, y, colour)
    "KVRaft": (760, 92, MINT), "TatkalRush": (905, 70, AMBER), "PR Pilot": (1060, 112, VIOLET),
    "RegCopilot": (1110, 232, SKY), "FraudShield": (960, 286, CORAL), "Tez": (815, 252, AMBER),
    "BITStruq": (930, 172, MINT), "ShopLens": (1138, 160, SKY),
}
edges = [("KVRaft", "TatkalRush"), ("TatkalRush", "PR Pilot"), ("PR Pilot", "RegCopilot"), ("RegCopilot", "FraudShield"),
         ("FraudShield", "Tez"), ("Tez", "KVRaft"), ("BITStruq", "KVRaft"), ("BITStruq", "PR Pilot"), ("BITStruq", "FraudShield"),
         ("BITStruq", "TatkalRush"), ("BITStruq", "RegCopilot"), ("BITStruq", "Tez"),
         ("ShopLens", "PR Pilot"), ("ShopLens", "RegCopilot"), ("ShopLens", "BITStruq")]

labels = "".join(nodes) + "Hi, I'm Aman Raj"
fonts = face("Unbounded", "Aman Raj", "Unb", 800) + face("InterSemi", "Full-stack + ML engineer", "InterSemi", 600) + face(
    "Mono", "Hi, I'm B.Tech CSE at BIT Mesra · systems, AI, ML and data " + labels + "0123456789/", "Mono")

css = f"""{fonts}
.dot{{fill:{LINE}}}
.edge{{stroke:{LINE};stroke-width:1.4}}
.pulse{{stroke-width:3.2;stroke-linecap:round;fill:none;stroke-dasharray:14 400;animation:flow 3.6s linear infinite}}
@keyframes flow{{from{{stroke-dashoffset:414}}to{{stroke-dashoffset:0}}}}
.node{{animation:glow 4.2s ease-in-out infinite}}
@keyframes glow{{0%,100%{{opacity:.55}}45%{{opacity:1}}}}
.ring{{fill:none;stroke-width:1.5;animation:ping 4.2s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes ping{{0%{{opacity:.8;transform:scale(1)}}70%,100%{{opacity:0;transform:scale(2.6)}}}}
.lbl{{font:500 13px Mono;fill:{MUTED}}}
.hi{{font:500 20px Mono;fill:{MINT}}}
.name{{font:800 78px Unb;fill:{TEXT};letter-spacing:-1px}}
.role{{font:600 32px InterSemi}}
.meta{{font:500 18px Mono;fill:{MUTED}}}
.caret{{animation:blink 1.1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

dots = "".join(f'<circle class="dot" cx="{x}" cy="{y}" r="1.2"/>' for x in range(20, W, 28) for y in range(20, H, 28))
edge_svg, pulse_svg = "", ""
for i, (a, b) in enumerate(edges):
    (x1, y1, c1), (x2, y2, _) = nodes[a], nodes[b]
    edge_svg += f'<line class="edge" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    length = math.dist((x1, y1), (x2, y2))
    pulse_svg += (f'<path class="pulse" d="M{x1} {y1}L{x2} {y2}" stroke="{c1}" '
                  f'style="stroke-dasharray:26 {length + 400:.0f};animation-delay:-{i * 0.55:.2f}s;animation-duration:{2.6 + (i % 4) * 0.5:.1f}s"/>')
node_svg = ""
for i, (name, (x, y, c)) in enumerate(nodes.items()):
    big = name == "BITStruq"
    r = 9 if not big else 11
    node_svg += (f'<circle class="ring" cx="{x}" cy="{y}" r="{r}" stroke="{c}" style="animation-delay:{i * 0.6:.1f}s"/>'
                 f'<circle class="node" cx="{x}" cy="{y}" r="{r}" fill="{c}" style="animation-delay:{i * 0.6:.1f}s"/>'
                 f'<circle cx="{x}" cy="{y}" r="{r - 5}" fill="{INK}"/>')
    ly = y - 18 if y < 180 else y + 30
    node_svg += f'<text class="lbl" x="{x}" y="{ly}" text-anchor="middle">{name}</text>'

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Aman Raj, full-stack and ML engineer, B.Tech CSE at BIT Mesra">
<style>{css}</style>
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{MINT}"/><stop offset=".55" stop-color="{SKY}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<radialGradient id="halo" cx=".78" cy=".5" r=".5"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".18"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{INK}"/>
{dots}
<rect width="{W}" height="{H}" fill="url(#halo)"/>
<g>{edge_svg}{pulse_svg}{node_svg}</g>
<g class="rise"><text class="hi" x="64" y="104">Hi, I'm</text></g>
<g class="rise" style="animation-delay:.12s"><text class="name" x="60" y="190">Aman Raj</text></g>
<g class="rise" style="animation-delay:.24s"><text class="role" x="64" y="244" fill="url(#g)">Full-stack + ML engineer</text></g>
<g class="rise" style="animation-delay:.36s"><text class="meta" x="64" y="290">B.Tech CSE at BIT Mesra · systems, AI and ML</text>
<rect class="caret" x="556" y="275" width="10" height="20" fill="{MINT}"/></g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="21.5" fill="none" stroke="{LINE}" stroke-width="1.5"/>
</g>
</svg>'''
open("/home/claude/amannraj0/assets/header.svg", "w").write(svg)
print(len(svg) // 1024, "KB")
