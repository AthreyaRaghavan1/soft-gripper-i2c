# Soft Gripper I2C Control

Code for the tendon-driven soft gripper I used to grasp produce in
*Soft Robotics for Homelab Agricultural Automation* (Athreya Raghavan).
A single Arduino drives 2 servos. A Python script on the host tells it when to
open and close.

```
host/gripper.py  --I2C (0x08)-->  Arduino (firmware/gripper_i2c)  -->  2 servos (pins 2–3)
```

## Hardware
| Arduino Uno | Connect to |
|---|---|
| D2–D3 | Servo signal wires |
| A4 (SDA) / A5 (SCL) | Host SDA / SCL |
| GND | Host GND **and** servo supply GND |

* Power the servos from an external 5–6 V supply, not the Arduino 5 V pin.
* A regular PC has no I2C pins. Use a Raspberry Pi (bus 1) or a USB-to-I2C
  adapter. If you only have USB, use `--transport serial`. The firmware
  accepts the same commands over USB.
* Pi GPIO is 3.3 V and the Uno is 5 V. Use a logic-level shifter on SDA/SCL.

## Firmware
Open `firmware/gripper_i2c/gripper_i2c.ino` in the Arduino IDE and upload it.
To change the grip angles, edit `OPEN_ANGLE` (90) and `CLOSE_ANGLE` (120).

| Command byte | Action |
|---|---|
| `O` | open |
| `C` | close |
| `S` | status (I2C read returns 0 = open, 1 = closed) |

## Host
```bash
pip install -r host/requirements.txt
python3 host/gripper.py close
python3 host/gripper.py open
python3 host/gripper.py cycle --cycles 10 --hold 0.3 --release 3.0
python3 host/gripper.py cycle --cycles 0                      # run until Ctrl+C (ends open)
python3 host/gripper.py cycle --transport serial --port /dev/ttyACM0
```
On a Raspberry Pi, turn on I2C with `sudo raspi-config` → Interface Options → I2C.
Then run `i2cdetect -y 1`. The Arduino should show up at `08`.

## Future Additions
- **Expand from 2 servos to 6 servos** for arm joints and additional degrees of freedom:
  - Wire the additional 4 servo signal lines to Arduino pins `D4–D7` (powered from the external 5–6 V supply with common GND).
  - Increase `NUM_SERVOS` from `2` to `6` in `firmware/gripper_i2c/gripper_i2c.ino`.
  - Extend the I2C command protocol to address individual joints/angles instead of sending a single open/close angle to all servos.
