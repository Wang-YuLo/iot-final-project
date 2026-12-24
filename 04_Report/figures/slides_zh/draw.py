"""Slide versions of the diagrams: Chinese, large type (smallest 28 px of a 1600 px wide slide).  python draw.py"""
from pathlib import Path
from html import escape
G,PALE,INK,SUB,RED,LINE="#00693e","#f1f4f2","#141414","#5a5f5c","#c8202f","#9aa39e"
OUT=Path(__file__).resolve().parent
class Fig:
    def __init__(s,title):s.b=[];s.text(50,66,title,48,G,700)
    def text(s,x,y,t,size=32,fill=INK,w=700,a="start"):
        s.b.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{escape(t)}</text>')
    def rect(s,x,y,w,h,fill="#fff",line=G,sw=3,dash=""):
        s.b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{line}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
    def box(s,x,y,w,h,title,sub="",solid=False,size=36,ss=30):
        s.rect(x,y,w,h,G if solid else "#fff");c=y+h/2
        s.text(x+w/2,c+(-8 if sub else size*.36),title,size,"#fff" if solid else G,700,"middle")
        if sub:s.text(x+w/2,c+ss+6,sub,ss,"#fff" if solid else INK,400,"middle")
    def arrow(s,x1,y1,x2,y2,both=False):
        s.b.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{INK}" stroke-width="4" marker-end="url(#a)" {"marker-start=\"url(#a)\"" if both else ""}/>')
    def svg(s):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900" font-family="\'Noto Sans JP\', \'Noto Sans TC\', \'Microsoft JhengHei\', Arial, sans-serif">'
            f'<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>'
            f'<rect width="1600" height="900" fill="#fff"/>'+"".join(s.b)+"</svg>")
figs={}

f=figs["01_系統架構"]=Fig("四層架構")
for i,(n,e) in enumerate((("介面","Cognition / UI"),("伺服器","Cyber"),("轉換","Conversion"),("裝置","Connected Things"))):
    y=100+i*208;f.rect(50,y,1500,146,PALE,PALE);f.text(72,y+66,n,40,G);f.text(72,y+112,e,28,SUB,400)
def row(i,items):
    w=(1200-20*(len(items)-1))/len(items)
    for j,t in enumerate(items):f.box(335+j*(w+20),100+i*208+18,w,110,*t)
row(0,(("住戶手機","核對、簽名"),("送貨員手機","選件、掃 QR Code"),("門口螢幕","按鈴、顯示 QR"),("戰情室","即時紀錄")))
row(1,(("派件檢查","人、件號、地址"),("驗章","ECDSA P-256"),("開箱 QR Code","只能用一次"),("SQLite","簽收紀錄")))
row(2,(("Mosquitto","MQTT broker"),("gateway.py","USB 轉 MQTT")))
row(3,(("感測器","開關、光線、鑰匙"),("Arduino UNO","控制箱子",True),("致動器","馬達、燈、蜂鳴器")))
for i,t in enumerate(("HTTPS，經 Cloudflare Tunnel","MQTT over TLS","USB serial")):
    y=246+i*208;f.arrow(935,y+6,935,y+56,True);f.text(965,y+42,t,30)

f=figs["02_箱子的裝置"]=Fig("箱子：Connected Things")
f.text(50,138,"感測器",36,SUB);f.text(1130,138,"致動器",36,SUB)
f.box(620,160,360,480,"Arduino UNO","依步驟控制箱子",True,44,34)
for i,(p,t) in enumerate((("D3","內蓋開關"),("D4","外門開關"),("A0","光感測器"),("D12","鑰匙開關"))):
    y=160+i*126;f.box(50,y,420,102,t,size=40);f.arrow(470,y+51,608,y+51);f.text(538,y+38,p,30,INK,700,"middle")
for i,(p,t) in enumerate((("D9","門鎖馬達 SG90"),("D6","箱內紅燈"),("D7, D8","綠燈、紅燈"),("D5","蜂鳴器"))):
    y=160+i*126;f.box(1130,y,420,102,t,size=40);f.arrow(980,y+51,1118,y+51);f.text(1048,y+38,p,30,INK,700,"middle")
f.box(330,740,940,124,"Raspberry Pi 4","接相機和 7 吋觸控螢幕",size=40,ss=34);f.arrow(800,640,800,728,True);f.text(828,696,"USB serial",32)

f=figs["03_網路與閘道"]=Fig("網路與閘道：Conversion")
f.rect(330,100,870,330,PALE,G,3,"12 9");f.text(355,150,"Raspberry Pi 4",36,G)
f.box(50,205,210,150,"Arduino","UNO",True);f.box(355,205,230,150,"gateway.py","閘道",size=34);f.box(650,205,230,150,"Mosquitto","MQTT broker");f.box(945,205,230,150,"Flask","網站伺服器")
f.arrow(260,280,343,280,True);f.arrow(585,280,638,280,True);f.arrow(880,280,933,280,True);f.text(286,190,"USB",28,INK,700,"middle");f.text(765,405,"MQTT over TLS",32,INK,700,"middle")
for y,t in ((100,"住戶手機"),(215,"送貨員手機"),(330,"全班手機")):f.box(1330,y,220,100,t,size=36);f.arrow(1175,280,1318,y+50,True)
f.text(1550,478,"HTTPS，經 Cloudflare Tunnel",32,INK,700,"end")
f.text(50,550,"MQTT topics",40,G)
for i,(a,b,c) in enumerate((("bell/B01/state","箱子 → 伺服器","門、光線、步驟，每 0.3 秒"),("bell/B01/cmd","伺服器 → 箱子","開鎖一次，3 秒內有效"),("bell/B01/ring","伺服器 → 箱子","門鈴響"),("bell/B01/ack","箱子 → 伺服器","步驟改變了"))):
    y=620+i*76;f.text(50,y,a,34);f.text(480,y,b,34,SUB,400);f.text(880,y,c,34,INK,400);f.b.append(f'<path d="M50 {y+24}H1550" stroke="{LINE}" stroke-width="1.5"/>')

f=figs["04_開箱前三道檢查"]=Fig("伺服器：開箱前三道檢查")
for i,(n,t,l) in enumerate((("1","送貨員對嗎？",("查派件表：","人、件號、地址")),("2","是住戶簽的嗎？",("用公鑰驗章","ECDSA P-256")),("3","QR Code 有效嗎？",("只能用一次","180 秒內有效")))):
    x=50+i*515;f.rect(x,110,470,350,PALE,PALE);f.text(x+30,200,n,72,G);f.text(x+30,280,t,44)
    for j,k in enumerate(l):f.text(x+30,346+j*52,k,36,SUB,400)
    if i<2:f.arrow(x+474,285,x+509,285)
f.arrow(800,466,800,526);f.text(830,508,"全部通過",34);f.box(450,540,700,110,"送出開鎖指令","",True,46)
f.text(50,720,"SQLite 資料表",36,G)
for i,(t,l) in enumerate((("dispatch","派件"),("orders","訂單"),("keys","只存公鑰"),("tasks","簽收"),("events","時間紀錄"))):f.box(50+i*304,745,284,125,t,l,ss=32)

f=figs["05_一次投遞流程"]=Fig("一次投遞")
L=dict(zip("CDSRB",(170,485,800,1115,1430)))
for k,n in zip("CDSRB",("送貨員手機","門口螢幕","伺服器","住戶手機","箱子")):
    x=L[k];f.b.append(f'<path d="M{x} 160V885" stroke="{LINE}" stroke-width="2.5" stroke-dasharray="7 8"/>');f.box(x-140,95,280,70,n,"",k=="S",40)
def mask(x,y,t,size,fill,w=700):
    n=sum(size if ord(c)>255 else size*.62 for c in t);f.b.append(f'<rect x="{x-n/2-8}" y="{y-size}" width="{n+16}" height="{size*1.25}" fill="#fff"/>');f.text(x,y,t,size,fill,w,"middle")
for i,(a,b,t,c) in enumerate((("C","S","選件","派給這位嗎？"),("D","S","按鈴",""),("S","R","件號＋即時影像",""),("R","S","簽名＋簽章","驗章通過嗎？"),("S","D","一次性 QR Code",""),("C","S","掃描 QR Code","還沒用過嗎？"),("S","B","開鎖",""),("B","S","有物、關門、上鎖",""),("S","R","投遞完成",""))):
    y=230+i*79;x1,x2=L[a],L[b];d=1 if x2>x1 else -1;f.arrow(x1+4*d,y,x2-6*d,y)
    mask((x1+x2)/2 if abs(x2-x1)<400 else 328 if a=="C" else (x1+x2)/2,y-13,f"{i+1} {t}",33,INK)
    if c:mask(957 if a!="R" else 643,y+11,c,33,RED)

f=figs["06_使用前後"]=Fig("沒人在家時，前後差在哪")
for x,t,c in ((290,"以前",SUB),(930,"使用後",G)):f.rect(x,100,620,76,c,c);f.text(x+310,153,t,42,"#fff",700,"middle")
for i,(k,a,b) in enumerate((("這一趟",("沒有人簽收，","東西被帶回去"),("在手機上簽名，","東西放進箱子")),("怎麼拿",("15 天內","自己去郵局領"),("回家後","從箱子拿")),("誰能送",("自稱物流的人","都可以按門鈴"),("派到這件的送貨員，","或住戶同意的訪客")),("簽名",("簽在","送貨員的簽單上"),("綁定這一件、","這一戶、這個時間")))):
    y=190+i*162;f.rect(50,y,226,148,PALE,PALE);f.text(163,y+88,k,42,G,700,"middle")
    for x,l,w in ((290,a,400),(930,b,700)):
        f.rect(x,y,620,148,"#fff",LINE,2)
        for j,t in enumerate(l):f.text(x+32,y+62+j*54,t,40,INK,w)
f.text(50,880,"15 天：掛號郵件，《郵件處理規則》第 48、50 條",28,SUB,400)

f=figs["07_多箱與MQTT"]=Fig("多個收件箱，為什麼用 MQTT")
def path(x1,y1,x2,y2,c,w=4,start=False):
    f.b.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#{"r" if c==RED else "a"})" {"marker-start=\"url(#a)\"" if start else ""}/>')
f.b.append(f'<defs><marker id="r" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="{RED}"/></marker></defs>')
f.box(700,120,250,540,"Mosquitto","MQTT broker",True,40,32)
for i,(n,t) in enumerate((("B01","這次做的"),("B02","規劃"),("B03","規劃"))):
    y=120+i*195;f.rect(50,y,300,150,"#fff",G,3,"" if i==0 else "12 9")
    f.text(200,y+66,f"{i+1} 號箱",40,G,700,"middle");f.text(200,y+116,"UNO＋Pi，"+t,30,INK if i==0 else SUB,400,"middle")
    path(356,y+(100 if i==0 else 75),688,y+(100 if i==0 else 75),INK,4,True)
    f.text(522,y+(142 if i==0 else 58),f"頻道 bell/{n}",30,INK,700,"middle")
path(690,155,362,155,RED,7);f.text(526,138,"開鎖",36,RED,700,"middle")
f.box(1210,300,340,180,"網站伺服器","大家共用一台",False,42,32);path(956,410,1198,410,INK,4,True)
path(1202,350,962,350,RED,7);f.text(1084,332,"1 號箱開鎖",36,RED,700,"middle")
f.box(1210,120,340,100,"住戶、送貨員手機",size=36);path(1380,226,1380,290,INK,4,True);f.text(1402,270,"HTTPS",30)
f.rect(50,700,1500,170,PALE,PALE)
for y,a,b in ((768,"箱子主動連出去","伺服器不用連進每一戶的家用網路"),(834,"一戶一個頻道","只有 1 號箱收到開鎖，加一戶就加一個頻道")):f.text(80,y,a,38,G);f.text(430,y,b,36,INK,400)

f=figs["08_系統硬軟體架構"]=Fig("系統硬軟體架構")
for x,a in ((300,"硬體"),(935,"軟體")):f.rect(x,92,615,56,G,G);f.text(x+307,133,a,38,"#fff",700,"middle")
for i,(n,e,h,s) in enumerate((("介面","Cognition / UI",("手機、觸控螢幕、筆電","住戶和送貨員、門口、戰情室"),("網頁：HTML、CSS、JavaScript","手機簽章、掃描 QR Code")),
 ("伺服器","Cyber",("Raspberry Pi 4","Raspberry Pi OS，接門口相機"),("Python：Flask、SQLite","派件檢查、驗章、一次性 QR Code")),
 ("轉換","Conversion",("Raspberry Pi 4","同一台，用 USB 接 UNO"),("gateway.py、Mosquitto","把 USB 訊息轉成 MQTT")),
 ("裝置","Connected Things",("Arduino UNO R3","開關、光感測器、鑰匙、馬達、燈、蜂鳴器"),("C++：doorbell.ino","控制門鎖、判斷有沒有放東西")))):
    y=160+i*188;f.rect(50,y,1500,136,PALE,PALE);f.text(68,y+62,n,42,G);f.text(68,y+104,e,26,SUB,400)
    f.box(300,y+10,615,116,*h,size=38,ss=31);f.box(935,y+10,615,116,*s,size=38,ss=31)
    if i<3:f.arrow(800,y+140,800,y+184,True);f.text(830,y+173,("HTTPS，經 Cloudflare Tunnel","MQTT over TLS","USB serial")[i],30)

if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(channel="msedge");g=b.new_page(viewport=dict(width=1600,height=900),device_scale_factor=2)
        for n,f in figs.items():
            (OUT/(n+".svg")).write_text(f.svg(),encoding="utf-8",newline="\n")
            g.set_content(f'<body style="margin:0">{f.svg()}');g.screenshot(path=str(OUT/(n+".png")))
            bad=g.evaluate("()=>[...document.querySelectorAll('text')].filter(t=>{const b=t.getBBox();return b.x<0||b.x+b.width>1590||b.y+b.height>900}).map(t=>t.textContent)")
            if bad:print(n,bad)
        b.close()
