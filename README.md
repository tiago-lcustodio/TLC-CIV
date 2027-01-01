# TLC-CIV

Jogo de estratégia 4X por turnos em Python, inspirado em Civilization. A campanha percorre cinco eras, da Antiga à Contemporânea, contra civilizações controladas por IA.

**Estado:** **Versão estável v1.0.0**, jogável do início ao fim através de cinco eras, com ciclo completo auditado e mundo cilíndrico.

O mapa conecta suas bordas leste e oeste: unidades, visão, combate, comércio, religião, cultura, território e IA reconhecem o caminho mais curto através da emenda. Norte e sul continuam limitados, sem travessia pelos polos.

Florestas agrupadas cobrem parte da Grama e da Neve, concedem +1 Produção e podem ser configuradas como Poucas, Média ou Muitas no início da campanha. A visão urbana representa território e vizinhança explorada, arquitetura, edifícios, melhorias, estradas, rotas e tropas visíveis. A trilha renderizada muda em cada era, e conselheiros apresentam orientações contextualizadas, no máximo uma por turno.

Romanos, Egípcios, Gregos, Persas, Fenícios, Celtas, Chineses, Indianos, Japoneses e Astecas formam o catálogo de dez civilizações. Mapas 36/72/144/288 admitem respectivamente até 3/5/7/9 adversários. Uma tela de loading cobre a geração; o minimapa ocupa o canto inferior direito ao lado da ficha da unidade. A música usa canal reservado e volume próprio para não ser abafada pelos efeitos.

<img width="1095" height="742" alt="TLC CIV em jogo" src="https://github.com/user-attachments/assets/059cd240-6b4a-496f-b273-5bf4d2573196" />

Na 0.52, cidades grandes e pequenas competem pelas mesmas regras: colonos ficam mais caros a partir da terceira cidade existente; a administração e a infraestrutura ociosa custam ouro. Melhorias trabalhadas geram pontos, rendimentos e, se reveladas e adequadamente exploradas, recursos estratégicos. Estoques têm capacidade por tipo e unidades especializadas gastam insumos ao concluir a produção ou modernização. Consulte Economia e os requisitos na produção.

## Instalar no Windows

Acesse [Releases](https://github.com/tiago-lcustodio/TLC-CIV/releases) e escolha
o instalador TLC-CIV da versão 1.0.0 para Windows 10/11 de 64 bits. Quando
disponível, o instalador inclui o runtime e os recursos do jogo: não é
necessário instalar Python. O instalador não tem assinatura digital; o Windows
pode solicitar confirmação do editor. As partidas instaladas ficam em
`%LOCALAPPDATA%/TLC-CIV/tlc_civ_save.json`; para migrar um save da versão de
código-fonte, copie manualmente seu JSON para esse local, preservando uma cópia.

## Executar

No diretório do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

No Linux, utilize `.venv/bin/python` no lugar do executável acima.
O projeto utiliza Pygame Community Edition (`import pygame`); o jogo já foi iniciado com Python 3.14 no Windows. Não instale pygame e pygame-ce no mesmo ambiente.

Na abertura, **Jogo simples** inicia a configuração padrão imediatamente; **Jogo personalizado** abre todas as opções; **Carregar partida** retoma o save padrão quando ele existe. O ritmo Rápido, Padrão ou Épico controla o custo histórico sem alterar a inteligência da IA. A música usa onze composições OGG originais e um banco de efeitos pré-renderizados, com síntese procedural como fallback. Acesse Preferências (F3) para silenciar, regular música e efeitos separadamente, reduzir flashes, aumentar o contraste das fronteiras e escolher se o guia inicial deve aparecer.

## Deploy 1 — 0.65

A IA combina preferências do povo e do líder para decidir pesquisa, produção, guerra, defesa, religião e comércio. As alianças são defensivas: aceitar um pacto implica compromisso de defender o aliado em guerras novas. A negociação bilateral permite compor ofertas de ouro, mapas, tecnologias e insumos, sem transferências automáticas do jogador.

No jogo personalizado, escolha Todas, Clássica, Científica, Cultural, Religiosa, Econômica ou Diplomática. Domínio e limite de turnos continuam em todos os modos. As vitórias adicionais têm requisitos simultâneos mantidos por cinco fechamentos consecutivos, consultáveis em Classificação → Caminhos de vitória. Saves anteriores conservam o modo clássico.

## Apresentação, aprendizado e distribuição

O menu, a identidade visual, o carregamento e o encerramento foram renovados. A tela de ajuda está disponível no menu principal e durante a campanha: **F1** para o guia contextual de sete etapas, **F2** para a enciclopédia (193 fichas derivadas dos catálogos) e **F3** para as preferências. O filtro de busca aceita letras sem acentos; clique nos registros para ver atributos, custos, requisitos e desbloqueios. O guia inicial é dispensável e acompanha os marcos já alcançados. As preferências são locais e independentes do save.

Na versão 1.0, onze temas originais variam conforme era e contexto, com transições suaves, múltiplos movimentos e volume ajustável. O nome TLC-CIV foi mantido para o lançamento.

### Executar no Windows

Com Python 3 instalado, execute:

```powershell
py -3 -m pip install -r requirements.txt
py -3 main.py
```

Depois, pode usar `Jogar.bat`. Para gerar uma distribuição portátil **na plataforma onde será executada**:

```powershell
py -3 -m pip install pyinstaller
py -3 tools/build_portable.py
```

O script gera a pasta e o ZIP da versão em `dist/`, incluindo atlas e músicas. No Windows o executável é gerado no Windows (não se faz cross-compilação a partir de Linux). Para partidas pelo código-fonte, o save continua em `tlc_civ_save.json` no repositório. Na distribuição portátil, o mesmo nome de arquivo fica em `%LOCALAPPDATA%/TLC-CIV/` (ou na pasta de configuração do usuário em Linux). Copie o save existente para essa pasta se quiser migrar para o executável; não é necessário para quem continua pelo Python.

## Testes

```bash
python -m compileall -q -x '[.]venv' .
python -m pip install pytest
python -m pytest -q
```

Os testes do núcleo não exigem uma janela gráfica. A homologação manual do jogo continua necessária.

## Documentação

- [ROADMAP.md](ROADMAP.md): plano em três deploys até a 1.0.
- [GAME_DESIGN.md](GAME_DESIGN.md): regras atuais e decisões em aberto.
- [ARCHITECTURE.md](ARCHITECTURE.md): arquitetura e refatoração incremental.
- [CHANGELOG.md](CHANGELOG.md): evolução das versões.
- [README.txt](README.txt): registro original recuperado da v0.22.

## Desenvolvimento

Trabalhar em `dev`, testar e só promover para `main` após homologação. Não incluir saves, caches ou ambientes virtuais no Git.

## Árvore tecnológica

Abra Tecnologia. Clique em um cartão para inspecionar e em Pesquisar para iniciar ou trocar a pesquisa. Pausar devolve a ciência investida. Use setas, roda do mouse (Shift para rolagem horizontal), Home/End, botões Anterior/Próximo ou arraste o grafo com botão direito ou central. Escape fecha o painel. As conexões mostram os pré-requisitos.

## Arte e identidade visual

A v0.26 adiciona arte vetorial original de inspiração cartográfica e de jogos de tabuleiro. O atlas PNG é carregado localmente, sem dependência nova em execução; o SVG permanece como fonte editável. Consulte [art/README.md](art/README.md). Se a arte estiver ausente, o jogo usa seus marcadores anteriores.

As eras expandidas também usam arte procedural vetorial, gerada em execução e mantida em cache. Se o atlas estiver ausente ou não contiver um item marcado para arte procedural, unidades, tecnologias e edifícios continuam visíveis sem depender de arquivos PNG adicionais.

## Conteúdo histórico expandido

A Era Medieval continua as cadeias Antigas com Homem de Armas, Besteiro, Cavaleiro, Trabuco e Coca. A Era Renascentista introduz pólvora, navegação oceânica, imprensa, bancos e centralização estatal. A Era Industrial acrescenta vapor, ferrovias abstratas, eletricidade, medicina, nacionalismo e produção em massa. A Era Contemporânea conclui as cinco linhas em Infantaria Mecanizada, Forças Especiais, Tanque, Artilharia de Foguetes e Cruzador, além de computação, aviação, comunicações, energia nuclear e globalização. Edifícios exigem infraestrutura urbana precedente, e cada era amplia gradualmente as vagas de políticas dos governos.

## Conteúdo da Era Antiga

A v0.27 amplia o catálogo com novas tecnologias, três unidades e quatro edifícios. Na tela de cidade, alterne Unidades/Edifícios e use setas ou roda do mouse para trocar de página. Clique em item bloqueado para consultar o motivo. Combate e comércio entre civilizações ainda não estão implementados.

## Melhorias territoriais

Selecione Trabalhador ou Galé e abra Melhorias. A lista informa coordenadas, requisitos, bônus e custos. Minas requerem Metalurgia; pesca em água rasa requer Navegação e 5 ouro por instalação. Trabalhadores podem minerar montanhas adjacentes sem atravessá-las. As obras terrestres consomem uma carga, e toda obra consome o movimento restante. Estradas continuam disponíveis.

## IA civilizacional

A IA busca locais conhecidos para fundar novas cidades, explora com batedores, melhora território com trabalhadores e pesca com galés. Produção prioriza expansão, economia e uma reserva militar limitada. Combate, diplomacia e rotas comerciais ainda serão implementados.

## Combate (v0.30)

Selecione sua unidade e clique com o botão direito em um inimigo visível. Corpo a corpo exige mesmo domínio e alcance 1; arqueiros alcançam dois tiles e não recebem contra-ataque. Ataques consomem o movimento restante. F fortifica; repouso completo fortificado cura 15 PV. Clique direito em acampamento bárbaro desocupado e adjacente com unidade terrestre corpo a corpo para desativá-lo. Guerra e conquista de cidades estão disponíveis. Bárbaros podem danificar cidades, mas não conquistá-las.

## Diplomacia

Abra Diplomacia e converse com um povo conhecido. Presentes transferem 10 ouro e melhoram a atitude do destinatário em 15 pontos; intervalo de 10 turnos por par direcional. Fronteiras abertas requerem atitude cordial (+10) do destinatário. Acordos bilaterais permanentes podem ser encerrados quando ambos retirarem tropas do território alheio. Guerra ainda indisponível.

## Guerra e paz

No menu Diplomacia, converse com um povo conhecido e confirme Declarar guerra. Acordos de fronteira são cancelados; tropas podem entrar em território inimigo e atacar unidades visíveis com clique direito. Cidades continuam bloqueadas. Após cinco turnos, pode propor paz; adversário militarmente superior pode recusar até o 15º turno. A paz fecha fronteiras e impõe trégua de 10 turnos. Retire as tropas usando as regras de saída de território fechado.

## Cerco e conquista

Durante guerra, elimine a guarnição e clique com o botão direito na cidade com unidade militar terrestre ao alcance. Arqueiros reduzem resistência até 1; só corpo a corpo sobrevivente conquista. A cidade mantém edifícios e território, mas tem produção suspensa e rendimentos reduzidos durante cinco turnos de ocupação. Muralhas aumentam resistência e defesa.

## Comércio

Cidades próprias próximas conectam-se automaticamente por terra, criando estradas e rendendo +1 ouro por ligação ativa. Para destinos próprios mais distantes ou estrangeiros, pesquise Comércio, construa Mercado e abra Economia → Comércio → Despachar. A caravana custa 10 ouro, avança dois tiles por turno construindo estrada e, após chegar, rende +3 à origem e +1 ao destino por 20 turnos. Fronteiras abertas são necessárias para conexões estrangeiras. As abas Locais e Caravanas mostram situação e rendimento; linhas e carroças no mapa indicam os trajetos explorados.

## Políticas

Abra Política → Políticas para adotar orientações civilizacionais desbloqueadas por tecnologia. A quantidade de políticas ativas depende do governo; adoção gratuita e dez turnos entre mudanças. O efeito vale imediatamente para rendimentos e combate; a substituição remove apenas os bônus da política retirada. IA escolhe pelas mesmas regras. Religião virá na próxima versão.

## Governos

Abra Política → Governos. Organização tribal começa com uma vaga. Organização Cívica e tecnologias específicas desbloqueiam Monarquia, Oligarquia e República, cada qual com duas vagas e bônus próprio. Mudanças gratuitas com intervalo de 20 turnos; políticas continuam com intervalo de 10 turnos. Se todas as vagas estiverem preenchidas, escolha explicitamente a política substituída; ao reduzir vagas, escolha qual manter. Saves antigos começam no governo tribal.

## Religião

Abra Religião → Minha religião. Cerimonial, Templo próprio estável e 40 Fé permitem fundar uma religião por civilização com nome editável e crença permanente. O emblema deriva da crença e a cor do povo fundador. Difusão passiva em raio 5 e por caravanas ativas; Difusão ativa gasta 20 Fé, exige Templo próprio seguidor (até 8 tiles) e fronteiras abertas para destino estrangeiro, uma ação por turno. Cidades → Detalhes mostra as pressões e, para cidades próprias, previsão do próximo fechamento e fontes. A aba Religiões lista tradições conhecidas. Pressione R para ver os fluxos entre cidades visíveis. Pontos de pressão não são porcentagens. Crença predominante concede bônus à cidade, independentemente do dono. Sem missionários físicos nesta versão.

## Classificação e fim de partida

A configuração inicial permite 50, 100 (padrão), 150, 200 turnos ou sem limite. Classificação no menu superior mostra pontos e componentes de todas as civilizações. Vence por pontos ao concluir o último turno ou por ser a última civilização viável em partida com rivais. Perde sem cidades nem colonos vivos; cidades-estado e bárbaros não disputam classificação. Empate em primeiro é vitória compartilhada. Resultado congela partida e permite salvar, iniciar outra ou sair. Saves legados usam limite 100 ou turno atual se já ultrapassado.

## Simulação e auditoria (v0.39)

A simulação usa o motor real com SDL dummy, sem janela e sem alterar o save normal. O jogador de referência recebe piloto automático da IA; mantém sua identidade humana e ordem de turno. Não é um torneio CPU simétrico.

```bash
python simular.py --seeds 12345 --turnos 50 --cpus 3 --checkpoint 10
python simular.py --seeds 12345 23456 34567 --turnos 100 --checkpoint 25
```

Relatórios em `auditorias/<data>/seed-<seed>/`: metricas.csv, eventos.json, resumo.json; lote.json agrega resultados. Código de saída 1 sinaliza exceção ou falha de integridade. Checkpoints comparam campos essenciais de save/load (incluindo mapa persistente e estado aleatório), em diretório temporário, sem substituir a partida. Tempo por turno inclui piloto e fechamento, exclui renderização, auditoria e checkpoint. Para a partida manual consulte [AUDITORIA.md](AUDITORIA.md).

## Revisão 0.39.1

Produção-base 2, bônus populacional +1/+2/+3 aos níveis 3/6/9. Bárbaros têm atributos próprios por dificuldade, atacam qualquer povo e podem danificar (não conquistar) cidades. Combate entre unidades usa força ponderada pela vida e variação independente de ±20% no dano com RNG salvo. A previsão permanece estimativa central. Novas partidas usam limites de acampamentos revisados; saves antigos preservam os acampamentos já existentes.

## Revisão 0.39.2

Atividades no menu superior lista pendências acionáveis sem impedir avanço de turno. Ao fundar a primeira cidade abre automaticamente; pesquisa, política, religião e economia exigem cidade própria. Projetos urbanos podem ser pausados ou substituídos: os pontos investidos ficam associados ao item e retornam ao retomá-lo. Colono consome população na conclusão com espaço livre e população suficiente. Saves antigos preservam custos populacionais antecipados. Transferência de cidade descarta projetos ativos e pausados. Alertas e sugestões não escolhem ações pelo jogador.

## Revisão 0.39.3

Clique direito em destino visível ou já explorado para mover; se faltar movimento, a ordem continua automaticamente nos próximos turnos, após decisões dos adversários. Rota selecionada desenhada em amarelo nas áreas exploradas. Nova ordem válida substitui a anterior; X cancela. Obstáculo, ocupação estrangeira, fronteira fechada ou ataque recebido interrompem a rota; não há ataque automático. Clique direito em cidade própria permite deslocamento seguido de fortificação. Tab seleciona a próxima unidade livre; G encerra o movimento da unidade até o próximo turno; B abre melhorias de Trabalhador/Galé ou fundação do Colono; F fortifica. Seleção automática no início do turno e após consumir movimento, não bloqueia avanço de turno. Unidades fortificadas, embarcadas, aguardando ou em rota são ignoradas na seleção automática, mas podem ser selecionadas manualmente quando aplicável. Embarque/desembarque permanecem ações explícitas. Saves preservam rotas e espera. IA mantém decisões anteriores.

## Revisão 0.39.4

Os painéis Status Geral, Política, Religião, Economia, Diplomacia e Militar compartilham uma identidade visual. Status Geral tem abas Visão geral, Cidades, Bônus e efeitos e Unidades, com paginação e acesso às cidades próprias. Militar lista unidades com sprites, PV, movimento, coordenadas e situação, filtros Todas/Disponíveis/Feridas/Em rota e botão Localizar. Economia separa tesouro, receita comercial, manutenção e saldo líquido. Política destaca a aba e escolhas ativas. Religião destaca Fé e crença e exibe barras de maior pressão religiosa (não porcentagens). Diplomacia distingue visualmente cidades-estado e civilizações, sem mudar acordos. Nenhuma nova regra de jogo ou alteração do formato de save.

## Revisão 0.39.5

O menu inicial tem abas Civilização, Partida, Mapa e Terrenos. Escolha um dos seis líderes de cada civilização e confira retrato, perfil e bônus antes de iniciar. Os 36 nomes existentes são mantidos. Perfis: Militarista (+2 força militar), Construtor (+1 produção/cidade), Expansionista (+1 alimento/cidade), Comerciante (+1 ouro/cidade), Erudito (+1 ciência/cidade), Espiritual (+1 fé/cidade). Bônus aplicam-se igualmente ao humano e às CPUs; perfis da IA alteram prioridades de pesquisa, produção e critérios de guerra, sem dispensar requisitos. Retratos procedurais estilizados no menu, diplomacia e primeiro contato; não são reconstruções históricas. Saves anteriores sem lider_id mantêm regras antigas, nome e gênero. Saves novos persistem lider_id. A simulação usa o primeiro líder da civilização de referência se não houver escolha explícita.

## Revisão 0.39.6

Cidades-estado conhecidas acumulam influência de cada civilização: +1/turno com fronteiras abertas e relação >=10; +1 adicional com rota ativa (não acumula múltiplas rotas); -2 sem condições; guerra zera a influência bilateral. Menu Diplomacia > Influência e vínculos. Proteção exige 20 influência e relação +30. Vassalagem exige proteção há 15 turnos, influência 50 e relação +60; mantém autonomia e transfere 2 ouro/turno quando o vassalo dispõe do saldo. Integração exige vassalagem há 20 turnos, influência 85, relação +80, Organização Cívica, vizinhança, cidades estáveis e paz. Um patrono exclusivo; renúncia desconta 20 influência. Defesa automática em caso de declaração de guerra de terceiros, sem encadear novas garantias, respeita trégua (se impedida, o vínculo termina); não se aplica a bárbaros. Não há intervenção automática em guerras ofensivas do vassalo. Integração transfere cidades e unidades sem saque ou bônus de pontuação direto, cancela rotas e relações antigas; o registro histórico permanece. IA usa as mesmas condições. Saves anteriores começam sem influência ou vínculos. Valores experimentais.

## Revisão 0.39.7

Cada habitante consome 2 alimentos/turno. Base urbana de alimento 3 mais terreno, infraestrutura e bônus. O crescimento consome 30+15×(população−1) da reserva, exige saldo positivo e felicidade não negativa, e não ocorre em ocupação/revolta ou com crescimento contido. Após três turnos consecutivos de reservas insuficientes perde-se um habitante, sem reduzir a população abaixo de 1. Reservas novas são limitadas a duas vezes o custo do próximo crescimento. Cada habitante explora até uma melhoria válida; o motor escolhe primeiro alimento quando há necessidade e depois rendimento. Melhorias não exploradas continuam no mapa. Felicidade recalculada: base 3, pressão populacional até −8, fome −2, ocupação −3, infraestrutura e políticas. Praça Pública (+3, Cerâmica, custo 18), Templo (+1), Bem-estar cívico (+2, Cerâmica). Em Cidade > Administração: consultar balanço, conter crescimento ou realizar festival de 15 ouro (+5 felicidade, 8 turnos, intervalo 12), inclusive em revolta. IA também utiliza festivais e prioriza suprimento alimentar. Save 4 mantido; partidas antigas em andamento têm reservas migradas e felicidade recalculada, população e pontuação histórica preservadas. Valores provisórios; iniciar partida nova para comparação.

## Revisão 0.39.8

O botão Ativ. / Avisos reúne três abas. **Pendências** apresenta atalhos com ícones e contador. Ative “Autoabrir: Sim” para abrir o painel após fundar a primeira cidade e no início de turnos com pendências; por padrão, permanece desativado. **Avisos** (atalho N) guarda as mensagens da civilização sem interromper o jogo: abra para ler ou marque todos como lidos. A conclusão de pesquisa informa os novos desbloqueios tecnológicos (unidades, construções, melhorias, políticas, governos e pesquisas), sujeitos ainda às condições locais de uso. **Crônicas** registra acontecimentos próprios e de povos já conhecidos, sem revelar posições ou nomes de cidades estrangeiras ocultas. Consulte também pelo botão Diário na tela final. Avisos e crônicas persistem no save 4, inclusive estado de leitura e preferência de abertura; saves anteriores começam com diário vazio. Limites: 1.000 avisos e 3.000 crônicas por partida, priorizando avisos não lidos.

## Revisão 0.39.9

As unidades próprias exibem um marcador de estado com cor e símbolo: **!** (livre para ordens), **>** (em rota), **F** (fortificada), **Z** (espera voluntária) e **-** (movimento esgotado). Ferimentos mantêm sua barra de PV. Em pilhas o sprite selecionado tem prioridade. As trajetórias pendentes das unidades próprias permanecem no mapa, com tracejado azul discreto; a selecionada é desenhada em amarelo e o destino conhecido recebe contorno. Somente o trecho contíguo de terreno explorado aparece. Tab e Próxima unidade percorrem outras unidades livres; se não houver outra, seleção e câmera permanecem intactas.

Ao selecionar uma unidade surge uma ficha compacta centralizada na parte inferior: sprite, civilização, estado, PV, movimento, força, defesa, alcance, experiência e capacidades relevantes (obras/carga). Os botões contextuais incluem Aguardar (G), Fortificar (F), Cancelar rota (X, quando aplicável), Fundar cidade ou Melhorias (B, conforme unidade) e Detalhes. Unidades estrangeiras não recebem ordens. Sem seleção (Esc), a ficha desaparece e sua área volta ao mapa. Barra superior dedicada aos dados gerais e ações de civilização; contador de outras unidades livres ao lado de Tab. Mensagem de estado e barras de rolagem em áreas próprias. Em janelas excepcionalmente pequenas, a ficha é omitida até ampliar a janela. Nenhuma alteração de custos, IA, balanceamento ou schema de save.

## Revisão 0.39.10

Abra Cidade → Fila / Gov. (ou Status Geral → Cidades → Fila). Organize até cinco projetos futuros de unidades ou edifícios; use ↑/↓ para mudar a ordem, X para retirar. A primeira entrada válida inicia no próximo fechamento de turno em que a cidade estiver ociosa e estável, com produção positiva. A fila é estrita: se a primeira entrada perder requisitos, fica bloqueada até recuperá-los ou ser movida/removida. Unidades podem repetir; edifícios não. Projetos pausados preservam pontos conforme as regras anteriores. Suspender automação pausa a fila e o governador sem cancelar a produção atual. Cancelar a produção no painel urbano também suspende a automação; iniciar manualmente a retoma.

Governador desligado por padrão, ativado por cidade: apenas escolhe projetos para cidades ociosas sem fila, usando prioridades da IA. Não troca a produção atual, não gasta ouro diretamente, não controla unidades, festivais, crescimento, pesquisa ou políticas. Saves 4 antigos mantêm gestão manual; transferência de cidade descarta fila e governador.

## Revisão 0.39.11

As cidades visíveis usam miniaturas vetoriais procedurais com quatro portes (população 1–2, 3–5, 6–9, 10+), telhados diferenciados, arquitetura por grupos de eras e bandeira de capital. Apenas cidades que efetivamente construíram Muralha têm anel defensivo, com três estilos visuais conforme porte/era. Não há bônus adicionais, novos custos ou níveis mecânicos de muralha; continuam vigentes as regras de resistência.

Abra uma cidade própria → **Visão urbana** para ver o panorama esquemático: casas, edifícios concluídos, campos, pastos, minas, pesca, estrada (quando presente), sinais de dano e guarnição no centro. Abas Edifícios, Território e Guarnição exibem a composição real, incluindo quantidades e estado de fortificação. A quantidade de casas e o posicionamento dos elementos são simbólicos, e a miniatura estrangeira não exibe os inventários privados. Arte calculada e armazenada em cache, sem novas imagens externas, dependências ou campos de save. Upgrades mecânicos de muralha ficam para a expansão do catálogo tecnológico.

## Revisão 0.39.12

Selecione o Trabalhador e pressione **A** ou use Automatizar/Manual na ficha inferior. Marcador A identifica a automação; Tab ignora esses trabalhadores. A tecla A passa a ser reservada à automação (use a seta esquerda para mover a câmera). O trabalhador tenta uma obra ao ativar e no começo dos próximos turnos; usa os mesmos requisitos e cargas, procura Fazenda/Pasto/Mina em território próprio explorado e evita posições com inimigos/acampamentos visíveis em raio 2. Enquanto houver ameaça no seu local ou inexistir obra segura, espera sem consumir cargas. Replaneja a cada turno e reavalia ameaças após passos; não explora território desconhecido, não constrói estradas e não automatiza galés. A, X, ordem de movimento válida, G/F, embarque, obra manual bem-sucedida ou dano recebido interrompem automação. Saves 4 gravam a preferência por trabalhador; saves antigos começam manuais.

Modernização: selecione um Guerreiro próprio e abra **Modernizar**. Metalurgia, 15 ouro, movimento disponível e presença em cidade própria estável permitem transformar em Lanceiro (força-base 10→14, defesa-base 8→12). Confirmação explícita preserva ID, experiência, nível, efeitos e proporção de PV; consome movimento restante e encerra rota/fortificação. Guerreiros permanecem treináveis. IA pode modernizar com as mesmas condições quando permanecerem pelo menos 20 ouro de reserva; não busca cidades especificamente para isso. O save permanece 4.

## Revisão 0.39.13

Estradas deixam de ser uma obra manual de Trabalhador. Ligações locais próprias são gratuitas até distância 5 e 7 passos terrestres explorados; a rede evita ciclos redundantes. Caravanas chegam a distância 12 e até 18 passos, uma por Mercado. A viagem não gera ouro; os pagamentos começam no fechamento seguinte à chegada. Revolta, ocupação e bloqueios de terceiros suspendem; perda da origem/destino, fim das fronteiras abertas ou do prazo encerram. Estradas construídas permanecem. A carroça é uma representação de rota, não unidade militar ou controlável. A classificação inclui conexões locais, caravanas internas, enviadas e recebidas ativas. Saves anteriores preservam estradas e rotas abstratas até seu vencimento.

## Revisão 0.39.14

Nome editável na fundação (até 28 caracteres, sem duplicação), símbolo vetorial da crença e cor do fundador. Emblemas junto às cidades visíveis; aro dourado marca cidade sagrada mesmo se conquistada ou convertida. R ou Fluxos no painel alterna setas de influência passiva entre cidades atualmente visíveis. A aba Cidades explica pressão, limiar 10, prevalência sem empate e previsão de fontes próximas, comércio, cidade sagrada e perda nas cidades próprias. Caravanas ativas transmitem até +2 de pressão por religião/cidade/turno, nos dois sentidos, além dos +4 de proximidade e +2 de cidade sagrada já existentes; não substituem perda de um ponto nas religiões não predominantes. A difusão ativa mostra a origem e a pressão prevista (+25, demais −10) e a interface oferece destinos próprios ou visíveis. Crônicas registram mudanças observáveis de predomínio e difusão ativa própria. Save 4 preservado; identidades derivadas de crença, nome e fundador já gravados.

## Revisão 0.39.15

Cultura é local: +1 base, +1 por três habitantes (até +3), Monumento +2 (14 produção, disponível desde o início), Templo, Biblioteca e Praça Pública +1 cada, Festival +2. O patrimônio cultural acumulado não é gasto; a reserva local (até 40) financia um tile neutro contíguo por fechamento ao custo 8 + 2 por distância de Chebyshev do centro, até raio 6. Não há mais expansão em anéis pela Lealdade; território inicial e fronteiras antigas permanecem. Territórios de outras cidades, acampamentos, água profunda e unidades estrangeiras bloqueiam a expansão. Disputas resolvidas simultaneamente por força cultural; empates entre povos deixam o tile neutro e cidades podem tentar outro. Não há anexação direta de território estrangeiro. Influência até 6 tiles de cidades estáveis; diferença rival de 5 ou 12 pontos causa −1 ou −2 Lealdade no próximo turno. As regras existentes de secessão continuam. Abra Cultura para produção, reserva, possíveis alvos, patrimônio e pressão; C alterna a camada visual (dourado: alvo próprio possível; vermelho: penalidade cultural). Revolta e ocupação suspendem produção e influência ativa. Saves 4 antigos começam com cultura zero sem perder território; conquista conserva patrimônio, zera reserva e pressão anterior. Não há pontuação cultural direta nesta revisão.

## Revisão 0.39.16

A IA envia propostas à civilização humana durante a preparação do turno. Abra **Diplomacia → Propostas recebidas** ou **Atividades → Pendências** para examinar os termos, aceitar, recusar ou decidir depois. Tipos: paz (trégua de 10 turnos), fronteiras abertas, presente de 10 ouro, pedido de ajuda de 10 ouro, pedido de proteção ou proposta de vassalagem por cidade-estado. Presente aceito transfere 10 ouro do remetente, +15 atitude do destinatário e +5 do remetente; ajuda aceita usa a regra existente de presente do humano à IA (+15 atitude da IA). Proteção/vassalagem exigem todas as condições de influência e relação atuais e assumem os compromissos correspondentes. Nenhum acordo bilateral ou pagamento é executado automaticamente pelo humano; declarações de guerra unilaterais continuam possíveis. Propostas duram 5 turnos (incluindo o turno de envio), até 3 simultâneas, no máximo uma nova por turno e intervalo de 12 turnos por proponente. Mudanças de estado invalidam propostas; tesouro e requisitos são reavaliados antes de aceitar. Recusar não impõe punição adicional. Crônicas e avisos registram o andamento; save 4 preserva caixa e intervalos. O piloto automatizado aceita paz, fronteiras e presentes e recusa ajuda/vínculos, apenas em simulações explicitamente ativadas.

## Revisão 0.39.17

A fundação sugere nomes próprios de cada civilização, sem impedir nomes personalizados. Produções exibem custos, atributos, efeitos e requisitos; a aba Caravanas esclarece que elas são despachadas em **Economia → Despachar**, após Comércio e Mercado. A visão urbana representa os tiles territoriais reais, suas posições, terrenos, melhorias, estradas, rendimentos e espaços vazios. No Status Geral, passe o mouse pelos recursos para decompor a geração por cidade e, no Ouro, também a manutenção. Atividades agora nasce com Autoabrir ligado e reaparece enquanto restar uma pendência no turno. Avisos de pesquisa concluída detalham os itens desbloqueados. O equilíbrio não foi alterado nesta versão: ele será revisto depois que o conteúdo mínimo da partida estiver completo.

O botão **Conselho** reúne Administração, Economia, Ciência, Militar, Diplomacia e Cultura e Fé. Cada conselheiro interpreta o estado real conhecido pelo jogador e ordena orientações por prioridade, sem conceder bônus nem executar decisões. Na criação da partida, **Dicas dos conselheiros** define se os alertas prioritários abrem automaticamente no início dos turnos; a preferência também pode ser alterada dentro do Conselho. Mesmo desligadas as aparições automáticas, todas as áreas permanecem disponíveis para consulta manual.

## Revisão 0.40.0

A progressão histórica passa a ter cinco eras: Antiga, Medieval, Renascentista, Industrial e Contemporânea. Saves anteriores convertem Clássica para Antiga, Renascimento para Renascentista e Moderna/Atômica/Informação para Contemporânea. A Era Antiga recebe Montaria, Alvenaria, Filosofia, Moeda, Construção Naval, Táticas Militares e Engenharia; Cavalaria, Espadachim, Catapulta e Trirreme; Aqueduto, Academia, Casa da Moeda e Arena; e três políticas. Galé moderniza para Trirreme e Lanceiro para Espadachim. A IA passa a escolher produção e pesquisa por funções e tags, reconhecendo conteúdo novo sem depender apenas de listas nominais. Os novos itens possuem arte vetorial procedural e manutenção moderada, criando usos adicionais para ouro.

## Revisão 0.41.0

A Era Medieval acrescenta nove tecnologias e 298 pontos de ciência. Homem de Armas, Besteiro, Cavaleiro, Trabuco e Coca continuam as linhas de Espadachim, Arqueiro, Cavalaria, Catapulta e Trirreme, com modernização em cidade e obsolescência das versões anteriores. Castelo, Universidade, Catedral, Salão das Guildas e Porto continuam cadeias urbanas existentes. Castelo exige Muralha e soma +40 resistência e +5 defesa; Universidade exige Academia; Catedral exige Templo; Salão das Guildas exige Oficina; Porto exige Mercado e costa. Vassalagem, Escolástica monástica, Privilégios das guildas e Código de cavalaria ampliam as políticas. Monarquia feudal, Teocracia e República mercantil possuem três vagas e prioridades próprias para a IA. Todo o conteúdo novo utiliza arte vetorial procedural.
