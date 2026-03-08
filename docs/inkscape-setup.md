# Inkscape Extension Setup

This guide explains how to install and configure the EggBot Inkscape extension
to work with a CH340-based Arduino clone running EggDuino firmware.

## Which Inkscape Version?

| Version | Python | Status |
|---------|--------|--------|
| 0.91.x | Python 2.7 (bundled) | Works, officially supported by EggBot 2.5.0 |
| 0.92.x | Python 2.7 (bundled) | Works, most common with these kits |
| 1.0+ | Python 3 (system) | Requires updated extensions |

**Recommended:** Inkscape 0.92.x for maximum compatibility with existing extensions.

## Step 1: Install Inkscape

Download Inkscape 0.92.5 from https://inkscape.org/release/inkscape-0.92.5/
or use the portable version included with your kit.

## Step 2: Install CH340 Driver

If Windows doesn't auto-detect your Arduino clone, install the CH340 driver:
- Download from https://www.wch-ic.com/downloads/CH341SER_EXE.html
- Or look in your kit's software package

After installing, confirm the board appears in Device Manager under **Ports (COM & LPT)**
as "USB-SERIAL CH340 (COMx)".

## Step 3: Install EggBot Extensions

1. Locate your Inkscape extensions folder:
   - Windows: `C:\Program Files\Inkscape\share\extensions\`
   - Linux: `/usr/share/inkscape/extensions/` or `~/.config/inkscape/extensions/`
   - Portable: `<inkscape-folder>\share\extensions\`

2. Copy the EggBot extension files from the EggBot release into the extensions folder.
   The key files are:
   ```
   eggbot.py
   eggbot.inx
   eggbot_conf.py
   eggbot_scanlinux.py / eggbot_scanwin32.py
   ebb_serial.py
   ebb_motion.py
   plot_utils.py
   ```

## Step 4: Patch ebb_serial.py for CH340 Detection

The stock `ebb_serial.py` only looks for the original EBB board's USB VID:PID (`04D8:FD92`).
Your CH340 clone uses `1A86:7523`, so the extension won't find it.

Open `ebb_serial.py` in a text editor and find the `findPort()` function. Add CH340
detection. Look for a section that checks USB vendor/product IDs and add:

```python
# CH340 USB-serial adapter (Arduino clone)
if port.vid == 0x1A86 and port.pid == 0x7523:
    return port.device
```

Or look for string matching on the port description and add `"CH340"` to the list
of recognized names:

```python
if "CH340" in port.description:
    return port.device
```

A pre-patched version is available in the `inkscape-extensions/` directory of this project.

## Step 5: Test from Inkscape

1. Launch Inkscape
2. Open a template SVG (e.g., from the `templates/` directory)
3. Go to **Extensions → EggBot → EggBot Control**
4. On the **Setup** tab, click **Toggle Pen** — the servo should move
5. On the **Manual** tab, try small motor movements

If the extension can't find the board, check:
- Is the correct COM port visible in Device Manager?
- Did you patch `ebb_serial.py`?
- Is another program (Arduino IDE Serial Monitor, etc.) holding the port open?

## Servo Position Tuning

The pen up/down positions almost certainly need adjustment for your specific hardware.
In the EggBot Control dialog:

- **Pen up position**: Start with 70, increase if pen doesn't lift clear
- **Pen down position**: Start with 40, decrease if pen doesn't touch surface
- **Pen lift speed**: Start with 150

Use the **Toggle Pen** button to test positions interactively.
