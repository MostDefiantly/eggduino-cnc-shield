# Troubleshooting

## Firmware Won't Upload

**Symptom:** Arduino IDE shows "avrdude: stk500_recv(): programmer is not responding"

**Solutions:**
1. Select the correct board: **Tools → Board → Arduino Uno**
2. Select the correct COM port: **Tools → Port → COMx**
3. If using a CH340 clone, you may need to install the CH340 driver
4. Try pressing the reset button on the Arduino just before upload begins
5. If still failing, add a **10µF capacitor between RST and GND** on the Arduino
   to disable auto-reset, then manually time the reset button press

## Diagnostics: No Response to Version Query

**Symptom:** `diagnostics.py` reports "FAIL — no valid response"

**Check:**
1. Correct COM port? Run `python -m serial.tools.list_ports -v` to list ports
2. Is Arduino IDE Serial Monitor open? Close it — only one program can use a COM port
3. Correct firmware uploaded? Open Arduino IDE Serial Monitor at 115200 baud, type `v`
   and press Enter — you should see `EBBv13_and_above...`
4. Baud rate? Must be 115200 in both firmware and tools

## Servo Doesn't Move

**Symptom:** Firmware responds to commands, pen state toggles in software, but servo
doesn't physically move.

**Check:**
1. **Most common cause:** Servo plugged into wrong header. It MUST be on the **SpnEn**
   header (pin 12) on the CNC Shield, NOT the Z-axis or any other header.
2. Servo wiring: Signal (orange/white) → SpnEn signal pin, Red → 5V, Brown → GND
3. Is the servo getting 5V power? The CNC Shield's SpnEn header has a 5V pin.
4. Try a known-good servo to rule out a dead servo.

## Motors Don't Move

**Symptom:** Firmware responds, servo works, but stepper motors won't turn.

**Check:**
1. **12V power connected?** Motors need external 12V — USB alone only powers the Arduino logic.
2. **A4988 drivers seated correctly?** The orientation matters — the trimpot should face
   toward the outside edge of the CNC Shield (away from the Arduino headers).
3. **Microstepping jumpers?** Install all three jumpers under each A4988 for 1/16 step mode.
4. **Motor wiring:** Each NEMA 17 has two coil pairs. If wiring is wrong, the motor
   will buzz/vibrate but not turn. Try swapping the middle two wires of the 4-pin connector.
5. **A4988 current limit:** The trimpot on each A4988 sets the current limit.
   For EggBot applications (low torque), target **0.2–0.3V** (Vref) which gives
   ~0.3–0.5A motor current. Higher values (0.4V+) cause unnecessary heat.
   See [hardware-assembly.md](../docs/hardware-assembly.md) for tuning steps.

## Motors Move Wrong Direction

If the egg rotates the wrong way or the pen arm moves backward:
- **Software fix:** Swap the sign of steps in the SVG/Inkscape config
- **Hardware fix:** Flip the motor connector 180° on the CNC Shield, or swap one
  coil pair (swap wires 1↔2 or 3↔4 within the connector)

## Inkscape Can't Find the Board

**Symptom:** EggBot extension says "Failed to find an EggBot" or similar.

**Check:**
1. Did you patch `ebb_serial.py` for CH340? See [inkscape-setup.md](inkscape-setup.md)
2. Close Arduino IDE / Serial Monitor / diagnostics.py — only one program can use the port
3. On Linux, your user may need to be in the `dialout` group:
   ```bash
   sudo usermod -a -G dialout $USER
   ```
   Then log out and back in.

## Drawing Is Distorted or Wrong Size

**Check:**
1. Microstepping: all three jumpers must be installed for 1/16 mode (3200 steps/rev)
2. If using custom step counts, adjust `STEP_SCALE` in `eggbot_conf.py`
3. Verify the SVG document size matches the EggBot template (3200 × 800 units)
4. If you upgraded stepper drivers, see [driver-upgrade.md](driver-upgrade.md) for
   the correct `STEP_SCALE` and Vref values

## Visible Stepping / Jagged Curves

**Symptom:** Lines look like staircases instead of smooth curves, especially on the pen arm axis.

**Solutions (in order of effort):**
1. **Tune A4988 Vref** — the pen arm motor is very sensitive to current. Adjust in small
   increments (0.01V at a time) between 0.2–0.3V until movement is smooth.
2. **Upgrade stepper drivers** — DRV8825 (1/32 microstepping) gives 2× resolution and
   noticeably smoother curves. See [driver-upgrade.md](driver-upgrade.md).

## Pen Drags / Doesn't Lift Cleanly

Adjust pen up/down servo positions in the EggBot extension's Setup tab. The defaults
rarely work perfectly — every build has slightly different geometry.
