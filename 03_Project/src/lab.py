"""Single-bell teaching application. Run on the Pi. Never use real identities."""
import argparse, base64, csv, hashlib, io, json, os, re, secrets, sqlite3, threading, time
from collections import deque
from datetime import datetime,timedelta,timezone
from pathlib import Path
import qrcode
from PIL import Image,ImageDraw,ImageFont
from flask import Flask, request, session, jsonify, abort, Response
from cryptography.hazmat.primitives.asymmetric import ec,utils
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.exceptions import InvalidSignature
from gateway import HOME, ROOT, broker, parse

HERE=Path(__file__).resolve().parent
app=Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=250000,SESSION_COOKIE_SAMESITE="Strict",
                  SESSION_COOKIE_HTTPONLY=True,PERMANENT_SESSION_LIFETIME=6*3600)
app.secret_key=secrets.token_bytes(32)
lock=threading.RLock()
camera=None
last={}
last_at=0
visit=None     # someone rang without a delivery: id, state (ringing opening refused done check), since, op
announce=None
sent_at=0
stage=1
db=None
ticket=""
codes={}
attempts={}
send=None
# Classroom: everyone joins as a resident or a courier, the panel makes one of each genuine. Memory only.
people={}      # phone id -> number, role, genuine role, one-time link
crowd_log=deque(maxlen=60)   # what the server did with each signature and scan, for the panel
tries=0
linked=True    # the resident can disconnect the bell
used_ticket=""
players=dict(sid="",n=())   # the two genuine phones of the latest classroom delivery
closed=""      # a finished delivery that the screens no longer show; its record stays in the database
# What the courier sees after signing: 1 the watermarked signature, 2 only the result. The panel switches it.
view=1
roles={"U01":"resident","D01":"courier","D02":"courier","B01":"display","H01":"panel"}
# One-time sign-in links, so that a classmate can take a role on their own phone without a password.
# Using a link signs out the phone that held the role before (its session generation is outdated).
invites={}
turn={}
# Made-up people, senders and numbers. The last four digits are what people read out loud.
BOOK,LETTER,SCAM,OTHER="721603584192","38520110617018","905512736408","721603587735"
items={BOOK:("包裹","拾頁書店","D01","B01",True),
       LETTER:("掛號","臺大教務處","D01","B01",False),
       SCAM:("包裹","超值嚴選賣場","D01","B01",False),
       OTHER:("包裹","巷口五金行","D02","B02",True)}
NAMES={"U01":"吳爾羅","D01":"宋達誠","D02":"賈明章"}
names=dict(NAMES)   # what people call themselves, until the next restart
LOOK=60    # seconds the resident has to look at the camera and decide
CLASS=300  # the same with the whole class signing and scanning
WAIT=180   # seconds from the bell to the scan, including the classroom attack
def sha(buf):return hashlib.sha256(buf).hexdigest()
def task():
    return db.execute("SELECT * FROM tasks ORDER BY rowid DESC LIMIT 1").fetchone()
def event(what,detail=""):
    t=task()
    db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?)",
       (time.time(),t["sid"] if t else "",what,detail,last.get("phase",""),
        last.get("base"),last.get("delta"),last.get("op","")))
def update(status):
    db.execute("UPDATE tasks SET status=? WHERE sid=?",(status,task()["sid"]))
    event(status)
def setup(level):
    global stage,db,codes,ticket,last,last_at,visit,view,linked,tries,closed
    view=1
    linked=True
    tries=0
    people.clear()
    crowd_log.clear()
    invites.clear()
    turn.clear()
    visit=None
    names.update(NAMES)
    stage=level
    ticket=""
    last={}
    last_at=0
    HOME.mkdir(exist_ok=True,parents=True,mode=0o700)
    path=HOME/"codes.json"
    codes=json.loads(path.read_text()) if path.exists() else {}
    if set(roles)-set(codes):
        codes={k:codes.get(k) or secrets.token_urlsafe(14) for k in roles}
        path.touch(mode=0o600)
        path.write_text(json.dumps(codes,indent=2))
    codes["H01"]="0304"   # panel password, the same on every Pi
    db=sqlite3.connect(HOME/"bell.sqlite",check_same_thread=False,isolation_level=None)
    db.row_factory=sqlite3.Row
    db.executescript("""
      CREATE TABLE IF NOT EXISTS tasks(sid TEXT PRIMARY KEY,item TEXT,courier TEXT,
      status TEXT,deadline INTEGER,nonce TEXT,stage INTEGER,boot TEXT,issued INTEGER,
      ink BLOB,sig BLOB,digest TEXT,ticket_hash TEXT UNIQUE,op TEXT UNIQUE);
      CREATE TABLE IF NOT EXISTS events(ts REAL,sid TEXT,event TEXT,detail TEXT,
      phase TEXT,baseline INTEGER,delta INTEGER,op TEXT);
      CREATE TABLE IF NOT EXISTS keys(owner TEXT PRIMARY KEY,spki BLOB);
      CREATE TABLE IF NOT EXISTS dispatch(item TEXT PRIMARY KEY,kind TEXT,sender TEXT,
      courier TEXT,bell TEXT);
      CREATE TABLE IF NOT EXISTS orders(item TEXT PRIMARY KEY);
    """)
    for item,(kind,sender,driver,addr,ordered) in items.items():
        db.execute("INSERT OR IGNORE INTO dispatch VALUES(?,?,?,?,?)",(item,kind,sender,driver,addr))
        if ordered:db.execute("INSERT OR IGNORE INTO orders VALUES(?)",(item,))
    # Never reissue a command after restart.
    t=task()
    if t and t["status"] in ("選件","待簽名","待核銷"):update("已失效")
    if t and t["status"]=="已核銷":update("待處理")
    # A restart begins at the idle page. An unclear delivery stays until the box is ready again.
    t=task()
    closed=t["sid"] if t and t["status"]!="待處理" else ""

def assigned(driver,item):
    return db.execute("SELECT 1 FROM dispatch WHERE item=? AND courier=? AND bell='B01'",
                      (item,driver)).fetchone() is not None
def ticket_ok(t,code):
    """The one test every scanned or guessed ticket has to pass."""
    return bool(t) and t["status"]=="待核銷" and secrets.compare_digest(t["ticket_hash"],sha(code.encode()))
def online():return time.monotonic()-last_at<2 and bool(last)
def available():return online() and last["phase"]=="READY"
def ringable():return online() and last["phase"] in ("READY","DONE")   # after a delivery the bell still shows who is there
def happened(state):
    visit.update(state=state,at=time.monotonic())
    event("訪客",{"ringing":"按鈴","opening":"住戶開門","refused":"住戶不開門","done":"已投入","check":"箱子要檢查"}[state])
def follow():
    """Move the visitor along: the resident decides, then the box reports how it went."""
    global visit
    if not visit:return
    state,age=visit["state"],time.monotonic()-visit["at"]
    if state=="ringing" and (age>LOOK or not ringable()):visit=None
    elif state=="refused" and age>10:visit=None
    elif state=="opening":
        if not online() or visit["boot"]!=last.get("boot") or (last.get("op")!=visit["op"] and age>5):happened("check")
        elif last.get("op")==visit["op"] and last["phase"] in ("DONE","HOLD"):
            happened("done" if last["phase"]=="DONE" else "check")
            visit["when"]=time.time()
    elif available() and (state=="done" or age>15):visit=None   # the key emptied and relocked the box
def expire():
    global ticket
    follow()
    t=task()
    if not t:return
    if t["status"] in ("選件","待簽名","待核銷") and (time.time()>=t["deadline"] or
       not available() or t["boot"]!=last.get("boot")):
        ticket=""
        update("已失效")
    if t["status"]=="已核銷" and (not online() or t["boot"]!=last.get("boot") or
       (last.get("op")!=t["op"] and time.time()>sent_at+5)):
        update("待處理")
def receive(p):
    global last,last_at,closed
    with lock:
        if abs(time.time()-p["ts"])>2:return
        prev=last
        # Turned by key: the box stays open for free use until it is empty, closed and the key is OFF.
        p["freed"]=p["phase"]=="BOOT" and (p.get("pickup")==1 or bool(prev.get("freed")) and prev.get("boot")==p["boot"])
        if p["boot"]==prev.get("boot") and p["seq"]<=prev["seq"]:return
        last=p
        last_at=time.monotonic()
        if p["phase"]!=prev.get("phase"):event("UNO",p["phase"])
        t=task()
        # The key emptied and relocked the box, so every screen goes back to idle.
        if t and p["phase"]=="READY" and prev.get("phase") not in (None,"READY") and t["status"] in ("已交付","待處理") and t["sid"]!=closed:
            closed=t["sid"]
            # The next round needs two new phones: the class has just seen who was genuine.
            if t["status"]=="已交付":
                for q in people.values():
                    if not q.get("spent"):continue   # picked for the next round already
                    if q["real"]=="U01":db.execute("DELETE FROM keys WHERE owner='U01'")
                    q.update(real="",spent=False)
        expire()
        t=task()
        if not t:return
        if t["status"]=="已核銷" and p["op"]==t["op"]:
            if p["phase"]=="DONE":update("已交付")
            if p["phase"]=="HOLD":update("待處理")

def record(t,digest):
    return "|".join(["RS1",t["item"],"B01","U01",t["courier"],t["sid"],str(t["issued"]),
                     str(t["deadline"]),t["nonce"],digest]).encode("ascii")
def invite(uid,seconds):
    invites[uid]=(secrets.token_urlsafe(16),time.monotonic()+seconds)
    return invites[uid][0]
def in_use():
    t=task()
    return bool(visit and visit["state"]=="opening") or bool(t) and t["status"] in ("選件","待簽名","待核銷","已核銷")
def claim(code):
    """Role for a valid unused link, or None. The new phone replaces the old one, including its key."""
    for uid,(token,end) in list(invites.items()):
        if secrets.compare_digest(token.encode(),code.encode()) and time.monotonic()<end:
            del invites[uid]
            turn[uid]=turn.get(uid,0)+1
            if uid=="U01":db.execute("DELETE FROM keys WHERE owner='U01'")
            event("換手機",uid)
            return uid
    return None
def registered():
    return db.execute("SELECT spki FROM keys WHERE owner='U01'").fetchone()
def verify(t,digest,sig):return signed(record(t,digest),sig)
def signed(message,sig):
    """Was this message signed by the key of the resident's own phone?"""
    return bool(registered()) and checked(registered()[0],message,sig)
def checked(spki,message,sig):
    if len(sig)!=64:return False
    key=serialization.load_der_public_key(spki)
    if not isinstance(key,ec.EllipticCurvePublicKey) or not isinstance(key.curve,ec.SECP256R1):return False
    der=utils.encode_dss_signature(int.from_bytes(sig[:32],"big"),int.from_bytes(sig[32:],"big"))
    try:key.verify(der,message,ec.ECDSA(hashes.SHA256()))
    except (InvalidSignature,ValueError):return False
    return True

def tampered(t):
    """Re-run the same check on altered copies, for the projector: only the original record may pass."""
    other=LETTER if t["item"]!=LETTER else BOOK
    return [["原本這一筆",verify(t,t["digest"],t["sig"])],
            [f"同一個簽名，件號換成 {other[-4:]}",verify(dict(t,item=other),t["digest"],t["sig"])],
            ["同一件，簽名換成另一張",verify(t,sha(t["ink"]+b"x"),t["sig"])]]
def when(t,name):
    row=db.execute("SELECT ts FROM events WHERE sid=? AND event=? ORDER BY rowid DESC LIMIT 1",
                   (t["sid"],name)).fetchone()
    return row[0] if row else None
def sees_ink():return stage==1 or view==1
def receipt(t):
    if not t["op"]:return ""
    return ("已簽收" if sees_ink() else "簽章已驗證")+" · "+masked(names["U01"])
def masked(n):return n if len(n)<2 else n[0]+"〇"*max(1,len(n)-2)+(n[-1] if len(n)>2 else "")
def clean(n):
    """A name someone typed: one short line of printable text."""
    return "".join(c for c in " ".join(str(n).split()) if c.isprintable())[:12].strip()
def label(p):return f"手機 {p['n']}"   # numbers only: names stay on the phones
def stamp(uid,t):
    """Watermark text this viewer may see now, or None."""
    text={"待核銷":"PENDING","已核銷":"PENDING","已交付":"DELIVERED","待處理":"CHECK BOX"}.get(t["status"])
    if not text or not t["ink"]:return None
    if uid in ("U01","H01"):return text   # H01 is the classroom panel
    if uid==t["courier"] and sees_ink():return text
    # Stage 1 also shows the handwriting at the door. Later stages do not.
    if uid=="B01" and stage==1:
        if text=="PENDING" or (text=="DELIVERED" and time.time()-(when(t,"已交付") or 0)<30):return text
    return None
def stamped(t,text):
    """Draw the watermark on a copy. The stored PNG stays byte-identical to what was signed."""
    def font(size):
        try:return ImageFont.truetype("DejaVuSans.ttf",size)
        except OSError:
            try:return ImageFont.load_default(size)
            except TypeError:return ImageFont.load_default()
    clock=lambda ts:datetime.fromtimestamp(ts,timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S") if ts else "-"
    signed,done=when(t,"待核銷"),when(t,"已交付")
    color={"PENDING":(180,83,9),"DELIVERED":(11,148,68)}.get(text,(225,29,72))
    out=Image.new("RGBA",(500,250),"white")
    mark=Image.new("RGBA",(700,460),(255,255,255,0))
    pen=ImageDraw.Draw(mark)
    for y in range(0,460,62):
        pen.text((y%124,y),f"{t['item']}  BOX 1  {clock(signed)[:10]}   "*3,font=font(20),fill=color+(60,))
    out.alpha_composite(mark.rotate(18).crop((100,145,600,315)))
    out.alpha_composite(Image.open(io.BytesIO(t["ink"])).convert("RGBA"))
    pen=ImageDraw.Draw(out)
    pen.rectangle((0,170,500,250),fill="white")
    pen.line((0,171,500,171),fill=color+(255,),width=3)
    pen.text((14,180),f"{t['item']}  BOX 1  {text}",font=font(17),fill=color+(255,))
    pen.text((14,209),"Signed     "+clock(signed),font=font(15),fill=(60,60,60))
    pen.text((14,229),"Delivered  "+(clock(done) if text=="DELIVERED" else "waiting for box sensors" if text=="PENDING" else "not confirmed"),font=font(15),fill=(60,60,60))
    if text=="DELIVERED":
        seal=Image.new("RGBA",(150,150),(255,255,255,0))
        ring=ImageDraw.Draw(seal)
        ring.ellipse((4,4,146,146),fill=(255,255,255,225),outline=color+(230,),width=5)
        ring.ellipse((13,13,137,137),outline=color+(230,),width=2)
        ring.line((14,56,136,56),fill=color+(230,),width=3)
        ring.line((14,94,136,94),fill=color+(230,),width=3)
        day=datetime.fromtimestamp(done or time.time(),timezone(timedelta(hours=8)))
        for y,line,size in ((40,t["item"][-4:],24),(75,f"{day:%Y.%m.%d}",19),(110,f"{day:%H:%M}",21)):
            ring.text((75,y),line,font=font(size),fill=color+(230,),anchor="mm")
        out.alpha_composite(seal.rotate(10,resample=Image.BICUBIC),(342,94))
    buf=io.BytesIO()
    out.convert("RGB").save(buf,"PNG")
    return buf.getvalue()

@app.after_request
def secure(r):
    r.headers.setdefault("Cache-Control","no-store")
    r.headers.update({"X-Content-Type-Options":"nosniff",
       "Content-Security-Policy":"default-src 'self'; script-src 'self' 'unsafe-inline'; img-src 'self' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
       "Referrer-Policy":"no-referrer"})
    return r

@app.get("/join")
def join():
    if stage!=3:abort(404)
    return Response((HERE/"join.html").read_bytes(),mimetype="text/html")
def box():
    p=last.get("phase")
    return ("離線" if not online() else "鎖著" if p in ("READY","DONE","UNLOCK") else "開了" if p in ("OPEN","LOAD","CHECK","EMPTY","PASS")
            else "上鎖中" if p=="LOCKING" else "要檢查" if p=="HOLD" else "準備中")
SENT="已送出，最後一步揭曉"
BAD_INK="筆跡格式或內容錯誤"
def running():
    """The delivery whose outcome must stay secret on the projector and the classmates' phones."""
    t=task()
    return t["sid"] if t and t["status"] in ("選件","待簽名","待核銷","已核銷") else ""
def note(who,what,why,sid=None):
    crowd_log.appendleft(dict(sid=running() if sid is None else sid,at=datetime.now(timezone(timedelta(hours=8))).strftime("%H:%M:%S"),who=who,what=what,why=why or "通過",ok=not why))
def phone(d):
    """The classmate behind this request. The id is a random secret made by the phone."""
    if stage!=3:abort(404)
    if request.headers.get("X-Bell")!="1" or not request.is_json:abort(403)
    pid=str(d.get("pid","")) if isinstance(d,dict) else ""
    if not re.fullmatch("[0-9a-f]{16}",pid):abort(400)
    return pid
def chosen(uid):
    """The classmate's phone the panel made genuine for this role, or None."""
    return next((p for p in people.values() if p["real"]==uid),None)
def told(sid):
    """Who was genuine stays secret until that delivery is complete."""
    row=db.execute("SELECT status FROM tasks WHERE sid=?",(sid,)).fetchone()
    return bool(row) and row[0]=="已交付"
def goods(item):return dict(item=item,kind=items[item][0],sender=items[item][1])
@app.post("/join/state")
def join_state():
    """What a classmate's phone shows. Genuine or not makes no difference here before the last step."""
    d=request.get_json(silent=True)
    pid=phone(d)
    with lock:
        expire()
        p=people.get(pid)
        t=task()
        now=t["status"] if t and t["sid"]!=closed else ""
        live=now in ("待簽名","待核銷","已核銷")
        if d.get("role")=="back" and p:
            if in_use():return jsonify(error="投遞進行中，等這一件完成再換身分"),403
            if p["real"]:
                turn[p["real"]]=turn.get(p["real"],0)+1
                if p["real"]=="U01":db.execute("DELETE FROM keys WHERE owner='U01'")
            p.update(role="",real="",item="")
        if d.get("role") in ("resident","courier") and (not p or p["role"]!=d["role"]) and not (p and p["real"]):
            if not p and len(people)>=300:abort(429)
            p=people[pid]=dict(n=p["n"] if p else len(people)+1,role=d["role"],real="",at=0,item="",
                               name=p.get("name","") if p else "",spki=p.get("spki") if p else None)
        if p and "name" in d:p["name"]=clean(d["name"])
        if p and d.get("spki") and not live:
            try:
                spki=base64.b64decode(d["spki"],validate=True)
                checked(spki,b"",bytes(64))   # raises when it is not a key at all
                p["spki"]=spki
                if p["real"]=="U01":db.execute("INSERT OR REPLACE INTO keys VALUES('U01',?)",(spki,))
            except (TypeError,ValueError):return jsonify(error="金鑰格式錯誤"),400
        if p and p["role"]=="courier" and d.get("item") in items and assigned("D01",d["item"]) and (not live or not p.get("item")):
            p["item"]=d["item"]
        data=dict(box=box(),step="sign" if now=="待簽名" else "scan" if now=="待核銷" else "put" if now=="已核銷" else "",
                  failed=now in ("待處理","已失效","已拒收"))
        if p:
            mine=p.get("tried") or {}
            mine=mine if t and mine.get("sid")==t["sid"] else {}
            data.update(n=p["n"],role=p["role"],name=p.get("name",""),key=bool(p.get("spki")),sent=bool(mine))
            if live and p["role"]=="resident":data.update(goods(t["item"]),prefix=record(t,"").decode())
            if p["role"]=="resident" and visit and not live:
                data["visit"]=dict(id=visit["id"],state=visit["state"],left=max(0,int(LOOK-time.monotonic()+visit["at"])),can=bool(chosen("U01")) and available())
            if p["role"]=="courier":
                if p.get("item"):data.update(goods(p["item"]))
                data["choices"]=[goods(i) for i in ([t["item"]] if live else [i for i in items if assigned("D01",i)])]
            if now=="已交付":   # only the last step tells who was genuine
                real=players["sid"]==t["sid"] and p["n"] in players["n"]
                data["reveal"]=dict(real=real,why="" if real else mine.get("why") or "這次沒有參加",at=clock(when(t,"已交付") or time.time()))
    return jsonify(data)
shot=dict(at=0,jpg=b"")
looked=-99   # when a resident last looked without a ring; the door says so
shooting=threading.Lock()
@app.post("/join/camera")
def join_camera():
    """The door for every classmate who plays the resident: to sign, for a visitor, or by pressing the button. Small and shared."""
    global looked
    d=request.get_json(silent=True)
    pid=phone(d)
    with lock:
        expire()
        p,t=people.get(pid),task()
        guest=bool(visit) and visit["state"] in ("ringing","opening")
        if d.get("look") is True and p and p["role"]=="resident":
            guest=True
            looked=time.monotonic()
        if not p or p["role"]!="resident" or not (guest or t and t["status"] in ("待簽名","待核銷")):abort(403)
    if camera is None:abort(503)
    with shooting:
        if time.monotonic()-shot["at"]>.7:
            out=io.BytesIO()
            Image.open(io.BytesIO(camera())).convert("RGB").resize((400,300)).save(out,"JPEG",quality=50)
            shot.update(at=time.monotonic(),jpg=out.getvalue())
        jpg=shot["jpg"]
    return Response(jpg,mimetype="image/jpeg")
@app.get("/join/qr")
def join_qr():
    if stage!=3:abort(404)
    # The panel may be open on the Pi itself, where the host is 127.0.0.1 and useless to a phone.
    host=request.host
    saved=HOME/"url"
    local=host.split(":")[0] in ("127.0.0.1","localhost")
    url=(saved.read_text().strip() if local and saved.exists() else ("http" if local else "https")+"://"+host)+"/join"
    out=io.BytesIO()
    qrcode.make(url,border=2,box_size=12).save(out,format="PNG")
    return Response(out.getvalue(),mimetype="image/png")
@app.post("/join/try")
def join_try():
    """Every signature and scan goes through accept() or redeem(). The answer never tells who is genuine."""
    global tries
    d=request.get_json(silent=True)
    pid=phone(d)
    with lock:
        p=people.get(pid)
        if not p or not p["role"]:abort(403)
        now=time.monotonic()
        if now-p["at"]<1:abort(429)
        p["at"]=now
        expire()
        t=task()
        if not t or t["status"] not in ("待簽名","待核銷","已核銷"):return jsonify(text="現在沒有投遞中的包裹")
        if (p.get("tried") or {}).get("sid")==t["sid"]:return jsonify(ok=True,text=SENT)
        who,status=label(p),t["status"]
        if p["role"]=="resident":
            what="簽名"
            why=accept(t,d)
            if why==BAD_INK:return jsonify(text="沒有收到簽名，請重簽")
        else:
            code=str(d.get("code",""))
            if status=="待簽名":return jsonify(text="住戶還沒簽名")
            if not p.get("item"):return jsonify(text="請先選擇要投遞的郵件")
            # Same answer for everyone, so a stale picture of a code can be scanned again.
            if not code or code not in (ticket,used_ticket):return jsonify(text="這個 QR Code 過期了，請再掃一次")
            what="掃描開箱 QR Code"
            why=redeem(t,p["real"] or who,code)
        tries+=1
        note(who,what,why,t["sid"])
        p["tried"]=dict(sid=t["sid"],why=why or "")
    return jsonify(ok=True,text=SENT)

@app.get("/<page>")
def page(page):
    if page=="font.woff2":
        r=Response((HERE/"font.woff2").read_bytes(),mimetype="font/woff2")
        r.headers["Cache-Control"]="public, max-age=86400"
        return r
    if page=="jsQR.js":
        f=HOME/"jsQR.js"
        if not f.exists():abort(404)
        return Response(f.read_bytes(),mimetype="application/javascript")
    if page=="wall":return Response((HERE/"wall.html").read_bytes(),mimetype="text/html")
    if page=="show":return Response((HERE/"show.html").read_bytes(),mimetype="text/html")
    if page not in roles.values():abort(404)
    return Response((HERE/("panel.html" if page=="panel" else "lab.html")).read_bytes(),mimetype="text/html")

def drawn(d):
    """The PNG and signature a phone sent, or ValueError and friends."""
    ink=base64.b64decode(d["ink"],validate=True)
    im=Image.open(io.BytesIO(ink))
    if im.format!="PNG" or im.size!=(500,170):raise ValueError
    if sum(im.convert("RGBA").getchannel("A").histogram()[128:])<30:raise ValueError
    return ink,base64.b64decode(d.get("sig",""),validate=True)

def decide(a,d):
    """The resident lets a visitor in or not. Returns why it was refused, or None."""
    if not visit or visit["state"]!="ringing" or d.get("visit")!=visit["id"]:return "訪客已離開或逾時"
    if a=="refuse":
        happened("refused")
        return None
    if in_use() or not available():return "箱子裡還有包裹，現在只能看，不能開門"
    # Same rule as a delivery: a password is not enough, the registered phone has to sign.
    try:sig=base64.b64decode(d.get("sig",""),validate=True)
    except (ValueError,TypeError):return "簽章格式錯誤"
    if stage>=2 and not signed(("VISIT|B01|U01|"+visit["id"]).encode(),sig):return "金鑰不是住戶手機的，請用登記的手機開門"
    visit["op"]=secrets.token_hex(6)
    happened("opening")
    note("住戶","替訪客開門",None,"")
    try:send(visit["op"],visit["boot"])
    except Exception:
        happened("check")
        return "未收到裝置回報，請人工檢查"
    return None
@app.post("/join/door")
def join_door():
    """Every resident phone can look, but only the one the panel picked can open."""
    d=request.get_json(silent=True)
    pid=phone(d)
    with lock:
        expire()
        p=people.get(pid)
        if not p or p["role"]!="resident" or d.get("action") not in ("admit","refuse"):abort(403)
        why=decide(d["action"],d) if p["real"]=="U01" else "只有被指定的住戶可以決定"
    return jsonify(ok=not why,text=why or "")

def accept(t,d):
    """The only way to sign. Returns why it was refused, or None once the code is on the door."""
    global ticket
    try:
        ink,sig=drawn(d)
    except (ValueError,KeyError,TypeError,OSError):return BAD_INK
    digest=sha(ink)
    if stage>=2 and not verify(t,digest,sig):return "金鑰不是住戶手機的"
    if t["status"]!="待簽名":return "已經簽收過"
    ticket="RS1."+secrets.token_hex(16)
    db.execute("UPDATE tasks SET status='待核銷',ink=?,digest=?,sig=?,ticket_hash=? WHERE sid=?",
               (ink,digest,sig,sha(ticket.encode()),t["sid"]))
    event("待核銷")

def redeem(t,uid,code):
    """The only way to open the box. Returns why it was refused, or None once the unlock command is sent."""
    global ticket,sent_at,used_ticket
    if uid!=t["courier"]:return "這件不是派給"+names.get(uid,uid)
    if not ticket_ok(t,code):
        return "開箱碼已使用或逾時" if t["status"]!="待核銷" else "這個碼已經用過" if code==used_ticket else "沒有這個開箱碼"
    if stage==3 and not assigned(uid,t["item"]):return "派件已變更"
    if stage>=2 and (sha(t["ink"])!=t["digest"] or not verify(t,t["digest"],t["sig"])):return "核銷驗章失敗"
    op=secrets.token_hex(6)
    # Conditional update is committed before dispatch. No retry on ambiguous delivery.
    result=db.execute("UPDATE tasks SET status='已核銷',op=? WHERE sid=? AND status='待核銷' AND deadline>?",
                      (op,t["sid"],int(time.time())))
    if result.rowcount!=1:return "已過期或重複"
    ticket=""
    used_ticket=code
    sent_at=time.time()
    event("核銷",op)
    try:send(op,t["boot"])
    except Exception:
        update("待處理")
        return "未收到裝置回報，請人工檢查"

def identity():
    uid=session.get("uid")
    if uid not in roles or session.get("turn")!=turn.get(uid,0):abort(401)
    return uid
def signin(uid):
    session.clear()
    session.permanent=True
    session.update(uid=uid,turn=turn.get(uid,0),csrf=secrets.token_hex(20))
    return jsonify(csrf=session["csrf"])
def deny(text):
    event("拒絕",text)
    return jsonify(error=text),403

@app.post("/api")
def api():
    global visit,view,linked
    if request.headers.get("X-Bell")!="1" or not request.is_json:abort(403)
    d=request.get_json()
    if not isinstance(d,dict):abort(400)
    a=d.get("action")
    with lock:
        if a=="login" and "invite" in d:
            expire()
            if in_use():return deny("投遞進行中，等這一件完成再換手機")
            uid=claim(str(d["invite"]))
            if not uid:return deny("連結已用過或過期，請重新產生")
            return signin(uid)
        if a=="login":
            uid=d.get("uid","")
            if not isinstance(uid,str) or uid not in codes:abort(403)
            now=time.monotonic()
            recent=[v for v in attempts.get(uid,[]) if now-v<60]
            if len(recent)>=8:abort(429)
            if not secrets.compare_digest(str(d.get("password","")).encode(),codes[uid].encode()):
                attempts[uid]=recent+[now]
                abort(403)
            return signin(uid)
        uid=identity()
        if d.get("csrf")!=session["csrf"]:abort(403)
        if a=="logout":
            session.clear()
            return jsonify(ok=True)
        if a=="pick" and uid=="H01":
            expire()
            if in_use():return deny("投遞進行中，等這一件完成再換人")
            for p in people.values():
                if p["n"]==d.get("n") and p["role"]:break
            else:return deny("找不到這支手機")
            who={"resident":"U01","courier":"D01"}[p["role"]]
            if who=="U01" and not p.get("spki"):return deny(f"手機 {p['n']} 還沒準備好，請用 Safari 或 Chrome 開啟")
            for q in people.values():
                if q["real"]==who:q["real"]=""
            # The phone stays on the same page as everyone else. Its own key becomes the resident's key.
            turn[who]=turn.get(who,0)+1
            if who=="U01":
                db.execute("INSERT OR REPLACE INTO keys VALUES('U01',?)",(p["spki"],))
                linked=True
            p.update(real=who,spent=False)
            if chosen("U01") and chosen("D01") and visit and visit["state"]=="ringing" and available():visit=None   # the round comes first
            event("指定",f"{who} 手機 {p['n']}")
            return jsonify(ok=True)
        if a=="rename" and uid in NAMES:
            names[uid]=clean(d.get("name","")) or NAMES[uid]
            return jsonify(ok=True)
        if a=="link" and uid=="U01":
            if in_use():return deny("投遞進行中，不能中斷")
            linked=d.get("on") is True
            if not linked:visit=None
            event("門鈴連接","開" if linked else "關")
            return jsonify(ok=True)
        if a=="view" and uid=="H01":
            if stage<2 or d.get("to") not in (1,2):return deny("這個階段不能切換")
            view=d["to"]
            return jsonify(ok=True)
        if a=="register" and uid=="U01" and stage>=2:
            if registered():return deny("已登記，禁止覆寫")
            try:
                spki=base64.b64decode(d["spki"],validate=True)
                pub=serialization.load_der_public_key(spki)
                if not isinstance(pub,ec.EllipticCurvePublicKey) or not isinstance(pub.curve,ec.SECP256R1):raise ValueError
            except (TypeError,KeyError,ValueError):return deny("公鑰格式錯誤")
            db.execute("INSERT INTO keys VALUES('U01',?)",(spki,))
            return jsonify(ok=True)
        expire()
        t=task()
        item=d.get("item")
        if a=="select" and roles[uid]=="courier":
            if item not in items or (stage==3 and not assigned(uid,item)):return deny("未指派或地址不符")
            if not available():return deny("裝置未就緒")
            if not linked:return deny("住戶沒有連接門鈴")
            if in_use():return deny("已有任務")
            if stage>=2 and not registered():return deny("請先登記手機")
            db.execute("INSERT INTO tasks(sid,item,courier,status,deadline,nonce,stage,boot) VALUES(?,?,?,?,?,?,?,?)",
                (secrets.token_hex(12),item,uid,"選件",int(time.time())+WAIT,secrets.token_hex(16),stage,last["boot"]))
            visit=None
            view=1   # every delivery starts from the watermarked signature
            event("選件",item)
            return jsonify(ok=True)
        if a=="ring":
            if uid!="B01" or not ringable():return deny("門鈴尚未就緒")
            if not linked:return deny("住戶沒有連接門鈴")
            if available() and stage==3 and chosen("U01") and chosen("D01") and registered() and not d.get("sid") and not in_use():
                # Classroom: one press at the door asks every resident to sign.
                visit=None
                view=1
                now=int(time.time())
                pick=chosen("D01").get("item") or BOOK
                sid=secrets.token_hex(12)
                for r in ("U01","D01"):chosen(r)["spent"]=True
                players.update(sid=sid,n=(chosen("U01")["n"],chosen("D01")["n"]))
                db.execute("INSERT INTO tasks(sid,item,courier,status,deadline,issued,nonce,stage,boot) VALUES(?,?,?,?,?,?,?,?,?)",
                    (sid,pick,"D01","待簽名",now+CLASS,now,secrets.token_hex(16),stage,last["boot"]))
                event("選件",pick)
                event("待簽名")
                kind="delivery"
            elif t and t["status"]=="選件":
                if d.get("sid")!=t["sid"]:return deny("選件已變更，請重新按鈴")
                if stage==3 and not assigned(t["courier"],t["item"]):
                    update("未指派")
                    return deny("未指派或地址不符")
                now=int(time.time())
                db.execute("UPDATE tasks SET deadline=?,issued=? WHERE sid=?",(now+WAIT,now,t["sid"]))
                update("待簽名")
                kind="delivery"
            else:
                if d.get("sid") or (t and t["status"] in ("待簽名","待核銷","已核銷")):
                    return deny("本次已按鈴，請等待")
                if visit and visit["state"] in ("ringing","opening","refused"):return deny("已通知，請稍候")
                visit=dict(id=secrets.token_hex(12),op="",boot=last["boot"])
                happened("ringing")
                kind="visitor"
            if announce:announce(kind)
            return jsonify(ok=True)
        if a in ("admit","refuse") and uid=="U01":
            why=decide(a,d)
            return deny(why) if why else jsonify(ok=True)
        if not t or d.get("sid")!=t["sid"] or item!=t["item"]:return deny("任務或件號不符")
        if a=="reject" and uid=="U01" and t["status"] in ("待簽名","待核銷"):
            ticket=""
            update("已拒收")
            return jsonify(ok=True)
        if a=="sign" and uid=="U01":
            why=accept(t,d)
            note(names[uid],"簽名",why)
            return deny(why) if why else jsonify(ok=True)
        if a=="redeem" and roles[uid]=="courier":
            code=str(d.get("code",""))
            if not re.fullmatch(r"RS1\.[0-9a-f]{32}",code):return deny("這不是開箱碼")
            why=redeem(t,uid,code)
            note(names[uid],"掃描門口的 QR Code",why)
            return deny(why) if why else jsonify(ok=True)
        return deny("角色、期限或順序不符")

def clock(ts):return datetime.fromtimestamp(ts,timezone(timedelta(hours=8))).strftime("%Y.%m.%d %H:%M")
@app.get("/state")
def state():
    uid=identity()
    with lock:
        expire()
        t=task()
        data=dict(uid=uid,stage=stage,csrf=session["csrf"],online=online(),
                  phase=last.get("phase","離線") if online() else "離線",
                  paired=bool(registered()),status="待機")
        data["view"]=1 if sees_ink() else 2
        data["linked"]=linked
        if uid=="H01":
            data.update(box=box(),tries=tries,log=[dict(x,why="最後一步揭曉",ok=False) if x["sid"] and not told(x["sid"]) else x for x in list(crowd_log)[:12]],
                people=[dict(n=p["n"],role=p["role"],real=bool(t) and t["status"]=="已交付" and t["sid"]!=closed and t["sid"]==players["sid"] and p["n"] in players["n"]) for p in people.values() if p["role"]],
                picked=dict(resident=bool(chosen("U01")),courier=bool(chosen("D01"))),
                sent={r:sum(1 for p in people.values() if p["role"]==r and t and (p.get("tried") or {}).get("sid")==t["sid"]) for r in ("resident","courier")},
                sensors={k:last.get(k) for k in ("inner","outer","delta")} if online() else None)
        if uid in names:data["name"]=names[uid]
        if uid=="B01":data["key"]="on" if last.get("pickup")==1 else "off" if last.get("freed") else ""
        if uid=="B01":data["watched"]=time.monotonic()-looked<3
        if uid in ("B01","U01","H01") and visit:
            data["visit"]=dict(state=visit["state"],left=max(0,int(LOOK-time.monotonic()+visit["at"])))
            if uid=="U01":data["visit"]["id"]=visit["id"]
            if visit["state"]=="done":data["done"]=clock(visit["when"])
        if not t or t["sid"]==closed or uid not in ("U01","B01","H01",t["courier"]):return jsonify(data)
        if uid=="U01" and t["status"]=="選件":return jsonify(data)
        data.update(status=t["status"],sid=t["sid"],item=t["item"],remaining=max(0,t["deadline"]-int(time.time())),
                    stamp=stamp(uid,t))
        done=when(t,"已交付") if t["status"]=="已交付" else None
        if done:data["done"]=clock(done)
        if uid=="U01":
            meta=db.execute("SELECT kind,sender FROM dispatch WHERE item=?",(t["item"],)).fetchone()
            known=db.execute("SELECT 1 FROM orders WHERE item=?",(t["item"],)).fetchone()
            data.update(kind=meta[0],sender=meta[1],courier=names[t["courier"]],prefix=record(t,"").decode() if t["issued"] else "")
            if stage==3:data["order"]="不適用" if meta[0]=="掛號" else ("符合訂單" if known else "未預期包裹")
        if uid=="H01" and t["sig"]:data["checks"]=tampered(t)
        if uid in ("H01",t["courier"]):data["receipt"]=receipt(t)
        return jsonify(data)

@app.get("/media/<kind>")
def media(kind):
    global looked
    uid=identity()
    with lock:
        expire()
        t=task()
        # The door camera is for the resident only. Looking without a ring is shown at the door.
        look=kind=="camera" and uid=="U01" and request.args.get("look")=="1"
        if look:looked=time.monotonic()
        live=(kind=="camera" and uid=="U01" and bool(visit) and visit["state"] in ("ringing","opening")
              and request.args.get("visit")==visit["id"]) or look
        if not live and (not t or request.args.get("sid")!=t["sid"]):abort(403)
        live=live or kind=="camera" and uid=="U01" and t["status"]=="待簽名"
        if kind=="ink":
            text=stamp(uid,t)
            if not text:abort(403)
            return Response(stamped(t,text),mimetype="image/png")
        # The used code stays on the projector while the box is open, so that everyone can still try it.
        code="" if not t else ticket if t["status"]=="待核銷" else used_ticket if t["status"]=="已核銷" and uid=="H01" else ""
        if kind=="qr" and uid in ("B01","H01") and code:
            out=io.BytesIO()
            qrcode.make(code,border=4,box_size=9).save(out,format="PNG")
            return Response(out.getvalue(),mimetype="image/png")
    if not live:abort(403)
    if camera is None:abort(503)
    return Response(camera(),mimetype="image/jpeg")   # outside the lock: the phone asks for frames non-stop

def start_usb(port):
    global send,announce
    import serial
    board=serial.Serial(port,9600,timeout=1)
    boot=secrets.token_hex(8)
    def rx():
        seq=0
        while True:
            try:p=parse(board.readline().decode("ascii").strip())
            except ValueError:continue
            seq+=1
            receive(dict(p,boot=boot,ts=time.time(),seq=seq))
    def tx(op,expected):
        if boot!=expected:raise RuntimeError("stale boot")
        board.write(("G"+op+"\n").encode())
    send=tx
    announce=lambda kind:board.write(b"R\n")
    threading.Thread(target=rx,daemon=True).start()

def start_mqtt():
    global send,announce
    c=broker(stage,"server")
    c.on_connect=lambda client,*args:client.subscribe(ROOT+"state")
    announce=lambda kind:c.publish(ROOT+"ring",json.dumps(dict(kind=kind,ts=time.time())),retain=False)
    def incoming(client,user,message):
        if not message.retain:
            try:receive(json.loads(message.payload))
            except (TypeError,KeyError,ValueError):return
    def tx(op,boot):
        info=c.publish(ROOT+"cmd",json.dumps(dict(op=op,boot=boot,until=time.time()+3)))
        if info.rc:raise RuntimeError("broker offline")
    c.on_message=incoming
    c.loop_start()
    send=tx

def start_camera(flip=False):
    global camera
    from picamera2 import Picamera2
    from libcamera import Transform
    cam=Picamera2()
    cam.configure(cam.create_preview_configuration(main={"size":(640,480),"format":"RGB888"},
                                                   transform=Transform(hflip=flip,vflip=flip)))
    cam.options["quality"]=60
    cam.start()
    def jpeg():
        out=io.BytesIO()
        cam.capture_file(out,format="jpeg")
        return out.getvalue()
    camera=jpeg

def main():
    from waitress import serve
    parser=argparse.ArgumentParser()
    parser.add_argument("--stage",type=int,choices=[1,2,3],required=True)
    parser.add_argument("--usb")
    parser.add_argument("--camera",action="store_true")
    parser.add_argument("--flip",action="store_true",help="rotate the camera image by 180 degrees")
    parser.add_argument("--export",action="store_true")
    parser.add_argument("--reset-key",action="store_true")
    parser.add_argument("--links",metavar="URL",help="print the sign-in links of the running server")
    a=parser.parse_args()
    if a.links:
        (HOME/"url").write_text(a.links)
        qr=qrcode.QRCode(border=2)
        qr.add_data(a.links+"/join")
        qr.print_ascii(invert=True)
        print("Classmates (QR above):",a.links+"/join")
        print("Panel, on the projector:",a.links+"/panel")
        return
    if a.export:
        conn=sqlite3.connect(HOME/"bell.sqlite")
        path=HOME/time.strftime("log-%Y%m%d-%H%M%S.csv")
        with path.open("x",encoding="utf-8-sig",newline="") as f:
            out=csv.writer(f)
            out.writerow("ts sid event detail phase baseline delta op".split())
            out.writerows(conn.execute("SELECT * FROM events ORDER BY rowid"))
        print(path)
        return
    setup(a.stage)
    if a.reset_key:
        db.execute("DELETE FROM keys")
        print("Register U01 again before use")
        return
    if a.camera:start_camera(a.flip)
    if a.usb:start_usb(a.usb)
    else:start_mqtt()
    path=HOME/"links.json"
    path.touch(mode=0o600)
    path.write_text(json.dumps({"B01":invite("B01",6*3600)}))
    print("http://127.0.0.1:8080/display  |  codes:",HOME/"codes.json",flush=True)
    serve(app,host="127.0.0.1",port=8080,threads=12,clear_untrusted_proxy_headers=True)
if __name__=="__main__":main()
