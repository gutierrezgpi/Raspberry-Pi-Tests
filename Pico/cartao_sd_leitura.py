"""
Leitura do cartão micro SD (sem gravar nada)

Monta o cartão como somente leitura, mostra tamanho e espaço livre, lista
todas as pastas e arquivos e mostra o começo e o fim de cada arquivo de
texto. Serve para conferir o que outro programa (cartao_sd.py, Datalogger)
gravou, sem tirar o cartão do módulo.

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

GitHub Modules
https://github.com/adafruit/Adafruit_CircuitPython_SD
https://github.com/adafruit/Adafruit_CircuitPython_BusDevice
"""

# Core Modules
import os
import board
import busio
import digitalio
import storage

# CircuitPython Libraries
import adafruit_sdcard

# Setup
PONTO = "/sd"       # não precisa existir no CIRCUITPY
LINHAS_INICIO = 3   # linhas mostradas do começo de cada arquivo de texto
LINHAS_FIM = 3      # e do fim
TEXTO = (".txt", ".csv", ".log")

spi = busio.SPI(board.GP10, MOSI=board.GP11, MISO=board.GP12)
cs = digitalio.DigitalInOut(board.GP13)

try:
    sdcard = adafruit_sdcard.SDCard(spi, cs)
    storage.mount(storage.VfsFat(sdcard), PONTO, readonly=True)
except Exception as e:
    print("Falha ao montar o cartão: {}: {}".format(type(e).__name__, e))
    raise SystemExit

blocos = sdcard.count()
s = os.statvfs(PONTO)
print("Cartão: {:.1f} MB, livre: {:.1f} MB".format(
    blocos * 512 / 1e6, s[0] * s[3] / 1e6))


def eh_pasta(caminho):
    return os.stat(caminho)[0] & 0x4000


def mostrar_texto(caminho):
    total = 0
    ultimas = []
    with open(caminho) as f:
        for linha in f:
            total += 1
            linha = linha.rstrip()
            if total <= LINHAS_INICIO:
                print("      | " + linha)
            else:
                ultimas.append(linha)
                if len(ultimas) > LINHAS_FIM:
                    ultimas.pop(0)
    if total > LINHAS_INICIO + LINHAS_FIM:
        print("      | ... ({} linhas no total)".format(total))
    for linha in ultimas:
        print("      | " + linha)


def listar(pasta, nivel=0):
    for nome in sorted(os.listdir(pasta)):
        caminho = pasta + "/" + nome
        recuo = "  " * (nivel + 1)
        if eh_pasta(caminho):
            print("{}{}/".format(recuo, nome))
            listar(caminho, nivel + 1)
        else:
            print("{}{} ({} bytes)".format(recuo, nome, os.stat(caminho)[6]))
            if nome.lower().endswith(TEXTO):
                try:
                    mostrar_texto(caminho)
                except Exception as e:
                    print("      erro ao ler: {}".format(e))


# Routine
print("Conteúdo de " + PONTO + ":")
listar(PONTO)
storage.umount(PONTO)
print("Fim da leitura.")
