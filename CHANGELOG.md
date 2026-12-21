# Changelog

O que mudou no projeto, o mais recente no topo.

- 2026-12-21: novo teste do receptor IR (`Pico/receptor_ir.py`)
  - ligado ao GP19 e alimentado pelo 3V3, com filtro RC no VS (100 Ω, 100 µF e 100 nF) contra o ruído; identificação como VS1838 é suposição
  - mostra os pulsos e os bytes de cada tecla e decodifica NEC e Panasonic (Kaseikyo), sem bibliotecas externas
  - foto, pinagem, diagrama de ligação e datasheet do VS1838B (Sivago); detalhes em docs/receptor_ir.md
- 2026-12-21: resultados do cartão SD saem do README para docs/cartao_sd.md
  - o README fica com um resumo e o link; o formato vale para os próximos componentes
  - anotado que todos os testes do SD foram feitos sem capacitores
  - o `sdcardio` deixa de aparecer como alternativa melhor: é mais rápido, mas trava o Pico se o cartão sair
- 2026-12-21: README descreve por que o cartão B falha
  - leitura de vários blocos pelo `adafruit_sdcard` volta zeros e trava o cartão; só uma inicialização com o `sdcardio` recupera
  - os 3,3 V do módulo caíram abaixo de 1 V nas falhas, com o Pico funcionando: a queda é local ao módulo
  - módulo na VBUS: a VSYS cai quase o mesmo e as falhas continuaram; a folga do AMS1117 não é a causa
- 2026-12-20: README descreve a VSYS durante o uso do cartão SD e a diferença entre dois cartões
  - gravando, a VSYS na USB cai de ~4,6 V para até 4,17 V, perto do limite do regulador AMS1117 do módulo
  - um segundo cartão de 8 GB falhou em 4 de 24 rodadas; o primeiro não falhou nenhuma vez
  - a inserção do cartão não derruba a VSYS mais que a gravação
- 2026-12-20: documentação segue o padrão README / CLAUDE / CHANGELOG / TODO
  - o README explica o projeto, sem histórico nem datas; o que muda fica neste CHANGELOG
  - TODO.md e CLAUDE.local.md ficam fora do Git
- 2026-12-20: testes de componente ficam só neste repositório
  - um teste por componente, com pinagem, diagrama de ligação, datasheet e comportamento
  - motivo: os testes estavam espalhados entre este repositório e o `teste_hardware/` do Datalogger
- 2026-12-20: Raspberry-Pi-Tests e Datalogger continuam separados
  - motivo: este é a referência dos componentes; o Datalogger é um projeto que usa alguns deles e aponta para cá
- 2026-12-20: README aponta os pinos que diferem da montagem do Datalogger
  - `botao.py` (GP15) e `controle_midia.py` (GP11 a GP15) usam pinos do BMP280 e do cartão SD
- 2026-12-20: comportamento do cartão SD documentado no README
  - a pasta `sd` precisa existir no CIRCUITPY; o SPI funciona de 250 kHz a 10,4 MHz sem erro
  - sem cartão: `OSError` em até 0,4 s, e remonta com os mesmos `spi`/`cs` quando o cartão volta
  - `sdcardio` trava o Pico (até a USB) se o cartão sair durante a gravação; `adafruit_sdcard` dá `OSError` e se recupera
- 2026-12-20: `cartao_sd.py` remonta sozinho e não trava sem cartão
  - velocidade do SPI configurável em `BAUDRATE`
- 2026-12-20: novos `cartao_sd_leitura.py` e `cartao_sd_velocidade.py`
  - leitura: lista o cartão e mostra os arquivos de texto, montado como somente leitura
  - velocidade: compara `adafruit_sdcard` e `sdcardio` em várias frequências, conferindo os dados
