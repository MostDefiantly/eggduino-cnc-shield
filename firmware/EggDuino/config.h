#pragma once

// =============================================================================
// Pin Configuration for Arduino Uno + CNC Shield V3 + A4988 Stepper Drivers
// =============================================================================
//
// CNC Shield V3 Pin Map:
//   X_STEP=D2, X_DIR=D5, Y_STEP=D3, Y_DIR=D6, Z_STEP=D4, Z_DIR=D7
//   EN=D8 (active LOW, shared by all axes)
//   SpnEn=D12, SpnDir=D13 (spindle header — we use SpnEn for servo)
//   Abort=A0, Hold=A1, Resume=A2
//
// We use the X and Y axis slots for the two stepper motors and the
// spindle-enable header for the pen-lift servo.

// Rotational Stepper: ("X" axis on CNC Shield)
#define X_STEP_PIN 2
#define X_DIR_PIN 5
#define X_ENABLE_PIN 8

// Pen Stepper:        ("Y" axis on CNC Shield)
#define Y_STEP_PIN 3
#define Y_DIR_PIN 6
#define Y_ENABLE_PIN 8

// Servo — connected to the "SpnEn" header on CNC Shield V3
#define SERVO_PIN 12

// Engraver output — connected to "SpnDir" header (optional)
#define ENGRAVER_PIN 13

// Buttons (active LOW, optional — comment out lines you don't use)
// These map to the Abort/Hold/Resume headers on the CNC Shield.
#define PRG_BUTTON_PIN A0       // PRG / abort button
#define PEN_TOGGLE_BUTTON_PIN A1 // pen up/down toggle button
#define MOTORS_BUTTON_PIN A2     // motors enable/disable button

// Auto-disable motors after this many milliseconds of inactivity (0 = disabled)
#define MOTOR_TIMEOUT_MS 60000  // 60 seconds
