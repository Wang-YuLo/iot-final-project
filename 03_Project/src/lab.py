"""Remote receipt teaching prototype. Only use fake orders on an isolated lab LAN."""
import argparse, hashlib, hmac, json, secrets, sqlite3, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

class Lab:
    def __init__(self, db, sim, ttl):
        self.db, self.sim, self.ttl = db, sim, ttl
        self.lock = threading.Lock()
        self.roles = {r: secrets.token_hex(5) for r in ('resident','courier')}
        self.key = secrets.token_bytes(32)
        self.db.execute("CREATE TABLE IF NOT EXISTS events(ts REAL, order_id TEXT, sid TEXT, state TEXT, action TEXT, detail TEXT)")
        self.closed, self.full, self.ring = True, False, False
        self.last = None
        self.order, self.sid, self.state = '-', '-', 'IDLE'
        self.until, self.proof, self.name = 0, '', ''
        self.log('BOOT')

    def log(self, action, detail=''):
        self.db.execute("INSERT INTO events VALUES(?,?,?,?,?,?)",
                        (time.time(), self.order, self.sid, self.state, action, detail))
        self.db.commit()
        print(self.order, self.sid, self.state, action, detail, flush=True)

    def move(self, state, action):
        self.state = state
        self.log(action)

    def online(self):
        return self.sim or (self.last is not None and time.monotonic()-self.last<2)

    def tick(self):
        if self.state in ('WAIT','ALLOW','OPEN','READY','SIGNED'):
            if not self.online():
                self.move('STOP','LINK_LOST')
            elif time.monotonic() >= self.until:
                self.move('STOP','EXPIRED')

    def sample(self, ring, closed, full):
        self.tick()
        press = ring and not self.ring
        self.last = time.monotonic()
        old = self.closed, self.full
        self.ring, self.closed, self.full = ring, closed, full
        if old != (closed, full):
            self.log('SENSOR', f'closed={int(closed)} full={int(full)}')
        if self.state in ('ARMED','WAIT') and (not closed or full):
            self.move('STOP','UNEXPECTED')
        elif self.state=='ARMED' and press:
            self.until = time.monotonic()+self.ttl
            self.move('WAIT','RING')
        elif self.state=='ALLOW':
            if not closed:
                self.move('OPEN','LID_OPEN')
            elif full:
                self.move('STOP','UNEXPECTED')
        elif self.state=='OPEN' and closed:
            self.move('READY' if full else 'STOP','DEPOSIT' if full else 'EMPTY')
        elif self.state in ('READY','SIGNED') and (not closed or not full):
            self.move('STOP','CHANGED')

    def tag(self):
        msg = json.dumps(['v1','BOX01',self.order,self.sid,'ACCEPT',self.name],
                         ensure_ascii=False,separators=(',',':')).encode()
        return hmac.new(self.key,msg,hashlib.sha256).hexdigest()

    def act(self, role, data):
        self.tick()
        a = data.get('action','')
        val = str(data.get('value','')).strip()
        def deny(reason):
            self.log('REJECT',reason)
            raise ValueError(reason)
        if data.get('sid') != self.sid:
            deny('STALE')
        if role=='courier' and a=='start':
            if self.state not in ('IDLE','STOP','DONE') or not self.online() or self.full or not self.closed:
                deny('BOX_BUSY')
            if val not in ('A101','B202','P303'):
                deny('ORDER')
            if self.db.execute("SELECT 1 FROM events WHERE order_id=? AND action='REDEEM'",(val,)).fetchone():
                deny('ALREADY_DONE')
            self.order, self.sid = val, secrets.token_hex(16)
            self.proof = self.name = ''
            self.move('STOP' if val=='P303' else 'ARMED','IN_PERSON' if val=='P303' else 'START')
        elif role=='courier' and self.sim and a in ('ring','lid','item'):
            self.sample(a=='ring',self.closed^(a=='lid'),self.full^(a=='item'))
            self.ring=False
        elif role=='resident' and a=='deny' and self.state in ('WAIT','READY'):
            self.move('STOP','DECLINED')
        elif role=='resident' and a=='allow' and self.state=='WAIT':
            self.move('ALLOW','AUTHORIZE')
        elif role=='resident' and a=='sign' and self.state=='READY':
            if not 1<=len(val)<=24 or not val.isprintable():
                deny('NAME')
            self.name=val
            self.proof=self.tag()
            self.move('SIGNED','CONSENT')
        elif role=='courier' and a=='redeem':
            if self.state!='SIGNED' or not hmac.compare_digest(self.tag().encode(),val.encode()):
                deny('INVALID_OR_USED')
            self.move('DONE','REDEEM')
        else:
            deny('STATE_OR_ROLE')

    def view(self):
        self.tick()
        return dict(order=self.order,sid=self.sid,state=self.state,sim=self.sim,
                    online=self.online(),closed=self.closed,full=self.full,
                    proof=self.proof if self.state=='SIGNED' else '',
                    seconds=max(0,int(self.until-time.monotonic())) if self.state in ('WAIT','ALLOW','OPEN','READY','SIGNED') else 0)

def bridge(port, lab):
    while True:
        try:
            line=port.readline().strip()
            if len(line)==3 and set(line)<=set(b'01'):
                with lab.lock:
                    lab.sample(*(c==49 for c in line))
                    port.write(b'1' if lab.state=='ALLOW' else b'0')
        except OSError as exc:
            print('Serial disconnected, restart after inspection:',exc)
            return

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, mime='application/json'):
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path!='/':
            return self.reply(404,b'{}')
        self.reply(200,Path(__file__).with_name('index.html').read_bytes(),'text/html')

    def do_POST(self):
        lab=self.server.lab
        who=next((r for r,t in lab.roles.items() if secrets.compare_digest(t.encode(),self.headers.get('X-Lab','').encode())),None)
        if not who:
            return self.reply(403,b'{"error":"TOKEN"}')
        try:
            n=int(self.headers.get('Content-Length','0'))
            if self.path!='/api' or not 0<n<=2048:
                raise ValueError()
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):
                raise ValueError()
        except ValueError:
            return self.reply(400,b'{"error":"REQUEST"}')
        with lab.lock:
            try:
                if data.get('action'):
                    lab.act(who,data)
                obj=dict(role=who,**lab.view())
                self.reply(200,json.dumps(obj).encode())
            except ValueError as exc:
                self.reply(409,json.dumps(dict(error=str(exc))).encode())

    def log_message(self,*args):
        pass

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--serial')
    p.add_argument('--bind',default='127.0.0.1')
    p.add_argument('--ttl',type=int,default=120)
    p.add_argument('--db',default='bell.db')
    args=p.parse_args()
    lab=Lab(sqlite3.connect(args.db,check_same_thread=False),not args.serial,args.ttl)
    http=ThreadingHTTPServer((args.bind,8080),Handler)
    http.lab=lab
    if args.serial:
        import serial
        port=serial.Serial(args.serial,9600,timeout=.4,write_timeout=.4)
        threading.Thread(target=bridge,args=(port,lab),daemon=True).start()
    print('http://'+args.bind+':8080/',lab.roles,flush=True)
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        http.server_close()
