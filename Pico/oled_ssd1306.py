"""
Pinout

|OLED |Pico    |
|-----|--------|
|VCC  |3V3(OUT)|
|GND  |GND     |
|SDA  |GP8     |
|SCL  |GP9     |

GitHub Modules
https://github.com/adafruit/Adafruit_CircuitPython_SSD1306
https://github.com/adafruit/Adafruit_CircuitPython_framebuf
(copie também o font5x8.bin para a raiz do CIRCUITPY)
"""
# Core Modules
from time import sleep, monotonic
import board
import busio
import microcontroller

# CircuitPython Libraries
import adafruit_ssd1306

# Setup
i2c = busio.I2C(scl=board.GP9, sda=board.GP8)
oled = adafruit_ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3C)

# Routine
while True:
    oled.fill(0)
    oled.text("Teste OLED", 0, 0, 1)
    oled.text(f"Uptime: {monotonic():.0f} s", 0, 18, 1)
    oled.text(f"CPU: {microcontroller.cpu.temperature:.1f} C", 0, 36, 1)
    oled.show()
    sleep(1)
