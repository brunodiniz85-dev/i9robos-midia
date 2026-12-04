import json, sys, base64, html, pathlib
from playwright.sync_api import sync_playwright

spec = json.load(open(sys.argv[1], encoding="utf-8"))
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
logo = base64.b64encode(open(sys.argv[3], "rb").read()).decode()
F = "file:///usr/share/fonts/opentype/inter/"

CSS = f"""
@font-face{{font-family:D;src:url('{F}InterDisplay-Black.otf');font-weight:900}}
@font-face{{font-family:D;src:url('{F}InterDisplay-Bold.otf');font-weight:700}}
@font-face{{font-family:T;src:url('{F}Inter-Regular.otf');font-weight:400}}
@font-face{{font-family:T;src:url('{F}Inter-SemiBold.otf');font-weight:600}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;background:#0E1116;color:#F2F0EA;font-family:T}}
.s{{width:1080px;height:1350px;padding:88px 96px;display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden}}
.glow{{position:absolute;right:-260px;top:-260px;width:720px;height:720px;border-radius:50%;background:radial-gradient(circle,rgba(245,165,36,.16),rgba(245,165,36,0) 70%)}}
.top{{display:flex;justify-content:space-between;align-items:center;position:relative}}
.top img{{height:58px}}
.pg{{font-family:D;font-weight:700;font-size:28px;letter-spacing:3px;color:#8C93A0}}
.mid{{display:flex;flex-direction:column;gap:38px;position:relative}}
.bar{{width:140px;height:10px;background:#F5A524}}
.lab{{font-family:D;font-weight:700;font-size:32px;letter-spacing:4px;color:#F5A524;text-transform:uppercase}}
h1{{font-family:D;font-weight:900;font-size:104px;line-height:1.02;letter-spacing:-1px}}
h2{{font-family:D;font-weight:900;font-size:84px;line-height:1.05;letter-spacing:-.5px}}
.big{{font-family:D;font-weight:900;font-size:170px;line-height:.9;color:#F5A524}}
p{{font-size:44px;line-height:1.4;color:#C9CDD4}}
em{{font-style:normal;color:#F5A524}}
ul{{list-style:none;display:flex;flex-direction:column;gap:30px}}
li{{display:flex;gap:26px;font-size:44px;line-height:1.3}}
li b{{color:#F5A524;font-family:D;font-weight:900}}
.cards{{display:flex;flex-direction:column;gap:28px}}
.card{{border:2px solid #2A303A;border-left:10px solid #F5A524;padding:34px 40px;background:#141821}}
.card .n{{font-family:D;font-weight:900;font-size:60px}}
.card .d{{font-size:36px;color:#C9CDD4;margin-top:8px}}
.btn{{align-self:flex-start;border:3px solid #F5A524;padding:26px 44px;font-family:D;font-weight:900;font-size:44px}}
.foot{{display:flex;justify-content:space-between;font-size:30px;color:#8C93A0;position:relative}}
.disc{{font-size:24px;color:#7A818D;line-height:1.4;margin-bottom:18px}}
"""

def esc(t):
    return html.escape(t).replace("[[", "<em>").replace("]]", "</em>").replace("\n", "<br>")

def body(sl, i, n):
    k = sl["k"]; parts = []
    if k == "cover":
        parts.append('<div class="bar"></div>')
        if sl.get("lab"): parts.append(f'<div class="lab">{esc(sl["lab"])}</div>')
        parts.append(f'<h1>{esc(sl["t"])}</h1>')
        if sl.get("p"): parts.append(f'<p>{esc(sl["p"])}</p>')
    elif k == "stat":
        if sl.get("num"): parts.append(f'<div class="big">{esc(sl["num"])}</div>')
        if sl.get("lab"): parts.append(f'<div class="lab">{esc(sl["lab"])}</div>')
        parts.append(f'<h2>{esc(sl["t"])}</h2>')
        if sl.get("p"): parts.append(f'<p>{esc(sl["p"])}</p>')
    elif k == "list":
        if sl.get("lab"): parts.append(f'<div class="lab">{esc(sl["lab"])}</div>')
        parts.append(f'<h2>{esc(sl["t"])}</h2>')
        parts.append("<ul>" + "".join(f'<li><b>{"+" if not sl.get("num") else str(j+1).zfill(2)}</b><span>{esc(x)}</span></li>' for j, x in enumerate(sl["items"])) + "</ul>")
    elif k == "cards":
        if sl.get("lab"): parts.append(f'<div class="lab">{esc(sl["lab"])}</div>')
        parts.append(f'<h2>{esc(sl["t"])}</h2>')
        parts.append('<div class="cards">' + "".join(f'<div class="card"><div class="n">{esc(a)}</div><div class="d">{esc(b)}</div></div>' for a, b in sl["items"]) + "</div>")
    elif k == "cta":
        parts.append('<div class="bar"></div>')
        if sl.get("lab"): parts.append(f'<div class="lab">{esc(sl["lab"])}</div>')
        parts.append(f'<h2>{esc(sl["t"])}</h2>')
        if sl.get("p"): parts.append(f'<p>{esc(sl["p"])}</p>')
        parts.append(f'<div class="btn">{esc(sl["btn"])}</div>')
    last = i == n - 1
    foot_r = "@i9robos" if last else "deslize →"
    disc = '<div class="disc">Conteúdo informativo, não é recomendação de investimento. Day trade envolve risco e nenhuma estratégia elimina perdas.</div>' if last else ""
    return f'''<div class="s"><div class="glow"></div>
<div class="top"><img src="data:image/png;base64,{logo}"><span class="pg">{i+1} / {n}</span></div>
<div class="mid">{"".join(parts)}</div>
<div>{disc}<div class="foot"><span>@i9robos</span><span>{foot_r}</span></div></div></div>'''

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for name, slides in spec.items():
        for i, sl in enumerate(slides):
            hp = out / "_tmp.html"
            hp.write_text(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body(sl, i, len(slides))}</body></html>", encoding="utf-8")
            pg.goto(hp.resolve().as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(200)
            pg.screenshot(path=str(out / f"{name}-{i+1:02d}.png"))
    b.close()
print("ok")
