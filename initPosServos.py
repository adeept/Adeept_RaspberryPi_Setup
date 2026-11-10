#!/usr/bin/env python3
# File name   : initPosServos.py
# Author      : Adeept
import time
from smbus import SMBus

class PCA9685:
    """PCA9685 16-channel 12-bit PWM chip driver"""
    _MODE1 = 0x00
    _PRESCALE = 0xFE
    _LED0_ON_L = 0x06
    _RESOLUTION = 4096
    _OSC_CLOCK = 25000000  # 25MHz internal oscillator

    def __init__(self, bus_num=1, address=0x40, freq=50):
        self.bus = SMBus(bus_num)
        self.addr = address
        # Reset chip
        self._write_reg(self._MODE1, 0x00)
        # Set default PWM frequency
        self.set_frequency(freq)

    def _write_reg(self, reg, value):
        self.bus.write_byte_data(self.addr, reg, value & 0xFF)

    def _read_reg(self, reg):
        return self.bus.read_byte_data(self.addr, reg)

    def set_frequency(self, freq):
        prescale = int(round(self._OSC_CLOCK / (self._RESOLUTION * freq)) - 1)
        # Enter sleep mode to update prescale
        old_mode = self._read_reg(self._MODE1)
        self._write_reg(self._MODE1, (old_mode & 0x7F) | 0x10)
        self._write_reg(self._PRESCALE, prescale)
        self._write_reg(self._MODE1, old_mode)
        time.sleep(0.005)
        # Enable auto-increment mode
        self._write_reg(self._MODE1, old_mode | 0xA1)

    def set_pwm(self, channel, on_count, off_count):
        base = self._LED0_ON_L + 4 * channel
        self._write_reg(base, on_count & 0xFF)
        self._write_reg(base + 1, (on_count >> 8) & 0xFF)
        self._write_reg(base + 2, off_count & 0xFF)
        self._write_reg(base + 3, (off_count >> 8) & 0xFF)

    def deinit(self):
        for ch in range(16):
            self.set_pwm(ch, 0, 0)
        self.bus.close()


SERVO_MIN_PULSE = 500
SERVO_MAX_PULSE = 2400
SERVO_ANGLE_RANGE = 180
PCA_ADDR = 0x5F
PCA_FREQ = 50
servo_num = 16

if __name__ == "__main__":
    pwm = PCA9685(bus_num=1, address=PCA_ADDR, freq=PCA_FREQ)
    try:
        angle = 90
        pulse = SERVO_MIN_PULSE + (SERVO_MAX_PULSE - SERVO_MIN_PULSE) * angle / SERVO_ANGLE_RANGE
        off_count = int(pulse / 20000 * PCA9685._RESOLUTION)

        for i in range(servo_num):
            pwm.set_pwm(i, 0, off_count)

        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pwm.deinit()
        print("\nExit, PCA9685 released.")
