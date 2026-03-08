// Servo test on pin D13 (SpnDir on CNC Shield V3).
// LED uses pin 2 (X_STEP) for blink since 13 is now servo.

#include <Servo.h>

Servo testServo;

void setup() {
    Serial.begin(9600);
    pinMode(2, OUTPUT);
    delay(1000);
    Serial.println("=== SERVO TEST: Pin D13 (SpnDir) ===");
    testServo.attach(13);
}

void loop() {
    digitalWrite(2, HIGH);
    Serial.println("-> 0 degrees");
    testServo.write(0);
    delay(1000);

    digitalWrite(2, LOW);
    Serial.println("-> 180 degrees");
    testServo.write(180);
    delay(1000);
}
