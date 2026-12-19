// UNO R3, desktop demonstrator only. Calibrate unloaded. D7 LOW = safety path clear.
#include <Servo.h>
#include <string.h>
const bool CALIBRATE=true;
const int LOCK=90, RELEASE=15, SHUT=30, RAISE=140;
const int DIR=1, EMPTY_MIN=220, LOAD_MAX=140, DROP_MIN=80;
const int CLOSED_RAW=LOW;
Servo latch, lid;
enum Phase {BOOT, READY, UNLOCK, OPENING, BASE, INSERT, LOAD, CHECK, CLOSING, LOCKING, DONE, HOLD};
const char *names[]={"BOOT","READY","UNLOCK","OPENING","BASE","INSERT","LOAD","CHECK","CLOSING","LOCKING","DONE","HOLD"};
Phase phase=BOOT;
unsigned long since=0, lastStep=0, lastReport=0, bellStart=0, resetStart=0, lightStart=0;
bool inner,shut,up,clearPath,lit=false,bell=false,resetHeld=false,armed=false;
int dark=0,bright=0,delta=0,base=0,n=0,latchPos=90,lidPos=90;
long sum=0;
char op[13]="-",line[24];
byte used=0;
void enter(Phase p){
  phase=p;since=millis();n=0;sum=0;
  if(p==CLOSING){lit=false;digitalWrite(6,LOW);}
  if(p==HOLD){lid.detach();latch.detach();}
  if(!CALIBRATE && (p==READY || p==DONE || p==HOLD || p==UNLOCK)){
    lit=false;digitalWrite(6,LOW);
  }
  if(p==INSERT || p==OPENING || p==BASE || p==CHECK || p==BOOT){
    lit=true; digitalWrite(6,HIGH);lightStart=millis();
  }
}
void drive(Servo &motor,int pin,int pos){
  motor.write(pos);
  if(!motor.attached()) motor.attach(pin);
}
bool ramp(int goal){
  if(lidPos==goal)return true;
  if(millis()-lastStep>=20){
    lastStep=millis();lidPos+=goal>lidPos?1:-1;
    drive(lid,10,lidPos);
  }
  return false;
}
void command(){
  line[used]=0;
  if(CALIBRATE){
    if(!strcmp(line,"+")||!strcmp(line,"-")){
      latchPos=constrain(latchPos+(line[0]=='+'?5:-5),10,170);
      drive(latch,9,latchPos);Serial.print("D9=");Serial.println(latchPos);
    }
    if(!strcmp(line,"u")||!strcmp(line,"d")){
      lidPos=constrain(lidPos+(line[0]=='u'?5:-5),10,170);
      drive(lid,10,lidPos);Serial.print("D10=");Serial.println(lidPos);
    }
  }else if(used==13 && line[0]=='G' && phase==READY && inner && shut && !up && clearPath){
    strcpy(op,line+1);
    drive(latch,9,RELEASE); enter(UNLOCK);
  }
  used=0;
}
void setup(){
  Serial.begin(9600);
  for(int p=2;p<=5;p++)pinMode(p,INPUT_PULLUP);
  pinMode(7,INPUT_PULLUP);pinMode(12,INPUT_PULLUP);pinMode(6,OUTPUT);
  enter(BOOT);
}
bool lightPair(){
  if(!CALIBRATE && phase!=BASE && phase!=CHECK && phase!=BOOT){
    if(phase==OPENING){bright=analogRead(A0);}
    return false;
  }
  if(millis()-lightStart<150)return false;
  int value=0;
  for(int i=0;i<8;i++)value+=analogRead(A0);
  value/=8;
  if(lit)bright=value;else dark=value;
  lit=!lit;digitalWrite(6,lit);lightStart=millis();
  if(lit)return false;
  delta=DIR*(bright-dark);
  return true;
}
void runBox(bool sample){
  unsigned long elapsed=millis()-since;
  if(digitalRead(12)==HIGH){resetStart=millis();resetHeld=false;}
  else if(!resetHeld && millis()-resetStart>=1500){
    resetHeld=true;
    if((phase==BOOT || phase==DONE || phase==HOLD) && inner && shut && !up && clearPath){
      // Operator has removed the item, shut and latched by hand with power isolated.
      strcpy(op,"-");base=0;armed=true;lidPos=SHUT;enter(BOOT);
    }
  }
  if(phase==BOOT){
    if(!armed || !inner || !shut || up || !clearPath){n=0;return;}
    if(sample && elapsed>500){
      if(delta<EMPTY_MIN)n=0;
      else if(++n>=3){armed=false;drive(latch,9,LOCK);enter(READY);}
    }
    return;
  }
  if(phase==DONE || phase==HOLD)return;
  if((shut && up) || (!clearPath && phase!=INSERT && phase!=LOAD && phase!=CHECK)){
    enter(HOLD);return;
  }
  if(phase!=READY && elapsed>90000UL){enter(HOLD);return;}
  switch(phase){
    case READY:
      if(!inner || !shut || up)enter(HOLD);
      break;
    case UNLOCK:
      if(!inner || !shut)enter(HOLD);
      else if(elapsed>=700){drive(lid,10,SHUT);enter(OPENING);}
      break;
    case OPENING:
      if(!inner || elapsed>5000)enter(HOLD);
      else if(up && !shut)enter(BASE);
      else ramp(RAISE);
      break;
    case BASE: case CHECK:
      if(!up || shut || !inner){enter(HOLD);break;}
      if(!clearPath){n=0;sum=0;break;}
      if(sample && elapsed>500){
        if(phase==BASE && (delta<EMPTY_MIN || bright==dark)){enter(HOLD);break;}
        if(phase==CHECK && (delta>LOAD_MAX || base-delta<DROP_MIN)){enter(HOLD);break;}
        sum+=delta;
        if(++n>=3){
          if(phase==BASE){base=sum/3;enter(INSERT);}
          else enter(CLOSING);
        }
      }
      break;
    case INSERT: case LOAD:
      if(!up || shut)enter(HOLD);
      else if(phase==INSERT && !inner)enter(LOAD);
      else if(phase==LOAD && inner && clearPath)enter(CHECK);
      break;
    case CLOSING:
      if(!inner || elapsed>5000)enter(HOLD);
      else if(shut && !up){
        if(++n>=15){drive(latch,9,LOCK);enter(LOCKING);}
      }else{n=0;ramp(SHUT);}
      break;
    case LOCKING:
      if(!shut || !inner || up)enter(HOLD);
      else if(elapsed>=700)enter(DONE);
      break;
    default:break;
  }
}
void loop(){
  inner=digitalRead(3)==LOW;shut=digitalRead(4)==CLOSED_RAW;
  up=digitalRead(5)==LOW;clearPath=digitalRead(7)==LOW;
  if(digitalRead(2)==HIGH)bellStart=millis();
  else if(millis()-bellStart>=50)bell=true;
  while(Serial.available()){
    char c=Serial.read();
    if(c=='\n')command();
    else if(c!='\r' && used<sizeof(line)-1)line[used++]=c;
  }
  bool sample=lightPair();
  if(!CALIBRATE)runBox(sample);
  if(millis()-lastReport>=300){
    lastReport=millis();
    Serial.print(bell);Serial.print(',');Serial.print(!inner);Serial.print(',');
    Serial.print(digitalRead(4));Serial.print(',');Serial.print(dark);Serial.print(',');
    Serial.print(bright);Serial.print(',');Serial.print(bright-dark);
    Serial.print(',');Serial.print(!up);Serial.print(',');Serial.print(!clearPath);
    Serial.print(',');Serial.print(CALIBRATE?"CAL":names[phase]);
    Serial.print(',');Serial.print(op);Serial.print(',');Serial.println(base);
    bell=false;
  }
  delay(3);
}
