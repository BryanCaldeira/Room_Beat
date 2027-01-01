import time

from lib import ili9341
from lib.dht_sensor import read_sensor
from lib.display import LCD
from lib.fg_sensor import read_battery

lcd = LCD()

WHITE = ili9341.color565(255, 255, 255)
BLACK = ili9341.color565(0, 0, 0)
GRAY = ili9341.color565(80, 80, 80)
RED = ili9341.color565(255, 50, 50)
BLUE = ili9341.color565(40, 160, 255)

READ_INTERVAL = 30 * 60  # 30 mins between readings
RETRY_INTERVAL = 5  # seconds to wait after a failed reading

lcd.clear(BLACK)

# Header
lcd.large_text(88, 10, "ROOM BEAT", WHITE, scale=2)
lcd.fill_rect(10, 35, 300, 2, GRAY)

# Temperature section
lcd.fill_rect(10, 50, 6, 74, RED)
lcd.large_text(28, 52, "TEMPERATURE", RED, scale=2)

lcd.fill_rect(10, 134, 300, 1, GRAY)

# Humidity section
lcd.fill_rect(10, 145, 6, 74, BLUE)
lcd.large_text(28, 147, "HUMIDITY", BLUE, scale=2)

# What is currently on screen, so we only redraw what changed
shown_temp = None
shown_humidity = None
shown_battery = None
shown_error = False

while True:
    temp, humidity = read_sensor()
    _, percentage = read_battery()  # voltage isn't shown

    # Battery level in the top right corner, right-aligned
    level = "--" if percentage is None else percentage
    battery_text = "{:>4}".format("{}%".format(level))
    if battery_text != shown_battery:
        lcd.large_text(246, 10, battery_text, WHITE, scale=2)
        shown_battery = battery_text

    if temp is not None:
        if shown_error:
            lcd.fill_rect(28, 228, 280, 8, BLACK)
            shown_error = False

        # Pad to a fixed width so a shorter value covers a longer old one
        number = str(temp)
        temp_text = "{:<7}".format(number + " C")
        humidity_text = "{:<7}".format("{} %".format(humidity))

        # large_text paints its own black background, so no clearing is needed
        if temp_text != shown_temp:
            lcd.large_text(28, 80, temp_text, RED, scale=5)
            # The built-in font has no degree sign, so draw a small ring
            x = 28 + len(number) * 40 + 18
            lcd.fill_rect(x, 80, 14, 14, RED)
            lcd.fill_rect(x + 4, 84, 6, 6, BLACK)
            shown_temp = temp_text

        if humidity_text != shown_humidity:
            lcd.large_text(28, 175, humidity_text, BLUE, scale=5)
            shown_humidity = humidity_text

    elif not shown_error:
        lcd.text(28, 228, "Sensor read error", RED)
        shown_error = True

    # Retry soon after an error, so a bad read doesn't last 30 minutes
    time.sleep(RETRY_INTERVAL if temp is None else READ_INTERVAL)
