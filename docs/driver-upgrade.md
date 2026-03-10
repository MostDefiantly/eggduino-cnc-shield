# Stepper Driver Upgrade Guide

## Overview

The stock EggBot CNC Shield V3 kit ships with **A4988** stepper drivers at **1/16 microstepping**
(3200 steps/revolution). Upgrading to higher-resolution drivers can improve print quality
by reducing visible stepping in curves and diagonals.

This guide covers the upgrade path, required software changes, and trade-offs.

---

## Driver Comparison

| | A4988 (stock) | DRV8825 | TMC2209 |
|---|---|---|---|
| Max microstepping | 1/16 | 1/32 | 1/256 (interpolated) |
| Steps/rev (with NEMA 17) | 3200 | 6400 | 51,200 (effective) |
| Max current | 2A | 2.5A | 2A (RMS) |
| Noise level | Audible at low speed | Similar to A4988 | Near-silent (StealthChop) |
| Cost (each) | ~$1 | ~$2 | ~$3–5 |
| CNC Shield V3 compatible | Yes (stock) | Yes (drop-in, **flipped orientation**) | Yes (drop-in, UART optional) |
| Vref formula | Imax = Vref / 0.8 | Imax = Vref / 0.5 | Varies by board |

---

## Upgrade to DRV8825 (Recommended First Upgrade)

### What You Get

- **2× resolution** (3200 → 6400 steps/rev) — noticeably smoother curves
- Drop-in replacement on CNC Shield V3 (same footprint as A4988)
- No firmware changes needed — only one config value in software

### Hardware Changes

1. **Power off** — disconnect both USB and 12V
2. **Remove A4988 modules** from X and Y slots (gently pull straight up)
3. **Install DRV8825 modules** in the same slots, but **rotated 180°**:
   - A4988: trimpot faces **away** from Arduino headers
   - DRV8825: trimpot faces **toward** Arduino headers
   > ⚠️ Installing a DRV8825 in the same orientation as an A4988 will damage the driver
   > and possibly the Arduino. Double-check before powering on.
4. **Keep all 3 microstepping jumpers** installed under each slot
   - A4988 with 3 jumpers = 1/16
   - DRV8825 with 3 jumpers = 1/32
5. **Adjust Vref** — DRV8825 uses a different formula:
   - Target current: 0.3–0.5A (same as before)
   - DRV8825 formula: `Imax = Vref / 0.5`, so target **Vref = 0.15–0.25V**
   - This is **lower** than the A4988 setting — re-tune with multimeter

### Software Changes

**Only one change required** — edit `eggbot_conf.py`:

```python
# Before (A4988, 1/16, 3200 steps/rev):
STEP_SCALE = 2

# After (DRV8825, 1/32, 6400 steps/rev):
STEP_SCALE = 1
```

This file exists in two locations — update both:
- `eggduino-cnc-shield/inkscape-extensions/eggbot_conf.py` (repo copy)
- `%APPDATA%\inkscape\extensions\eggbot_conf.py` (Inkscape's active copy)

**No firmware changes.** The firmware passes step counts straight through — it does not
interpret or scale them. The Inkscape extension handles all coordinate-to-step math.

**No SVG resizing.** The canvas stays at 3200×800 pixels. The `STEP_SCALE` value changes
how many motor steps each pixel produces:
- `STEP_SCALE=2`: 1 pixel = 1 step → 3200 steps/rev (A4988)
- `STEP_SCALE=1`: 1 pixel = 2 steps → 6400 steps/rev (DRV8825)

### Verification

After swapping drivers and updating `STEP_SCALE`:
1. Run `diagnostics.py` — all 6 tests should still pass
2. The rotation motor test (800 steps) will now move **half** the distance it used to —
   this is correct (each step is smaller)
3. Plot `helloworld.svg` and compare line quality to the A4988 result

---

## Potential Upgrade to TMC2209 (Advanced)

### What You Get

- **Near-silent operation** (StealthChop mode eliminates stepper whine)
- Up to 1/256 microstepping via internal interpolation
- Stall detection (could enable homing without endstops)

### Trade-offs and Complications

| Concern | Details |
|---|---|
| **UART configuration** | TMC2209 defaults work on CNC Shield, but advanced features (StealthChop tuning, current setting via software) require UART wiring — one extra wire per driver to a free Arduino pin |
| **Current setting** | Without UART, current is set via Vref like A4988/DRV8825. With UART, it's software-controlled. |
| **Orientation** | Varies by manufacturer — some match A4988, some match DRV8825. Check the pinout diagram on your specific board. |
| **Step interpolation** | TMC2209 internally interpolates from any input microstepping up to 1/256. This means `STEP_SCALE=1` still works — the driver smooths the motion further in hardware. |
| **Heat** | At EggBot current levels (0.3–0.5A), TMC2209 runs cool. No heatsink needed. |
| **Firmware** | No changes required for basic operation. UART features would require adding TMC library code. |

### Software Changes for TMC2209

Same as DRV8825 — set `STEP_SCALE = 1` in `eggbot_conf.py`. The TMC2209's internal
interpolation provides additional smoothing beyond what the step count alone gives.

---

## Summary: What Changes Per Driver

| Component | A4988 (stock) | DRV8825 | TMC2209 |
|---|---|---|---|
| Microstepping jumpers | 3 installed | 3 installed | 3 installed |
| Driver orientation | Trimpot outward | **Trimpot inward (flipped!)** | Check datasheet |
| Vref target | 0.2–0.3V | **0.15–0.25V** | 0.15–0.25V (or UART) |
| `STEP_SCALE` | 2 | **1** | **1** |
| Firmware changes | None | None | None (basic) |
| SVG resizing | No | No | No |
| `eggbot_conf.py` locations | 2 files | 2 files | 2 files |

## Cons of Upgrading

1. **Slower maximum travel speed** — double the steps means the Arduino has to output
   pulses twice as fast for the same physical speed. At EggBot plotting speeds this is
   not a practical issue, but rapid pen-up travel moves may be slightly slower.
2. **Vref re-tuning required** — different formula, different target voltage. Getting it
   wrong causes skipped steps (too low) or overheating (too high).
3. **DRV8825 orientation reversal** — easy to get wrong and fry the driver. Mark the
   correct orientation before inserting.
4. **Diminishing returns** — for simple line art, A4988 at 1/16 may already be
   sufficient. The improvement is most visible on curves, fine text, and shading patterns.
5. **Diagnostics step distances change** — the `diagnostics.py` motor test moves a fixed
   step count, so the physical distance will halve. This doesn't affect plotting (handled
   by `STEP_SCALE`) but may be confusing during manual testing.
