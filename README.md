# Raspberry Pi Tests

Testes e exemplos com **Raspberry Pi Pico** em **CircuitPython**: sensores ambientais, cartão SD, monitoramento de energia, comunicação serial com o computador e o Pico funcionando como teclado USB.

Cada script é independente: copie para o drive `CIRCUITPY` como `code.py` (ou importe a partir dele) e veja a saída no console serial.

<p align="center">
  <img src="Imagens/Pico.webp" alt="Raspberry Pi Pico" width="160">
  <img src="Imagens/BMP280.webp" alt="Sensor BMP280" width="160">
  <img src="Imagens/DHT22.webp" alt="Sensor DHT22" width="160">
  <img src="Imagens/LDR.webp" alt="Sensor de luz LDR" width="160">
  <img src="Imagens/Termistor_NTC_10k.webp" alt="Termistor NTC 10k" width="160">
  <img src="Imagens/Modulo_Cartao_Micro_SD.webp" alt="Módulo de cartão micro SD" width="160">
  <img src="Imagens/OLED_SSD1306.webp" alt="Display OLED SSD1306 128×64" width="160">
</p>

## O que tem aqui

| Pasta / arquivo | O que faz |
| --- | --- |
| `Pico/bmp280.py`, `dht22.py` | Leitura de temperatura, pressão e umidade |
| `Pico/ldr.py`, `termistor.py` | Luz (LDR) e temperatura (termistor NTC 10k) por entrada analógica |
| `Pico/temperatura_placa.py` | Temperatura interna do RP2040 |
| `Pico/medir_vsys.py` | Tensão de alimentação (VSYS) com média móvel simples e exponencial |
| `Pico/cartao_sd.py` | Gravação em cartão micro SD |
| `Pico/oled_ssd1306.py` | Display OLED SSD1306 128×64 por I2C |
| `Pico/data_hora*.py`, `carimbo_tempo.py` | Data, hora e carimbo de tempo |
| `Pico/botao.py`, `led_placa_*.py` | Botão e LED da placa |
| `Pico/teclado_*.py` | Pico como teclado USB (HID), com layout brasileiro em `adafruit_hid/keyboard_layout_br.py` |
| `Pico/controle_midia.py` | Botões físicos de mídia (play/pause, faixa, volume) |
| `Serial/` | Troca de dados entre o Pico e o computador pela USB (`usb_cdc`), com leitores para Linux e Windows |
| `Datasheet/` | Datasheets dos componentes usados |
| `Imagens/` | Fotos dos componentes |
| `Pinagens/` | Pinagem de cada componente (SVG) |
| `Pico/conexao/` | Diagramas de ligação de cada componente ao Pico (SVG) |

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

A pinagem de cada componente fica em `Pinagens/` e os diagramas de ligação ao Pico em `Pico/conexao/`. A montagem abaixo é a mesma do [Datalogger](https://github.com/gutierrezgpi/Datalogger) na versão Pico, então os testes rodam sem mudar fios.

<img src="Pinagens/Pico.svg" alt="Pinagem do Raspberry Pi Pico" width="600">

### BMP280

| BMP280 | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| SDA | GP14 |
| SCL | GP15 |

<img src="Pico/conexao/Pico_X_BMP280.svg" alt="Ligação do BMP280 ao Pico" width="600">

### DHT22

| DHT22 | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| Dados | GP16 |

<img src="Pico/conexao/Pico_X_DHT22.svg" alt="Ligação do DHT22 ao Pico" width="600">

### OLED SSD1306 (128×64)

| OLED | Pico |
| --- | --- |
| VCC | 3V3(OUT) |
| GND | GND |
| SDA | GP8 |
| SCL ou SCK | GP9 |

Fica no I2C0, separado do BMP280 (I2C1).

<img src="Pico/conexao/Pico_X_OLED_SSD1306.svg" alt="Ligação do display OLED SSD1306 ao Pico" width="600">

### LDR

`3V3 — LDR — GP26 (A0) — resistor 10 kΩ — GND`

<img src="Pico/conexao/Pico_X_LDR.svg" alt="Ligação do LDR ao Pico" width="600">

### Termistor NTC 10k

`3V3 — resistor 10 kΩ — GP27 (A1) — termistor NTC 10 kΩ — GND`

O divisor é o inverso do LDR: o resistor fixo fica no 3V3 e o termistor no GND. O `Pico/termistor.py` calcula a resistência do NTC a partir da tensão em GP27 e converte em temperatura pela equação do parâmetro β (β = 3950, R₀ = 10 kΩ a 25 °C).

<img src="Pico/conexao/Pico_X_Termistor_NTC_10k.svg" alt="Ligação do termistor NTC 10k ao Pico" width="600">

### Cartão SD

| SD | Pico |
| --- | --- |
| VCC | VSYS |
| GND | GND |
| MISO | GP12 |
| MOSI | GP11 |
| SCK | GP10 |
| CS | GP13 |

<img src="Pico/conexao/Pico_X_Modulo_Cartao_Micro_SD.svg" alt="Ligação do módulo de cartão micro SD ao Pico" width="600">

### Alimentação externa

Bateria de lítio (3,7 V) ou fonte externa na VSYS através de um diodo Schottky (1N5819, datasheet em `Datasheet/1N5819.pdf`), que impede a alimentação externa de ser empurrada para a USB do computador quando as duas estão ligadas. O `Pico/medir_vsys.py` acompanha essa tensão.

<img src="Pico/conexao/Pico_X_Bateria.svg" alt="Bateria de lítio ligada à VSYS do Pico por um diodo Schottky" width="600">

### Estabilidade da alimentação

Com display, DHT22 e SD ligados juntos, a montagem só ficou estável com:

- **100 µF + 100 nF** em paralelo entre VCC e GND do DHT22;
- **100 µF + 100 nF** em paralelo entre VCC e GND do módulo SD;
- **470 µF** na linha de 3V3.

### Botão

| Botão | Pico |
| --- | --- |
| Terminal 1 | GND (pino 18) |
| Terminal 2 | GP15 |

Usado pelo `Pico/botao.py`. Pull-up interno, ativo em nível baixo (pressionado = `False`).

<img src="Pico/conexao/Pico_X_Botao.svg" alt="Ligação de um botão ao Pico" width="600">

### LED da placa

O `Pico/led_placa_piscar.py` pisca e o `Pico/led_placa_brilho.py` varia o brilho (PWM) do LED verde que já vem soldado no Pico (`board.LED`, ligado ao GP25 internamente). Não precisa de nenhuma ligação.

### Controle de mídia

| Comando | Pico |
| --- | --- |
| PLAY_PAUSE | GP14 |
| SCAN_PREVIOUS_TRACK | GP15 |
| SCAN_NEXT_TRACK | GP13 |
| VOLUME_DECREMENT | GP12 |
| VOLUME_INCREMENT | GP11 |

Cada botão liga o GPIO ao GND (pull-up interno, ativo em nível baixo).

<img src="Pico/conexao/Pico_X_Multimidia.svg" alt="Ligação dos botões multimídia ao Pico" width="600">

## Licença

MIT
