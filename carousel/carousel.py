#!/usr/bin/env python3
"""LinkedIn PDF carousel kit (1080x1350 pages, 6-8 slides).

Usage: python3 carousel/carousel.py spec.json out.pdf
Also writes out_preview.png (all slides tiled) - look at it before publishing.

spec.json:
 brand   : "personal" | "istu" | "ank"
 section : ank only - visa | property | legal | trade | group (picks the division logo)
 slides  : first = cover, last = end. Wrap a word in [[ ]] for the accent colour.
   {"type":"cover","kicker":"...","title":"<=60 chars","sub":"one sentence","fa":"optional Persian line"}
   {"type":"point","n":"1","title":"<=45 chars","text":"<=220 chars"}
   {"type":"list","title":"...","items":["<=80 chars", ...]}          3-5 items
   {"type":"stat","value":"94%","label":"what it is","text":"<=180 chars","source":"Source: ..."}
   {"type":"compare","title":"...","a":{"name":"..","points":[..]},"b":{"name":"..","points":[..]}}
   {"type":"end","title":"a question to the reader","text":"what to do next"}
"""
import base64, html, json, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent
ANK = H.parent / "ank"
B = {
 "personal": dict(bg="#F6F4EF", fg="#14213D", mut="#5B6478", ac="#B4551D", box="#FFFFFF", ln="#D9D4C8", head="Lora",
                  name="Dr. Shahram Keshavarzi", sub="Marketing · Editor-in-Chief, IJIRHST · Founder, ANK Consult", foot="linkedin.com/in/dr-shahram-keshavarzi-1979116a"),
 "istu": dict(bg="#0E2444", fg="#F6F2E9", mut="#B7C2D6", ac="#D1AC52", box="rgba(255,255,255,.07)", ln="rgba(200,162,75,.5)", head="Lora",
              name="IJIRHST", sub="E-ISSN 3072-4805 · Open Access", foot="journal.istu.edu.eu"),
 "ank": dict(bg="#0C1B42", fg="#F5F1EA", mut="#B9C4DE", ac="#FF7D30", box="rgba(255,255,255,.07)", ln="rgba(242,107,29,.55)", head="Inter Display",
             name="ANK CONSULT", sub="", foot="ankconsult.com"),
}
SEC = {"visa": ("logo_visa.png", "Immigration & Visa Services"), "property": ("logo_property.png", "Property · Real Estate"),
       "legal": ("logo_legal.png", "Legal Services"), "trade": ("logo_trade.png", "Trade · Import & Export"),
       "group": ("logo.png", "International Business Group")}
b64 = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
def e(s): return re.sub(r"\[\[(.+?)\]\]", r"<em>\1</em>", html.escape(str(s)))
def body(s):
    t = s["type"]
    if t == "cover":
        return (f'<div class="k">{e(s.get("kicker",""))}</div><h1>{e(s["title"])}</h1><p class="big">{e(s.get("sub",""))}</p>'
                + (f'<p class="fa">{e(s["fa"])}</p>' if s.get("fa") else ""))
    if t == "point":
        return f'<div class="n">{e(s.get("n",""))}</div><h2>{e(s["title"])}</h2><p class="big">{e(s["text"])}</p>'
    if t == "list":
        return f'<h2>{e(s["title"])}</h2><div class="ls">' + "".join(f'<div>{e(x)}</div>' for x in s["items"]) + "</div>"
    if t == "stat":
        return (f'<div class="v">{e(s["value"])}</div><h3>{e(s["label"])}</h3><p class="big">{e(s.get("text",""))}</p>'
                + (f'<p class="src">{e(s["source"])}</p>' if s.get("source") else ""))
    if t == "compare":
        c = lambda x: f'<div class="c"><h3>{e(x["name"])}</h3>' + "".join(f"<p>{e(i)}</p>" for i in x["points"]) + "</div>"
        return f'<h2>{e(s["title"])}</h2><div class="cc">{c(s["a"])}{c(s["b"])}</div>'
    if t == "end":
        return f'<h1>{e(s["title"])}</h1><p class="big">{e(s.get("text",""))}</p>'
    sys.exit(f"unknown slide type {t}")
def build(sp):
    b = dict(B[sp["brand"]]); logo = ""
    if sp["brand"] == "istu": logo = H / "logo_istu.png"
    if sp["brand"] == "ank":
        f, b["sub"] = SEC[sp.get("section", "group")]; logo = ANK / f
    img = f'<img src="data:image/png;base64,{b64(logo)}">' if logo else '<div class="mono">SK</div>'
    n = len(sp["slides"]); pg = ""
    for i, s in enumerate(sp["slides"], 1):
        nav = "Swipe →" if i == 1 else f"{i} / {n}"
        pg += (f'<section><header>{img}<div><b>{b["name"]}</b><span>{b["sub"]}</span></div></header>'
               f'<main>{body(s)}</main><footer><span>{b["foot"]}</span><span class="nav">{nav}</span></footer></section>')
    F = ANK / "fonts"
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Vaz;src:url(data:font/ttf;base64,{b64(F/'Vazirmatn-Bold.ttf')});font-weight:700}}
@page{{size:1080px 1350px;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:{b['bg']}}}
body{{font-family:Inter,sans-serif;color:{b['fg']};-webkit-print-color-adjust:exact}}
section{{width:1080px;height:1350px;background:{b['bg']};padding:72px 84px;display:flex;flex-direction:column;break-after:page;overflow:hidden}}
section:last-child{{break-after:auto}}
header{{display:flex;gap:22px;align-items:center;padding-bottom:30px;border-bottom:2px solid {b['ln']}}}
header img{{width:96px;height:96px;object-fit:contain;background:#fff;border-radius:18px;padding:4px}}
.mono{{width:84px;height:84px;border-radius:50%;background:{b['fg']};color:{b['bg']};display:flex;align-items:center;justify-content:center;font:700 32px Lora}}
header b{{display:block;font-size:30px}}header span{{font-size:22px;color:{b['mut']}}}
main{{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0}}
h1,h2,.n,.v{{font-family:'{b['head']}',serif;font-weight:700}}
h1{{font-size:88px;line-height:1.1}}h2{{font-size:68px;line-height:1.14}}h3{{font-size:40px;line-height:1.25}}
em{{color:{b['ac']};font-style:normal}}.k{{color:{b['ac']};font-size:28px;font-weight:700;margin-bottom:28px}}
.big{{font-size:40px;line-height:1.42;margin-top:36px;color:{b['mut']}}}
.fa{{font:700 40px/1.6 Vaz;direction:rtl;text-align:right;color:{b['ac']};margin-top:36px}}
.n{{font-size:120px;color:{b['ac']};line-height:1;margin-bottom:24px}}.v{{font-size:200px;color:{b['ac']};line-height:1;margin-bottom:28px}}
.src{{font-size:24px;color:{b['mut']};margin-top:40px}}
.ls{{margin-top:44px;display:grid;gap:22px}}.ls div{{font-size:36px;line-height:1.35;background:{b['box']};border-radius:18px;padding:26px 32px}}
.cc{{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:44px}}.c{{background:{b['box']};border-radius:22px;padding:36px 32px}}
.c h3{{color:{b['ac']}}}.c p{{font-size:32px;line-height:1.38;margin-top:22px}}
footer{{display:flex;justify-content:space-between;font-size:24px;color:{b['mut']};padding-top:26px;border-top:2px solid {b['ln']}}}
.nav{{color:{b['ac']};font-weight:700}}</style>{pg}"""
def main(spec, out):
    from playwright.sync_api import sync_playwright
    sp = json.load(open(spec, encoding="utf-8")); out = pathlib.Path(out)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(build(sp), wait_until="networkidle"); pg.wait_for_timeout(300)
        bad = pg.evaluate("""()=>[...document.querySelectorAll('section')].map((s,i)=>{const m=s.querySelector('main'),r=m.getBoundingClientRect();
          return [...m.querySelectorAll('*')].some(x=>{const q=x.getBoundingClientRect();return q.bottom>r.bottom-8||q.top<r.top+8||q.right>r.right+2})?i+1:0}).filter(Boolean)""")
        pg.pdf(path=str(out), width="1080px", height="1350px", print_background=True); br.close()
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter(clone_from=str(out))  # trim the rounding hairline at the bottom edge
    for q in w.pages:
        for box in (q.mediabox, q.cropbox): box.lower_left = (0, float(q.mediabox.top) - 1011.5)
    w.write(str(out))
    out.with_suffix(".pdf.b64").write_text(base64.b64encode(out.read_bytes()).decode())  # the Zapier publisher reads this copy
    prev = out.with_name(out.stem + "_preview.png")
    n = len(PdfReader(out).pages)
    subprocess.run(["pdftoppm", "-r", "32", "-png", str(out), str(out.with_suffix("")) + "_t"], check=True)
    from PIL import Image
    fs = sorted(out.parent.glob(out.stem + "_t-*.png")); im = [Image.open(f).convert("RGB") for f in fs]; w, h = im[0].size
    sh = Image.new("RGB", (w * 4 + 30, (h + 10) * ((len(im) + 3) // 4)), "#888")
    for i, x in enumerate(im): sh.paste(x, ((i % 4) * (w + 10), (i // 4) * (h + 10)))
    sh.save(prev); [f.unlink() for f in fs]
    print("WARNING overflow on slides", bad) if bad else print("ok", n, "pages", out)
    if n != len(sp["slides"]): print("WARNING page count", n, "expected", len(sp["slides"]))
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
