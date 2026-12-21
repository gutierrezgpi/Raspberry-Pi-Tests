# Receptor infravermelho (IR)

Receptor de controle remoto de 38 kHz ligado ao Raspberry Pi Pico, testado com o `Pico/receptor_ir.py`. Ligação no [README](../README.md#receptor-ir).

## Identificação

**Suposição:** o componente não tem nenhuma marcação no corpo. Pelo encapsulamento (corpo preto com blindagem de metal e três pernas), ele parece um **VS1838B** (também vendido como TL1838 ou 1838B), o receptor IR genérico mais comum. A pinagem dele, `1 = OUT, 2 = GND, 3 = VS`, bate com a do VS1838B da Sivago (datasheet em `Datasheet/VS1838B_IR_Receiver.pdf`), que tem a mesma blindagem com lente redonda de 4,5 mm. Pelo datasheet, ele funciona de 2,5 a 5,5 V, consome no máximo 2 mA, alcança 14 m de frente e 6 m a 45°.

Outros receptores de 38 kHz parecidos têm outra pinagem: o Vishay TSOP24xx/TSOP22xx, por exemplo, usa `1 = OUT, 2 = VS, 3 = GND`. Confira a pinagem antes de trocar o componente, porque VS e GND invertidos podem queimá-lo.

## Alimentação

O receptor deve ser alimentado pelo **3V3(OUT)** do Pico, com a saída no **GP19**. A saída sobe até a tensão de alimentação: na VSYS ou na VBUS, ela chegaria a ~5 V e danificaria o GPIO, que aceita no máximo 3,3 V. Todas as referências acima funcionam com 3,3 V.

Esses receptores são sensíveis a ripple na alimentação: o datasheet do VS1838B recomenda um filtro RC no VS, com resistor de 100 Ω (47 a 470 Ω) em série e capacitor de 100 µF (47 a 100 µF), e opcionalmente 1 a 10 nF na saída. Com o receptor ligado direto no 3V3, a saída mostrou muitos pulsos curtos de ruído, sem nenhum controle apontado. Um capacitor de 100 µF e outro de 100 nF em paralelo entre VS e GND, junto ao receptor, diminuíram bastante o ruído. Se ainda sobrar ruído, as próximas opções são um resistor de ~100 Ω em série no VS (antes dos capacitores) e afastar o receptor de lâmpadas LED, de luz do sol e de telas.

## O que o teste mostra

O `Pico/receptor_ir.py` usa o `pulseio.PulseIn`, que já vem no CircuitPython, para medir a duração de cada pulso. Para cada tecla, ele mostra:

- a quantidade de pulsos e os primeiros valores, em µs;
- o endereço e o comando da tecla, quando o controle usa o protocolo NEC;
- "repetição", quando a tecla é segurada, porque o NEC manda um quadro curto de repetição em vez de repetir o código;
- o cabeçalho: a primeira marca com mais de 2 ms, com o nome do protocolo quando ele é conhecido (NEC, Samsung, Sony SIRC, RC6 ou Panasonic); os pulsos antes dela são contados como ruído;
- os bits lidos pelo tamanho dos espaços, sem depender do protocolo, para comparar teclas, e os mesmos bits em bytes, bit menos significativo primeiro, avisando quando o 4º byte é o inverso do 3º (o comando, no NEC) e conferindo o byte de verificação do Panasonic;
- quantos pulsos com menos de 200 µs vieram no quadro;
- um resumo do ruído a cada 5 s (quadros com menos de 10 pulsos), para comparar montagens com e sem capacitor.

Por padrão o script imprime todos os pulsos de cada quadro; com `MOSTRAR_TODOS = False`, só os 16 primeiros.

No NEC, cada quadro tem uma marca de 9 ms, um espaço de 4,5 ms e 32 bits. Cada bit é uma marca de 560 µs seguida de um espaço de 560 µs (bit 0) ou de 1690 µs (bit 1). Controles de outros protocolos (RC5, Sony, ar-condicionado) aparecem como "protocolo não reconhecido", mas os pulsos são mostrados do mesmo jeito.

## Comportamento

- Sem capacitores na alimentação, o receptor gera muitos pulsos de ruído e os quadros do controle não são reconhecidos.
- Com 100 µF + 100 nF entre VS e GND, o ruído diminui.
- Com o filtro RC completo (100 Ω em série no VS mais os capacitores), os quadros do controle chegam inteiros.

O primeiro controle testado, de fita de LED, usa um formato parecido com o NEC, mas com outros tempos:

| | Este controle | NEC |
|---|---|---|
| Cabeçalho | marca de ~14,6 ms, espaço de ~5 ms | 9 ms e 4,5 ms |
| Marca de cada bit | ~0,7 a 0,9 ms | 560 µs |
| Espaço do bit 0 | ~0,65 a 0,9 ms | 560 µs |
| Espaço do bit 1 | ~1,8 a 2,0 ms | 1690 µs |
| Bits | 32, bit menos significativo primeiro | 32 |

Apertando várias vezes seguidas, alguns quadros falham. Segurando a tecla, depois de um espaço de ~44 ms começa outra marca de ~14,4 ms, mas a repetição não é lida. O controle da TV, no mesmo receptor, não falha nem segurando a tecla. Por isso as falhas parecem ser do controle de fita de LED, não do receptor.

Os bytes lidos são `00 EF`, seguidos do comando e do inverso do comando, como no NEC. Uma das teclas deu `00 EF 02 FD` (comando 0x02) nos três apertos. Outra deu `00 6F 02 FC` nos três apertos. Ela tem um trecho deformado no mesmo lugar (espaço de ~1,05 ms, marca de 250 a 420 µs), por isso o comando dela ainda não está confirmado.

Um controle de TV Panasonic, no mesmo receptor, chega com os tempos do protocolo Kaseikyo quase exatos:

| | Medido | Kaseikyo |
|---|---|---|
| Cabeçalho | 3448 µs e 1779 µs | 3456 µs e 1728 µs |
| Marca de cada bit | 400 a 430 µs | 432 µs |
| Espaço do bit 0 | 445 a 470 µs | 432 µs |
| Espaço do bit 1 | ~1345 µs | 1296 µs |
| Bits | 48 | 48 |

Em 9 apertos (três teclas, três vezes cada), todos os quadros chegaram com 99 pulsos, os mesmos bits a cada aperto da mesma tecla e o byte de verificação certo:

| Tecla | Bytes | Comando |
|---|---|---|
| 1ª | `02 20 80 00 10 90` | 0x10 |
| 2ª | `02 20 80 00 11 91` | 0x11 |
| 3ª | `02 20 80 00 12 92` | 0x12 |

`02 20` é o código do fabricante (Panasonic), `80 00` é o aparelho (128, subaparelho 0), o 5º byte é o comando e o último é o XOR dos três anteriores, como manda o protocolo. Como o receptor mede o controle da TV com erro de poucos por cento, os tempos esticados do controle de fita de LED vêm do próprio controle, não do receptor.

No formato da biblioteca Arduino-IRremote, esse controle é `Protocol=Panasonic Address=0x8`, com o comando no 5º byte.
