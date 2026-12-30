"""Draw the report figures for one IEEE column as PDF:  python draw_column.py   (needs playwright and Edge)"""
from pathlib import Path
from html import escape
G,PALE,INK,SUB,LINE="#00693e","#f1f4f2","#141414","#4c524f","#9aa39e"
OUT=Path(__file__).resolve().parent/"column"
class Fig:
    def __init__(s,h):s.h=h;s.b=[]
    def text(s,x,y,t,size=17,fill=INK,w=400,a="start"):s.b.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{escape(t)}</text>')
    def rect(s,x,y,w,h,fill="#fff",line=G,dash=""):s.b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{line}" stroke-width="1.8" stroke-dasharray="{dash}"/>')
    def box(s,x,y,w,h,title,lines=(),solid=False,ts=18,ls=16):
        s.rect(x,y,w,h,G if solid else "#fff");n=len(lines);top=y+(h-(n*20+ts))/2+ts-3
        s.text(x+w/2,top,title,ts,"#fff" if solid else G,700,"middle")
        for i,t in enumerate(lines):s.text(x+w/2,top+20*(i+1),t,ls,"#fff" if solid else INK,400,"middle")
    def arrow(s,x1,y1,x2,y2,both=False):s.b.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{INK}" stroke-width="2" marker-end="url(#a)" {"marker-start=\"url(#a)\"" if both else ""}/>')
    def svg(s):return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {s.h}" width="640" height="{s.h}" style="display:block" font-family="Arial, Helvetica, sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>'+"".join(s.b)+"</svg>")
figs={}

f=figs["overall"]=Fig(636)
for i,(n,sub) in enumerate((("Cognition / UI","web pages"),("Cyber","Raspberry Pi 4"),("Conversion","Raspberry Pi 4"),("Connected Things","parcel box"))):
    y=i*168;f.rect(1,y+1,638,124,PALE,PALE);f.text(10,y+22,n,18,G,700);f.text(630,y+22,sub,16,SUB,400,"end")
def row(y,items):
    for i,(t,l) in enumerate(items):f.box(8+i*158,y,150,84,t,l,ts=17)
row(33,(("Resident phone",("check item,","sign")),("Courier phone",("choose item,","scan QR code")),("Door screen",("ring bell,","show QR code")),("Control panel",("live log",))))
row(201,(("Dispatch check",("right courier,","right address")),("Signature check",("ECDSA P-256",)),("One-time code",("used once,","180 s")),("SQLite",("tasks, events,","keys"))))
f.box(8,369,300,84,"Mosquitto broker",("MQTT over TLS, port 8883",));f.box(332,369,300,84,"gateway.py",("USB serial lines to JSON",))
f.arrow(309,411,331,411,True)
f.box(8,537,218,84,"Sensors",("2 lid switches,","light, key switch"));f.box(250,537,140,84,"Arduino UNO",("doorbell.ino",),True);f.box(414,537,218,84,"Actuators",("servo latch, LEDs,","buzzer"))
f.arrow(227,579,249,579);f.arrow(391,579,413,579)
for y,t in ((126,"HTTPS through Cloudflare Tunnel"),(294,"MQTT publish / subscribe"),(462,"USB serial, 9600 baud")):f.arrow(320,y+2,320,y+40,True);f.text(332,y+27,t,16)

f=figs["flow"]=Fig(590)
N=("Courier","Door screen","Server","Resident","Box");L={n:64+i*128 for i,n in enumerate(N)}
for n,x in L.items():f.b.append(f'<path d="M{x} 38V588" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="5 6"/>');f.box(x-58,2,116,36,n,(),n=="Server",ts=17)
y=72
for i,(a,b,t,c) in enumerate((("Courier","Server","choose the item","assigned courier? right address?"),("Door screen","Server","press bell",""),("Server","Resident","live view",""),("Resident","Server","signature","signature valid?"),("Server","Door screen","QR code",""),("Courier","Server","scan the QR code","unused? on time? signature again?"),("Server","Box","unlock",""),("Box","Server","item found, locked",""),("Server","Resident","delivered",""))):
    x1,x2=L[a],L[b];d=1 if x2>x1 else -1;m=(x1+x2)/2;t=f"{i+1} {t}";w=len(t)*8.6
    f.b.append(f'<rect x="{m-w/2}" y="{y-22}" width="{w}" height="19" fill="#fff"/>');f.text(m,y-7,t,16.5,INK,700,"middle");f.arrow(x1+2*d,y,x2-2*d,y)
    if c:f.b.append(f'<rect x="326" y="{y+4}" width="{len(c)*7.9}" height="20" fill="#fff"/>');f.b.append(f'<text x="328" y="{y+20}" font-size="16" font-style="italic" fill="{SUB}">{escape(c)}</text>');y+=22
    y+=52

f=figs["endpoint"]=Fig(462)
f.text(1,18,"Sensors",18,G,700);f.text(639,18,"Actuators",18,G,700,"end")
f.box(245,30,150,316,"Arduino UNO",("doorbell.ino","","state machine:","READY, UNLOCK,","OPEN, LOAD,","CHECK, PASS,","LOCKING, DONE,","HOLD","","90 s limit"),True)
for i,(p,t,l,q,u,v) in enumerate((("D3","Inner lid switch","open / closed","D9","Servo SG90","outer door latch"),("D4","Outer door switch","open / closed","D6","Red LED","under clear floor"),("A0","Light sensor","in the inner lid","D7, D8","Green, red LED","done / attention"),("D12","Key switch","resident pick-up","D5","Buzzer","bell and result"))):
    y=30+i*82;f.box(1,y,184,70,t,(l,));f.box(455,y,184,70,u,(v,));f.arrow(186,y+42,244,y+42);f.arrow(396,y+42,454,y+42);f.text(214,y+34,p,15.5,INK,400,"middle");f.text(424,y+34,q,15.5,INK,400,"middle")
f.arrow(320,348,320,388,True);f.text(332,374,"USB: power, commands, status every 0.3 s",16)
f.box(100,390,440,70,"Raspberry Pi 4",("camera, 7-inch touchscreen, 5 V for the servo",))

f=figs["gateway"]=Fig(372)
f.rect(120,2,400,146,PALE,G,"7 6");f.text(320,24,"Raspberry Pi 4",17,G,700,"middle")
for i,(t,l) in enumerate((("UNO",("CSV lines",)),("gateway.py",("serial, MQTT",)),("Mosquitto",("port 8883",)),("lab.py",("Flask server",)),("Phones",("4G / Wi-Fi",)))):f.box(1+i*133.5,40,104,70,t,l,i==0,ts=17,ls=15.5)
for i in range(4):f.arrow(106+i*133.5,75,133.5+i*133.5,75,True)
f.text(1,136,"USB serial",16);f.text(320,136,"MQTT over TLS, client certificates",16,INK,400,"middle");f.text(639,136,"HTTPS",16,INK,400,"end")
for i,r in enumerate((("MQTT topic","Direction","Content"),("bell/B01/state","gateway to server","lids, light and phase"),("bell/B01/cmd","server to gateway","unlock; expires after 3 s"),("bell/B01/ring","server to gateway","sound the buzzer"),("bell/B01/ack","gateway to server","phase changed"))):
    y=190+i*42
    for x,t in zip((4,152,318),r):f.text(x+(0 if x<100 else 0),y,t,16.5,G if i==0 else INK,700 if i==0 else 400)
    f.b.append(f'<path d="M1 {y+13}H639" stroke="{LINE}"/>')

f=figs["backend"]=Fig(520)
f.box(1,2,170,62,"Phones, screen",("HTTPS requests",));f.arrow(172,33,204,33);f.box(205,2,180,62,"Login and role",("cookie, CSRF token",));f.arrow(386,33,418,33);f.box(419,2,220,62,"Flask, Waitress",("on the Raspberry Pi",),True)
f.arrow(529,65,529,87)
for i,(t,l) in enumerate((("1  May this courier ask?","dispatch table: courier, item, address"),("2  Did the resident sign this?","ECDSA over item, door, courier, time, nonce, handwriting"),("3  Is this code still good?","random 128-bit code, stored as a hash, used once, 180 s"))):
    y=88+i*90;f.box(1,y,638,66,t,(l,))
    f.arrow(320,y+67,320,y+89)
f.box(180,358,280,42,"Unlock command over MQTT",(),True)
f.text(1,430,"SQLite tables",18,G,700)
for i,(t,l) in enumerate((("dispatch",("who delivers",)),("orders",("purchases",)),("keys",("public keys",)),("tasks",("signatures",)),("events",("step times",)))):f.box(1+i*129.5,444,120,66,t,l)

f=figs["hours"]=Fig(178)
X=lambda h:150+(h-8)*43.5
f.text(1,24,"Monday to Friday",17,G,700)
for h in range(8,20):f.b.append(f'<path d="M{X(h)} 36V138" stroke="{LINE}" stroke-width=".8" stroke-dasharray="3 4"/>');f.text(X(h),156,str(h),15.5,SUB,400,"middle")
f.text(1,64,"Office job",17,INK,700);f.text(1,116,"Post office",17,INK,700)
def bar(a,b,y,c):f.b.append(f'<rect x="{X(a)}" y="{y}" width="{X(b)-X(a)}" height="30" fill="{c}"/>')
for a,b in ((8,9),(18,19)):bar(a,b,43,"#cfd5d1");f.text((X(a)+X(b))/2,62,"travel",13,INK,400,"middle")
bar(9,18,43,"#6b736e");f.text(X(13.5),64,"at work",16,"#fff",700,"middle")
for a,b in ((8,11.5),(12.5,16)):bar(a,b,95,G);f.text((X(a)+X(b))/2,116,"open",16,"#fff",700,"middle")
f.text(639,24,"Saturday, Sunday: post office closed",16,INK,700,"end");f.text(1,156,"Hour",15.5,SUB)

if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(channel="msedge")
        for n,f in figs.items():
            g=b.new_page();g.set_content(f'<style>@page{{margin:0}}body{{margin:0}}</style>{f.svg()}')
            g.pdf(path=str(OUT/(n+".pdf")),width="640px",height=f"{f.h+1}px",print_background=True,page_ranges="1");g.close()
        b.close()
