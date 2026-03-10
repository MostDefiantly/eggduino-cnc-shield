// Servo sweep test on pin D12 (SpnEn on CNC Shield V3).
// Does a slow 0->180->0 sweep so you can clearly see movement.
// LED on pin 13 blinks each step for visual heartbeat.

#include <Servo.h>

Servo testServo;
const int SERVO_PIN = 12;

void setup() {
    Serial.begin(9600);
    pinMode(13, OUTPUT);
    delay(1000);
    Serial.println("=== SERVO TEST: Pin D12 (SpnEn) ===");
    Serial.println("Sweeping 0 -> 180 -> 0 degrees in 10-degree steps");
    testServo.attach(SERVO_PIN);
    testServo.write(90);
    delay(500);
}

void loop() {
    // Sweep up: 0 -> 180
    for (int angle = 0; angle <= 180; angle += 10) {
        testServo.write(angle);
        Serial.print("-> ");
        Serial.print(angle);
        Serial.println(" degrees");
        digitalWrite(13, angle % 20 == 0 ? HIGH : LOW);
        delay(400);
    }
    delay(500);

    // Sweep down: 180 -> 0
    for (int angle = 180; angle >= 0; angle -= 10) {
        testServo.write(angle);
        Serial.print("-> ");
        Serial.print(angle);
        Serial.println(" degrees");
        digitalWrite(13, angle % 20 == 0 ? HIGH : LOW);
        delay(400);
    }
    delay(500);
}
