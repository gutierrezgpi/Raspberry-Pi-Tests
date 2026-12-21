"""
Velocidade do cartão micro SD

Compara os drivers adafruit_sdcard (biblioteca) e sdcardio (nativo do
CircuitPython) em várias frequências do SPI. Para cada combinação grava e
lê de volta um arquivo de TAMANHO bytes (conferindo os dados) e mede o
tempo de gravar uma linha de CSV abrindo e fechando o arquivo, como faz o
Datalogger. Grava só dentro de /sd/teste_velocidade e apaga no fim.

Para na primeira combinação que falhar ou devolver dados errados.

Não tire o cartão durante o teste: com o sdcardio isso trava o Pico
inteiro, até a USB (ver README, Cartão SD).

Pinout

|SD Card | Pico |
|--------|------|
|VCC     | VSYS |
|GND     | GND  |
|MISO    | GP12 |
|MOSI    | GP11 |
|SCK     | GP10 |
|CS      | GP13 |

A pasta /sd precisa existir no CIRCUITPY.

GitHub Modules
https://github.com/adafruit/Adafruit_CircuitPython_SD
https://github.com/adafruit/Adafruit_CircuitPython_BusDevice
"""

# Core Modules
import gc
import os
import time
import board
import busio
import digitalio
import sdcardio
import storage

# CircuitPython Libraries
import adafruit_sdcard

# Setup
SCK, MOSI, MISO, CS = board.GP10, board.GP11, board.GP12, board.GP13
PONTO = "/sd"
PASTA = PONTO + "/teste_velocidade"
VELOCIDADES = (None, 250_000, 1_320_000, 4_000_000, 8_000_000, 12_000_000)  # None = padrão
TAMANHO = 32 * 1024
BLOCO = 512
LINHAS = 30
LINHA = "123456,2026-12-20 12:00:00,25.1,1013.2,10.5,24.3,55.0,25.0,40,30.1"


def ms(t0):
    return (time.monotonic_ns() - t0) / 1e6


def criar(driver, baud, spi):
    """Devolve (sdcard, cs) já montado em PONTO."""
    cs = None
    if driver == "adafruit_sdcard":
        cs = digitalio.DigitalInOut(CS)
        args = {} if baud is None else {"baudrate": baud}
        sd = adafruit_sdcard.SDCard(spi, cs, **args)
    else:
        args = {} if baud is None else {"baudrate": baud}
        sd = sdcardio.SDCard(spi, CS, **args)
    try:
        storage.mount(storage.VfsFat(sd), PONTO)
    except Exception:
        liberar(sd, cs, montado=False)
        raise
    return sd, cs


def liberar(sd, cs, montado=True):
    if montado:
        storage.umount(PONTO)
    if hasattr(sd, "deinit"):
        sd.deinit()
    if cs is not None:
        cs.deinit()


def medir():
    """Devolve (ok, KB/s escrita, KB/s leitura, ms por linha de CSV)."""
    try:
        os.mkdir(PASTA)
    except OSError:
        pass
    dados = bytes(range(256)) * (BLOCO // 256)
    arq = PASTA + "/bloco.bin"

    t0 = time.monotonic_ns()
    with open(arq, "wb") as f:
        for _ in range(TAMANHO // BLOCO):
            f.write(dados)
    t_escrita = ms(t0)

    ok = True
    lidos = 0
    t0 = time.monotonic_ns()
    with open(arq, "rb") as f:
        while True:
            b = f.read(BLOCO)
            if not b:
                break
            ok = ok and b == dados
            lidos += len(b)
    t_leitura = ms(t0)
    ok = ok and lidos == TAMANHO

    arq_csv = PASTA + "/linhas.csv"
    t0 = time.monotonic_ns()
    for _ in range(LINHAS):
        with open(arq_csv, "a") as f:
            print(LINHA, file=f)
    t_linha = ms(t0) / LINHAS
    with open(arq_csv) as f:
        ok = ok and sum(1 for _ in f) == LINHAS

    os.remove(arq)
    os.remove(arq_csv)
    os.rmdir(PASTA)
    kb = TAMANHO / 1024
    return ok, kb / (t_escrita / 1000), kb / (t_leitura / 1000), t_linha


# Routine
print("{} KB em blocos de {} B; {} linhas de CSV abrindo e fechando o arquivo".format(
    TAMANHO // 1024, BLOCO, LINHAS))
print("driver           pedido     SPI real   escrita    leitura    linha")
spi = busio.SPI(SCK, MOSI, MISO)
for driver in ("adafruit_sdcard", "sdcardio"):
    for baud in VELOCIDADES:
        gc.collect()
        pedido = "padrao" if baud is None else str(baud)
        try:
            sd, cs = criar(driver, baud, spi)
        except Exception as e:
            print("{:<16} {:>8}  falha ao montar: {}: {}".format(driver, pedido, type(e).__name__, e))
            break
        try:
            ok, kbs_w, kbs_r, t_l = medir()
        except Exception as e:
            ok = False
            print("{:<16} {:>8}  erro: {}: {}".format(driver, pedido, type(e).__name__, e))
        else:
            print("{:<16} {:>8} {:>8} Hz {:6.1f} KB/s {:6.1f} KB/s {:5.1f} ms {}".format(
                driver, pedido, spi.frequency, kbs_w, kbs_r, t_l, "OK" if ok else "DADOS ERRADOS"))
        liberar(sd, cs)
        if not ok:
            break
spi.deinit()
print("Fim do teste de velocidade.")
