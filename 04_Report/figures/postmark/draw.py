"""The door screen's postmark as transparent PNG and SVG.  python draw.py"""
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent;src=(OUT.parents[2]/"03_Project/src/lab.html").read_text(encoding="utf-8")
body=re.search(r"function postmark\(\)\{.*?\n\}",src,re.S).group(0).replace('y="79" font-size="35"','y="82" font-size="30"').replace('font-size="39"','font-size="36"')
with sync_playwright() as p:
    b=p.chromium.launch(channel="msedge");g=b.new_page(viewport=dict(width=900,height=540),device_scale_factor=4)
    g.clock.set_fixed_time("2026-12-24T14:30:00+08:00")
    western=body.replace("${d.getFullYear()-1911}","${d.getFullYear()}").replace('font-size="36"','font-size="33"')
    for name,color,body in ((n+k,c,b) for n,b in (("郵戳_",body),("郵戳_2026_",western)) for k,c in (("綠","#00693e"),("白","#ffffff"),("紅","#c8202f"))):
        g.set_content(f"<style>body{{margin:0;background:transparent;font-family:'Noto Sans JP','Noto Sans TC';color:{color}}}#a svg{{display:block;width:900px;height:540px}}</style><div id=a></div>")
        svg=g.evaluate("body=>{const f=new Function('v','s',body+';return postmark()');const o={door:'B01',status:'已交付'};document.getElementById('a').innerHTML=f(o,o);const e=document.querySelector('#a svg');e.setAttribute('viewBox','0 0 450 270');const w=document.createElementNS('http://www.w3.org/2000/svg','path');w.setAttribute('d',[95,135,175].map(y=>'M262 '+y+'q21-18 42 0t42 0t42 0t42 0').join(''));w.setAttribute('stroke-width','7');w.setAttribute('stroke-linecap','round');e.appendChild(w);e.setAttribute('xmlns','http://www.w3.org/2000/svg');return e.outerHTML}",body)
        g.screenshot(path=str(OUT/(name+".png")),omit_background=True)
        (OUT/(name+".svg")).write_text(svg.replace("currentColor",color).replace("<svg ",f"<svg color=\"{color}\" font-family=\"'Noto Sans JP','Noto Sans TC'\" ",1),encoding="utf-8",newline="\n")
    b.close()
