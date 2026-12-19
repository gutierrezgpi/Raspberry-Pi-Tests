'''
Pinout

GND ---- [Button] ---- [GP15]

Ativo em nível baixo: pull-up interno, botão pressionado = False.
Diagrama: Pico/conexao/Pico_X_Botao.svg
'''

import time
import board
import digitalio

button = digitalio.DigitalInOut(board.GP15)
button.direction = digitalio.Direction.INPUT
button.pull = digitalio.Pull.UP

while True:
    if not button.value:
        print(f"[{time.monotonic()}] Botão pressionado!")
        time.sleep(0.2)
    else:
        print(f"[{time.monotonic()}] Botão não pressionado")
        time.sleep(0.2)