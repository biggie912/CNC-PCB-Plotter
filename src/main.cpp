#include <Arduino.h>
#include <Servo.h>

Servo penServo;

// X-axis stepper pins
#define X_STEP 2
#define X_DIR  5

// Y-axis stepper pins
#define Y_STEP 3
#define Y_DIR  6

// Enable pin (shared)
#define ENABLE 8

void setup() {
  // Stepper pins
  pinMode(X_STEP, OUTPUT);
  pinMode(X_DIR, OUTPUT);
  pinMode(Y_STEP, OUTPUT);
  pinMode(Y_DIR, OUTPUT);
  pinMode(ENABLE, OUTPUT);
  
  // Enable motors
  digitalWrite(ENABLE, LOW);
  
  // Servo setup
  penServo.attach(11);
  
  Serial.begin(9600);
  Serial.println("CNC Plotter Test Starting...");
  
  // Test servo - pen up
  penServo.write(90);
  delay(1000);
  
  // Test X-axis - move right
  digitalWrite(X_DIR, HIGH);
  for(int i = 0; i < 200; i++) {
    digitalWrite(X_STEP, HIGH);
    delayMicroseconds(1000);
    digitalWrite(X_STEP, LOW);
    delayMicroseconds(1000);
  }
  delay(500);
  
  // Test Y-axis - move forward
  digitalWrite(Y_DIR, HIGH);
  for(int i = 0; i < 200; i++) {
    digitalWrite(Y_STEP, HIGH);
    delayMicroseconds(1000);
    digitalWrite(Y_STEP, LOW);
    delayMicroseconds(1000);
  }
  delay(500);
  
  // Test servo - pen down
  penServo.write(0);
  delay(1000);
  
  // Test servo - pen up
  penServo.write(90);
  
  Serial.println("Test Complete!");
}

void loop() {
  // Empty for now
}