"""One person at the box, this program plays every phone. Run on the Pi while start.sh is running:
  python trial.py          10 deliveries, then one empty box, then one late scan (about 5 minutes, no hands)
  python trial.py 5        5 deliveries instead of 10
  python trial.py attack   20 rounds of attacks. No hands: the box has to stay locked all the time
The phones use the public address when it answers. The bell, box, item and lids are real."""
import base64, csv, io, json, re, secrets, sqlite3, sys, time, urllib.error, urllib.request
from http.cookiejar import CookieJar
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils
from PIL import Image,ImageDraw
from gateway import HOME

LOCAL="http://127.0.0.1:8080"
EACH=4      # residents and couriers; one of each is genuine, the rest are impostors
END=("已交付","待處理","已失效","已拒收")
b64=lambda b:base64.b64encode(b).decode()

class Client:
    def __init__(self,base):
        self.base,self.csrf=base,""
        self.web=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
    def raw(self,path,body=None):
        r=urllib.request.Request(self.base+path,None if body is None else json.dumps(body).encode(),
            {"X-Bell":"1","Content-Type":"application/json","User-Agent":"bell-trial"})
        with self.web.open(r,timeout=15) as f:return f.read()
    def json(self,path,body=None):
        try:return json.loads(self.raw(path,body))
        except urllib.error.HTTPError as e:
            text=e.read().decode(errors="replace")
            raise RuntimeError(f"{path} {e.code} {text[:120]}") from None
    def login(self,uid,password):
        self.csrf=self.json("/api",dict(action="login",uid=uid,password=password))["csrf"]
        return self
    def api(self,action,**d):return self.json("/api",dict(d,action=action,csrf=self.csrf))

class Phone:
    def __init__(self,base,role):
        self.web,self.role,self.pid=Client(base),role,secrets.token_hex(8)
        self.key=ec.generate_private_key(ec.SECP256R1())
        spki=self.key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
        self.n=self.state(role=role,spki=b64(spki))["n"]
    def state(self,**d):return self.web.json("/join/state",dict(d,pid=self.pid))
    def attempt(self,**d):return self.web.json("/join/try",dict(d,pid=self.pid))
    def signature(self,ink):
        digest=hashes.Hash(hashes.SHA256());digest.update(ink)
        text=self.state()["prefix"]+digest.finalize().hex()
        r,s=utils.decode_dss_signature(self.key.sign(text.encode(),ec.ECDSA(hashes.SHA256())))
        return dict(ink=b64(ink),sig=b64(r.to_bytes(32,"big")+s.to_bytes(32,"big")))
    def sign(self,ink):return self.attempt(**self.signature(ink))

def drawing(tilt=20):
    im=Image.new("RGBA",(500,170),(0,0,0,0))
    ImageDraw.Draw(im).line([(60+i*38,85+(-1)**i*(tilt+i*3)) for i in range(11)],fill=(20,20,20,255),width=6)
    out=io.BytesIO();im.save(out,"PNG")
    return out.getvalue()

def read_qr(png):
    """Read the code on the door screen: 9 pixels a module, border 4, one block of bytes (versions 1 to 3)."""
    im=Image.open(io.BytesIO(png)).convert("L")
    n=im.width//9-8
    on=lambda r,c:im.getpixel(((c+4)*9+4,(r+4)*9+4))<128
    mask=sum((on(8,c)^x)<<b for c,x,b in ((2,1,2),(3,0,1),(4,1,0)))
    flip=[lambda r,c:(r+c)%2,lambda r,c:r%2,lambda r,c:c%3,lambda r,c:(r+c)%3,lambda r,c:(r//2+c//3)%2,
          lambda r,c:r*c%2+r*c%3,lambda r,c:(r*c%2+r*c%3)%2,lambda r,c:((r+c)%2+r*c%3)%2][mask]
    fixed=lambda r,c:(r<9 and (c<9 or c>n-9)) or (r>n-9 and c<9) or 6 in (r,c) or (n>21 and abs(r-n+7)<3 and abs(c-n+7)<3)
    bits,up="",True
    for right in [c for c in range(n-1,0,-2) if c>6]+[5,3,1]:
        for r in (range(n-1,-1,-1) if up else range(n)):
            for c in (right,right-1):
                if not fixed(r,c):bits+=str(int(on(r,c)^(flip(r,c)==0)))
        up=not up
    size=int(bits[4:12],2)
    code=bytes(int(bits[12+8*i:20+8*i],2) for i in range(size)).decode("latin1")
    if bits[:4]!="0100" or not re.fullmatch(r"RS1\.[0-9a-f]{32}",code):raise RuntimeError("could not read the QR code")
    return code

def seconds(sid):
    """Bell to locked and scan to locked, from the server's own log."""
    db=sqlite3.connect(f"file:{(HOME/'bell.sqlite').as_posix()}?mode=ro",uri=True)
    at={}
    for ts,event in db.execute("SELECT ts,event FROM events WHERE sid=? ORDER BY rowid",(sid,)):at.setdefault(event,ts)
    db.close()
    gap=lambda a:round(at["已交付"]-at[a],1) if a in at and "已交付" in at else ""
    return gap("待簽名"),gap("核銷")

def until(door,test,limit=None):
    end=time.monotonic()+limit if limit else None
    while True:
        s=door.json("/state")
        if test(s):return s
        if end and time.monotonic()>end:return None
        time.sleep(.5)

def play(kind,turn,phones,door,panel,ink):
    """One round. Impostors always go first, so the genuine phone has to win on its key, not on speed."""
    ready=lambda s:s["phase"]=="READY" and s["status"] not in ("待簽名","待核銷","已核銷")
    if not ready(door.json("/state")):
        print("   → 取出東西，兩個蓋子關好，鑰匙轉 ON 按住 2 秒，再轉 OFF")
        until(door,ready)
    residents,couriers=(phones[k:]+phones[:k] for phones,k in ((phones[0],turn%EACH),(phones[1],turn%EACH)))
    for p in (residents[0],couriers[0]):panel.api("pick",n=p.n)
    if kind=="逾時":door.api("ring")
    else:print("   → 按箱子螢幕上的門鈴")
    s=until(door,lambda s:s["status"]=="待簽名")
    sid=s["sid"]
    for p in residents[1:]+residents[:1]:p.sign(ink)
    if door.json("/state")["status"]!="待核銷":raise RuntimeError("the genuine signature was not accepted")
    code=read_qr(door.raw("/media/qr?sid="+sid))
    for p in couriers:p.state(item="721603584192")
    for p in couriers[1:]:p.attempt(code=code)
    time.sleep(1)
    s=door.json("/state")
    held=s["phase"]=="READY" and s["status"]=="待核銷"   # neither the box nor the task moved
    if kind=="逾時":
        print("   不用動手，等 QR Code 過期（最多 5 分鐘）")
        until(door,lambda s:s["status"] in END)
        couriers[0].attempt(code=code)
        time.sleep(1)
    else:
        couriers[0].attempt(code=code)
        print("   → 箱子開了："+("放入東西" if kind=="投遞" else "打開內蓋，不要放東西")+"，關內蓋，再關外門")
    s=until(door,lambda s:s["status"] in END and s.get("sid")==sid)
    good=s["status"]==dict(投遞="已交付",空箱="待處理",逾時="已失效")[kind] and (kind!="逾時" or s["phase"]=="READY")
    fakes=2*(EACH-1)
    blocked=""
    if s["status"]=="已交付":
        shown=[p.state().get("reveal",{}).get("real") for p in residents+couriers]
        blocked=shown.count(False)
        good=good and shown[0] is True and shown[EACH] is True
    elif held:blocked=fakes
    bell,scan=seconds(sid)
    print(f"   {'符合預期' if good and held else '不符合預期'}：{s['status']}，箱子 {s['phase']}，冒用 {fakes} 次擋下 {blocked} 次，按鈴到上鎖 {bell or '-'} 秒\n")
    return [time.strftime("%H:%M:%S"),kind,"yes" if good else "no",s["status"],s["phase"],fakes,blocked,"yes" if held else "no",bell,scan]

def attack(rounds,phones,door,panel,resident_password):
    """Every kind of attack against a live delivery, which the resident then cancels. Counts what moved the task or the box."""
    count={}
    old=None
    def tell(name,status,act):
        act()
        time.sleep(.7)   # the box reports three times a second
        s=door.json("/state")
        n=count.setdefault(name,[0,0]);n[0]+=1
        held=s["status"]==status and s["phase"]=="READY"
        n[1]+=held
        if not held:raise RuntimeError(f"{name}: {s['status']}, box {s['phase']}")
    for i in range(rounds):
        k=i%EACH
        (a,*fr),(c,*fc)=(p[k:]+p[:k] for p in phones)
        for p in (a,c):panel.api("pick",n=p.n)
        door.api("ring")
        s=until(door,lambda s:s["status"]=="待簽名",10)
        if not s:raise RuntimeError("the bell did not start a delivery")
        good=a.signature(drawing())
        tell("signed with another phone",s["status"],lambda:fr[0].sign(drawing()))
        tell("another drawing under a genuine signature",s["status"],lambda:fr[1].attempt(ink=b64(drawing(9)),sig=good["sig"]))
        if old:tell("genuine signature of an earlier item",s["status"],lambda:fr[2].attempt(**old[0]))
        a.attempt(**good)
        if door.json("/state")["status"]!="待核銷":raise RuntimeError("the genuine signature was not accepted")
        code=read_qr(door.raw("/media/qr?sid="+s["sid"]))
        for p in (c,*fc):p.state(item="721603584192")
        for p in fc:tell("code scanned by another courier","待核銷",lambda:p.attempt(code=code))
        if old:tell("code of an earlier item","待核銷",lambda:c.attempt(code=old[1]))
        Client(LOCAL).login("U01",resident_password).api("reject",sid=s["sid"],item=s["item"])
        time.sleep(1.1)
        tell("code after the resident cancelled","已拒收",lambda:c.attempt(code=code))
        old=(good,code)
        print(f"第 {i+1}／{rounds} 輪，箱子一直鎖著")
    return count

def main():
    attacks="attack" in sys.argv
    number=[int(v) for v in sys.argv[1:] if v.isdigit()]
    rounds=number[0] if number else 20 if attacks else 10
    codes=json.loads((HOME/"codes.json").read_text())
    door=Client(LOCAL).login("B01",codes["B01"])
    panel=Client(LOCAL).login("H01","0304")
    base=(HOME/"url").read_text().strip() if (HOME/"url").exists() else LOCAL
    try:Client(base).raw("/join")
    except OSError:
        print("對外網址打不開，手機改走 Pi 本機：",base)
        base=LOCAL
    print("手機走的網址：",base)
    phones=[[Phone(base,role) for _ in range(EACH)] for role in ("resident","courier")]
    path=HOME.parent/time.strftime("trial-%Y%m%d-%H%M.csv")
    lock=HOME/"lock"
    mine=not lock.exists()
    lock.touch()   # no update in the middle of a round
    table=[]
    if attacks:
        try:
            if door.json("/state")["phase"]!="READY":print("箱子要先空著、關好、上鎖");until(door,lambda s:s["phase"]=="READY")
            count=attack(rounds,phones,door,panel,codes["U01"])
        finally:
            if mine:lock.unlink(missing_ok=True)
        path=path.with_name(path.name.replace("trial","attack"))
        with path.open("w",newline="",encoding="utf-8") as f:
            csv.writer(f).writerows([("attack","attempts","blocked"),*((k,*v) for k,v in count.items())])
        print("整份貼給 Claude："+str(path)+"\n"+path.read_text(encoding="utf-8"))
        return
    try:
        with path.open("w",newline="",encoding="utf-8") as f:
            out=csv.writer(f)
            out.writerow("time kind as_expected status box impostors blocked box_locked_after_impostors bell_to_locked_s scan_to_locked_s".split())
            for i,kind in enumerate(["投遞"]*rounds+["空箱","逾時"]):
                print(f"第 {i+1}／{rounds+2} 次　{kind}")
                try:row=play(kind,i,phones,door,panel,drawing())
                except (RuntimeError,OSError) as e:
                    print("   出錯，照樣記成失敗：",e,"\n")
                    row=[time.strftime("%H:%M:%S"),kind,"no",f"error: {e}"]+[""]*6
                    until(door,lambda s:s["status"] not in ("待簽名","待核銷","已核銷"))
                out.writerow(row);f.flush();table.append(row)
    except KeyboardInterrupt:print("\n提早結束，已做的都有存")
    finally:
        if mine:lock.unlink(missing_ok=True)
    done=[r for r in table if r[1]=="投遞"]
    print(f"投遞成功 {sum(r[2]=='yes' for r in done)}／{len(done)}")
    print(f"冒用擋下 {sum(r[6] or 0 for r in table)}／{sum(r[5] or 0 for r in table)}")
    for name,k in (("按鈴到上鎖",8),("掃描到上鎖",9)):
        v=[r[k] for r in done if r[k]!=""]
        if v:print(f"{name}：平均 {sum(v)/len(v):.1f} 秒，最快 {min(v)}，最慢 {max(v)}")
    print("整份貼給 Claude："+str(path)+"\n"+path.read_text(encoding="utf-8"))
if __name__=="__main__":main()
