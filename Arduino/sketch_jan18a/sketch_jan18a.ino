#include <Servo.h>

Servo myservo;

const int SERVO_PIN = 9;
const int FRAME_WIDTH = 640;

int currentPos = 90;
unsigned long lastUpdate = 0;
const unsigned long UPDATE_INTERVAL = 20; // ms

void setup() {
  Serial.begin(9600);
  myservo.attach(SERVO_PIN);
  myservo.write(currentPos);
}

void loop() {
  if (Serial.available()) {
    int x = Serial.parseInt();

    if (x >= 0) {
      int target = map(x, 0, FRAME_WIDTH, 0, 180);

      // menghaluskan pergeraka (EMA)
      currentPos = currentPos * 0.7 + target * 0.3;
    }
  }

  // update servo ketika fixed rate
  if (millis() - lastUpdate >= UPDATE_INTERVAL) {
    myservo.write(currentPos);
    lastUpdate = millis();
  }
}
