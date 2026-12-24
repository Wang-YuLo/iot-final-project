"""Offline acceptance tests. Uses a disposable database; never drives GPIO."""
import os, tempfile, base64, io, time, json, threading
from pathlib import Path
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor

def crowd(L,level,enc,ops,req):
    """With a real code waiting at the door, all four tricks reach redeem() or verify() and none opens the box."""
    c=L.app.test_client()
    head={"X-Bell":"1"}
    if level<3:
        assert c.get("/join").status_code==404
        return
    def go(i,kind,**data):return c.post("/join/try",json=dict(pid=f"{i:016x}",kind=kind,**data),headers=head)
    L.crowd_seen.clear();L.crowd_log.clear()
    for v in L.crowd.values():v[:]=[0,0]
    before,sent=tuple(L.task()),len(ops)
    v=c.get("/join/state?board").json
    assert v["live"] and v["box"]=="鎖著" and v["log"]==[] and req["code"] not in str(v)
    other=ec.generate_private_key(ec.SECP256R1())
    r,s=utils.decode_dss_signature(other.sign((v["prefix"]+"0"*64).encode(),ec.ECDSA(hashes.SHA256())))
    forged=enc(r.to_bytes(32,"big")+s.to_bytes(32,"big"))
    L.used_ticket=L.used_ticket or "RS1."+"1"*32
    for i,(kind,data) in enumerate(dict(guess=dict(code="RS1."+"0"*32),replay={},courier={},forge=dict(digest="0"*64,sig=forged)).items()):
        r=go(i,kind,**data)
        assert r.status_code==200 and r.json["text"].startswith("擋下"),(kind,r.data)
    assert go(0,"guess").status_code==429
    v=c.get("/join/state?board").json
    assert v["crowd"]=={k:[1,0] for k in L.crowd} and len(v["log"])==4 and req["code"][4:12] not in str(v["log"])
    assert tuple(L.task())==before and len(ops)==sent and c.get("/join/qr").data.startswith(b"\x89PNG")

def invites(L,level,users,pk_spki):
    """A one-time link moves a role to another phone, only between deliveries, and only once."""
    head={"X-Bell":"1"}
    def go(c,**d):return c.post("/api",json=d,headers=head)
    host,token=users["H01"]
    old=users["U01"][0]
    assert go(users["D01"][0],action="invite",who="U01",csrf=users["D01"][1]).status_code==403
    assert go(host,action="invite",who="B01",csrf=token).status_code==403
    assert go(host,action="invite",who="U01",csrf=token).status_code==200
    assert host.get("/media/invite?who=U01").data.startswith(b"\x89PNG")
    assert users["D01"][0].get("/media/invite?who=U01").status_code==403
    code=L.invites["U01"][0]
    new=L.app.test_client()
    assert go(new,action="login",invite="x"*22).status_code==403
    assert old.get("/state").status_code==200
    r=go(new,action="login",invite=code)
    assert r.status_code==200 and not L.registered()
    assert old.get("/state").status_code==401 and new.get("/state").json["uid"]=="U01"
    assert go(L.app.test_client(),action="login",invite=code).status_code==403
    if level>=2:assert go(new,action="register",spki=pk_spki,csrf=r.json["csrf"]).status_code==200
    assert go(host,action="invite",who="U01",csrf=token).status_code==200
    L.invites["U01"]=(L.invites["U01"][0],0)
    assert go(L.app.test_client(),action="login",invite=L.invites["U01"][0]).status_code==403
    L.invites.clear()
    users["U01"]=(new,r.json["csrf"])
    return new

def exercise(level):
    import lab as L
    L.setup(level)
    ops=[]
    L.send=lambda op,boot:ops.append(op)
    users={}
    def login(uid):
        c=L.app.test_client()
        r=c.post("/api",json=dict(action="login",uid=uid,password=L.codes[uid]),headers={"X-Bell":"1"})
        return c,r.json["csrf"]
    for uid in L.roles:users[uid]=login(uid)
    def post(uid,action,ok=True,**data):
        c,token=users[uid]
        r=c.post("/api",json=dict(action=action,csrf=token,**data),headers={"X-Bell":"1"})
        assert r.status_code==(200 if ok else 403),(action,r.data)
    seq=0
    def tick(phase="READY",op="-"):
        nonlocal seq
        seq+=1
        L.receive(dict(phase=phase,op=op,boot="test",seq=seq,ts=time.time(),pickup=0))
    resident=users["U01"][0]
    courier=users["D01"][0]
    screen=users["B01"][0]
    tick()
    post("B01","ring")
    assert resident.get("/state").json["visitor"] and not L.task() and not ops
    post("B01","ring",False)
    pk=ec.generate_private_key(ec.SECP256R1())
    enc=lambda b:base64.b64encode(b).decode()
    if level>=2:
        spki=enc(pk.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo))
        if not L.registered():post("U01","register",spki=spki)
        post("U01","register",False,spki=spki)
    resident=invites(L,level,users,spki if level>=2 else None)
    def start(item):
        tick()
        post("D01","select",item=item)
        assert resident.get("/state").json["status"]=="待機"
        sid=L.task()["sid"]
        post("D01","ring",False,sid=sid)
        post("B01","ring",False,sid="stale")
        post("B01","ring",sid=sid)
        post("B01","ring",False,sid=sid)
        v=resident.get("/state").json
        assert v["status"]=="待簽名"
        post("H01","invite",False,who="U01")
        return v
    def sign(v):
        sid,item=v["sid"],v["item"]
        im=Image.new("RGBA",(500,170))
        ImageDraw.Draw(im).line((10,10,230,100),fill="black",width=3)
        out=io.BytesIO();im.save(out,"PNG")
        ink=out.getvalue()
        msg=(v["prefix"]+L.sha(ink)).encode()
        r,s=utils.decode_dss_signature(pk.sign(msg,ec.ECDSA(hashes.SHA256())))
        sig=r.to_bytes(32,"big")+s.to_bytes(32,"big")
        if level>=2:
            post("U01","sign",False,item=item,sid=sid,ink=enc(ink),sig=enc(bytes(64)))
        post("U01","sign",sid=sid,item=item,ink=enc(ink),sig=enc(sig))
        assert screen.get("/media/qr?sid="+sid).data.startswith(b"\x89PNG")
        assert courier.get("/media/ink?sid="+sid).status_code==200
        assert users["D02"][0].get("/media/ink?sid="+sid).status_code==403
        assert screen.get("/media/ink?sid="+sid).status_code==(200 if level==1 else 403)
        mine=resident.get("/media/ink?sid="+sid)
        assert mine.status_code==200 and mine.data!=ink and L.task()["ink"]==ink
        assert resident.get("/state").json["stamp"]=="PENDING"
        wall=users["P01"][0]
        assert wall.get("/media/ink?sid="+sid).status_code==200 and not wall.get("/state").json["receipt"]
        if level>=2:assert [ok for _,ok in wall.get("/state").json["checks"]]==[True,False,False]
        assert "checks" not in courier.get("/state").json
        return dict(sid=sid,item=item,code=L.ticket)
    if level==3:
        post("D02","select",False,item=L.BOOK)
        post("D02","select",False,item=L.OTHER)
        assert resident.get("/sign?item=A101").status_code==404
        post("U01","sign",False,item=L.BOOK,sid="fake")
        v=start(L.SCAM)
        assert v["order"]=="未預期包裹"
        post("U01","reject",item=L.SCAM,sid=v["sid"])
        v=start(L.LETTER);assert v["order"]=="不適用"
        sign(v)
        post("D01","redeem",item=L.LETTER,sid=v["sid"],code=L.ticket)
        tick(phase="HOLD",op=ops[-1])
        assert L.task()["status"]=="待處理"
        ops.clear()
    v=start(L.BOOK)
    if level==3:assert v["order"]=="符合訂單"
    req=sign(v)
    post("D01","redeem",False,**dict(req,item=L.LETTER))
    post("D01","redeem",False,**dict(req,code="https://example.invalid"))
    post("D02","redeem",False,**req)
    if level>=2:
        L.db.execute("UPDATE tasks SET nonce='changed' WHERE sid=?",(req["sid"],))
        post("D01","redeem",False,**req)
        L.db.execute("UPDATE tasks SET nonce=? WHERE sid=?",(v["prefix"].split("|")[-2],req["sid"]))
    assert not ops
    crowd(L,level,enc,ops,req)
    def scan(_):
        c,csrf=login("D01")
        return c.post("/api",json=dict(action="redeem",csrf=csrf,**req),headers={"X-Bell":"1"}).status_code
    with ThreadPoolExecutor(2) as pool:assert sorted(pool.map(scan,range(2)))==[200,403]
    assert len(ops)==1
    tick(phase="DONE",op=ops[0])
    assert L.task()["status"]=="已交付"
    pic="/media/ink?sid="+req["sid"]
    assert resident.get("/state").json["stamp"]=="DELIVERED" and resident.get(pic).status_code==200
    # Step 1 shows the courier the watermarked signature. Step 2 leaves only the result.
    assert courier.get(pic).status_code==200 and courier.get("/state").json["receipt"].startswith("已簽收")
    post("D01","view",False,to=2)
    post("H01","view",level>=2,to=2)
    assert courier.get(pic).status_code==(200 if level==1 else 403)
    assert courier.get("/state").json["receipt"].startswith("已簽收" if level==1 else "簽章已驗證")
    assert bool(courier.get("/state").json["stamp"])==(level==1)
    assert screen.get(pic).status_code==(200 if level==1 else 403)
    L.db.execute("UPDATE events SET ts=ts-31 WHERE event='已交付'")
    assert screen.get(pic).status_code==403 and screen.get("/state").json["stamp"] is None
    if os.environ.get("SHOW"):Path(os.environ["SHOW"]).write_bytes(resident.get(pic).data)
    post("D01","redeem",False,**req)
    if level==3:
        # Control: the real scan passes the same function, so the box did open. A right guess would open it too.
        assert [x["ok"] for x in L.crowd_log].count(True)==1
        late=L.app.test_client().post("/join/try",json=dict(pid="f"*16,kind="courier"),headers={"X-Bell":"1"}).json
        assert "沒有等待" in late["text"]
    v=start(L.LETTER)
    if level==3:
        real=sign(v)
        won=L.app.test_client().post("/join/try",json=dict(pid="e"*16,kind="guess",code=real["code"]),headers={"X-Bell":"1"}).json
        assert won["text"].startswith("通過") and len(ops)==2
        tick(phase="HOLD",op=ops.pop())
        v=start(L.LETTER)
    exp=sign(v)   # sign() also checks that a new delivery is back at step 1
    L.db.execute("UPDATE tasks SET deadline=0 WHERE sid=?",(exp["sid"],))
    post("D01","redeem",False,**exp)
    assert len(ops)==1
    L.db.close()
    print("PASS Stage",level)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as folder:
        os.environ["BELL_HOME"]=folder
        import lab
        for i in (1,2,3):
            lab.HOME=Path(folder)/str(i)
            exercise(i)
