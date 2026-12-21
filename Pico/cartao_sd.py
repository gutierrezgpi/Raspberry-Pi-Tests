"""
Pinout

|SD Card | Pico |
|--------|------|
|VCC     | VSYS |
|GND     | GND  |
|MISO    | GP12 |
|MOSI    | GP11 |
|SCK     | GP10 |
|CS      | GP13 |

Diagrama: Pico/conexao/Pico_X_Modulo_Cartao_Micro_SD.svg

A pasta /sd precisa existir no CIRCUITPY: no CircuitPython 10 o
storage.mount() falha com "RuntimeError: Falta o diretório do ponto de
montagem" se o ponto de montagem não existir.

Grava, acrescenta e lê de volta o testfile.txt, depois grava a temperatura
da CPU no temphistory.txt a cada PAUSA segundos. Se o cartão faltar ou sair
durante a gravação, avisa e tenta montar de novo a cada PAUSA segundos.

GitHub Modules
https://github.com/adafruit/Adafruit_CircuitPython_SD
https://github.com/adafruit/Adafruit_CircuitPython_BusDevice
"""

# Core Modules
from time import sleep
import board
import busio
import digitalio
import storage
import microcontroller

# CircuitPython Libraries
import adafruit_sdcard

# Setup
SCK = board.GP10
MOSI = board.GP11
MISO = board.GP12
CS = board.GP13

PONTO = "/sd"
PAUSA = 5  # segundos
# None = padrão da biblioteca (1,32 MHz). Testado de 250 kHz a 12 MHz
# (o RP2040 entrega 10,4 MHz) com o módulo ligado por jumpers: tudo OK.
BAUDRATE = None

spi = busio.SPI(SCK, MOSI, MISO)
cs = digitalio.DigitalInOut(CS)
montado = False


def montar():
    """Tenta montar o cartão. Devolve True se conseguiu."""
    global montado
    if montado:
        try:
            storage.umount(PONTO)
        except OSError:
            pass
        montado = False
    try:
        if BAUDRATE is None:
            sdcard = adafruit_sdcard.SDCard(spi, cs)
        else:
            sdcard = adafruit_sdcard.SDCard(spi, cs, baudrate=BAUDRATE)
        storage.mount(storage.VfsFat(sdcard), PONTO)
        montado = True
        print("Cartão montado em " + PONTO)
    except Exception as e:
        # OSError: no SD card -> cartão ausente
        # RuntimeError: Falta o diretório... -> crie a pasta sd no CIRCUITPY
        print("Falha ao montar o cartão: {}: {}".format(type(e).__name__, e))
    return montado


# Routine
while not montar():
    sleep(PAUSA)

with open(PONTO + "/testfile.txt", "w") as writefile:
    print("First Line", file=writefile)

with open(PONTO + "/testfile.txt", "a") as appendfile:
    print("Second Line", file=appendfile)

with open(PONTO + "/testfile.txt", "r") as inputfile:
    for line in inputfile:
        print(line.rstrip())

print("Saving microcontroller temperature to SD card...")
while True:
    if montado:
        try:
            # Abrir e fechar a cada linha: se o cartão sair ou faltar
            # energia, perde-se no máximo a linha que estava sendo gravada
            with open(PONTO + "/temphistory.txt", "a") as appendfile:
                print(microcontroller.cpu.temperature, file=appendfile)
        except OSError as e:
            # Cartão retirado: OSError [Errno 5] na hora da gravação
            print("Erro ao gravar: {}".format(e))
            montar()
    else:
        montar()
    sleep(PAUSA)
