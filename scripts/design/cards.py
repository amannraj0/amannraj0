import asyncio, json, sys
ONLY = set(sys.argv[1:])  # optional: render only these slugs
from playwright.async_api import async_playwright
F = "/tmp/pf/node_modules"
P = [
 dict(slug="kvraft", name="KVRaft", kind="Distributed systems", accent="#43e5a0",
      what="A fault-tolerant, linearizable key-value store built from scratch on the Raft consensus algorithm, with a live browser playground.",
      chips=["Raft from scratch", "Linearizable", "mTLS + chaos tests"], stack="Python · Go · Java"),
 dict(slug="tatkalrush", name="TatkalRush", kind="High-concurrency backend", accent="#ff8a3d",
      what="Train-ticket booking where every berth is sold exactly once, even when 5,000 users hit Book at the same second.",
      chips=["5,000-user rush", "Each berth sold once", "Postgres SKIP LOCKED"], stack="FastAPI · Go · Java SDK · React"),
 dict(slug="prpilot", name="PR Pilot", kind="AI agents", accent="#9b8cff",
      what="A GitHub App whose agent reads the diff, explores the repo with tools, runs tests in a Docker sandbox and comments on exact lines.",
      chips=["83% planted bugs caught", "36-PR benchmark", "Docker sandbox"], stack="TypeScript · LLM tool use · Docker"),
 dict(slug="regcopilot", name="RegCopilot", kind="RAG / LLM", accent="#5cc8ff",
      what="Answers questions on 450+ RBI circulars and Master Directions, streaming each answer with verified paragraph citations.",
      chips=["450+ circulars", "BM25 + embeddings, RRF", "Eval-gated refresh"], stack="TypeScript · hybrid search · Vercel"),
 dict(slug="fraudshield", name="FraudShield", kind="MLOps", accent="#ff6f91",
      what="Real-time card-fraud detection with the whole loop: training, registry, quality gate, drift monitoring, auto-retrain and canary.",
      chips=["< 1 ms scoring", "Drift monitoring", "Auto-retrain + canary"], stack="Prefect · MLflow · FastAPI · Grafana"),
 dict(slug="tez", name="Tez", kind="ML optimisation", accent="#f2b300",
      what="Hindi + Hinglish sentiment: a MuRIL teacher distilled into a 6-layer student, then ONNX + INT8. Every step benchmarked.",
      chips=["5.1× faster", "9× smaller", "−1.1 F1"], stack="PyTorch · ONNX Runtime · FastAPI"),
 dict(slug="bitstruq", name="BITStruq", kind="Full-stack", accent="#2dd4bf",
      what="A study workspace: SQL sandbox with auto-checked answers, 80 CI-tested programs in 4 languages, a code runner and an AI tutor.",
      chips=["80/80 programs tested", "Playwright e2e", "Vercel + Neon"], stack="React · TypeScript · FastAPI · Postgres"),
 dict(slug="shoplens", name="ShopLens", kind="Data analytics", accent="#4f9dff",
      what="Where does an online marketplace lose its customers? 20 SQL queries on 99k real Olist orders: cohorts, RFM, CLV, funnel, delivery.",
      chips=["3% ever reorder", "Same SQL: DuckDB + Postgres", "Live dashboard + memo"], stack="SQL · DuckDB · PostgreSQL · Plotly"),
]
CSS = f"""
@font-face{{font-family:Unb;src:url(file://{F}/@fontsource/unbounded/files/unbounded-latin-700-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:400;src:url(file://{F}/@fontsource/inter/files/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:600;src:url(file://{F}/@fontsource/inter/files/inter-latin-600-normal.woff2)}}
@font-face{{font-family:Mono;src:url(file://{F}/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2)}}
*{{margin:0;box-sizing:border-box}} body{{background:transparent}}
.card{{width:860px;height:360px;border-radius:22px;background:#111833;border:1.5px solid #2a3566;padding:34px 38px;position:relative;overflow:hidden;font-family:Inter;color:#e8ecff}}
.glow{{position:absolute;right:-120px;top:-140px;width:420px;height:420px;border-radius:50%;background:radial-gradient(var(--a) 0%,transparent 65%);opacity:.16}}
.bar{{position:absolute;left:0;top:34px;width:5px;height:58px;border-radius:0 4px 4px 0;background:var(--a)}}
.kind{{font-family:Mono;font-size:16px;color:var(--a);letter-spacing:.2px}}
h1{{font-family:Unb;font-weight:700;font-size:44px;margin-top:6px;letter-spacing:-.5px}}
p{{font-size:20px;line-height:1.5;color:#aab4dd;margin-top:14px;max-width:760px}}
.chips{{display:flex;gap:10px;margin-top:22px;flex-wrap:wrap}}
.chip{{font-weight:600;font-size:16.5px;padding:7px 13px;border-radius:9px;background:color-mix(in srgb,var(--a) 14%,transparent);color:var(--a);border:1px solid color-mix(in srgb,var(--a) 35%,transparent)}}
.stack{{position:absolute;left:38px;bottom:28px;font-family:Mono;font-size:15.5px;color:#8b96c4}}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 900, "height": 400}, device_scale_factor=2)
        for c in P:
            if ONLY and c['slug'] not in ONLY: continue
            html = f"""<html><head><style>{CSS}</style></head><body><div class="card" style="--a:{c['accent']}"><div class="bar"></div>
<div class="kind">{c['kind']}</div><h1>{c['name']}</h1><p>{c['what']}</p>
<div class="chips">{''.join(f'<span class="chip">{x}</span>' for x in c['chips'])}</div><div class="stack">{c['stack']}</div></div></body></html>"""
            open("/tmp/pf/card.html", "w").write(html)
            await pg.goto("file:///tmp/pf/card.html"); await pg.wait_for_timeout(300)
            await (await pg.query_selector(".card")).screenshot(path=f"/home/claude/amannraj0/assets/card-{c['slug']}.png", omit_background=True)
        await b.close()
asyncio.run(main())
json.dump(P, open("/tmp/pf/projects.json", "w"))
