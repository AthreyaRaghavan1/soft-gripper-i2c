// Soft gripper controller - Arduino as I2C slave
//
// The host (Raspberry Pi / Linux PC with an I2C adapter) sends single-byte
// commands to address 0x08. Commands also work over USB Serial (115200 baud)
// for computers without an I2C bus.
//
// Commands:
//   'O' (0x4F) -> open gripper  (servos to OPEN_ANGLE)
//   'C' (0x43) -> close gripper (servos to CLOSE_ANGLE)
//   'S' (0x53) -> status request; next I2C read returns 0=open, 1=closed
//
// Wiring: servo signals on pins 2..3, I2C on SDA/SCL (A4/A5 on Uno),
// common GND between Arduino, servo supply and host.

#include <Servo.h>
#include <Wire.h>

const uint8_t I2C_ADDRESS = 0x08;
const uint8_t NUM_SERVOS  = 2;  // 2 gripper servos; planned expansion up to 6 for arm joints
const uint8_t FIRST_PIN   = 2;
const int OPEN_ANGLE      = 90;
const int CLOSE_ANGLE     = 120;

Servo servo[NUM_SERVOS];

volatile char pendingCmd = 0;   // set in I2C ISR, handled in loop()
volatile uint8_t gripState = 0; // 0 = open, 1 = closed

void setAll(int angle) {
  for (uint8_t i = 0; i < NUM_SERVOS; i++) {
    servo[i].write(angle);
  }
}

void handleCommand(char cmd) {
  switch (cmd) {
    case 'O': case 'o':
      setAll(OPEN_ANGLE);
      gripState = 0;
      Serial.println("OK OPEN");
      break;
    case 'C': case 'c':
      setAll(CLOSE_ANGLE);
      gripState = 1;
      Serial.println("OK CLOSE");
      break;
    case 'S': case 's':
      Serial.println(gripState ? "CLOSED" : "OPEN");
      break;
    default:
      break;
  }
}

// I2C: master wrote bytes to us
void onReceive(int count) {
  while (Wire.available()) {
    pendingCmd = (char)Wire.read();
  }
}

// I2C: master requested a byte
void onRequest() {
  Wire.write(gripState);
}

void setup() {
  Serial.begin(115200);
  for (uint8_t i = 0; i < NUM_SERVOS; i++) {   // attach gripper servos
    servo[i].attach(FIRST_PIN + i);
  }
  setAll(OPEN_ANGLE);

  Wire.begin(I2C_ADDRESS);
  Wire.onReceive(onReceive);
  Wire.onRequest(onRequest);
  Serial.println("READY");
}

void loop() {
  // Servo writes are done here, not inside the I2C interrupt.
  if (pendingCmd) {
    char cmd = pendingCmd;
    pendingCmd = 0;
    handleCommand(cmd);
  }
  if (Serial.available()) {
    handleCommand((char)Serial.read());
  }
}
