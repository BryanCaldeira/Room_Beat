import dht
from machine import Pin

from lib import config

sensor = dht.DHT11(Pin(config.DHT_IN))


def read_sensor():
    try:
        sensor.measure()

        temperature = int(sensor.temperature())
        humidity = int(sensor.humidity())

        return temperature, humidity

    except OSError as e:
        print("DHT11 error:", e)
        return None, None
