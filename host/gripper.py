#!/usr/bin/env python3
"""Open/close the soft gripper on the Arduino over I2C (or USB serial).

Examples:
    # I2C (Raspberry Pi: bus 1, Arduino at 0x08)
    python3 gripper.py open
    python3 gripper.py close
    python3 gripper.py cycle --cycles 5 --hold 0.3 --release 3.0

    # USB serial fallback (normal laptop/desktop)
    python3 gripper.py cycle --transport serial --port /dev/ttyACM0
"""
import argparse
import time

I2C_ADDRESS = 0x08
CMD_OPEN, CMD_CLOSE, CMD_STATUS = ord("O"), ord("C"), ord("S")


class I2CGripper:
    def __init__(self, bus=1, address=I2C_ADDRESS):
        from smbus2 import SMBus
        self.bus = SMBus(bus)
        self.address = address

    def send(self, cmd):
        self.bus.write_byte(self.address, cmd)

    def status(self):
        self.send(CMD_STATUS)
        time.sleep(0.01)
        return "closed" if self.bus.read_byte(self.address) else "open"

    def close_conn(self):
        self.bus.close()


class SerialGripper:
    def __init__(self, port="/dev/ttyACM0", baud=115200):
        import serial
        self.ser = serial.Serial(port, baud, timeout=1)
        time.sleep(2)  # Arduino resets when the port opens
        self.ser.reset_input_buffer()

    def send(self, cmd):
        self.ser.write(bytes([cmd]))

    def status(self):
        self.send(CMD_STATUS)
        return self.ser.readline().decode().strip().lower()

    def close_conn(self):
        self.ser.close()


def open_grip(g):
    print("Opening gripper")
    g.send(CMD_OPEN)


def close_grip(g):
    print("Closing gripper")
    g.send(CMD_CLOSE)


def main():
    p = argparse.ArgumentParser(description="Soft gripper controller")
    p.add_argument("action", choices=["open", "close", "cycle", "status"])
    p.add_argument("--transport", choices=["i2c", "serial"], default="i2c")
    p.add_argument("--bus", type=int, default=1, help="I2C bus number")
    p.add_argument("--address", type=lambda x: int(x, 0), default=I2C_ADDRESS)
    p.add_argument("--port", default="/dev/ttyACM0", help="serial port")
    p.add_argument("--cycles", type=int, default=1, help="grip cycles (0 = forever)")
    p.add_argument("--hold", type=float, default=0.3, help="seconds closed")
    p.add_argument("--release", type=float, default=3.0, help="seconds open")
    args = p.parse_args()

    g = (I2CGripper(args.bus, args.address) if args.transport == "i2c"
         else SerialGripper(args.port))
    try:
        if args.action == "open":
            open_grip(g)
        elif args.action == "close":
            close_grip(g)
        elif args.action == "status":
            print("Gripper is", g.status())
        else:  # cycle: same timing as the original sketch (0.3 s / 3 s)
            n = 0
            while args.cycles == 0 or n < args.cycles:
                n += 1
                print(f"Cycle {n}")
                close_grip(g)
                time.sleep(args.hold)
                open_grip(g)
                time.sleep(args.release)
    except KeyboardInterrupt:
        open_grip(g)
    finally:
        g.close_conn()


if __name__ == "__main__":
    main()
