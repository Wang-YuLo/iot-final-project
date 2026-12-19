// Dry-contact switches to GND: D2 pressed, D3 lid closed, D4 occupied.
// The built-in LED represents permission to open. No actual lock is driven.
const byte pin[] = {2, 3, 4};
bool current[3], raw[3];
unsigned long changed[3], lastReport, lastCommand;
void setup() {
  Serial.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
  for (byte i=0;i<3;i++) {
    pinMode(pin[i], INPUT_PULLUP);
    raw[i]=current[i]=digitalRead(pin[i])==LOW;
  }
}
void loop() {
  unsigned long now=millis();
  bool report=false;
  for(byte i=0;i<3;i++) {
    bool v=digitalRead(pin[i])==LOW;
    if(raw[i]!=v) { raw[i]=v; changed[i]=now; }
    if(v!=current[i] && now-changed[i]>=50) {
      current[i]=v;
      report=true;
    }
  }
  if(report || now-lastReport>=250) {
    for(byte i=0;i<3;i++) Serial.print(current[i] ? '1':'0');
    Serial.println();
    lastReport=now;
  }
  while(Serial.available()) {
    char c=Serial.read();
    if(c=='1' || c=='0') {
      digitalWrite(LED_BUILTIN,c=='1' ? HIGH : LOW);
      lastCommand=now;
    }
  }
  if(now-lastCommand>1500) digitalWrite(LED_BUILTIN,LOW);
}
