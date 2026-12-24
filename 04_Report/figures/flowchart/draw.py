"""The whole delivery as one road, with every branch under its step.  python draw.py"""
from pathlib import Path
G,ROAD,RED,INK,BG="#00693e","#cfe0d6","#c8202f","#141414","#f3f8f5";OUT=Path(__file__).resolve().parent;b=[]
def t(x,y,s,z,w=700,c=INK):b.append(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="middle">{s}</text>')
def ic(x,y,code,z,c):b.append(f'<text x="{x}" y="{y+z*.5}" font-size="{z}" fill="{c}" text-anchor="middle" font-family="Segoe Fluent Icons">&#x{code};</text>')
def path(d,arrow=False,dash=""):b.append(f'<path d="{d}" fill="none" stroke="{G if arrow else '#9fb5a9'}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{dash}" {"marker-end=\"url(#a)\"" if arrow else ""}/>')
import math
VW,VH=3520,1980;CELL=[(880,495,0),(2640,495,0),(2640,1485,0),(880,1485,0)];Z=.88   # centre and tilt of each group
N=[(300,330,"E77B","選件","送貨員選要送的件"),(800,330,"EA8F","按鈴","住戶手機收到通知"),(1300,330,"E722","核對","看件號和門口影像"),
(1900,330,"E70F","簽名","住戶在手機上簽"),(2400,330,"ED14","出現 QR Code","顯示在門口，只能用一次"),(2900,330,"E8EA","掃描 QR Code","用送貨員的手機"),
(2900,1230,"E785","開鎖","箱內是空的才會開"),(2400,1230,"E7B8","放入物品","放好後關內蓋"),(1900,1230,"E890","偵測物品","看光線有沒有被擋住"),
(1300,1230,"E74B","關外門","兩道蓋子都要關好"),(800,1230,"E72E","上鎖","自動鎖上"),(300,1230,"E73E","投遞完成","住戶手機收到郵戳")]
B=[(0,"E711","不是派給他的件","不能投遞",""),(1,"E916","太久沒完成","超過 180 秒就失效","全班展示放寬到 300 秒"),(2,"E711","住戶拒收","送貨員帶回",""),
(3,"E711","不是住戶的手機","擋下，箱子不動","住戶本人可以再簽"),(5,"E711","別人掃 QR Code","或 QR Code 已用過","擋下，箱子不動"),
(6,"E711","裡面已有東西","或蓋子沒關好","不開鎖，亮紅燈"),(7,"E916","超過 90 秒","流程暫停，亮紅燈",""),(8,"E711","沒有放東西","蜂鳴器響","螢幕請他重新放入"),
(9,"E711","沒放好就關門","不會完成投遞","流程暫停，亮紅燈"),(10,"E72C","暫停後怎麼辦","現在：用鑰匙重設","規劃：再請住戶同意重開"),(11,"E8D7","住戶取件","回家用鑰匙打開","")]
GR=[[],[],[],[]]
for i,(x,y,c,a,s) in enumerate(N):
    b=GR[i//3]
    b.append(f'<circle cx="{x}" cy="{y}" r="108" fill="{G}"/>');ic(x,y,c,104,"#fff");t(x,y-192,f"{i+1} {a}",56,900);t(x,y-138,s,34,400)
for i,c,a,s,u in B:
    b=GR[i//3]
    x,y=N[i][:2];ok=i>9
    if i!=10:path(f"M{x} {y+126}V{y+248}",dash="2 16")
    b.append(f'<circle cx="{x}" cy="{y+330}" r="70" fill="#fff" stroke="{G if ok else RED}" stroke-width="7"/>');ic(x,y+330,c,62,G if ok else RED);t(x,y+456,a,44,700,G if ok else RED);t(x,y+504,s,34,400);t(x,y+546,u,34,400)
b=GR[0];path("M715 660C560 660 420 600 372 452",True);t(575,600,"重新選件",34,700,G)
b=GR[2];path("M1985 1560C2160 1560 2280 1500 2328 1352",True);t(2130,1500,"再放一次",34,700,G)
b=GR[3];path("M1215 1560H894",True)
ORG=[(0,0),(1600,0),(1600,900),(0,900)];b=[]
def world(i,x,y):
    cx,cy,a=CELL[i];r=math.radians(a);x,y=(x-800)*Z,(y-450)*Z;return cx+x*math.cos(r)-y*math.sin(r),cy+x*math.sin(r)+y*math.cos(r)
p=lambda i,x:"%.0f %.0f"%world(i,x,330)
road=f"M{p(0,300)}L{p(0,1300)}C{p(0,1550)} {p(1,50)} {p(1,300)}L{p(1,1300)}C{p(1,1720)} {p(2,1720)} {p(2,1300)}L{p(2,300)}C{p(2,50)} {p(3,1550)} {p(3,1300)}L{p(3,300)}"
b.append(f'<path d="{road}" fill="none" stroke="{ROAD}" stroke-width="54" stroke-linecap="round"/><path d="{road}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="26 26"/>')
for (cx,cy,a),(ox,oy),g in zip(CELL,ORG,GR):b.append(f'<g transform="translate({cx} {cy}) rotate({a}) scale({Z}) translate({-ox-800} {-oy-450})">'+"".join(g)+"</g>")
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3520 1980" width="3520" height="1980" font-family="\'Noto Sans JP\',\'Noto Sans TC\',sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#00693e"/></marker></defs>'+f'<rect width="3520" height="1980" fill="{BG}"/>'+"".join(b)+"</svg>"
from playwright.sync_api import sync_playwright
(OUT/"流程圖.svg").write_text(svg,encoding="utf-8",newline="\n")
with sync_playwright() as p:
    e=p.chromium.launch(channel="msedge");g=e.new_page(viewport=dict(width=VW,height=VH),device_scale_factor=1.5);g.set_content(f'<body style="margin:0">{svg}');g.screenshot(path=str(OUT/"流程圖.png"));e.close()
