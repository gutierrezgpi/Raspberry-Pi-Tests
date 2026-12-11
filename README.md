# Raspberry Pi Tests

Testes e exemplos com **Raspberry Pi Pico** em **CircuitPython**: sensores ambientais, cartão SD, monitoramento de energia, comunicação serial com o computador e o Pico funcionando como teclado USB.

Cada script é independente: copie para o drive `CIRCUITPY` como `code.py` (ou importe a partir dele) e veja a saída no console serial.

<p align="center">
  <img src="Pico/img/Raspberry_Pi_Pico.webp" alt="Raspberry Pi Pico" width="160">
  <img src="Pico/img/BMP_280.webp" alt="Sensor BMP280" width="160">
  <img src="Pico/img/DHT_22.webp" alt="Sensor DHT22" width="160">
  <img src="Pico/img/Micro_SD_Card_Module.webp" alt="Módulo de cartão micro SD" width="160">
  <img src="Pico/img/Display_OLED_128x64.webp" alt="Display OLED SSD1306 128×64" width="160">
</p>

## O que tem aqui

| Pasta / arquivo | O que faz |
| --- | --- |
| `Pico/bmp_280.py`, `dht_22.py` | Leitura de temperatura, pressão e umidade |
| `Pico/ldr_sensor.py`, `thermistor_sensor.py` | Luz (LDR) e temperatura (termistor NTC 10k) por entrada analógica |
| `Pico/board_temperature.py` | Temperatura interna do RP2040 |
| `Pico/medir_vsys.py` | Tensão de alimentação (VSYS) com média móvel simples e exponencial |
| `Pico/sd_card.py` | Gravação em cartão micro SD |
| `Pico/oled_ssd1306.py` | Display OLED SSD1306 128×64 por I2C |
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
- [Adafruit_CircuitPython_BusDevice](https://github.com/adafruit/Adafruit_CircuitPython_BusDevice/releases/tag/5.2.9) (usada pelo BMP280, pelo SD e pelo OLED)
- [Adafruit_CircuitPython_SSD1306](https://github.com/adafruit/Adafruit_CircuitPython_SSD1306) e [Adafruit_CircuitPython_framebuf](https://github.com/adafruit/Adafruit_CircuitPython_framebuf) (OLED; copie também o `font5x8.bin` para a raiz do `CIRCUITPY`)

## Ligações

Os diagramas ficam em `Pico/pinout/`. A montagem abaixo é a mesma do [Datalogger](https://github.com/gutierrezgpi/Datalogger) na versão Pico, então os testes rodam sem mudar fios.

<img src="Pico/pinout/Pico.png" alt="Pinagem do Raspberry Pi Pico" width="600">

### BMP280

| BMP280 | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| SDA | GP14 |
| SCL | GP15 |

<img src="Pico/pinout/Pico%20X%20BMP280.png" alt="Ligação do BMP280 ao Pico" width="600">

### DHT22

| DHT22 | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| Dados | GP16 |

<img src="Pico/pinout/Pico%20X%20DHT22.png" alt="Ligação do DHT22 ao Pico" width="600">

### OLED SSD1306 (128×64)

| OLED | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| SDA | GP8 |
| SCL | GP9 |

Fica no I2C0, separado do BMP280 (I2C1).

### LDR

`3V3 — LDR — GP26 (A0) — resistor 10 kΩ — GND`

### Cartão SD

| SD | Pico |
| --- | --- |
| VCC | VSYS |
| GND | GND |
| MISO | GP12 |
| MOSI | GP11 |
| SCK | GP10 |
| CS | GP13 |

<img src="Pico/pinout/Pico%20X%20SD%20Card.png" alt="Ligação do módulo de cartão SD ao Pico" width="600">

### Alimentação externa

Fonte de 5 V na VSYS através de um diodo Schottky (1N5819, datasheet em `Datasheet/`), que impede a fonte de alimentar a USB do computador quando as duas estão ligadas. O `Pico/medir_vsys.py` acompanha essa tensão.

<img src="Pico/pinout/Pico%20X%20Battery.png" alt="Fonte de 5 V ligada à VSYS do Pico por um diodo" width="600">

### Estabilidade da alimentação

Com display, DHT22 e SD ligados juntos, a montagem só ficou estável com:

- **100 µF + 100 nF** em paralelo entre VCC e GND do DHT22;
- **100 µF + 100 nF** em paralelo entre VCC e GND do módulo SD;
- **470 µF** na linha de 3V3.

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
