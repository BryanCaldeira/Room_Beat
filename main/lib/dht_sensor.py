import dht
from machine import Pin

from lib import config

sensor = dht.DHT11(Pin(config.DHT_IN))


def read_sensor():
    try:
        sensor.measure()

        # temperature() and humidity() can drop the decimal part,
        # so build the values from the raw bytes the sensor sent
        data = sensor.buf
        temperature = data[2] + (data[3] & 0x0F) / 10
        if data[3] & 0x80:  # sign bit: below zero
            temperature = -temperature
        humidity = data[0] + data[1] / 10

        print("Raw DHT11 bytes:", list(data))

        return temperature, humidity

    except OSError as e:
        print("DHT11 error:", e)
        return None, None
