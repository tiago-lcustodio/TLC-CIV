# Auditoria 0.90.0 — Deploy 2: release candidate

## Escopo fechado

A base de regras da 0.65 foi preservada. A identidade está concentrada em `identity.py`; o nome TLC-CIV segue provisório até confirmação do autor. O emblema e o panorama são desenhos vetoriais originais gerados pelo código, não arquivos de outro jogo.

- Menu ilustrado, seleção por teclado, ajuda e preferências acessíveis; carregamento e resultado com a mesma identidade.
- Guia contextual de sete etapas, 193 fichas pesquisáveis derivadas diretamente dos catálogos (57 tecnologias, 32 unidades, 35 construções, 4 melhorias, 16 governos, 29 políticas, 10 civilizações, 5 crenças, 5 recursos; a contagem usa o catálogo real).
- F1, F2 e F3 no mapa; preferências persistentes, independentes de saves.
- Nova abertura original instrumental gerada com Sound, 80 s, em OGG/44,1 kHz estéreo. Normalização moderada, fade de 0,6 s na entrada e 1,2 s na saída; arquivos originais preservados fora do repositório. Faixa exportada: pico aproximado −0,8 dBFS, RMS −18,1 dBFS. Os temas das cinco eras foram preservados; troca de tema com crossfade de 1 s e cache limitado a dois sons.
- Efeitos de pesquisa, acordos e mudança de era; síntese de efeitos em cache, sem reconstruir sons já criados.
- Contraste de fronteiras opcional, redução de flashes, textura florestal em cache, descarte de desenho de fronteiras e infraestrutura fora do viewport.
- Gravação atômica no mesmo diretório, compatibilidade com saves de versões anteriores. Erros de carregamento aparecem na interface.
- Launcher Windows e empacotamento local via PyInstaller; pasta de save do executável sob configuração do usuário. O fluxo anterior por Python continua funcionando.

## Validação

- 380 testes aprovados com Pygame/SDL dummy; sete novos testes dedicados à 0.90.
- Renderização do menu e central (guia, catálogo, atalhos, preferências) em 640×480, 800×600 e 1100×720; verificação de botões dentro da janela e revisão visual de telas.
- Teste de cache de efeitos, mudança de era com som desligado e retomada do tema correto, persistência de preferências, save atômico em falha simulada.
- Campanha automatizada seed 753, 36×36, Padrão, três CPUs: vitória científica no turno 135; zero falhas e cinco checkpoints equivalentes.
- Campanha automatizada seed 525, 72×72, Difícil, quatro CPUs: final por pontuação no turno 90; zero falhas e três checkpoints equivalentes.
- PyInstaller gerou a distribuição portátil no Linux, com atlas e músicas incluídos; o binário permaneceu em execução durante smoke test de quatro segundos em SDL dummy. O executável Windows ainda deve ser gerado/testado no Windows.
- A faixa do menu foi decodificada, medida e carregada no mixer; a escuta subjetiva depende da homologação humana, pois o ambiente não permite audição.

## Critério para 1.0

Homologação manual da campanha, especialmente legibilidade, áudio real, ritmo, vitórias e estabilidade. A partir da 0.90 não incluir novos sistemas: somente nome final quando confirmado, falhas, balanceamento e distribuição do lançamento.
