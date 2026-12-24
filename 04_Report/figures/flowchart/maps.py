"""The topic map; every circle is a link in the deck.  python maps.py"""
from pathlib import Path
G,ROAD,DARK="#00693e","#2f8a62","#005a35";D=Path(__file__).resolve().parent;W,H=3200,1800
R=185   # x, y, tilt, icon, name, line under the name
TOPICS=[(430,560,0,"E80F","Need","沒人在家，簽名被冒用"),(1190,330,0,"E70F","Approach","簽名變成開箱的 QR Code"),(1990,560,0,"E76E","Benefit","使用前後差在哪"),(2760,360,0,"E9D9","Competition","和現有產品比"),
(2700,1220,0,"E90F","Design","怎麼做、怎麼跑"),(1970,1400,0,"E7C1","Plan","做到哪、下一步"),(1190,1180,0,"E8FA","Valuation","對誰有用"),(430,1370,0,"E7B8","Resource","用了什麼")]
def curve(p):
    q=[p[0]]+list(p)+[p[-1]];d="M%d %d"%p[0]
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):d+="C%.0f %.0f %.0f %.0f %d %d"%(b[0]+(c[0]-a[0])/5,b[1]+(c[1]-a[1])/5,c[0]-(e[0]-b[0])/5,c[1]-(e[1]-b[1])/5,*c)
    return f'<path d="{d}" fill="none" stroke="{ROAD}" stroke-width="64" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#7fb89d" stroke-width="6" stroke-dasharray="30 30"/>'
def deco():
    o="".join(f'<circle cx="1600" cy="860" r="{r}" fill="none" stroke="{DARK}" stroke-width="26"/>' for r in (620,560,1050,1110))
    return o
def page(b):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="\'Noto Sans JP\',\'Noto Sans TC\',sans-serif"><rect width="{W}" height="{H}" fill="{G}"/>{deco()}{b}</svg>'
def topics():
    b=curve([t[:2] for t in TOPICS])
    for x,y,a,c,n,s in TOPICS:
        b+=f'<g transform="translate({x} {y}) rotate({a})"><circle r="{R}" fill="#fff"/><text y="86" font-size="172" text-anchor="middle" fill="{G}" font-family="Segoe Fluent Icons">&#x{c};</text></g><g text-anchor="middle" fill="#fff" stroke="{G}" stroke-width="16" paint-order="stroke" stroke-linejoin="round"><text x="{x}" y="{y+R+78}" font-size="76" font-weight="900">{n}</text><text x="{x}" y="{y+R+134}" font-size="42">{s}</text></g>'
    return page(b)
if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        e=p.chromium.launch(channel="msedge");g=e.new_page(viewport=dict(width=W,height=H),device_scale_factor=1.25)
        for n,s in(("地圖_主題",topics()),):g.set_content(f'<body style="margin:0">{s}');g.wait_for_timeout(600);g.screenshot(path=str(D/(n+".png")))
        e.close()
