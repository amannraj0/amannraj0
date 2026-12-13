import base64, io
from fontTools import subset
from fontTools.ttLib import TTFont
F = "/tmp/pf/node_modules"
SRC = {
    "Unbounded": f"{F}/@fontsource/unbounded/files/unbounded-latin-800-normal.woff2",
    "InterSemi": f"{F}/@fontsource/inter/files/inter-latin-600-normal.woff2",
    "Inter": f"{F}/@fontsource/inter/files/inter-latin-400-normal.woff2",
    "Mono": f"{F}/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2",
}
def face(name, text, family=None, weight="normal"):
    f = TTFont(SRC[name])
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "liga"] if name != "Mono" else ["kern"]
    s = subset.Subsetter(opts); s.populate(text=text + " "); s.subset(f)
    buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
    b = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{family or name}';src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:{weight}}}"
