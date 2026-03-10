"""
EggDuino Serial Diagnostics
============================
Interactive tool to test communication with an EggDuino board running
EBB-protocol firmware over a CH340 USB-serial adapter.

Tests firmware, servo, and stepper motors one layer at a time so you can
verify each component works before attempting a full plot from Inkscape.

Usage:
    python diagnostics.py              # auto-detect COM port
    python diagnostics.py --port COM5  # specify port manually
"""

import sys
import time
import argparse
import serial
import serial.tools.list_ports


def find_eggduino_port():
    """Auto-detect CH340 or EBB-compatible USB-serial port."""
    for port in serial.tools.list_ports.comports():
        # CH340 clone (most common for Chinese kits)
        if port.vid == 0x1A86 and port.pid == 0x7523:
            return port.device
        # Original EBB board
        if port.vid == 0x04D8 and port.pid == 0xFD92:
            return port.device
        # Name-based fallback
        if "CH340" in (port.description or ""):
            return port.device
    return None


def send_command(ser, cmd, expect_data=False, timeout=3):
    """Send an EBB command and return (data_line, ok_status)."""
    ser.reset_input_buffer()
    ser.write((cmd + "\r").encode())

    data_line = None
    ok = False
    deadline = time.time() + timeout

    while time.time() < deadline:
        line = ser.readline().decode(errors="replace").strip()
        if not line:
            continue
        if line == "OK":
            ok = True
            break
        elif line.startswith("!"):
            print(f"  ERROR from board: {line}")
            break
        else:
            data_line = line

    return data_line, ok


def test_version(ser):
    """Test: query firmware version string.
    Note: the V command only returns the version string, no trailing OK."""
    print("\n[1/6] Querying firmware version (V)...")
    data, ok = send_command(ser, "v", expect_data=True)
    # V command doesn't send OK — just check for data containing "EBB"
    if data and "EBB" in data:
        print(f"  OK — {data}")
        return True
    else:
        print("  FAIL — no valid response. Is the correct firmware uploaded?")
        return False


def test_query_pen(ser):
    """Test: query pen state."""
    print("\n[2/6] Querying pen state (QP)...")
    data, ok = send_command(ser, "QP", expect_data=True)
    if data is not None and ok:
        state = "UP" if data.strip() == "1" else "DOWN"
        print(f"  OK — pen is {state} (raw: {data})")
        return True
    else:
        print("  FAIL — no response to QP command")
        return False


def test_toggle_pen(ser):
    """Test: toggle pen servo and verify state changes."""
    print("\n[3/6] Toggling pen servo (TP)...")
    # Read initial state
    data0, _ = send_command(ser, "QP", expect_data=True)

    # Toggle
    _, ok = send_command(ser, "TP,500")
    time.sleep(0.6)

    # Read new state
    data1, _ = send_command(ser, "QP", expect_data=True)

    if ok and data0 is not None and data1 is not None and data0 != data1:
        print(f"  OK — servo toggled ({data0} → {data1})")
        print("  >> Did you see/hear the servo move? (visually confirm)")

        # Toggle back
        send_command(ser, "TP,500")
        time.sleep(0.6)
        return True
    elif ok and data0 == data1:
        print(f"  WARNING — command accepted but state didn't change (stuck at {data0})")
        print("  Check: is the servo connected to the SpnEn header (pin 12)?")
        return False
    else:
        print("  FAIL — no OK response")
        return False


def test_enable_motors(ser):
    """Test: enable stepper motors."""
    print("\n[4/6] Enabling motors (EM,1,1)...")
    _, ok = send_command(ser, "EM,1,1")
    if ok:
        print("  OK — motors enabled (you should feel resistance if you try to turn them)")
        return True
    else:
        print("  FAIL — no OK response")
        return False


def test_motor_x(ser):
    """Test: move rotation motor (X axis)."""
    print("\n[5/6] Moving rotation motor — 800 steps forward (SM,1500,0,800)...")
    _, ok = send_command(ser, "SM,1500,0,800", timeout=5)
    if ok:
        time.sleep(1.6)
        print("  OK — command accepted")

        print("  Moving back 800 steps (SM,1500,0,-800)...")
        _, ok2 = send_command(ser, "SM,1500,0,-800", timeout=5)
        time.sleep(1.6)
        if ok2:
            print("  OK — rotation motor test passed")
            print("  >> Did the egg/rotation axis move back and forth?")
        return ok2
    else:
        print("  FAIL — no OK response")
        return False


def test_motor_y(ser):
    """Test: move pen motor (Y axis)."""
    print("\n[6/6] Moving pen motor — 400 steps forward (SM,1500,400,0)...")
    _, ok = send_command(ser, "SM,1500,400,0", timeout=5)
    if ok:
        time.sleep(1.6)
        print("  OK — command accepted")

        print("  Moving back 400 steps (SM,1500,-400,0)...")
        _, ok2 = send_command(ser, "SM,1500,-400,0", timeout=5)
        time.sleep(1.6)
        if ok2:
            print("  OK — pen motor test passed")
            print("  >> Did the pen arm move back and forth?")
        return ok2
    else:
        print("  FAIL — no OK response")
        return False


def disable_motors(ser):
    """Disable motors to allow free movement."""
    send_command(ser, "EM,0,0")


def run_diagnostics(port_name):
    """Run the full diagnostic sequence."""
    print(f"Connecting to {port_name} at 115200 baud...")

    try:
        ser = serial.Serial(port_name, 115200, timeout=2)
    except serial.SerialException as e:
        print(f"ERROR: Could not open {port_name}: {e}")
        return False

    # Give Arduino time to reset after serial connect.
    # CH340 clones can take up to 3-4 seconds to stabilize.
    print("Waiting for board reset (4 seconds)...")
    time.sleep(4)
    ser.reset_input_buffer()

    results = {}
    results["version"] = test_version(ser)

    if not results["version"]:
        print("\n*** Firmware version query failed. ***")
        print("Possible causes:")
        print("  - Wrong firmware uploaded (or no firmware)")
        print("  - Wrong COM port")
        print("  - Baud rate mismatch (should be 115200)")
        ser.close()
        return False

    results["query_pen"] = test_query_pen(ser)
    results["toggle_pen"] = test_toggle_pen(ser)
    results["enable_motors"] = test_enable_motors(ser)
    results["motor_x"] = test_motor_x(ser)
    results["motor_y"] = test_motor_y(ser)

    # Clean up
    disable_motors(ser)
    ser.close()

    # Summary
    print("\n" + "=" * 50)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 50)
    passed = 0
    total = len(results)
    for name, result in results.items():
        status = "PASS" if result else "FAIL"
        print(f"  {name:20s} {status}")
        if result:
            passed += 1

    print(f"\n{passed}/{total} tests passed")

    if passed == total:
        print("\nAll tests passed! Your hardware is working.")
        print("Next step: set up Inkscape extensions (see docs/inkscape-setup.md)")
    elif results["version"] and not results["toggle_pen"]:
        print("\nFirmware responds but servo doesn't move.")
        print("Check: is the servo plugged into the SpnEn header on the CNC Shield?")
    elif results["version"] and not (results["motor_x"] or results["motor_y"]):
        print("\nFirmware responds but motors don't move.")
        print("Check: are A4988 drivers seated? Is 12V power connected?")
        print("Check: are microstepping jumpers installed under the A4988 modules?")

    return passed == total


def interactive_mode(port_name):
    """Drop into an interactive EBB command shell."""
    print(f"\nInteractive EBB shell on {port_name}")
    print("Type EBB commands (e.g., 'v', 'QP', 'TP', 'SM,1000,200,200')")
    print("Type 'quit' to exit\n")

    ser = serial.Serial(port_name, 115200, timeout=2)
    time.sleep(2)
    ser.reset_input_buffer()

    while True:
        try:
            cmd = input("EBB> ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if cmd.lower() in ("quit", "exit", "q"):
            break
        if not cmd:
            continue

        data, ok = send_command(ser, cmd, expect_data=True)
        if data:
            print(f"  {data}")
        if ok:
            print("  OK")
        elif not data:
            print("  (no response)")

    disable_motors(ser)
    ser.close()
    print("Disconnected.")


def main():
    parser = argparse.ArgumentParser(description="EggDuino serial diagnostics")
    parser.add_argument("--port", "-p", help="Serial port (e.g., COM5, /dev/ttyUSB0)")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Drop into interactive EBB command shell after diagnostics")
    parser.add_argument("--shell", "-s", action="store_true",
                        help="Skip diagnostics, go straight to interactive shell")
    args = parser.parse_args()

    port = args.port or find_eggduino_port()
    if not port:
        print("ERROR: No EggDuino/CH340 device found.")
        print("Check that the Arduino is plugged in and drivers are installed.")
        print("You can specify a port manually with --port COM5")
        sys.exit(1)

    print(f"Found device on {port}")

    if args.shell:
        interactive_mode(port)
    else:
        success = run_diagnostics(port)
        if args.interactive:
            interactive_mode(port)
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
