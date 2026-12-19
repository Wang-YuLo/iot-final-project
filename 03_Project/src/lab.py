"""Local single-user teaching rig. No network access or hardware required."""
import argparse, csv, io, json, secrets, time, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

try:
    import qrcode
    import qrcode.image.svg
except ImportError:
    qrcode = None

ROOT = Path(__file__).resolve().parent
mutex = threading.RLock()
log = []
client = None
serial_port = None
device = "電腦模擬"
cfg = None
last = 0
last_bell = False
band = []
pending = None
s = dict(phase="待機", item="A101", count=0, inner=True, outer=True, light=300,
         motor="鎖定", note="請先按門鈴", sid=0, code="", used="", expiry=0)

def report(msg):
    s["note"] = msg
    log.append([time.strftime("%H:%M:%S"), s["sid"], s["item"], s["phase"],
                int(s["outer"]), int(s["inner"]), s["light"], s["count"], s["motor"], msg])

def move(target):
    global pending
    if cfg.mode == "sim":
        s["motor"] = target
        return
    op = secrets.token_hex(5)
    pending = (op, target, time.monotonic())
    s["motor"] = "等待回報"
    cmd = ("U" if target == "釋放" else "L") + op
    if serial_port:
        serial_port.write((cmd+"\n").encode())
    else:
        client.publish("bell/B01/cmd",cmd)

def check():
    p = s["phase"]
    if p in ("待簽名","待核銷") and time.monotonic() >= s["expiry"]:
        s.update(phase="已逾時",code="")
        report("已逾時，請取件復歸")
    if cfg.mode!="sim" and (time.monotonic()-last>2 or
            (pending and time.monotonic()-pending[2]>2)):
        if s["phase"]!="離線":
            s.update(phase="離線",code="",motor="未知")
            report("未收到裝置資料或動作回報，檢查後復歸")

def evaluate():
    p=s["phase"]
    if pending or p not in ("等開外門","等開內蓋","放件中","等關外門","待處理"):
        return
    if p=="等開外門" and not s["outer"]:
        s["phase"]="等開內蓋"
        report("請打開內蓋")
    elif p=="等開內蓋" and not s["inner"] and not s["outer"]:
        s["phase"]="放件中"
        report("請放入物品，再關內蓋")
    elif p=="放件中" and s["inner"] and not s["outer"]:
        s["phase"]="等關外門"
        report("請關外門")
    elif p=="等關外門" and not s["inner"]:
        s["phase"]="放件中"
    elif p in ("等開內蓋","放件中") and s["outer"]:
        s["phase"]="待處理"
        report("順序錯誤，人工檢查後復歸")
    elif p=="等關外門" and s["outer"] and s["inner"] and len(band)>=3:
        if max(band)<=cfg.low:
            s["phase"]="交付完成" if cfg.mode=="sim" else "等鎖定回報"
            move("鎖定")
            report("有物，送出鎖定命令")
        else:
            s["phase"]="待處理"
            report("空關或讀值不確定，不上鎖")

def action(a,d):
    global pending
    check()
    p=s["phase"]
    if a=="reset":
        if cfg.mode!="sim" and (time.monotonic()-last>2 or not s["inner"] or
                not s["outer"] or len(band)<3 or min(band)<cfg.high):
            return report("請確認裝置在線、移走物品並關妥兩蓋")
        if pending and time.monotonic()-pending[2]<2:
            return report("請等待馬達回報")
        pending=None
        s.update(phase="待機",code="",inner=True,outer=True,expiry=0)
        if cfg.mode=="sim":
            s["light"]=300
        move("鎖定")
        return report("已復歸，累計開閂次數保留")
    if a=="replay":
        return report("拒絕重掃，票已使用" if s["used"] else "還沒有用過的票")
    if a=="redeem" and d.get("code") and d["code"]==s["used"]:
        return report("拒絕重掃，票已使用")
    if pending or p=="離線":
        return report("裝置未就緒，請檢查後復歸")
    if a=="bell" and p=="待機":
        if cfg.mode!="sim" and not d.get("physical"):
            return report("請按實體 D2")
        if d.get("courier")!="D01" or d.get("item") not in ("A101","R17"):
            return report("未指派，拒絕建立任務")
        if not (s["inner"] and s["outer"] and s["light"]>=cfg.high):
            return report("請先確認兩蓋關閉且空箱")
        s.update(item=d["item"],sid=s["sid"]+1,phase="待簽名",expiry=time.monotonic()+120)
        return report("核對件號，請在白框簽名")
    if a=="sign" and p=="待簽名" and d.get("sid")==s["sid"] and d.get("ink"):
        s.update(phase="待核銷",code="RS1."+secrets.token_hex(16))
        return report("已簽名，尚未開閂")
    if a=="redeem" and p=="待核銷" and secrets.compare_digest(s["code"].encode(),str(d.get("code")).encode()):
        s.update(used=s["code"],code="",phase="等開外門",count=s["count"]+1)
        move("釋放")
        return report("核銷一次，請開外門")
    if cfg.mode=="sim" and a in ("outer","inner","put") and p in (
            "等開外門","等開內蓋","放件中","等關外門"):
        if a=="put":
            if p!="放件中": return report("請先打開兩蓋")
            s["light"]=40
            report("已放入物品")
        else:
            s[a]=not s[a]
        band[:]=[s["light"]]*3
        return evaluate()
    report("拒絕操作，請確認目前階段、筆跡和票號")

selection=dict(item="A101",courier="D01")
def receive(line):
    global last,last_bell,pending
    with mutex:
        if line.startswith("ACK,"):
            if pending and line[4:]==pending[0] and s["phase"]!="離線":
                s["motor"]=pending[1]
                pending=None
                if s["phase"]=="等鎖定回報": s["phase"]="交付完成"
                report("UNO 已執行指令，仍需目視確認")
            return
        try: bell,inner,outer,dark,lit,diff=map(int,line.split(","))
        except ValueError: return
        last=time.monotonic()
        old=(s["inner"],s["outer"])
        s.update(inner=bool(inner),outer=outer==cfg.closed,light=diff*cfg.direction)
        if old!=(s["inner"],s["outer"]): band.clear()
        band.append(s["light"])
        del band[:-3]
        if bell and not last_bell: action("bell",dict(selection,physical=True))
        last_bell=bool(bell)
        evaluate()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,data,kind="application/json"):
        if isinstance(data,str): data=data.encode()
        self.send_response(200)
        self.send_header("Content-Type",kind+"; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/": return self.send((ROOT/"lab.html").read_bytes(),"text/html")
        with mutex:
            check()
            if path=="/state":
                view={k:v for k,v in s.items() if k not in ("used","expiry")}
                view.update(device=device,qr=bool(qrcode),left=max(0,int(s["expiry"]-time.monotonic())))
                return self.send(json.dumps(view))
            if path=="/qr" and qrcode and s["code"]:
                img=qrcode.make(s["code"],image_factory=qrcode.image.svg.SvgPathImage)
                return self.send(img.to_string(),"image/svg+xml")
            if path=="/log.csv":
                out=io.StringIO()
                csv.writer(out).writerows([["時間","任務","件號","階段","外關","內關","光差","開閂命令","馬達","事件"]]+log)
                return self.send("\ufeff"+out.getvalue(),"text/csv")
        self.send_error(404)
    def do_POST(self):
        if self.path!="/action" or self.headers.get("X-Lab")!="1" or self.headers.get("Host")!="127.0.0.1:8080":
            return self.send_error(403)
        size=int(self.headers.get("Content-Length","0"))
        if size>4096: return self.send_error(413)
        d=json.loads(self.rfile.read(size))
        with mutex:
            if d["a"]=="select":
                selection.update(item=d["item"],courier=d["courier"])
                report("選件完成，請按實體 D2")
            else:
                d.pop("physical",None)
                action(d["a"],d)
        self.send("{}")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--mode",choices=["sim","usb","mqtt"],default="sim")
    ap.add_argument("--port")
    ap.add_argument("--closed",type=int,choices=(0,1),default=0)
    ap.add_argument("--direction",type=int,choices=(-1,1),default=1)
    ap.add_argument("--low",type=int,default=100)
    ap.add_argument("--high",type=int,default=200)
    cfg=ap.parse_args()
    if cfg.low>=cfg.high: ap.error("low must be below high")
    if cfg.mode!="sim":
        s.update(phase="離線",motor="未知",note="收到讀值後請按取件復歸")
        if cfg.mode=="usb":
            import serial
            serial_port=serial.Serial(cfg.port,9600,timeout=1)
            def read_usb():
                while True: receive(serial_port.readline().decode(errors="ignore").strip())
            threading.Thread(target=read_usb,daemon=True).start()
            device="USB "+cfg.port
        else:
            import paho.mqtt.client as mqtt
            client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
            def connect(c,*args):
                for t in ["state","ack"]: c.subscribe("bell/B01/"+t)
            client.on_connect=connect
            client.on_message=lambda c,u,m: receive(m.payload.decode(errors="ignore"))
            client.connect("127.0.0.1")
            client.loop_start()
            device="MQTT B01"
    server=HTTPServer(("127.0.0.1",8080),Handler)
    print("http://127.0.0.1:8080",flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
