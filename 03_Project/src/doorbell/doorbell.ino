// UNO R3, desktop demonstrator only. The courier opens and closes both lids by hand.
// D9 only drives the outer-door latch. D12 is the resident's pickup key.
#include <Servo.h>
#include <string.h>
const bool CALIBRATE=false;
const byte BUZZ_MODE=1; // 0 silent, 1 passive piezo, 2 active
const byte BUZZ_PIN=5;
// Five progress windows from left to right when viewed from outside.
const byte PROGRESS[] = {A1, A2, A3, A4, A5};
const byte DONE_LAMP = 7, FAULT = 8;
byte lampTest = 0;
const int LOCK=90, RELEASE=30;
const int DIR=1, EMPTY_MIN=44, LOAD_MAX=22, DROP_MIN=22;
const int CLOSED_RAW=LOW;
const unsigned long LIMIT=90000UL;   // one delivery must finish within 90 s of the unlock command
Servo latch;
enum Phase {BOOT, READY, UNLOCK, OPEN, LOAD, CHECK, EMPTY, PASS, LOCKING, DONE, HOLD};
const char *names[]={"BOOT","READY","UNLOCK","OPEN","LOAD","CHECK","EMPTY","PASS","LOCKING","DONE","HOLD"};
Phase phase=BOOT;
unsigned long since=0, started=0, lastReport=0, resetStart=0, lightStart=0;
unsigned long innerAt=0, shutAt=0;
bool inner=false, shut=false, rawInner=false, rawShut=false;
bool lit=false, resetHeld=true, armed=false, opened=false;
int dark=0, bright=0, delta=0, base=0, n=0, latchPos=90;
long sum=0;
char op[13]="-", line[24];
byte used=0;

unsigned long beepStart=0;
unsigned int beepLength=0;
byte repeats=0, soundMode=0;

void sound(byte mode, unsigned int duration, byte extra, int pitch){
  noTone(BUZZ_PIN);
  digitalWrite(BUZZ_PIN,LOW);
  soundMode=mode;
  repeats=extra;
  beepLength=duration;
  beepStart=millis();
  if(mode==1) tone(BUZZ_PIN,pitch,duration);
  if(mode==2) digitalWrite(BUZZ_PIN,HIGH);
}
void updateSound(){
  if(!soundMode) return;
  unsigned long elapsed=millis()-beepStart;
  if(elapsed<beepLength) return;
  if(soundMode==2) digitalWrite(BUZZ_PIN,LOW);
  if(!repeats) soundMode=0;
  else if(elapsed>=beepLength+110UL) sound(soundMode,beepLength,repeats-1,1500);
}

void drive(int pos){
  latch.write(pos);
  if(!latch.attached()) latch.attach(9);
}
void enter(Phase p){
  if(p==OPEN || p==PASS) sound(BUZZ_MODE,100,0,2100);
  if(p==DONE) sound(BUZZ_MODE,140,1,1150);
  if(p==EMPTY || p==HOLD) sound(BUZZ_MODE,480,0,750);
  phase=p; since=millis(); n=0; sum=0;
  lit=false; digitalWrite(6,LOW); lightStart=millis();
}
// Light is sampled only while it can matter: calibration, empty check before READY,
// empty baseline before unlocking, and the item check after the inner lid is closed.
bool sampling(){return CALIBRATE || phase==BOOT || phase==UNLOCK || phase==CHECK;}
bool lightPair(){
  if(!sampling()){
    if(lit){lit=false; digitalWrite(6,LOW);}
    return false;
  }
  if(millis()-lightStart<150) return false;
  int value=0;
  for(int i=0;i<8;i++) value+=analogRead(A0);
  value/=8;
  if(lit) bright=value; else dark=value;
  lit=!lit; digitalWrite(6,lit); lightStart=millis();
  if(lit) return false;
  delta=DIR*(bright-dark);
  return true;
}
// A switch must hold the same level for 30 ms before it counts.
bool stable(bool now,bool &raw,unsigned long &at,bool current){
  if(now!=raw){raw=now; at=millis(); return current;}
  return millis()-at>=30 ? now : current;
}
// Capture E (closed empty), O (outer open empty), P (letter), B (parcel).
// Discard a settling pair after each command. No calibration is saved to EEPROM.
const char groups[]="EOPB";
int lo[4], hi[4], group=-1, countPairs=0, nextGroup=0;
void calibratePair(){
  if(group<0 || ++countPairs==1) return;
  int v=bright-dark;
  lo[group]=min(lo[group],v);
  hi[group]=max(hi[group],v);
  if(countPairs<11) return;
  Serial.print(groups[group]); Serial.print(F(" range "));
  Serial.print(lo[group]); Serial.print(' '); Serial.println(hi[group]);
  group=-1;
  if(++nextGroup<4) return;
  nextGroup=0;
  int dir=lo[0]>0 ? 1 : -1;
  int e=dir>0 ? min(lo[0],lo[1]) : -max(hi[0],hi[1]);
  int p=dir>0 ? max(hi[2],hi[3]) : -min(lo[2],lo[3]);
  // Include a fully blocked beam and reject reversed or marginal signals.
  p=max(p,0);
  int gap=e-p;
  if(gap<30 || hi[2]*dir < -10 || lo[2]*dir < -10 ||
     hi[3]*dir < -10 || lo[3]*dir < -10){
    Serial.println(F("RETRY: align LED, shield sensor, restart E"));
    return;
  }
  int load=p+gap/3, empty=e-gap/3;
  Serial.print(F("const int DIR=")); Serial.print(dir);
  Serial.print(F(", EMPTY_MIN=")); Serial.print(empty);
  Serial.print(F(", LOAD_MAX=")); Serial.print(load);
  Serial.print(F(", DROP_MIN=")); Serial.print(empty-load); Serial.println(';');
}
void command(){
  line[used]=0;
  if(CALIBRATE){
    if(used==2 && line[0]=='L' && line[1]>='0' && line[1]<='7' && group<0){
      lampTest=line[1]-'0';
      Serial.print(F("Lamp ")); Serial.println(lampTest);
    }
    if(!strcmp(line,"Z")) sound(1,220,1,2500);
    if(!strcmp(line,"Y")) sound(2,300,0,0);
    const char *key=used==1 ? strchr(groups,line[0]) : NULL;
    if(key && *key){
      int id=key-groups;
      if(id==0 || (group<0 && id==nextGroup)){
        lampTest=0;
        group=nextGroup=id; countPairs=0;
        lo[id]=1024; hi[id]=-1024;
        Serial.println(F("Measuring..."));
      }else Serial.println(F("Wait for range; use E O P B in order"));
    }else if(!strcmp(line,"+")||!strcmp(line,"-")){
      latchPos=constrain(latchPos+(line[0]=='+'?5:-5),10,170);
      drive(latchPos); Serial.print("D9="); Serial.println(latchPos);
    }
  }else if(!strcmp(line,"R") && phase==READY){
    sound(BUZZ_MODE,170,1,2400);
  }else if(used==13 && line[0]=='G' && phase==READY && inner && shut){
    strcpy(op,line+1); started=millis(); enter(UNLOCK);
  }
  used=0;
}
void runBox(bool sample){
  // Pickup key: hold D12 for 1.5 s to release the latch, any time no delivery is running.
  // While the key is ON both lids open and close freely. After it is OFF the box relocks by itself
  // once both lids are closed and the light path reads empty three times.
  if(digitalRead(12)==HIGH){resetStart=millis(); resetHeld=false;}
  else if(!resetHeld && millis()-resetStart>=1500){
    resetHeld=true;
    if(phase==BOOT || phase==READY || phase==DONE || phase==HOLD){
      drive(RELEASE); strcpy(op,"-"); base=0; armed=true; enter(BOOT);
    }
  }
  if(phase==BOOT){
    if(!armed || digitalRead(12)==LOW || !inner || !shut){n=0; return;}
    if(sample){
      if(delta<EMPTY_MIN) n=0;
      else if(++n>=3){armed=false; drive(LOCK); enter(READY);}
    }
    return;
  }
  if(phase==READY){ if(!inner || !shut) enter(HOLD); return; }
  if(phase==DONE || phase==HOLD) return;
  if(millis()-started>LIMIT){enter(HOLD); return;}
  switch(phase){
    case UNLOCK:   // empty baseline with both lids closed, then release the latch
      if(!inner || !shut){enter(HOLD); break;}
      if(sample){
        if(delta<EMPTY_MIN){enter(HOLD); break;}
        sum+=delta;
        if(++n>=3){base=sum/3; drive(RELEASE); opened=false; enter(OPEN);}
      }
      break;
    case OPEN:     // waiting for the courier to open the outer door
      if(!shut) enter(LOAD);
      break;
    case LOAD:     // inner lid must be opened and closed again
      if(!inner) opened=true;
      else if(opened) enter(CHECK);
      else if(shut) enter(HOLD);   // outer door closed without opening the inner lid
      break;
    case CHECK:    // inner lid closed: compare with the empty baseline
      if(!inner){enter(LOAD); break;}
      if(sample){
        if(delta>LOAD_MAX || base-delta<DROP_MIN){enter(shut?HOLD:EMPTY); break;}
        if(++n>=3) enter(PASS);
      }
      break;
    case EMPTY:    // no item seen: the courier may reopen the inner lid and try again
      if(!inner){opened=true; enter(LOAD);}
      else if(shut) enter(HOLD);
      break;
    case PASS:     // item confirmed: lock once the outer door is closed
      if(!inner){opened=true; enter(LOAD);}
      else if(shut){drive(LOCK); enter(LOCKING);}
      break;
    case LOCKING:
      if(!shut || !inner) enter(HOLD);
      else if(millis()-since>=700) enter(DONE);
      break;
    default: break;
  }
}
void updatePanel(){
  byte completed=0;
  bool green=false, red=false;
  if(CALIBRATE){
    // O/P/B reproduce the steady three lights used during CHECK.
    if(group>0) completed=3;
    green=lampTest==6;
    red=lampTest==7;
  }else{
    switch(phase){
      case OPEN: completed=1; break;
      case LOAD: completed=opened ? 3 : 2; break;
      case CHECK: completed=3; break;
      case EMPTY: completed=3; break;
      case PASS: completed=4; break;
      case LOCKING: completed=4; break;
      case DONE: completed=5; green=true; break;
      case HOLD: red=true; break;
      default: break;
    }
  }
  for(byte i=0;i<5;i++){
    digitalWrite(PROGRESS[i],i<completed || (CALIBRATE && lampTest==i+1));
  }
  digitalWrite(DONE_LAMP,green);
  digitalWrite(FAULT,red);
}
void setup(){
  Serial.begin(9600);
  for(int p=3;p<=4;p++) pinMode(p,INPUT_PULLUP);
  pinMode(BUZZ_PIN,OUTPUT);
  for(byte i=0;i<5;i++) pinMode(PROGRESS[i],OUTPUT);
  pinMode(DONE_LAMP,OUTPUT); pinMode(FAULT,OUTPUT);
  pinMode(12,INPUT_PULLUP); pinMode(6,OUTPUT);
  rawInner=inner=digitalRead(3)==LOW;
  rawShut=shut=digitalRead(4)==CLOSED_RAW;
  enter(BOOT);
}
void loop(){
  updateSound();
  inner=stable(digitalRead(3)==LOW,rawInner,innerAt,inner);
  shut=stable(digitalRead(4)==CLOSED_RAW,rawShut,shutAt,shut);
  while(Serial.available()){
    char c=Serial.read();
    if(c=='\n') command();
    else if(c!='\r' && used<sizeof(line)-1) line[used++]=c;
  }
  bool sample=lightPair();
  if(CALIBRATE && sample) calibratePair();
  if(!CALIBRATE) runBox(sample);
  updatePanel();
  if(millis()-lastReport>=300){
    lastReport=millis();
    // pickup button (D12), D3 raw, D4 raw, dark, bright, bright-dark, phase, op, baseline
    Serial.print(digitalRead(12)==LOW); Serial.print(',');
    Serial.print(digitalRead(3)); Serial.print(',');
    Serial.print(digitalRead(4)); Serial.print(',');
    Serial.print(dark); Serial.print(','); Serial.print(bright); Serial.print(',');
    Serial.print(bright-dark); Serial.print(',');
    Serial.print(CALIBRATE?"CAL":names[phase]); Serial.print(',');
    Serial.print(op); Serial.print(','); Serial.println(base);
  }
  delay(3);
}
