# CLAUDE.md — Raspberry Pi Tests

Testes de componente para o Raspberry Pi Pico em CircuitPython. Toda a comunicação, comentários de código, documentação e mensagens de commit em **português do Brasil**.

A documentação segue o padrão do `~/.claude/CLAUDE.md`: `README.md` explica o projeto, `CHANGELOG.md` registra o que mudou e por quê, `TODO.md` (fora do Git) guarda as pendências e `CLAUDE.local.md` (fora do Git) guarda os dados desta máquina.

## Regras

- O README descreve o que tem no repositório, as ligações e como rodar cada teste. Para cada componente, ele traz um resumo de duas ou três linhas e o link para o relatório.
- Os resultados de teste ficam em `docs/<componente>.md` (ex.: `docs/cartao_sd.md`), escritos como comportamento do componente, com as condições da medição (versão do CircuitPython, biblioteca, montagem, capacitores), sem datas e sem cara de log.
- Um teste por componente, com pinagem (`Pinagens/`), diagrama de ligação (`Pico/conexao/`), datasheet (`Datasheet/`) e relatório em `docs/`.
- O Datalogger e os outros projetos ficam em repositórios separados e apontam para cá. Não mexer neles a partir daqui sem o usuário pedir.
- **Combinar com o usuário antes de usar o Pico.** O `code.py` da placa pode ser de outro projeto: fazer backup antes de trocar e devolver no fim.
