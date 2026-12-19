#include <Servo.h>
Servo latch;
const int LOCK=90, OPEN=15; // replace with your unloaded measurements
const bool CALIBRATE=true; // false for USB/MQTT
int angle=90, dark, bell=0;
unsigned long start=0, changed=0;
bool lit=false;
int previous=HIGH;
String line="", lastOp="";
void setup(){
  Serial.begin(9600);
  pinMode(2,INPUT_PULLUP); pinMode(3,INPUT_PULLUP);
  pinMode(4,INPUT_PULLUP); pinMode(6,OUTPUT);
  if(CALIBRATE){latch.attach(9);latch.write(angle);}
}
void command(){
  line.trim();
  if(CALIBRATE && (line=="+" || line=="-")){
    angle=constrain(angle+(line=="+"?5:-5),10,170);
    latch.write(angle);Serial.print("deg=");Serial.println(angle);
  }
  if(!CALIBRATE && line.length()==11 && (line[0]=='U'||line[0]=='L')){
    String id=line.substring(1);
    if(id!=lastOp){
      if(!latch.attached()) latch.attach(9);
      latch.write(line[0]=='U'?OPEN:LOCK);
      lastOp=id;
    }
    Serial.print("ACK,");Serial.println(id);
  }
  line="";
}
void loop(){
  while(Serial.available()){
    char ch=Serial.read();
    if(ch=='\n') command();
    else if(line.length()<20) line+=ch;
  }
  unsigned long now=millis();
  int raw=digitalRead(2);
  if(raw!=previous){previous=raw;changed=now;}
  if(raw==LOW && now-changed>=50) bell=1;
  if(now-start<150) return;
  start=now;
  long sum=0;
  for(int i=0;i<10;i++)sum+=analogRead(A0);
  int value=sum/10;
  if(!lit) dark=value;
  else {
    Serial.print(bell);Serial.print(',');
    Serial.print(!digitalRead(3));Serial.print(',');
    Serial.print(digitalRead(4));Serial.print(',');
    Serial.print(dark);Serial.print(',');
    Serial.print(value);Serial.print(',');
    Serial.println(value-dark);
    bell=0;
  }
  lit=!lit;digitalWrite(6,lit);
}
