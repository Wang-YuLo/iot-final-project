"""Draw the slide and report diagrams as SVG and PNG:  python draw.py   (needs playwright and Edge)"""
from pathlib import Path
from html import escape
G,G2,PALE,INK,SUB,RED,LINE,BLUE="#0b9444","#0b9444","#e7f4ed","#1e293b","#475569","#e11d48","#94a3b8","#0284c7"
OUT=Path(__file__).resolve().parent
class Fig:
    def __init__(s,title,h=900):s.h=h;s.b=[];s.text(50,62,title,36,G,700)
    def text(s,x,y,t,size=22,fill=INK,w=400,a="start"):
        s.b.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{escape(t)}</text>')
    def rect(s,x,y,w,h,fill="#fff",line=G,sw=2.5,dash=""):
        s.b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{line}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
    def box(s,x,y,w,h,title,lines=(),solid=False,size=21):
        s.rect(x,y,w,h,G if solid else "#fff")
        gap=size*1.4;top=y+(h-(26+gap*len(lines)))/2+22
        s.text(x+w/2,top,title,25,"#fff" if solid else G,700,"middle")
        for i,t in enumerate(lines):s.text(x+w/2,top+gap*(i+1)+2,t,size,"#fff" if solid else INK,400,"middle")
    def arrow(s,x1,y1,x2,y2,label="",both=False,color=BLUE,dx=0,dy=-10,a="middle",size=20):
        s.b.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="3" marker-end="url(#a)" {"marker-start=\"url(#a)\"" if both else ""}/>')
        if label:s.text((x1+x2)/2+dx,(y1+y2)/2+dy,label,size,INK if color==BLUE else color,400,a)
    def svg(s):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 {s.h}" width="1600" height="{s.h}" font-family="Arial, Helvetica, sans-serif">'
            f'<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{BLUE}"/></marker></defs>'
            f'<rect width="1600" height="{s.h}" fill="#fff"/>'+"".join(s.b)+"</svg>")
figs={}

f=figs["01_overall_architecture"]=Fig("System architecture: four layers")
for i,(name,sub) in enumerate((("Cognition / UI","web pages"),("Cyber","Raspberry Pi 4"),("Conversion","Raspberry Pi 4"),("Connected Things","parcel box"))):
    y=100+i*200;f.rect(50,y,1500,140,PALE,PALE);f.text(70,y+64,name,25,G,700);f.text(70,y+94,sub,20,SUB)
for x,t,l in ((310,"Resident phone",("check photo, sign",)),(625,"Courier phone",("choose item, scan QR",)),(940,"Door screen",("ring bell, show QR",)),(1255,"Audience phones",("try to cheat it",))):f.box(x,115,275,110,t,l)
for x,t,l in ((310,"Dispatch check",("right courier, right door",)),(625,"Signature check",("ECDSA P-256",)),(940,"One-time ticket",("used once, 120 s",)),(1255,"SQLite",("tasks, events, keys",))):f.box(x,315,275,110,t,l)
f.box(310,515,590,110,"Mosquitto broker",("MQTT over TLS, port 8883",));f.box(940,515,590,110,"gateway.py",("USB serial lines to JSON messages",))
f.box(310,715,430,110,"Sensors",("2 lid switches, light, key",));f.box(780,715,310,110,"Arduino UNO",("doorbell.ino",),True);f.box(1130,715,400,110,"Actuators",("servo latch, LEDs, buzzer",))
f.arrow(605,303,605,237,"HTTPS through Cloudflare Tunnel",True,dx=16,dy=7,a="start")
f.arrow(605,503,605,437,"MQTT publish / subscribe",True,dx=16,dy=7,a="start")
f.arrow(1060,703,1060,637,"USB serial, 9600 baud",True,dx=16,dy=7,a="start")
f.arrow(740,770,768,770);f.arrow(1090,770,1118,770);f.arrow(900,570,928,570,"",True)
f.text(310,868,"The Pi camera (CSI) and the 7-inch touchscreen (DSI) connect directly to the Raspberry Pi.",20,SUB)

f=figs["02_endpoint"]=Fig("Connected Things: endpoint subsystem")
f.box(640,170,320,470,"Arduino UNO R3",("C++ (doorbell.ino)","","state machine","READY, UNLOCK, OPEN,","LOAD, CHECK, PASS,","LOCKING, DONE, HOLD","","90 s limit per delivery"),True)
f.text(50,130,"Sensors",25,G,700);f.text(1150,130,"Actuators",25,G,700)
for i,(p,t,l) in enumerate((("D3","Inner lid switch","closed or open"),("D4","Outer door switch","closed or open"),("A0","Light sensor","in the inner lid"),("D12","Key switch","resident pick-up"))):
    y=160+i*125;f.box(50,y,360,95,t,(l,));f.arrow(410,y+48,628,y+48,p)
for i,(p,t,l) in enumerate((("D9","Servo SG90","outer door latch"),("D6","Red LED","under the clear floor"),("D7 / D8","Green / red LED","done / needs attention"),("D5","Buzzer","bell and result"))):
    y=160+i*125;f.box(1190,y,360,95,t,(l,));f.arrow(960,y+48,1178,y+48,p)
f.box(420,740,760,110,"Raspberry Pi 4",("camera (CSI), 7-inch touchscreen (DSI), 5 V for the servo",));f.arrow(800,640,800,728,"USB: power, commands, status every 0.3 s",True,dx=16,dy=7,a="start")

f=figs["03_gateway_network"]=Fig("Conversion: network topology and gateway")
f.rect(400,110,790,330,PALE,G,2.5,"10 8");f.text(420,145,"Raspberry Pi 4 (Raspberry Pi OS, Debian 13)",22,G,700)
f.box(50,240,220,130,"UNO",("9 fields, CSV",),True);f.box(430,240,220,130,"gateway.py",("pyserial, paho",));f.box(690,240,210,130,"Mosquitto",("localhost:8883",));f.box(940,240,220,130,"lab.py",("Flask server",))
f.box(1330,130,220,90,"Resident",("4G / Wi-Fi",));f.box(1330,260,220,90,"Courier",("4G / Wi-Fi",));f.box(1330,390,220,90,"Audience",("4G / Wi-Fi",))
f.arrow(270,305,418,305,"USB",True);f.arrow(650,305,678,305,"",True);f.arrow(900,305,928,305,"",True);f.text(788,410,"MQTT over TLS, client certificates",20,INK,400,"middle")
for y in (175,305,435):f.arrow(1160,305,1318,y,"",True)
f.text(1240,500,"HTTPS",20,INK,700,"middle");f.text(1240,526,"Cloudflare Tunnel",20,INK,400,"middle")
f.text(50,590,"MQTT topics",25,G,700)
for i,r in enumerate((("Topic","From","To","Content"),("bell/B01/state","gateway","server","lid, light and phase, every 0.3 s"),("bell/B01/cmd","server","gateway","unlock once; expires after 3 s"),("bell/B01/ring","server","gateway","sound the buzzer"),("bell/B01/ack","gateway","server","phase changed"))):
    y=640+i*48
    for x,t in zip((60,420,620,820),r):f.text(x,y,t,22,SUB if i==0 else INK,700 if i==0 else 400)
    f.b.append(f'<path d="M50 {y+15}H1550" stroke="{LINE}"/>')

f=figs["04_backend"]=Fig("Cyber: backend subsystem")
f.box(50,140,300,100,"Phones, door screen",("HTTPS requests",));f.arrow(350,190,418,190)
f.box(430,140,360,100,"Login and role",("session cookie + CSRF token",));f.arrow(790,190,858,190);f.box(870,140,680,100,"Python 3, Flask, Waitress on Linux",("on-premise: everything runs on the Raspberry Pi",),True)
f.text(50,310,"Three gates before the latch can open",25,G,700)
for i,(t,l) in enumerate((("1  May this courier ask?",("dispatch table: courier, item,","address; then the bell is pressed")),("2  Did the resident sign this?",("ECDSA over item, door, courier,","session, time, nonce, handwriting")),("3  Is this ticket still good?",("random 128-bit ticket, stored as","a hash, valid once for 120 s")))):
    x=50+i*515;f.box(x,340,470,150,t,l)
    if i<2:f.arrow(x+470,415,x+503,415)
f.arrow(1315,490,1315,560,"all passed",dx=14,dy=7,a="start");f.box(1080,572,470,80,"Unlock command over MQTT",(),True)
f.text(50,725,"SQLite tables",25,G,700)
for i,(t,l) in enumerate((("dispatch","who delivers what"),("orders","what was bought"),("keys","public key only"),("tasks","signature, ticket hash"),("events","time of every step"))):f.box(50+i*304,750,284,100,t,(l,),size=20)

f=figs["05_ui_core_flow"]=Fig("Application and UI: one delivery",960)
L=dict(zip(("Courier phone","Door screen","Server","Resident phone","Box"),(170,485,800,1115,1430)))
for n,x in L.items():f.box(x-125,95,250,56,n,(),n=="Server");f.b.append(f'<path d="M{x} 151V930" stroke="{LINE}" stroke-width="2" stroke-dasharray="6 7"/>')
for i,(a,b,t,c) in enumerate((("Courier phone","Server","choose the item","assigned courier? right address?"),("Door screen","Server","press the bell",""),("Server","Resident phone","item + live camera",""),("Resident phone","Server","handwriting + signature","signature valid?"),("Server","Door screen","one-time QR",""),("Courier phone","Server","scan the QR","unused? not expired? signature again"),("Server","Box","unlock",""),("Box","Server","item detected, both lids closed, locked",""),("Server","Resident phone","delivered",""))):
    y=205+i*84;x1,x2=L[a],L[b];d=1 if x2>x1 else -1
    f.arrow(x1+4*d,y,x2-6*d,y);mid=(x1+x2)/2
    if a=="Box":mid=1115
    f.b.append(f'<rect x="{mid-len(t)*5.6-24}" y="{y-35}" width="{len(t)*11.2+48}" height="27" fill="#fff"/>')
    f.text(mid,y-14,f"{i+1}  {t}",21,INK,700,"middle")
    if c:f.b.append(f'<rect x="{812}" y="{y+8}" width="{len(c)*10+16}" height="29" fill="#fff"/>');f.text(818,y+30,c,19,RED,400)

f=figs["06_before_after"]=Fig("Before and after: nobody is home",720)
for x,t,c in ((330,"Before",SUB),(960,"After: this project",G)):f.rect(x,95,590,56,c,c);f.text(x+295,132,t,26,"#fff",700,"middle")
for i,(k,a,b) in enumerate((("This visit",("fails, unless an eligible","person can receive it"),("resident signs on the phone,","item goes into the box")),("Next step",("collect it at the post office","within 15 days"),("take it from the box","after work")),("Who may ask",("anyone at the door or","in a text message"),("only the courier assigned","to this item and address")),("Proof",("a signature on the","courier's slip"),("a signature tied to one item,","one door, one time")))):
    y=165+i*132;f.rect(50,y,265,118,PALE,PALE);f.text(70,y+67,k,25,G,700)
    for x,l in ((330,a),(960,b)):
        f.rect(x,y,590,118,"#fff",LINE,1.5)
        for j,t in enumerate(l):f.text(x+24,y+52+j*32,t,24)
f.text(50,705,"Collection period: Mail Handling Rules, Articles 48 and 50 (registered mail).",19,SUB)

if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(channel="msedge")
        for n,f in figs.items():
            (OUT/(n+".svg")).write_text(f.svg(),encoding="utf-8",newline="\n")
            g=b.new_page(viewport=dict(width=1600,height=f.h),device_scale_factor=1.5);g.set_content(f'<body style="margin:0">{f.svg()}');g.screenshot(path=str(OUT/(n+".png")));g.close()
        b.close()
