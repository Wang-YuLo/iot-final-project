"""Local Mosquitto to USB adapter for the bench lab."""
import re,sys,serial
import paho.mqtt.client as mqtt

def connect(client,userdata,flags,reason,props):
    client.subscribe('bell/B01/cmd')

def command(client,userdata,msg):
    if not msg.retain and re.fullmatch(rb'[UL][a-f0-9]{10}',msg.payload):
        board.write(msg.payload+b'\n')

with serial.Serial(sys.argv[1],9600,timeout=1) as board:
    client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect=connect
    client.on_message=command
    client.connect('127.0.0.1')
    client.loop_start()
    try:
        while True:
            line=board.readline().strip()
            if not line: continue
            topic='ack' if line.startswith(b'ACK,') else 'state'
            client.publish('bell/B01/'+topic,line)
            print(topic,line.decode(errors='replace'),flush=True)
    finally:
        client.disconnect()
        client.loop_stop()
