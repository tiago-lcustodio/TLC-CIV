# TLC-CIV

Jogo de estratégia 4X por turnos em Python, inspirado em Civilization. O objetivo da Alpha 0.50 é permitir uma partida completa contra civilizações controladas por IA, da Antiguidade à Era da Informação.

**Estado:** protótipo v0.22 em consolidação (branch `dev`). A branch `main` é reservada para versões homologadas.

<img width="1102" height="712" alt="Captura histórica do protótipo" src="https://github.com/user-attachments/assets/ece59045-c6ba-49bf-8ba7-76d6d13d9d80" />

## Executar

No diretório do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

No Linux, utilize `.venv/bin/python` no lugar do executável acima.
O projeto utiliza Pygame Community Edition (`import pygame`); o jogo já foi iniciado com Python 3.14 no Windows. Não instale pygame e pygame-ce no mesmo ambiente.

## Testes

```bash
python -m compileall -q -x '[.]venv' .
python -m unittest discover -s tests -v
```

Os testes do núcleo não exigem uma janela gráfica. A homologação manual do jogo continua necessária.

## Documentação

- [ROADMAP.md](ROADMAP.md): plano até a Alpha.
- [GAME_DESIGN.md](GAME_DESIGN.md): regras atuais e decisões em aberto.
- [ARCHITECTURE.md](ARCHITECTURE.md): arquitetura e refatoração incremental.
- [CHANGELOG.md](CHANGELOG.md): evolução das versões.
- [README.txt](README.txt): registro original recuperado da v0.22.

## Desenvolvimento

Trabalhar em `dev`, testar e só promover para `main` após homologação. Não incluir saves, caches ou ambientes virtuais no Git.
