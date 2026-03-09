# Hardware Assembly

## Parts List

| # | Component | Quantity | Notes |
|---|-----------|----------|-------|
| 1 | Arduino Uno R3 (or CH340 clone) | 1 | |
| 2 | CNC Shield V3 | 1 | Stacks on top of Arduino |
| 3 | A4988 stepper driver module | 2 | Insert in X and Y slots |
| 4 | NEMA 17 stepper motor | 2 | Egg rotation + pen arm |
| 5 | 9g micro servo | 1 | Pen lift mechanism |
| 6 | 12V 2A DC power adapter | 1 | Powers motors via CNC Shield |
| 7 | USB cable (Type A to B) | 1 | Arduino to PC |
| 8 | Microstepping jumper caps | 6 | 3 per A4988 slot |

Plus the mechanical frame (acrylic/aluminum), pen holder, bearings, egg cup,
and fasteners that come with the kit.

## Assembly Steps

### 1. Install A4988 Drivers on CNC Shield

Insert the two A4988 modules into the **X** and **Y** slots on the CNC Shield.

**Orientation matters!** The A4988 trimpot (small potentiometer) should face the
**outside edge** of the shield (away from the Arduino pin headers). Getting this
backwards can destroy the driver.

Install **all three microstepping jumper caps** under each A4988 module:

```
  [ MS1 ] [ MS2 ] [ MS3 ]    ← place jumper cap on each pair of pins
  ═══════════════════════
       A4988 module
       (trimpot side)
```

### 2. Stack CNC Shield on Arduino

Align the CNC Shield's pin headers with the Arduino Uno's sockets and press down
firmly. All pins should be fully seated.

### 3. Connect Stepper Motors

- **Egg rotation motor** → X axis terminals (4-pin connector on CNC Shield)
- **Pen arm motor** → Y axis terminals

If a motor vibrates but doesn't spin, swap the middle two wires in the connector.

### 4. Connect Servo

Wire the servo to the **SpnEn** header on the CNC Shield:

```
Servo Wire    CNC Shield SpnEn Header
──────────    ───────────────────────
Signal        Pin closest to board edge (D12)
+5V (red)     Center pin (5V)
GND (brown)   Pin closest to Arduino (GND)
```

> ⚠️ Do NOT connect the servo to the Z-axis stepper header — it uses different
> pins and the servo won't work there.

### 5. Connect Power

- **USB cable**: Arduino to PC (for firmware upload and communication)
- **12V adapter**: Barrel jack to CNC Shield power terminal (+ and -, check polarity)

The CNC Shield has a power terminal block. 12V is required for the stepper motors.
USB alone only powers the Arduino logic.

### 6. Adjust A4988 Current Limit

**This step is critical.** The A4988 driver modules ship with the current limit set
high. EggBot motors need very little current — running them at factory defaults causes
excessive heat and audible whining.

Each A4988 has a tiny brass trimpot (adjustable screw) on its top surface.

1. Power on the board (USB + 12V), enable motors via software or button
2. Set multimeter to DC voltage
3. Touch one probe to the trimpot screw, the other to GND
4. **Target Vref: 0.2–0.3V** (corresponds to ~0.3–0.5A motor current)
5. Turn the trimpot slowly with a small screwdriver — check voltage as you go
6. Repeat for both A4988 modules (X and Y slots)

If the motors skip steps during plotting, increase Vref slightly (up to 0.4V max).

> ⚠️ Small adhesive heatsinks on the A4988 modules are recommended even after tuning.
> They are included with some kits; if not, they cost ~$1 for a pack of 10.

### 6. Verify Before Powering On

- [ ] A4988 modules oriented correctly (trimpots facing outward)
- [ ] All 6 microstepping jumpers installed (3 under X slot, 3 under Y slot)
- [ ] Servo connected to SpnEn header (not Z-axis)
- [ ] 12V power polarity correct
- [ ] Motors connected to X and Y terminals

### 7. Optional: Reset Capacitor

The CH340 USB chip resets the Arduino every time software opens the serial port.
This causes a ~4 second delay and loses motor/pen state between operations.

**Fix:** Place a **10µF electrolytic capacitor** between the **RESET** and **GND** pins
on the Arduino (or CNC Shield header). The capacitor's **negative leg (–)** goes to GND.

Benefits:
- Eliminates 4-second reset delay on each Inkscape connection
- Motors and pen state persist between Inkscape operations
- More reliable serial communication

> **Note:** With this capacitor installed, auto-reset during firmware upload is
> disabled. To upload new firmware, **press the reset button manually** just as
> the Arduino IDE starts uploading. Alternatively, wire a small switch in series
> with the capacitor so you can bypass it for uploads.
