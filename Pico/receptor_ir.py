"""
Receptor infravermelho de 38 kHz (encapsulamento parecido com o VS1838/TL1838)

Mostra os pulsos de cada tecla de um controle remoto e, quando o controle
usa o protocolo NEC (o mais comum), o endereço e o comando da tecla.

Pinout (olhando para a frente do receptor, a parte arredondada)

|Receptor IR |Pico                  |
|------------|----------------------|
|1 OUT       |GP19 (pino 25)        |
|2 GND       |GND (pino 28)         |
|3 VS        |3V3(OUT) (pino 36)    |

Alimente com 3,3 V, nunca com VSYS ou VBUS: a saída vai até a tensão de
alimentação, e 5 V num GPIO danifica o Pico. A saída fica em nível alto em
repouso e vai para nível baixo enquanto recebe os 38 kHz do controle.

Sem bibliotecas externas: o pulseio já vem no CircuitPython.
"""

# Core Modules
import time
import board
import pulseio

# Setup
PINO = board.GP19
FIM_DO_QUADRO_S = 0.03  # sem pulso novo por esse tempo = fim da tecla
MAX_PULSOS = 300
MIN_PULSOS = 10         # quadros menores que isso são contados como ruído
RELATORIO_RUIDO_S = 5   # resumo do ruído a cada tantos segundos
MOSTRAR_TODOS = True    # False: imprime só os 16 primeiros pulsos de cada quadro
MARCA_LONGA_US = 2000   # cabeçalhos começam com uma marca maior que isso
FIM_BLOCO_US = 5000     # espaço maior que isso separa o quadro da repetição

pulsos = pulseio.PulseIn(PINO, maxlen=MAX_PULSOS, idle_state=True)


def ler_quadro():
    """Espera um quadro completo e devolve a lista de durações em µs."""
    while len(pulsos) == 0:
        time.sleep(0.005)
    tamanho = -1
    inicio = time.monotonic()
    # espera parar de chegar pulso (com limite, para ruído contínuo)
    while tamanho != len(pulsos) and time.monotonic() - inicio < 0.5:
        tamanho = len(pulsos)
        time.sleep(FIM_DO_QUADRO_S)
    pulsos.pause()
    quadro = [pulsos[i] for i in range(len(pulsos))]
    pulsos.clear()
    pulsos.resume()
    return quadro


def perto(valor, alvo, folga=0.3):
    return abs(valor - alvo) <= alvo * folga


CABECALHOS = (
    # (nome, marca, espaço) do início de cada protocolo, em µs
    ("NEC", 9000, 4500),
    ("NEC repetição", 9000, 2250),
    ("Samsung", 4500, 4500),
    ("Sony SIRC", 2400, 600),
    ("RC6", 2666, 889),
    ("Panasonic (Kaseikyo)", 3456, 1728),
)


def achar_cabecalho(q):
    """Acha o cabeçalho: a primeira marca longa (> MARCA_LONGA_US).

    Os pulsos antes dela são ruído. Só olha a primeira marca longa, porque
    comparar a tabela em qualquer posição acha cabeçalhos falsos no meio
    dos dados. Devolve (nome, posição); nome é None se o cabeçalho não está
    na tabela, e a posição é None se não há marca longa.
    """
    for i in range(0, len(q) - 1, 2):
        if q[i] > MARCA_LONGA_US:
            for nome, marca, espaco in CABECALHOS:
                if perto(q[i], marca, 0.2) and perto(q[i + 1], espaco, 0.25):
                    return nome, i
            return None, i
    return None, None


def bits_genericos(q, i0):
    """Lê os bits pelo tamanho dos espaços, sem saber o protocolo.

    Espaço maior que a média entre o menor e o maior = 1. A leitura para no
    primeiro espaço longo (> FIM_BLOCO_US), que separa o quadro da repetição.
    Serve para comparar teclas: a mesma tecla deve dar os mesmos bits.
    """
    espacos = []
    for e in q[i0 + 3::2]:
        if e > FIM_BLOCO_US:
            break
        espacos.append(e)
    if not espacos:
        return None
    menor, maior = min(espacos), max(espacos)
    if maior < menor * 1.5:
        return "espaços todos parecidos ({} a {} µs)".format(menor, maior)
    limiar = (menor + maior) / 2
    return "".join("1" if e > limiar else "0" for e in espacos)


def bytes_lsb(bits):
    """Agrupa os bits em bytes, bit menos significativo primeiro (como no NEC)."""
    if not bits or len(bits) % 8 or not bits.isdigit():
        return None
    # o CircuitPython não aceita fatia com passo -1 em str, por isso o laço
    octetos = []
    for i in range(0, len(bits), 8):
        valor = 0
        for j in range(8):
            if bits[i + j] == "1":
                valor |= 1 << j
        octetos.append(valor)
    return octetos


def decodificar_nec(q):
    """Devolve (endereço, comando), "repetição" ou None se não for NEC.

    NEC: marca de 9 ms, espaço de 4,5 ms e 32 bits (marca de 560 µs; espaço
    de 560 µs = 0, de 1690 µs = 1), bit menos significativo primeiro:
    endereço, endereço invertido, comando, comando invertido.
    Segurar a tecla envia repetições: marca de 9 ms e espaço de 2,25 ms.
    """
    nome, i0 = achar_cabecalho(q)
    if nome == "NEC repetição":
        return "repetição"
    if nome != "NEC":
        return None
    q = q[i0:]
    if len(q) < 66:
        return None
    bits = 0
    for i in range(32):
        espaco = q[3 + 2 * i]
        if perto(espaco, 1690):
            bits |= 1 << i
        elif not perto(espaco, 560, 0.5):
            return None
    endereco = bits & 0xFF
    endereco_inv = (bits >> 8) & 0xFF
    comando = (bits >> 16) & 0xFF
    comando_inv = (bits >> 24) & 0xFF
    if comando ^ comando_inv != 0xFF:
        return None
    if endereco ^ endereco_inv == 0xFF:
        return "0x{:02X}".format(endereco), "0x{:02X}".format(comando)
    # NEC estendido: endereço de 16 bits
    return "0x{:04X}".format(bits & 0xFFFF), "0x{:02X}".format(comando)


# Routine
print("Aponte um controle remoto para o receptor e aperte as teclas.")
print("Sem apertar nada, o ruído aparece num resumo a cada {} s.".format(RELATORIO_RUIDO_S))
ruido_quadros = 0
ruido_pulsos = 0
ultimo_relatorio = time.monotonic()
while True:
    quadro = ler_quadro()
    agora = time.monotonic()
    if len(quadro) < MIN_PULSOS:
        ruido_quadros += 1
        ruido_pulsos += len(quadro)
    else:
        nome, i0 = achar_cabecalho(quadro)
        if i0 is None:
            cab = "sem marca longa"
        else:
            cab = "{} (marca {}, espaço {} µs)".format(
                nome or "desconhecido", quadro[i0], quadro[i0 + 1])
        print("{} pulsos{}; cabeçalho: {}{}".format(
            len(quadro),
            " (CHEIO: ruído contínuo ou sinal longo)" if len(quadro) >= MAX_PULSOS else "",
            cab,
            "; {} pulsos de ruído antes".format(i0) if i0 else ""))
        print("  pulsos (µs):", quadro if MOSTRAR_TODOS else quadro[:16])
        curtos = sum(1 for d in quadro if d < 200)
        if curtos:
            print("  {} pulsos com menos de 200 µs (ruído)".format(curtos))
        if i0 is not None:
            bits = bits_genericos(quadro, i0)
            print("  bits ({}): {}".format(len(bits) if bits and bits.isdigit() else "-", bits))
            octetos = bytes_lsb(bits)
            if octetos:
                texto = " ".join("{:02X}".format(o) for o in octetos)
                if len(octetos) == 4 and octetos[2] ^ octetos[3] == 0xFF:
                    texto += "  (comando 0x{:02X}, o 4º byte é o inverso)".format(octetos[2])
                elif len(octetos) == 6 and octetos[0:2] == [0x02, 0x20] \
                        and octetos[5] == octetos[2] ^ octetos[3] ^ octetos[4]:
                    texto += "  (Panasonic: comando 0x{:02X}, conferência OK)".format(octetos[4])
                print("  bytes:", texto)
        nec = decodificar_nec(quadro)
        if nec == "repetição":
            print("  NEC: repetição (tecla segurada)")
        elif nec:
            print("  NEC: endereço {}, comando {}".format(*nec))
    if agora - ultimo_relatorio >= RELATORIO_RUIDO_S and ruido_quadros:
        print("ruído: {} quadros curtos, {} pulsos nos últimos {:.0f} s".format(
            ruido_quadros, ruido_pulsos, agora - ultimo_relatorio))
        ruido_quadros = ruido_pulsos = 0
        ultimo_relatorio = agora
    elif agora - ultimo_relatorio >= RELATORIO_RUIDO_S:
        ultimo_relatorio = agora
