"""Pi: python gateway.py /dev/ttyACM0 --stage 1"""
import argparse, json, os, re, secrets, ssl, time
from pathlib import Path

HOME = Path(os.environ.get("BELL_HOME", Path.home()/".bell"))
ROOT = "bell/B01/"

def broker(stage, who):
    import paho.mqtt.client as mqtt
    c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if stage>=2:
        c.tls_set(ca_certs=str(HOME/"ca.crt"),certfile=str(HOME/(who+".crt")),
                  keyfile=str(HOME/(who+".key")),tls_version=ssl.PROTOCOL_TLS_CLIENT)
    c.connect_async("127.0.0.1",8883 if stage>=2 else 1883,keepalive=10)
    return c

def parse(line):
    pickup,i,o,d,l,delta,phase,op,base=line.split(",")
    return dict(pickup=int(pickup),inner=int(i),outer=int(o),dark=int(d),light=int(l),
                delta=int(delta),phase=phase,op=op,base=int(base))

def main():
    import serial
    args=argparse.ArgumentParser()
    args.add_argument("port")
    args.add_argument("--stage",type=int,choices=(1,2,3),required=True)
    a=args.parse_args()
    boot=secrets.token_hex(8)
    sent=set()
    c=broker(a.stage,"bridge")
    with serial.Serial(a.port,9600,timeout=1) as port:
        c.on_connect=lambda cl,*args: cl.subscribe([(ROOT+"cmd",0),(ROOT+"ring",0)])
        def command(cl,user,msg):
            if msg.retain:return
            try:
                req=json.loads(msg.payload)
                if msg.topic==ROOT+"ring":
                    if req["kind"] in ("visitor","delivery") and 0<=time.time()-req["ts"]<=3:
                        port.write(b"R\n")
                    return
                if msg.topic!=ROOT+"cmd":return
                op=req["op"]
                if (not re.fullmatch("[0-9a-f]{12}",op) or op in sent or
                    req["boot"]!=boot or not 0<req["until"]-time.time()<=4):return
                sent.add(op)
                port.write(("G"+op+"\n").encode())
            except (ValueError,KeyError,TypeError):return
        c.on_message=command
        c.loop_start()
        seq=0
        old=None
        while True:
            try: packet=parse(port.readline().decode("ascii").strip())
            except ValueError:continue
            seq+=1
            packet.update(boot=boot,seq=seq,ts=time.time())
            payload=json.dumps(packet)
            c.publish(ROOT+"state",payload)
            if packet["phase"]!=old:
                print(packet,flush=True)
                c.publish(ROOT+"ack",payload)
                old=packet["phase"]
if __name__=="__main__":main()
