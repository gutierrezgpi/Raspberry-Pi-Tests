# Cartão micro SD

Comportamento do módulo de cartão micro SD ligado ao Raspberry Pi Pico, medido com os scripts `Pico/cartao_sd*.py`. Ligação e pinagem no [README](../README.md#cartão-sd).

## Módulo e condições dos testes

O módulo tem um regulador AMS1117-3.3, que gera os 3,3 V do cartão a partir da VSYS, e um buffer de nível 74LVC125 nos sinais.

- Módulo ligado sozinho ao Pico por jumpers, **sem capacitores** (nem os do módulo SD nem o da linha de 3V3 citados no README).
- Pico alimentado pela USB, no CircuitPython 10.1.4 com o `adafruit_sdcard` 3.3.28.
- VCC do módulo na VSYS, exceto onde a tabela da VSYS indica VBUS.
- Dois cartões de 8 GB em FAT32: o **cartão A** (classe 4) e o **cartão B** (classe 10). A tabela de velocidade é do cartão A.

## Ponto de montagem

**A pasta `sd` precisa existir no `CIRCUITPY`.** Montar num caminho que não existe falha com `RuntimeError: Falta o diretório do ponto de montagem`.

## Velocidade do SPI

Medida pelo `Pico/cartao_sd_velocidade.py`, que grava e lê de volta 32 KB (conferindo os dados) e mede o tempo de gravar uma linha de CSV abrindo e fechando o arquivo. Nenhuma das combinações abaixo deu erro.

| Driver | SPI pedido | SPI real | Escrita | Leitura | Uma linha de CSV |
| --- | --- | --- | --- | --- | --- |
| `adafruit_sdcard` | 250 000 | 250 kHz | 20 KB/s | 22 KB/s | 130–150 ms |
| `adafruit_sdcard` | padrão (1 320 000) | 1,30 MHz | 75–86 KB/s | 83–91 KB/s | 32–37 ms |
| `adafruit_sdcard` | 4 000 000 | 3,9 MHz | 170 KB/s | 160–178 KB/s | 16–19 ms |
| `adafruit_sdcard` | 12 000 000 | 10,4 MHz | 245 KB/s | 220–250 KB/s | 11–13 ms |
| `sdcardio` | padrão (8 000 000) | 7,8 MHz | 555 KB/s | 340–415 KB/s | 7,5–8,3 ms |
| `sdcardio` | 12 000 000 | 10,4 MHz | 680–700 KB/s | 305–480 KB/s | 6,7–7,6 ms |

- O RP2040 arredonda a frequência para um divisor do clock: 12 MHz pedidos viram 10,4 MHz.
- Em 250 kHz, gravar é cerca de 4× mais lento que no padrão. Baixar a velocidade não é necessário para o módulo funcionar.
- O `sdcardio`, nativo do CircuitPython, é de 2 a 3× mais rápido que o `adafruit_sdcard` na mesma frequência, mas trava o Pico se o cartão sair durante a gravação (ver abaixo).
- A inicialização do cartão leva cerca de 210 ms em qualquer velocidade, porque sempre começa em baixa frequência.

## Cartão ausente ou retirado com o programa rodando

Os objetos `spi` e `cs` podem ser criados uma vez só e reaproveitados em todas as tentativas de montagem.

| Situação | `adafruit_sdcard` | `sdcardio` |
| --- | --- | --- |
| Montar sem cartão | `OSError: no SD card` em 60 a 400 ms | `OSError: nenhum cartão SD` em ~40 ms |
| Cartão colocado depois | A tentativa seguinte monta normalmente | A tentativa seguinte monta normalmente |
| Cartão retirado durante a gravação | A gravação seguinte dá `OSError: [Errno 5]` na hora | **O Pico trava por inteiro**, inclusive a USB, e só volta reconectando o cabo |

- Com o `adafruit_sdcard`, abrir e fechar o arquivo a cada linha garante que as linhas que gravaram sem erro estão no cartão quando ele volta. Depois da falha, o `os.listdir()` também dá erro e o `storage.umount()` funciona normalmente.
- O `os.statvfs()` continua respondendo com dados em cache mesmo sem o cartão, então **não serve para saber se o cartão está lá**.
- O travamento do `sdcardio` não acontece no `open`/`write`/`close`, que terminam normalmente, mas logo depois, durante o `time.sleep()`, quando o CircuitPython cuida das tarefas de fundo. Recolocar o cartão não destrava. O que já estava gravado e o sistema de arquivos ficam íntegros. A causa ainda não foi confirmada: a suspeita é a segunda unidade USB que o CircuitPython oferece ao PC para o cartão (o Windows mostra um disco "Raspberr Pico" extra).
- O CS precisa ser sempre controlado pelo Pico. Se o GP13 ficar sem configurar, o CS do módulo flutua e o cartão às vezes responde a comandos destinados a outro pino.

## Diferença entre cartões

O cartão A não deu nenhum erro em dezenas de montagens, gravações e leituras. O cartão B falha de vez em quando:

- Em 50 rodadas de gravar e ler 32 KB, metade com o módulo na VSYS e metade na VBUS, deu 6 erros, sem relação com a velocidade: `OSError: [Errno 5]` ao gravar ou apagar, `OSError: [Errno 19]` ao montar e dados lidos diferentes dos gravados.
- **Quando falha, a leitura de vários blocos de uma vez (`readblocks` com mais de 512 bytes) volta só zeros**, e daí em diante até as leituras de um bloco saem erradas. O sistema de arquivos no cartão continua íntegro: o MBR, o setor de boot e a FAT estão certos e o `sdcardio` monta e lista tudo normalmente.
- Criar outro `adafruit_sdcard.SDCard` não recupera o cartão: a montagem segue falhando com `Errno 19`, mesmo depois de reiniciar o programa e de tirar e pôr o cartão. **Inicializar com o `sdcardio.SDCard` recupera**, e depois disso o `adafruit_sdcard` volta a funcionar.
- Os dados errados com o `sdcardio` só apareceram logo depois de uma falha do `adafruit_sdcard`.
- Medidos com multímetro, os 3,3 V do módulo ficam entre 3,37 e 3,38 V, mesmo gravando. Mas, nas falhas de montagem, caíram para menos de 3 V e depois para menos de 1 V, enquanto o Pico seguia funcionando. A queda é só no módulo: mau contato no VCC ou no GND, no slot do cartão, ou o cartão puxando corrente demais. Um cartão que perde a alimentação no meio de uma operação reinicia, o que bate com as leituras zeradas.

Ou seja, a confiabilidade depende do cartão e da ligação do módulo. Cada cartão novo deve passar pelo `cartao_sd_velocidade.py` antes de ir para um projeto.

## VSYS durante o uso do cartão

Com o Pico na USB. A VSYS foi lida pelo `board.VOLTAGE_MONITOR`, entre os blocos gravados e de forma contínua com o `analogbufio` (50 000 amostras/s) durante a inserção do cartão. Nas duas primeiras colunas de valores, o VCC do módulo está na VSYS; na última, está na VBUS, os 5 V da USB antes do diodo da VSYS.

| Situação | Cartão A, módulo na VSYS | Cartão B, módulo na VSYS | Cartão B, módulo na VBUS |
| --- | --- | --- | --- |
| Repouso, cartão desmontado | 4,61 V | 4,63 V | 4,62 V |
| Gravando blocos de 512 B sem parar (média) | 4,43 V | 4,36 V | 4,43 V |
| Gravando blocos de 512 B sem parar (mínima) | 4,33 V | 4,17 V | 4,23 V |
| Gravando linhas de CSV, abrindo e fechando o arquivo (mínima) | 4,33 V | 4,22 V | 4,23 V |
| Inserção do cartão (mínima) | 4,42 V | 4,42 V | — |

- O ruído da leitura em repouso é de cerca de ±80 mV, então quedas menores que isso não aparecem.
- Gravar derruba a VSYS em 180 a 270 mV na média e até 460 mV nos picos. O cartão B, o que falha, é também o que puxa mais corrente.
- Pelo datasheet, o AMS1117 precisa de uns 4,3 a 4,4 V na entrada para manter 3,3 V na saída. Na USB, a VSYS fica perto desse limite em repouso e abaixo dele durante a gravação. Mesmo assim, o multímetro mostrou a saída do módulo estável em 3,37 V (fora das falhas descritas acima). Na bateria de 3,7 V, a VSYS fica sempre abaixo desse limite: ainda falta medir.
- A inserção do cartão não derrubou a VSYS mais do que a gravação.
- Com o módulo na VBUS, a VSYS cai quase o mesmo durante a gravação, então a maior parte da queda vem do cabo e da porta USB, e não do diodo. A entrada do AMS1117 fica uns 0,3 V acima da VSYS, com folga. As falhas do cartão B continuaram, então a falta de folga do regulador não é a causa delas.
