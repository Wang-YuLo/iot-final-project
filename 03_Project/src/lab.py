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
visitor_at=None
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
names={"U01":"吳爾羅","D01":"宋達誠","D02":"賈明章"}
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
    global stage,db,codes,ticket,last,last_at,visitor_at,view,linked,tries
    view=1
    linked=True
    tries=0
    people.clear()
    crowd_log.clear()
    invites.clear()
    turn.clear()
    visitor_at=None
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

def assigned(driver,item):
    return db.execute("SELECT 1 FROM dispatch WHERE item=? AND courier=? AND bell='B01'",
                      (item,driver)).fetchone() is not None
def ticket_ok(t,code):
    """The one test every scanned or guessed ticket has to pass."""
    return bool(t) and t["status"]=="待核銷" and secrets.compare_digest(t["ticket_hash"],sha(code.encode()))
def online():return time.monotonic()-last_at<2 and bool(last)
def available():return online() and last["phase"]=="READY"
def expire():
    global ticket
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
    global last,last_at
    with lock:
        if abs(time.time()-p["ts"])>2:return
        prev=last
        if p["boot"]==prev.get("boot") and p["seq"]<=prev["seq"]:return
        last=p
        last_at=time.monotonic()
        if p["phase"]!=prev.get("phase"):event("UNO",p["phase"])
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
    return bool(t) and t["status"] in ("選件","待簽名","待核銷","已核銷")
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
def verify(t,digest,sig):
    if len(sig)!=64 or not registered():return False
    key=serialization.load_der_public_key(registered()[0])
    der=utils.encode_dss_signature(int.from_bytes(sig[:32],"big"),int.from_bytes(sig[32:],"big"))
    try:key.verify(der,record(t,digest),ec.ECDSA(hashes.SHA256()))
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
    return ("已簽收" if sees_ink() else "簽章已驗證")+" · 吳〇羅"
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
        pen.text((y%124,y),f"{t['item']}  B01  {clock(signed)[:10]}   "*3,font=font(20),fill=color+(60,))
    out.alpha_composite(mark.rotate(18).crop((100,145,600,315)))
    out.alpha_composite(Image.open(io.BytesIO(t["ink"])).convert("RGBA"))
    pen=ImageDraw.Draw(out)
    pen.rectangle((0,170,500,250),fill="white")
    pen.line((0,171,500,171),fill=color+(255,),width=3)
    pen.text((14,180),f"{t['item']}  B01  {text}",font=font(17),fill=color+(255,))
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
        for y,line,size in ((40,t["item"][-4:],24),(75,f"{day.year-1911}.{day:%m.%d}",21),(110,f"{day:%H:%M}",21)):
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
def note(who,what,why):
    crowd_log.appendleft(dict(at=datetime.now(timezone(timedelta(hours=8))).strftime("%H:%M:%S"),who=who,what=what,why=why or "通過",ok=not why))
def phone(d):
    """The classmate behind this request. The id is a random secret made by the phone."""
    if stage!=3:abort(404)
    if request.headers.get("X-Bell")!="1" or not request.is_json:abort(403)
    pid=str(d.get("pid","")) if isinstance(d,dict) else ""
    if not re.fullmatch("[0-9a-f]{16}",pid):abort(400)
    return pid
@app.post("/join/state")
def join_state():
    d=request.get_json(silent=True)
    pid=phone(d)
    with lock:
        expire()
        p=people.get(pid)
        if d.get("role") in ("resident","courier") and (not p or p["role"]!=d["role"]) and not (p and p["real"]):
            if not p and len(people)>=300:abort(429)
            p=people[pid]=dict(n=p["n"] if p else len(people)+1,role=d["role"],real="",go="",at=0)
        t=task()
        now=t["status"] if t else ""
        data=dict(box=box(),step="sign" if now=="待簽名" else "scan" if now=="待核銷" else "done" if now in ("已核銷","已交付") else "")
        if p:
            data.update(n=p["n"],role=p["role"])
            if p["go"]:
                data["go"]=p["go"]
                p["go"]=""
        if t and now in ("待簽名","待核銷"):
            data.update(item=t["item"],kind=items[t["item"]][0],sender=items[t["item"]][1],prefix=record(t,"").decode())
    return jsonify(data)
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
    """A classmate's signature or scan goes through accept() or redeem(), exactly like the genuine one."""
    global tries
    d=request.get_json(silent=True)
    pid=phone(d)
    with lock:
        p=people.get(pid)
        if not p:abort(403)
        now=time.monotonic()
        if now-p["at"]<1:abort(429)
        p["at"]=now
        expire()
        t=task()
        who=f"手機 {p['n']}"
        if not t or t["status"] not in ("待簽名","待核銷","已核銷"):return jsonify(text="現在沒有投遞中的包裹")
        if p["role"]=="resident":
            what="簽名"
            why=accept(t,d)
        else:
            if t["status"]=="待簽名":return jsonify(text="住戶還沒簽名")
            what="掃描開箱 QR Code"
            why=redeem(t,who,str(d.get("code","")))
        tries+=1
        note(who,what,why)
    return jsonify(ok=not why,text=why or "通過")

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
    if page=="show":return Response((HERE/"show.html").read_bytes(),mimetype="text/html")
    if page not in roles.values():abort(404)
    return Response((HERE/("panel.html" if page=="panel" else "lab.html")).read_bytes(),mimetype="text/html")

def accept(t,d):
    """The only way to sign. Returns why it was refused, or None once the code is on the door."""
    global ticket
    try:
        ink=base64.b64decode(d["ink"],validate=True)
        im=Image.open(io.BytesIO(ink))
        if im.format!="PNG" or im.size!=(500,170):raise ValueError
        if sum(im.convert("RGBA").getchannel("A").histogram()[128:])<30:raise ValueError
        sig=base64.b64decode(d.get("sig",""),validate=True)
    except (ValueError,KeyError,TypeError,OSError):return "筆跡格式或內容錯誤"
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
    global visitor_at,view,linked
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
            # Read again, so a password set while the server runs works at once.
            try:codes.update(json.loads((HOME/"codes.json").read_text()))
            except (OSError,ValueError):pass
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
                if p["n"]==d.get("n"):break
            else:return deny("找不到這支手機")
            who={"resident":"U01","courier":"D01"}[p["role"]]
            for q in people.values():
                if q["real"]==who:q["real"]=""
            p["real"]=who
            p["go"]="/"+p["role"]+"#i="+invite(who,180)
            return jsonify(ok=True)
        if a=="link" and uid=="U01":
            if in_use():return deny("投遞進行中，不能中斷")
            linked=d.get("on") is True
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
            if t and t["status"] in ("選件","待簽名","待核銷","已核銷"):return deny("已有任務")
            if stage>=2 and not registered():return deny("請先登記手機")
            db.execute("INSERT INTO tasks(sid,item,courier,status,deadline,nonce,stage,boot) VALUES(?,?,?,?,?,?,?,?)",
                (secrets.token_hex(12),item,uid,"選件",int(time.time())+WAIT,secrets.token_hex(16),stage,last["boot"]))
            view=1   # every delivery starts from the watermarked signature
            event("選件",item)
            return jsonify(ok=True)
        if a=="ring":
            if uid!="B01" or not available():return deny("門鈴尚未就緒")
            if not linked:return deny("住戶沒有連接門鈴")
            if t and t["status"]=="選件":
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
                if visitor_at is not None and time.monotonic()-visitor_at<15:
                    return deny("已通知，請稍候")
                visitor_at=time.monotonic()
                event("一般按鈴")
                kind="visitor"
            if announce:announce(kind)
            return jsonify(ok=True)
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
            data.update(box=box(),tries=tries,log=list(crowd_log)[:12],
                people=[dict(n=p["n"],role=p["role"],real=p["real"]) for p in people.values()],
                sensors={k:last.get(k) for k in ("inner","outer","delta")} if online() else None)
        if uid in ("B01","U01"):data["visitor"]=visitor_at is not None and time.monotonic()-visitor_at<15
        if not t or uid not in ("U01","B01","H01",t["courier"]):return jsonify(data)
        if uid=="U01" and t["status"]=="選件":return jsonify(data)
        data.update(status=t["status"],sid=t["sid"],item=t["item"],remaining=max(0,t["deadline"]-int(time.time())),
                    stamp=stamp(uid,t))
        if uid=="U01":
            meta=db.execute("SELECT kind,sender FROM dispatch WHERE item=?",(t["item"],)).fetchone()
            known=db.execute("SELECT 1 FROM orders WHERE item=?",(t["item"],)).fetchone()
            data.update(kind=meta[0],sender=meta[1],prefix=record(t,"").decode() if t["issued"] else "")
            if stage==3:data["order"]="不適用" if meta[0]=="掛號" else ("符合訂單" if known else "未預期包裹")
        if uid=="H01" and t["sig"]:data["checks"]=tampered(t)
        if uid in ("H01",t["courier"]):data["receipt"]=receipt(t)
        return jsonify(data)

@app.get("/media/<kind>")
def media(kind):
    uid=identity()
    with lock:
        expire()
        t=task()
        if not t or request.args.get("sid")!=t["sid"]:abort(403)
        live=kind=="camera" and uid=="U01" and t["status"]=="待簽名"
        if kind=="ink":
            text=stamp(uid,t)
            if not text:abort(403)
            return Response(stamped(t,text),mimetype="image/png")
        if kind=="qr" and uid in ("B01","H01") and t["status"]=="待核銷" and ticket:
            out=io.BytesIO()
            qrcode.make(ticket,border=4,box_size=9).save(out,format="PNG")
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
    parser.add_argument("--password",help="set the panel password (kept on the Pi, never in Git)")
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
    if a.password:
        codes["H01"]=a.password
        (HOME/"codes.json").write_text(json.dumps(codes,indent=2))
        print("Panel password saved")
        return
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
