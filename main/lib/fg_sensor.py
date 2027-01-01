"""MAX17043 fuel gauge: battery voltage and charge level over I2C."""

from machine import I2C, Pin

from lib import config

MAX17043_ADDR = 0x36
VCELL_REG = 0x02
SOC_REG = 0x04

i2c = I2C(0, scl=Pin(config.FG_SCL), sda=Pin(config.FG_SDA), freq=100000)


def _read_register(register):
    """Return a 16-bit register value (high byte first)."""
    data = i2c.readfrom_mem(MAX17043_ADDR, register, 2)
    return (data[0] << 8) | data[1]


def read_battery():
    """Return (voltage in volts, charge in whole percent), or (None, None)."""
    try:
        # Voltage is the top 12 bits, 1.25 mV per step
        voltage = (_read_register(VCELL_REG) >> 4) * 0.00125

        # The high byte is whole percent; the gauge can report slightly over 100
        percentage = min(_read_register(SOC_REG) >> 8, 100)

        return voltage, percentage

    except OSError as e:
        print("MAX17043 error:", e)
        return None, None
