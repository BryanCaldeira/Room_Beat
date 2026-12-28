from lib import ili9341
from machine import SPI, Pin
from framebuf import FrameBuffer, MONO_HLSB, RGB565

from lib import config


class LCD:
    def __init__(self):

        self.spi = SPI(
            config.SPI_ID,
            baudrate=config.SPI_BAUDRATE,
            sck=Pin(config.LCD_SCK),
            mosi=Pin(config.LCD_MOSI),
            miso=None,
        )

        self.cs = Pin(config.LCD_CS, Pin.OUT)
        self.dc = Pin(config.LCD_DC, Pin.OUT)
        self.rst = Pin(config.LCD_RST, Pin.OUT)

        self.backlight = Pin(config.LCD_BL, Pin.OUT)
        self.backlight.value(1)

        self.display = ili9341.Display(
            self.spi,
            cs=self.cs,
            dc=self.dc,
            rst=self.rst,
            width=config.LCD_WIDTH,
            height=config.LCD_HEIGHT,
            rotation=config.LCD_ROTATION,
        )

    def clear(self, color=None):
        if color is None:
            color = ili9341.color565(0, 0, 0)

        self.display.clear(color)

    def fill_rect(self, x, y, width, height, color):
        self.display.fill_rectangle(x, y, width, height, color)

    def text(self, x, y, message, color=None):
        if color is None:
            color = ili9341.color565(255, 255, 255)

        self.display.draw_text8x8(x, y, message, color)

    def large_text(self, x, y, message, color, scale=4):
        """Draw the built-in 8x8 font enlarged by a whole-number scale."""
        width = len(message) * 8
        small = FrameBuffer(bytearray(width), width, 8, MONO_HLSB)
        small.text(message, 0, 0, 1)

        buf = bytearray(width * 8 * scale * scale * 2)
        big = FrameBuffer(buf, width * scale, 8 * scale, RGB565)
        swapped = ((color & 0xFF) << 8) | (color >> 8)  # display byte order
        for row in range(8):
            for col in range(width):
                if small.pixel(col, row):
                    big.fill_rect(col * scale, row * scale, scale, scale, swapped)

        self.display.block(x, y, x + width * scale - 1, y + 8 * scale - 1, buf)
