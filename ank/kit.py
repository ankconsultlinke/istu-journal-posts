#!/usr/bin/env python3
"""ANK Consult LinkedIn poster kit (1080x1350 PNG).

Usage:  python3 ank/kit.py spec.json out.png

spec.json fields:
  kicker    short label above the title, e.g. "IMMIGRATION NEWS · SCHENGEN"
  title     big headline (English, <= ~70 chars). Wrap a word in [[ ]] to colour it orange.
  subtitle  one or two sentences (optional)
  fa        one Persian line shown under the subtitle (optional)
  layout    one of: bullets | stat | compare | mythfact | steps | qa
  items     depends on layout:
     bullets  : ["point", ...]                      (3-5)
     steps    : ["step", ...]                       (3-5)
     stat     : {"value": "75%", "label": "...", "points": ["...", ...]}
     compare  : {"a": {"name": "...", "points": [...]}, "b": {"name": "...", "points": [...]}}
     mythfact : [{"myth": "...", "fact": "..."}, ...] (2-3)
     qa       : [{"q": "...", "a": "..."}, ...]      (2-3)
  source    "Source: Eurostat, 2025" (optional, small line at bottom)
  cta       button text (default "Free consultation · WhatsApp")
  tag       top-right label, e.g. "MON · NEWS ANALYSIS"
  section   which ANK division the topic belongs to; picks the logo and header line:
            visa (immigration, visas, study abroad, residency permits) | property (real estate,
            golden visa / residency by property) | legal (Turkish law, company registration, legal
            services) | trade (import/export, international trade) | group (general company post)
"""
import json, re, sys, html, pathlib

HERE = pathlib.Path(__file__).resolve().parent
TEAL, DEEP, ORANGE, IVORY, MUTED = "#13265C", "#08142F", "#F26B1D", "#F5F1EA", "#AEB9D4"


SECTIONS = {
    "visa": ("logo_visa.png", "Immigration & Visa Services"),
    "property": ("logo_property.png", "Property · Real Estate Intelligence"),
    "legal": ("logo_legal.png", "Legal Services"),
    "trade": ("logo_trade.png", "Trade · Import & Export"),
    "group": ("logo.png", "International Business Group · Ankara"),
}


def esc(s):
    s = html.escape(str(s))
    return re.sub(r"\[\[(.+?)\]\]", rf'<span style="color:{ORANGE}">\1</span>', s)


def block(layout, items):
    if layout in ("bullets", "steps"):
        rows = []
        for i, t in enumerate(items, 1):
            mark = f"{i:02d}" if layout == "steps" else "✓"
            rows.append(f'<div class="row"><div class="mk">{mark}</div><div>{esc(t)}</div></div>')
        return '<div class="list">' + "".join(rows) + "</div>"
    if layout == "stat":
        pts = "".join(f'<div class="row"><div class="mk">✓</div><div>{esc(t)}</div></div>' for t in items.get("points", []))
        return (f'<div class="stat"><div class="val">{esc(items["value"])}</div>'
                f'<div class="lbl">{esc(items["label"])}</div></div><div class="list">{pts}</div>')
    if layout == "compare":
        def col(c, cls):
            p = "".join(f"<li>{esc(t)}</li>" for t in c["points"])
            return f'<div class="col {cls}"><h3>{esc(c["name"])}</h3><ul>{p}</ul></div>'
        return '<div class="cmp">' + col(items["a"], "a") + '<div class="vs">VS</div>' + col(items["b"], "b") + "</div>"
    if layout == "mythfact":
        return '<div class="mf">' + "".join(
            f'<div class="m"><b>MYTH</b> {esc(x["myth"])}</div><div class="f"><b>FACT</b> {esc(x["fact"])}</div>'
            for x in items) + "</div>"
    if layout == "qa":
        return '<div class="qa">' + "".join(
            f'<div class="q">Q · {esc(x["q"])}</div><div class="a">{esc(x["a"])}</div>' for x in items) + "</div>"
    raise SystemExit(f"unknown layout {layout}")


def page(spec):
    import base64
    b64 = lambda f: base64.b64encode((HERE / f).read_bytes()).decode()
    logo_file, header_line = SECTIONS.get(spec.get("section", "group"), SECTIONS["group"])
    logo = "data:image/png;base64," + b64(logo_file)
    fr, fb = b64("fonts/Vazirmatn-Regular.ttf"), b64("fonts/Vazirmatn-Bold.ttf")
    fa = f'<p class="fa">{esc(spec["fa"])}</p>' if spec.get("fa") else ""
    sub = f'<p class="sub">{esc(spec["subtitle"])}</p>' if spec.get("subtitle") else ""
    src = f'<div class="src">{esc(spec["source"])}</div>' if spec.get("source") else ""
    cta = esc(spec.get("cta", "Free consultation · WhatsApp"))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Vaz;src:url(data:font/ttf;base64,{fr});font-weight:400}}
@font-face{{font-family:Vaz;src:url(data:font/ttf;base64,{fb});font-weight:700}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;font-family:Inter,sans-serif;color:{IVORY};
 background:radial-gradient(circle at 85% 8%,#22397a 0,{TEAL} 35%,{DEEP} 100%);overflow:hidden}}
.wrap{{position:absolute;inset:0;padding:64px 76px;display:flex;flex-direction:column}}
.hd{{display:flex;align-items:center;gap:20px;padding-bottom:26px;border-bottom:2px solid rgba(242,107,29,.55)}}
.hd img{{width:116px;height:116px;border-radius:50%;background:#fff;object-fit:contain}}
.hd .nm{{font-weight:800;font-size:27px;letter-spacing:2px}}
.hd .sm{{font-size:18px;color:{MUTED};margin-top:4px}}
.hd .tag{{margin-left:auto;color:{ORANGE};font-weight:700;font-size:19px;letter-spacing:2.5px}}
.kick{{margin-top:48px;color:{ORANGE};font-weight:700;font-size:23px;letter-spacing:4px;text-transform:uppercase}}
h1{{font-family:'Inter Display',Inter,sans-serif;font-weight:800;font-size:68px;line-height:1.08;margin-top:16px;letter-spacing:-1px}}
.sub{{font-size:29px;line-height:1.4;color:#D8E6E8;margin-top:24px}}
.fa{{font-family:Vaz;direction:rtl;text-align:right;font-size:29px;color:{ORANGE};margin-top:14px;font-weight:700}}
.body{{margin-top:38px;flex:1}}
.list .row{{display:flex;gap:20px;align-items:flex-start;font-size:29px;line-height:1.35;margin-bottom:22px}}
.mk{{flex:0 0 52px;height:52px;border-radius:14px;background:rgba(242,107,29,.16);border:1.5px solid {ORANGE};
 color:{ORANGE};font-weight:800;font-size:22px;display:flex;align-items:center;justify-content:center}}
.stat{{display:flex;align-items:center;gap:30px;margin-bottom:30px}}
.stat .val{{font-family:'Inter Display';font-weight:900;font-size:150px;color:{ORANGE};line-height:1}}
.stat .lbl{{font-size:30px;line-height:1.35;color:#E6F0F1}}
.cmp{{display:flex;gap:18px;align-items:stretch}}
.col{{flex:1;border-radius:22px;padding:28px;background:rgba(255,255,255,.06);border:1.5px solid rgba(255,255,255,.18)}}
.col.b{{border-color:{ORANGE}}}
.col h3{{font-size:32px;font-weight:800;margin-bottom:16px}} .col.b h3{{color:{ORANGE}}}
.col li{{list-style:none;font-size:25px;line-height:1.35;margin-bottom:14px;padding-left:22px;position:relative}}
.col li:before{{content:'';position:absolute;left:0;top:13px;width:9px;height:9px;border-radius:50%;background:{ORANGE}}}
.vs{{align-self:center;font-weight:900;font-size:26px;color:{ORANGE}}}
.mf .m,.mf .f{{font-size:26px;line-height:1.35;padding:18px 24px;border-radius:16px}}
.mf .m{{background:rgba(255,255,255,.06);color:#C9D8DA;text-decoration:none}}
.mf .f{{background:rgba(242,107,29,.14);border-left:6px solid {ORANGE};margin:8px 0 22px}}
.mf b{{font-weight:900;letter-spacing:2px;margin-right:10px;font-size:20px}} .mf .f b{{color:{ORANGE}}}
.qa .q{{font-size:28px;font-weight:800;color:{ORANGE};margin-bottom:8px}}
.qa .a{{font-size:26px;line-height:1.38;color:#E6F0F1;margin-bottom:26px}}
.src{{font-size:19px;color:{MUTED};margin-bottom:18px}}
.ft{{display:flex;align-items:center;gap:24px;padding-top:24px;border-top:2px solid rgba(242,107,29,.55)}}
.btn{{background:{ORANGE};color:#fff;font-weight:800;font-size:26px;padding:20px 34px;border-radius:40px}}
.ft .web{{margin-left:auto;text-align:right;font-size:21px;color:{MUTED};line-height:1.45}}
.ft .web b{{color:{IVORY};font-size:25px}}
</style></head><body><div class="wrap">
<div class="hd"><img src="{logo}"><div><div class="nm">ANK CONSULT</div>
<div class="sm">{esc(header_line)}</div></div>
<div class="tag">{esc(spec.get('tag',''))}</div></div>
<div class="kick">{esc(spec.get('kicker',''))}</div>
<h1>{esc(spec['title'])}</h1>{sub}{fa}
<div class="body">{block(spec['layout'], spec['items'])}</div>
{src}
<div class="ft"><div class="btn">{cta} →</div>
<div class="web"><b>ankconsult.com</b><br>WhatsApp +90 535 780 4224</div></div>
</div></body></html>"""


def render(spec, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(page(spec), wait_until="networkidle")
        pg.wait_for_timeout(300)
        over = pg.evaluate("""() => {const w=document.querySelector('.wrap');
          const ft=document.querySelector('.ft').getBoundingClientRect();
          const body=document.querySelector('.body').getBoundingClientRect();
          const last=[...document.querySelectorAll('.body *')].reduce((m,e)=>Math.max(m,e.getBoundingClientRect().bottom),0);
          return {overflow: w.scrollHeight>w.clientHeight || last>ft.top-10, last, ftTop: ft.top};}""")
        pg.screenshot(path=out)
        b.close()
    if over["overflow"]:
        print("WARNING: content overflows into footer - shorten text", over)
    else:
        print("ok", out)


if __name__ == "__main__":
    render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
