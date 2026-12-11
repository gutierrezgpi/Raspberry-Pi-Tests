# Raspberry Pi Tests

Testes e exemplos com **Raspberry Pi Pico** em **CircuitPython**: sensores ambientais, cartão SD, monitoramento de energia, comunicação serial com o computador e o Pico funcionando como teclado USB.

Cada script é independente: copie para o drive `CIRCUITPY` como `code.py` (ou importe a partir dele) e veja a saída no console serial.

<p align="center">
  <img src="Pico/Img/Raspberry_Pi_Pico.webp" alt="Raspberry Pi Pico" width="160">
  <img src="Pico/Img/BMP_280.webp" alt="Sensor BMP280" width="160">
  <img src="Pico/Img/DHT_22.webp" alt="Sensor DHT22" width="160">
  <img src="Pico/Img/Micro_SD_Card_Module.webp" alt="Módulo de cartão micro SD" width="160">
</p>

## O que tem aqui

| Pasta / arquivo | O que faz |
| --- | --- |
| `Pico/bmp_280.py`, `dht_22.py` | Leitura de temperatura, pressão e umidade |
| `Pico/ldr_sensor.py`, `thermistor_sensor.py` | Luz (LDR) e temperatura (termistor NTC 10k) por entrada analógica |
| `Pico/board_temperature.py` | Temperatura interna do RP2040 |
| `Pico/medir_vsys.py` | Tensão de alimentação (VSYS) com média móvel simples e exponencial |
| `Pico/sd_card.py` | Gravação em cartão micro SD |
| `Pico/datetime*.py`, `timestamp.py` | Data, hora e carimbo de tempo |
| `Pico/button.py`, `board_led_*.py` | Botão e LED da placa |
| `Pico/keyboard_*.py` | Pico como teclado USB (HID), com layout brasileiro em `adafruit_hid/keyboard_layout_br.py` |
| `Pico/media_control.py` | Botões físicos de mídia (play/pause, faixa, volume) |
| `Serial/` | Troca de dados entre o Pico e o computador pela USB (`usb_cdc`), com leitores para Linux e Windows |
| `Datasheet/` | Datasheets dos componentes usados |

## Ambiente

- Adafruit CircuitPython 9.1.1
- Para o cartão SD, crie a pasta `sd` no drive `CIRCUITPY`.

Bibliotecas da Adafruit (copie para `CIRCUITPY/lib`):

- [Adafruit_CircuitPython_BMP280](https://github.com/adafruit/Adafruit_CircuitPython_BMP280/releases/tag/3.3.2)
- [Adafruit_CircuitPython_DHT](https://github.com/adafruit/Adafruit_CircuitPython_DHT/releases/tag/4.0.4)
- [Adafruit_CircuitPython_SD](https://github.com/adafruit/Adafruit_CircuitPython_SD/releases/tag/3.3.23)
- [Adafruit_CircuitPython_HID](https://github.com/adafruit/Adafruit_CircuitPython_HID/releases/tag/6.1.1)
- [Adafruit_CircuitPython_BusDevice](https://github.com/adafruit/Adafruit_CircuitPython_BusDevice/releases/tag/5.2.9) (usada pelo BMP280 e pelo SD)

## Ligações

Os diagramas estão em `Pico/Pinout/`.

### BMP280

| BMP280 | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| SDA | GP14 |
| SCL | GP15 |

### DHT22

| DHT22 | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| Dados | GP9 |

### Cartão SD

| SD | Pico |
| --- | --- |
| VCC | VSYS |
| GND | GND |
| MISO | GP12 |
| MOSI | GP11 |
| SCK | GP10 |
| CS | GP13 |

### Controle de mídia

| Comando | Pico |
| --- | --- |
| PLAY_PAUSE | GP14 |
| SCAN_PREVIOUS_TRACK | GP15 |
| SCAN_NEXT_TRACK | GP13 |
| VOLUME_DECREMENT | GP12 |
| VOLUME_INCREMENT | GP11 |

## Licença

MIT
