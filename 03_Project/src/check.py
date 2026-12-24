"""Offline acceptance tests. Uses a disposable database; never drives GPIO."""
import os, tempfile, base64, io, time, json, threading
from pathlib import Path
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor

def join(L,i,role,**d):
    return L.app.test_client().post("/join/"+("try" if d else "state"),json=dict(pid=f"{i:016x}",role=role,**d),headers={"X-Bell":"1"})
def crowd(L,level,enc,ops,ink,code=""):
    """Classmates sign and scan along with the genuine phones, through accept() and redeem(). All are refused."""
    if level<3:
        assert L.app.test_client().get("/join").status_code==404 and join(L,1,"courier").status_code==404
        return
    before,sent=tuple(L.task()),len(ops)
    v=join(L,1,"resident").json
    assert v["step"]==("scan" if code else "sign") and v["prefix"]
    other=ec.generate_private_key(ec.SECP256R1())
    r,s=utils.decode_dss_signature(other.sign((v["prefix"]+L.sha(ink)).encode(),ec.ECDSA(hashes.SHA256())))
    L.people[f"{1:016x}"]["at"]=-9
    assert join(L,1,"resident",ink=enc(ink),sig=enc(r.to_bytes(32,"big")+s.to_bytes(32,"big"))).json=={"ok":True,"text":L.SENT}
    assert L.people[f"{1:016x}"]["tried"]["why"]=="金鑰不是住戶手機的"
    v=join(L,1,"resident").json
    assert v["sent"] and "reveal" not in v and "金鑰" not in json.dumps(v,ensure_ascii=False)
    assert join(L,1,"resident",ink=enc(ink),sig="").status_code==429
    join(L,2,"courier")
    L.people[f"{2:016x}"].update(at=-9,item="")
    if code:assert "請先選擇" in join(L,2,"courier",code=code).json["text"]
    L.people[f"{2:016x}"]["item"]=L.BOOK
    L.people[f"{2:016x}"]["at"]=-9
    r=join(L,2,"courier",code=code or "x").json
    assert (r["text"]==L.SENT and "不是派給" in L.people[f"{2:016x}"]["tried"]["why"]) if code else "還沒簽名" in r["text"]
    assert tuple(L.task())==before and len(ops)==sent

def pick(L,level,users,spki):
    """The panel makes one classmate genuine: a one-time link that works once and signs the old phone out."""
    head={"X-Bell":"1"}
    def go(c,**d):return c.post("/api",json=d,headers=head)
    host,token=users["H01"]
    old=users["U01"][0]
    assert go(users["D01"][0],action="pick",n=1,csrf=users["D01"][1]).status_code==403
    assert go(host,action="pick",n=99,csrf=token).status_code==403
    L.people["a"*16]=dict(n=7,role="resident",real="",at=0)
    assert go(host,action="pick",n=7,csrf=token).status_code==403   # it has no key yet
    L.people.clear()
    code=L.invite("U01",99)
    new=L.app.test_client()
    assert go(new,action="login",invite="x"*22).status_code==403
    r=go(new,action="login",invite=code)
    assert r.status_code==200 and not L.registered()
    assert old.get("/state").status_code==401 and new.get("/state").json["uid"]=="U01"
    assert go(L.app.test_client(),action="login",invite=code).status_code==403
    if level>=2:assert go(new,action="register",spki=spki,csrf=r.json["csrf"]).status_code==200
    L.invites["U01"]=("y"*22,0)
    assert go(L.app.test_client(),action="login",invite="y"*22).status_code==403
    L.invites.clear();L.people.clear()
    users["U01"]=(new,r.json["csrf"])
    # The resident can disconnect the bell: no delivery and no ring until it is connected again.
    assert go(host,action="link",on=False,csrf=token).status_code==403
    assert go(new,action="link",on=False,csrf=r.json["csrf"]).status_code==200
    assert go(users["D01"][0],action="select",item=L.BOOK,csrf=users["D01"][1]).status_code==403
    assert go(new,action="link",on=True,csrf=r.json["csrf"]).status_code==200
    return new

def classroom(L,users,tick,post,ops):
    """The demonstration: everyone does the same, the panel chose two phones, only the end tells which."""
    enc=lambda b:base64.b64encode(b).decode()
    L.people.clear();ops.clear();L.crowd_log.clear()
    L.camera=lambda:(lambda b:(Image.new("RGB",(640,480)).save(b,"JPEG"),b.getvalue())[1])(io.BytesIO())
    keys={i:ec.generate_private_key(ec.SECP256R1()) for i in range(1,7)}
    def call(i,path="state",want=200,**d):
        r=L.app.test_client().post("/join/"+path,json=dict(pid=f"{i:016x}",role="resident" if i<4 else "courier",**d),headers={"X-Bell":"1"})
        assert r.status_code==want,(i,path,r.data);return r.json if path!="camera" else r
    for i,k in keys.items():
        call(i,name="甲",spki=enc(k.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)))
    call(1,spki="eA==",want=400)
    wall=lambda:users["H01"][0].get("/state").json
    assert "甲" not in json.dumps(wall()["people"],ensure_ascii=False) and not any(wall()["picked"].values())
    post("H01","pick",n=2);post("H01","pick",n=5)
    assert all(wall()["picked"].values()) and not any(p["real"] for p in wall()["people"])
    def same(a,b):
        x,y=call(a),call(b);[z.pop("n") for z in (x,y)];assert x==y,(x,y);return x
    call(4,item=L.LETTER);call(5,item=L.LETTER);call(5,item=L.OTHER)
    assert same(4,5)["item"]==L.LETTER and same(1,2)["step"]==""
    call(1,"camera",want=403)
    tick();post("B01","ring");post("B01","ring",False)
    assert L.task()["item"]==L.LETTER and L.task()["status"]=="待簽名" and same(1,2)["step"]=="sign" and same(4,5)["step"]=="sign"
    assert call(1,"camera").data[:2]==b"\xff\xd8";call(4,"camera",want=403)
    assert L.app.test_client().post("/join/state",json=dict(pid=f"{1:016x}",role="back"),headers={"X-Bell":"1"}).status_code==403
    im=Image.new("RGBA",(500,170));ImageDraw.Draw(im).line((10,10,230,100),fill="black",width=3)
    b=io.BytesIO();im.save(b,"PNG");ink=b.getvalue()
    def sign(i):
        r,s=utils.decode_dss_signature(keys[i].sign((call(i)["prefix"]+L.sha(ink)).encode(),ec.ECDSA(hashes.SHA256())))
        return call(i,"try",ink=enc(ink),sig=enc(r.to_bytes(32,"big")+s.to_bytes(32,"big")))
    assert call(2,"try",ink="",sig="")["text"]=="沒有收到簽名，請重簽";L.people[f"{2:016x}"]["at"]=-9
    a=sign(1);assert L.task()["status"]=="待簽名" and a==sign(2) and L.task()["status"]=="待核銷"
    assert sign(3)==a and same(1,2)["sent"]           # signing after the genuine one still works
    qr="/media/qr?sid="+L.task()["sid"]
    assert L.app.test_client().get("/wall").status_code==200 and L.app.test_client().get(qr).status_code==401   # the code needs the panel password
    assert users["H01"][0].get(qr).status_code==200
    code=L.ticket
    assert "請先選擇" in call(6,"try",code=code)["text"];L.people[f"{6:016x}"]["at"]=-9
    assert [x["item"] for x in call(6)["choices"]]==[L.LETTER];call(6,item=L.LETTER)
    assert "過期" in call(5,"try",code="RS1."+"0"*32)["text"];L.people[f"{5:016x}"]["at"]=-9
    a=call(4,"try",code=code);assert not ops and a==call(5,"try",code=code) and len(ops)==1
    assert users["H01"][0].get(qr).status_code==200 and call(6,"try",code=code)==a and len(ops)==1
    tick(phase="OPEN",op=ops[0]);assert same(4,5)["step"]=="put" and same(1,2)["step"]=="put"
    h=wall();assert h["sent"]==dict(resident=3,courier=3) and all(x["why"]=="最後一步揭曉" and not x["ok"] for x in h["log"]) and not any(p["real"] for p in h["people"])
    tick(phase="DONE",op=ops[0])
    assert [call(i)["reveal"]["real"] for i in keys]==[False,True,False,False,True,False]
    assert "金鑰" in call(1)["reveal"]["why"] and "不是派給" in call(6)["reveal"]["why"]
    h=wall();assert {p["n"] for p in h["people"] if p["real"]}=={2,5} and sum(x["ok"] for x in h["log"])==2
    tick(phase="BOOT");tick();assert not any(p["real"] for p in wall()["people"]) and "reveal" not in call(1)
    # Next round: nobody joins again, the panel picks two other phones.
    assert not any(wall()["picked"].values()) and not L.registered()
    # The button: residents may look at any time, and the door says so.
    door_says=lambda:users["B01"][0].get("/state").json["watched"]
    L.looked=-99;assert not door_says();call(1,"camera",want=403);call(4,"camera",want=403,look=True);assert not door_says()
    assert call(1,"camera",look=True).data[:2]==b"\xff\xd8" and door_says()
    # The key opens the box in standby. It changes the door text and leaves the picks alone.
    door_key=lambda:users["B01"][0].get("/state").json["key"]
    tick(phase="BOOT",pickup=1);assert door_key()=="on";tick(phase="BOOT");assert door_key()=="off";tick();assert door_key()==""
    # Nobody picked: the bell is a peephole. Residents look, nobody can open.
    ops.clear();post("B01","ring");g=call(1)["visit"];assert g["state"]=="ringing" and not g["can"] and "visit" not in call(4)
    assert call(1,"camera").data[:2]==b"\xff\xd8";call(4,"camera",want=403)
    def door(i,do):
        r,s=utils.decode_dss_signature(keys[i].sign(("VISIT|B01|U01|"+call(i)["visit"]["id"]).encode(),ec.ECDSA(hashes.SHA256())))
        return call(i,"door",action=do,visit=call(i)["visit"]["id"],sig=enc(r.to_bytes(32,"big")+s.to_bytes(32,"big")))["ok"]
    assert not door(1,"admit") and not door(1,"refuse") and not ops
    # Only a resident picked: everyone sees the buttons, one phone can use them.
    post("H01","pick",n=1);assert call(2)["visit"]["can"] and call(1)["visit"]==call(2)["visit"]
    assert not door(2,"admit") and not ops and door(1,"admit") and len(ops)==1
    tick(phase="DONE",op=ops[0]);assert call(1)["visit"]["state"]=="done";tick(phase="BOOT");tick()
    assert "visit" not in call(1) and wall()["picked"]["resident"]   # an earlier delivery does not clear the pick
    post("B01","ring");assert call(1)["visit"]
    post("H01","pick",n=4);assert "visit" not in call(1);ops.clear()
    post("B01","ring");ops.clear()
    for p in L.people.values():p["at"]=-9
    b1=sign(2);assert L.task()["status"]=="待簽名";assert sign(1)==b1 and L.task()["status"]=="待核銷"
    for i in (4,5):L.people[f"{i:016x}"]["at"]=-9
    code=L.ticket;call(5,"try",code=code);assert not ops;call(4,"try",code=code);assert len(ops)==1
    tick(phase="DONE",op=ops[0]);assert [call(i)["reveal"]["real"] for i in keys]==[True,False,False,True,False,False]
    # The bell keeps working before the key is turned: residents look, nobody can open, the result comes back.
    n=len(ops);post("B01","ring");g=call(1)["visit"];assert g["state"]=="ringing" and not g["can"] and call(2)["visit"] and "visit" not in call(4)
    assert call(2,"camera").data[:2]==b"\xff\xd8" and not door(1,"admit") and len(ops)==n and L.task()["status"]=="已交付"
    post("H01","pick",n=2);post("H01","pick",n=5);assert call(1)["visit"];L.visit["at"]-=61;assert "visit" not in call(1)
    # Picking the next two while the last result is still showing changes nothing on screen.
    post("H01","pick",n=2);post("H01","pick",n=5)
    assert [call(i)["reveal"]["real"] for i in keys]==[True,False,False,True,False,False] and {p["n"] for p in wall()["people"] if p["real"]}=={1,4}
    tick(phase="BOOT");tick();assert all(wall()["picked"].values()) and L.registered()
    # A round that fails tells nobody anything, and the next ring starts again.
    post("B01","ring");L.db.execute("UPDATE tasks SET deadline=0 WHERE sid=?",(L.task()["sid"],))
    assert same(1,2)["failed"] and "reveal" not in call(2);tick();post("B01","ring");assert same(1,2)["step"]=="sign"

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
    def tick(phase="READY",op="-",pickup=0):
        nonlocal seq
        seq+=1
        L.receive(dict(phase=phase,op=op,boot="test",seq=seq,ts=time.time(),pickup=pickup))
    resident=users["U01"][0]
    courier=users["D01"][0]
    screen=users["B01"][0]
    tick()
    post("B01","ring")
    assert resident.get("/state").json["visit"]["state"]=="ringing" and not L.task() and not ops
    post("B01","ring",False)
    pk=ec.generate_private_key(ec.SECP256R1())
    enc=lambda b:base64.b64encode(b).decode()
    if level>=2:
        spki=enc(pk.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo))
        if not L.registered():post("U01","register",spki=spki)
        post("U01","register",False,spki=spki)
    resident=pick(L,level,users,spki if level>=2 else None)
    # A visitor without a delivery: only the resident sees the camera and only the registered phone opens.
    now=lambda:resident.get("/state").json.get("visit",{})
    def knock():
        tick();post("B01","ring");return now()["id"]
    def yes(i,key=pk):
        r,s=utils.decode_dss_signature(key.sign(("VISIT|B01|U01|"+i).encode(),ec.ECDSA(hashes.SHA256())))
        return dict(visit=i,sig=enc(r.to_bytes(32,"big")+s.to_bytes(32,"big")))
    L.visit=None
    i=knock()
    L.camera=lambda:b"jpg"
    pic="/media/camera?visit="
    assert resident.get(pic+i).data==b"jpg" and resident.get(pic+"x").status_code==403
    for u in ("D01","B01","H01"):assert users[u][0].get(pic+i).status_code==403
    assert resident.get("/media/camera?look=1").status_code==200
    for u in ("D01","B01","H01"):assert users[u][0].get("/media/camera?look=1").status_code==403
    assert "id" not in screen.get("/state").json["visit"] and "visit" not in courier.get("/state").json
    post("D01","admit",False,**yes(i));post("U01","admit",False,**yes("0"*24))
    if level>=2:
        post("U01","admit",False,visit=i,sig="")
        post("U01","admit",False,**yes(i,ec.generate_private_key(ec.SECP256R1())))
    assert not ops
    post("U01","refuse",visit=i)
    assert now()["state"]=="refused" and resident.get(pic+i).status_code==403
    post("U01","admit",False,**yes(i));post("B01","ring",False)
    L.visit["at"]-=11;i=knock();L.visit["at"]-=61;assert not now()
    i=knock();post("U01","admit",**yes(i));post("U01","admit",False,**yes(i))
    assert len(ops)==1 and now()["state"]=="opening" and resident.get(pic+i).status_code==200
    post("D01","select",False,item=L.BOOK);post("B01","ring",False)
    tick(phase="OPEN",op=ops[0]);assert now()["state"]=="opening"
    tick(phase="DONE",op=ops[0]);assert now()["state"]=="done" and screen.get("/state").json["done"]
    assert resident.get(pic+i).status_code==403
    tick(phase="BOOT");assert now()["state"]=="done"
    tick();assert not now()
    i=knock();post("U01","admit",**yes(i));tick(phase="HOLD",op=ops[1]);assert now()["state"]=="check"
    L.visit["at"]-=16;tick();assert not now()
    i=knock();post("U01","admit",**yes(i));L.visit["at"]-=6;tick();assert now()["state"]=="check"
    L.visit=None;ops.clear();assert not L.task()
    # Names people choose themselves
    post("D01","rename",name="  小\n明 "+"x"*30);assert courier.get("/state").json["name"]==("小 明 "+"x"*30)[:12]
    post("D01","rename",name="");assert courier.get("/state").json["name"]=="宋達誠"
    post("H01","rename",False,name="x");post("U01","rename",name="王小美")
    assert resident.get("/state").json["name"]=="王小美" and L.masked("王小美")=="王〇美" and L.masked("小美")=="小〇"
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
        post("H01","pick",False,n=1)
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
        crowd(L,level,enc,ops,ink)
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
        wall=users["H01"][0]
        assert wall.get("/media/ink?sid="+sid).status_code==200 and not wall.get("/state").json["receipt"]
        if level>=2:assert [ok for _,ok in wall.get("/state").json["checks"]]==[True,False,False]
        assert "checks" not in courier.get("/state").json
        crowd(L,level,enc,ops,ink,L.ticket)
        if level==3:   # the projector keeps the secret too
            h=wall.get("/state").json
            assert all(x["why"]=="最後一步揭曉" and not x["ok"] for x in h["log"] if x["sid"]==sid) and not any(p["real"] for p in h["people"])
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
    def scan(_):
        c,csrf=login("D01")
        return c.post("/api",json=dict(action="redeem",csrf=csrf,**req),headers={"X-Bell":"1"}).status_code
    with ThreadPoolExecutor(2) as pool:assert sorted(pool.map(scan,range(2)))==[200,403]
    assert len(ops)==1
    tick(phase="DONE",op=ops[0])
    assert L.task()["status"]=="已交付"
    if level==3:
        r=join(L,2,"courier").json["reveal"];assert "不是派給" in r["why"] and not r["real"]
        assert not join(L,1,"resident").json["reveal"]["real"]
        assert any("不是派給" in x["why"] for x in users["H01"][0].get("/state").json["log"])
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
    # The key empties and relocks the box: everyone is back at idle, and the record is kept.
    everyone=[users[u][0] for u in ("U01","D01","B01","H01")]
    day=resident.get("/state").json["done"]
    assert day[:10]==time.strftime("%Y.%m.%d",time.gmtime(time.time()-31+8*3600))
    tick(phase="DONE",op=ops[0]);tick(phase="BOOT")
    assert resident.get("/state").json["status"]=="已交付"
    tick()
    for c in everyone:assert c.get("/state").json["status"]=="待機" and "sid" not in c.get("/state").json
    assert L.task()["status"]=="已交付"
    if level==3:
        assert join(L,1,"resident").json["step"]==""
        assert join(L,1,"back").json.get("role")=="" and join(L,1,"").json["role"]==""
        assert join(L,1,"courier").json["role"]=="courier"
    v=start(L.LETTER)
    exp=sign(v)   # sign() also checks that a new delivery is back at step 1
    L.db.execute("UPDATE tasks SET deadline=0 WHERE sid=?",(exp["sid"],))
    post("D01","redeem",False,**exp)
    assert len(ops)==1
    if level==3:
        # A genuine phone may give its role up, but not during a delivery.
        me=L.people[f"{1:016x}"]
        me["real"]="D01"
        v=start(L.BOOK)
        assert join(L,1,"back").status_code==403 and me["real"]=="D01"
        post("U01","reject",item=L.BOOK,sid=v["sid"])
        assert join(L,1,"back").status_code==200 and not me["real"]
        assert courier.get("/state").status_code==401
        classroom(L,users,tick,post,ops)
    L.db.close()
    L.setup(level)
    assert L.task() and L.closed==L.task()["sid"]
    L.db.close()
    print("PASS Stage",level)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as folder:
        os.environ["BELL_HOME"]=folder
        import lab
        for i in (1,2,3):
            lab.HOME=Path(folder)/str(i)
            exercise(i)
