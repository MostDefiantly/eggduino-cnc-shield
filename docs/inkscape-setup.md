# Inkscape Setup Guide

Complete guide to installing Inkscape, the EggBot extensions, and running your
first plot on a CNC Shield V3 EggBot clone.

## 1. Install Inkscape 0.92.5

Download the **64-bit** installer from:
https://inkscape.org/release/inkscape-0.92.5/windows/64-bit/exe/dl/

> **Important:** Use version **0.92.5** specifically. Inkscape 1.0+ changed the
> extension API to Python 3, and the EggBot extensions are written for Python 2.7
> which is bundled with 0.92.x. Version 0.92.5 is the last release before the
> rewrite.

Install with default settings.

## 2. Install CH340 Driver

If Windows doesn't auto-detect your Arduino clone:
- Download the CH340 driver from https://www.wch-ic.com/downloads/CH341SER_EXE.html
- Install and reboot if prompted

Verify in **Device Manager → Ports (COM & LPT)** — you should see:
```
USB-SERIAL CH340 (COMx)
```
Note the COM port number (e.g., COM5).

## 3. Install EggBot Extensions

The extensions go in your **user** Inkscape folder (no admin needed):

**Windows path:**
```
%APPDATA%\inkscape\extensions\
```
(Typically `C:\Users\<you>\AppData\Roaming\inkscape\extensions\`)

Create the `extensions` folder if it doesn't exist, then copy **all files** from
this project's `inkscape-extensions/` directory into it:

```
ebb_serial.py        ← patched for CH340 detection
ebb_motion.py
plot_utils.py
eggbot.py
eggbot.inx
eggbot_conf.py
eggbot_hatch.py
eggbot_hatch.inx
eggbot_presethatch.py
eggbot_presethatch.inx
eggbot_reorder.py
eggbot_reorder.inx
eggbot_scanlinux.py
launch_webbrowser.py
```

> The `ebb_serial.py` in this project is **already patched** to detect CH340 boards
> (VID:PID `1A86:7523`) and has an increased serial timeout (5 seconds) to handle
> the CH340 reset delay. You don't need to edit anything.

## 4. Verify Extension Installation

1. Launch Inkscape
2. Go to **Extensions** menu
3. You should see **EggBot** and **EggBot Contributed** submenus

If the menus don't appear:
- Check that the files are in the correct folder
- Delete any `.pyc` files in the extensions folder
- Restart Inkscape

## 5. Test Connection

1. Plug in your EggBot (USB + 12V power)
2. Open **Extensions → EggBot → EggBot Control...**
3. Go to the **Setup** tab
4. Set "Action on Apply" to **Toggle pen up/down**
5. Click **Apply**

If it connects without errors, you're good. (The servo won't move if it's not
installed or configured yet — that's OK.)

### Troubleshooting Connection Issues

| Problem | Solution |
|---------|----------|
| "No EBB found" | Check COM port in Device Manager. Close Arduino IDE / Serial Monitor. |
| Python import error | A file is missing from the extensions folder. Check the list above. |
| Timeout / no response | The board may need a reset. Unplug USB, wait 5 seconds, reconnect. |

## 6. Test Motors

1. In EggBot Control, go to the **Manual** tab
2. Try **Walk egg motor** — the rotation motor should turn
3. Try **Walk pen motor** — the pen arm should move
4. Test both positive and negative directions

> **Safety:** The pen arm has physical stops. Start with small step counts
> and make sure the arm is centered before running large moves or plots.

## 7. Run Your First Plot

1. **File → Open** a template SVG:
   - `templates/EggBotTemplate.svg` — blank 3200×800 canvas
   - `templates/helloworld.svg` — simple text
   - `templates/examples/Geometric Eggs/diagonals-efficient.svg` — continuous pattern
   - `templates/examples/Getting Started/smiley_tut.svg` — smiley face tutorial

2. If Inkscape shows a **DPI scaling popup**, choose to **scale to 96 DPI**

3. Go to **Extensions → EggBot → EggBot Control...**

4. On the **Plot** tab, click **Apply**

5. The motors will trace the pattern. Watch for:
   - Smooth movement (no grinding or skipping)
   - The pen arm staying within its physical range
   - Full rotation completing without stalling

6. **After plotting:** Go to the **Setup** tab, set action to **Turn off motors**,
   click Apply. (Or wait 60 seconds — the firmware auto-disables motors after
   1 minute of inactivity.)

## 8. EggBot Control Tabs Reference

| Tab | Purpose |
|-----|---------|
| **Plot** | Plot the current SVG document |
| **Setup** | Pen up/down positions, toggle pen, disable motors |
| **Manual** | Walk motors by step count (for positioning and testing) |
| **Timing** | Adjust pen-up and pen-down travel speeds |
| **Options** | Layer selection, plot direction, auto-rotate |

## 9. Servo Position Tuning (When Servo is Installed)

In the **Setup** tab:

- **Pen up position**: Start with 70, increase if pen doesn't lift clear
- **Pen down position**: Start with 40, decrease if pen doesn't touch surface

Use **Toggle pen up/down** to test positions interactively. Adjust until:
- Pen up lifts the pen clearly off the surface
- Pen down presses the pen gently against the object
- The transitions are smooth (no slamming or buzzing)

## 10. Creating Your Own Designs

1. Open `templates/EggBotTemplate.svg` (3200×800 pixel canvas)
2. The canvas represents the full surface of the egg/ball:
   - **Width (3200px)** = one full rotation
   - **Height (800px)** = pen arm travel range
3. Draw with **paths** (not filled shapes) — the EggBot traces outlines only
4. Use **Extensions → EggBot Contributed** for fills:
   - **Hatch Fill** — fills closed shapes with parallel lines
   - **Preset Hatch** — quick hatch fill presets
5. For text, convert to paths first: **Path → Object to Path**

> **Tip:** The `templates/examples/` folder has 156 ready-to-plot designs
> organized by category (holidays, geometric patterns, general art).
