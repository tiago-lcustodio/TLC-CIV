# Arquitetura e padrões

## Módulos atuais

| Arquivo | Responsabilidade |
| --- | --- |
| main.py / menu.py | Inicialização, janela e configuração |
| game.py | Orquestração, estado, turnos, ações e interface |
| world.py | Mapa, hidrografia, terrenos e caminhos |
| entities.py / players.py | Entidades e estado das civilizações |
| data.py / catalog.py | Definições de conteúdo e consultas |
| requirements.py / modifiers.py | Requisitos e efeitos |
| events.py / ids.py / timeline.py | Eventos, identificadores e calendário |
| ai.py | Controladores de IA |
| savegame.py | Persistência JSON versionada |
| economy.py | Rendimentos, estimativas de produção, manutenção e saldo líquido |
| turn_manager.py | Sequência incremental de turnos |
| research.py | Validação de catálogo e motor de pesquisa sem Pygame |
| tech_layout.py | Layout determinístico do grafo de tecnologias, sem Pygame |
| tech_ui.py | Renderização e interação da árvore tecnológica |
| assets.py | Atlas, fallback e cache de sprites |
| territory.py | Validação e execução de melhorias e estradas, sem Pygame |
| territory_ui.py | Interface e previsão de obras |
| city_production_ui.py | Produção urbana paginada e motivos de bloqueio |
| visual.py | Indicadores e botões com arte |
| art/ | SVG fonte, PNG e manifesto de regiões |
| ui_text.py | Quebra de texto, sem dependência do Pygame |
| tests/ | Testes automatizados do núcleo |

## Refatoração incremental

Não dividir arquivos apenas por contagem de linhas. Separar por responsabilidade e preservar APIs existentes. Priorizar: helpers de UI e renderização de mapa/painéis; orquestração dos turnos; economia e produção; motor de pesquisa; regras de ações compartilhadas entre humano e IA. Separar hidrografia de world.py apenas se houver benefício concreto e testes. Novos módulos sugeridos: turn_manager.py, economy.py, research.py, combat.py, diplomacy.py, trade.py e victory.py. Nomes e fronteiras são propostas, não módulos já implementados.

Evitar dependências de Pygame nos novos motores de regras; a interface solicita ações e apresenta resultados. O orquestrador mantém o processamento incremental da IA, evitando travar a janela. Separar estado, validação de ações e efeitos sem duplicar estado. Não criar dependências circulares.

## Dados e persistência

O catálogo centraliza dados de unidades, construções, melhorias e tecnologias. Usar IDs consistentes, requisitos declarativos, tags, modificadores com escopo, custo, era e regras de obsolescência. Não renomear IDs persistidos sem migração; quando alterar o schema de save, definir defaults, compatibilidade e testes. O formato atual é 4 (leitura das versões 1–3 mantida).

## Testes e fluxo

Commits pequenos por responsabilidade. Refatorações não devem mudar regras; alterações de mecânica em commits separados. Executar compilação e unittest; validar manualmente menu, nova partida, turnos, IA, fundação, produção, exploração, save/load, encerramento e legibilidade. Mais adiante: testes de integração e simulação headless. Usar dev para desenvolvimento e main após aprovação.

## Padronização

UTF-8, nomes de código em português compatíveis com o legado, arquivos snake_case, classes PascalCase, constantes maiúsculas; docstrings para contratos e comentários para decisões não evidentes. Preferir funções pequenas quando isso melhora clareza, não metas arbitrárias de linhas. Não introduzir dependências sem justificar.

### Contrato econômico v0.23

Cada cidade é processada no máximo uma vez por turno global. A taxa de produção é capturada no começo do processamento da cidade; a revolta impede avanço. Pontos investidos são persistidos, sem carregar excedente. A manutenção é capturada antes das ações e descontada no fechamento. O motor de pesquisa futuro consumirá ciência pelo mesmo ciclo, sem duplicar a geração de recursos.

### Contrato de pesquisa v0.24

O fechamento de turno chama research.processar depois dos rendimentos de todas as cidades. O saldo de ciência não investido é preservado, efeitos de descoberta valem a partir do turno seguinte e somente uma tecnologia pode ser concluída por jogador por turno. A era é a maior era de uma tecnologia concluída; saltos de mais de uma era são bloqueados. research.selecionar é a entrada validada para humano e IA. Os campos de persistência existentes pesquisa_atual e progresso_pesquisa são reutilizados. MotorRequisitos.verificar_item combina requisitos explícitos, desbloqueios declarados pelas tecnologias e obsolescência. Conteúdo novo deve usar o catálogo em vez de listas fixas; a UI de produção ainda precisará de paginação quando o catálogo crescer.

### Interface tecnológica v0.25

tech_layout.gerar_layout valida o catálogo, agrupa tecnologias por era e nível de dependência dentro da era e gera retângulos, faixas e polilinhas. Conexões longas contornam cartões intermediários por baixo. tech_ui renderiza apenas cartões visíveis e recorta o grafo no viewport; estado de foco e rolagem é transitório e não entra no save. A seleção de pesquisa continua usando research.selecionar. A visualização não altera o catálogo ou as regras econômicas. Em catálogos grandes, o roteamento de múltiplas arestas pode precisar de otimização de legibilidade.

### Fundação visual v0.26

O atlas é local e independente do catálogo de regras. GerenciadorAssets resolve categoria/nome via manifesto, recorta o PNG, redimensiona com smoothscale e guarda o resultado por chave, dimensão e estado de escurecimento. A névoa continua determinada por explorado/visível; o renderizador não revela novas informações. As cores das civilizações e áreas de clique não mudam. Novos conteúdos podem funcionar mesmo sem ilustração, usando o fallback. SVG original é a fonte de edição; o PNG pode ser regenerado por CairoSVG opcional em desenvolvimento. Não há dependência gráfica adicional em execução.

### Expansão de catálogo v0.27

As novas unidades reutilizam domínio, atributos e regras de produção existentes. Os edifícios usam modificadores locais de rendimento. A interface urbana separa categorias e pagina segundo a altura disponível; não altera as regras de produção. Os sprites novos seguem o manifesto categoria/nome. Testes de layout e pesquisa usam o catálogo dinâmico, não números fixos de nós ou descobertas.

### Obras territoriais v0.28

O mundo valida terreno e registra a obra; territory.verificar e territory.executar validam ator, propriedade, tecnologia e custo. A UI usa as mesmas funções que a futura IA. A previsão de bônus usa Mundo.prever_bonus_melhoria, compartilhada com a contabilidade real. O save conserva os registros existentes; nenhuma migração é necessária. Minas em montanhas não alteram a passabilidade. Não há estoque de minério nem consumo de recursos estratégicos nesta versão.

### IA v0.29

ai_strategy.py separa planejamento local da orquestração de ControladorIA. Dijkstra limitado a área explorada, raio e custo máximos de oito, com ocupação e fronteiras como restrições. A IA usa mover_ate_esgotar e as funções de obras compartilhadas; a fundação passa pela validação pode_fundar_unidade também usada pelo humano. A seleção de produção considera filas das outras cidades. Estado de decisão é recalculado a cada turno, sem novo campo persistido. O turn manager continua incremental. IA bárbara permanece inalterada.

### Combate v0.30

combat.py centraliza hostilidade, validação, previsão, resolução, cura e escolha de alvos. A interface e ambos os controladores de IA usam o mesmo motor. O evento ON_COMBAT_END registra os resultados. O turno cura unidades fortificadas que conservaram o movimento integral antes de sua renovação; a vida e a experiência já fazem parte do save 4. Mundo.caminho aceita bloqueios opcionais. A hostilidade temporária entre bárbaros e não bárbaros será substituída pelo estado diplomático quando houver guerra.

### Diplomacia v0.31

diplomacy.py centraliza contato bilateral, transferência de ouro, atitude e permissão territorial. diplomacy_ui.py é apenas interface. Jogador.fronteiras_abertas guarda UIDs; acordo só é válido quando ambos registram o outro. ultimos_presentes guarda turno por destinatário. Save 4 mantém compatibilidade com defaults vazios. Human e IA consultam bloqueios_fronteira. ON_DIPLOMACY registra mudanças. Guerra futura substituirá a paz padrão. A negociação CPU-CPU ocorre após a atualização da visão global, no fechamento do turno.

### Guerra e paz v0.32

Jogador.guerras e Jogador.treguas são mapas por UID, simétricos e persistidos no save 4. diplomacy.em_guerra é consultado por combat.hostis e pode_entrar; declaração cancela acordos; paz elimina estado de guerra e grava primeiro turno de nova declaração. diplomacy.processar_cpu integra decisões ao fechamento do turno. IA de campanha reutiliza planejamento local, sem ataques a cidades. A interface apenas chama o motor; confirmação é transitória.

### Cerco e conquista v0.33

siege.py integra validação, dano urbano, reparo, transferência de cidade e decisão de ataque da IA. A transferência de propriedade também atende secessões via wrapper original; ON_CITY_CAPTURED é distinto de ON_CITY_SECESSION. Cidade guarda dano_cerco, ultimo_ataque e ocupacao_ate no save 4 com defaults retrocompatíveis. Resistência máxima é derivada de população e muralha. Economia e produção consultam ocupação. A ordem incremental de cidades usa IDs processados para evitar rendimento duplicado após conquista no mesmo fechamento.

### Comércio v0.34 (histórico)

trade.py gerencia rotas por jogador, com IDs estáveis de cidades e UID do parceiro original. Validação compartilhada por humano e CPU; estado derivado de diplomacia, propriedade, prazo e estabilidade. trade.processar paga uma vez por fechamento global; trade.rendimentos projeta o saldo sem alterar estado. Mudança diplomática ou de propriedade cancela as rotas imediatamente. trade_ui.py é interface. Save 4 mantém defaults vazios. Rotas são abstrações comerciais sem pathfinding ou unidade física.

### Políticas v0.35

POLITICAS em data.py descreve pré-requisitos e modificadores; policy.py valida, adota, controla intervalo e escolhe para CPU. Jogador.modificadores já agrega políticas; efeitos econômicos passam por economy, efeitos militares por combat. policy_ui.py usa o atlas existente e não muda regras. Save 4 preserva conjunto de políticas e último turno de troca, opcional. ON_POLICY_CHANGED registra adoção. Vagas base encapsuladas para expansão na 0.36.

### Governos v0.36

GOVERNOS no catálogo e government.py definem pré-requisitos, capacidade, transições e decisão CPU. Jogador.modificadores agrega efeitos de governo apenas para civilizações. policy.vagas consulta government; adotar adiciona a vaga livre ou substitui política explicitamente (compatibilidade com vaga única). Redução de vagas exige seleção explícita e emite eventos de governo e política. Carregamento normaliza governo antes de políticas. Save 4 permanece retrocompatível. UI de política passa a ter duas abas; motor CPU é chamado antes da escolha de políticas.

### Religião v0.37

religion.py usa UID do fundador como chave, registro em Jogador.religiao_fundada e pressão em Cidade.pressao_religiosa. Economia agrega bônus declarativo à base. Processamento passivo usa snapshot e CPU age no fechamento. religion_ui.py chama as mesmas regras. Save 4 carrega fundações antes das pressões. Eventos registram fundação, difusão e predominância.

### Classificação e fim v0.38

victory.py calcula componentes e classificação sem mutar estado, avalia resultado ao fim do turno e emite ON_GAME_END uma vez. Turn Manager interrompe antes do próximo turno. Jogo.resultado_partida contém snapshot persistido no save 4; UI final recebe somente comandos de salvar, reiniciar e sair, sem permitir ações de jogo. victory_ui.py exibe pontuação global agregada, sem posições de entidades. Configuração inclui limite_turnos; 0 desativa vitória temporal. Saves antigos recebem limite max(100,turno atual). Não há reavaliação de resultado salvo.

### Simulação v0.39

simular.py inicializa Jogo com SDL dummy e consome o gerador de turn_manager, sem loop de renderização. Piloto usa ControladorIA e seletores existentes; a opção automatizado preserva humano=True e não altera regras normais. auditoria.py verifica invariantes e coleta séries por civilização. Eventos são capturados via wildcard além do histórico limitado. Checkpoint temporário usa save/load real, compara campos essenciais, mapa persistente e estado aleatório, e mantém partida original. Relatórios independentes do save de usuário; falhas geram saída não zero. Auditoria não mede FPS nem substitui homologação visual.

### Revisão 0.39.1

barbaros.py aplica limites e atributos por dificuldade na criação e leitura; catálogo inclui unidade exclusiva com alias visual. economy.bonus_producao_populacao compõe base antes dos modificadores. combat.prever não avança RNG; executar usa jogo.random persistido no save. Notificações de combate aceitam registro com texto e nomes de sprites; avisos normais permanecem strings. siege usa hostilidade compartilhada e impede captura bárbara.

### Gerenciamento v0.39.2

Cidade.verificar_producao valida antes de mutar; iniciar_producao pausa projeto anterior e retoma saldo em projetos_pausados (chave categoria:nome). Conclusão consome população uma vez; campo producao_populacao_paga trata saves legados. Transferência de propriedade descarta projetos ativos/pausados. activities.py calcula pendências sem mutação; activities_ui.py abre interfaces existentes. Contador atualizado a cada 350 ms. Save 4 mantém campos opcionais. research.verificar_pesquisa requer cidade própria.

### Movimento v0.39.3

movement.py centraliza a ordem humana persistente, valida bloqueios por passo, preserva rota ao renovar movimento do humano e fornece seleção circular. O caminho antigo ordenar_movimento_unidade mantém comportamento instantâneo para IA e aproximações de embarque/desembarque. Turn Manager consome rotas humanas em pequenos lotes após decisões diplomáticas de CPU; interface seleciona próxima unidade após fechamento. Save 4 aceita rota adjacente passável e estado de espera; bloqueios dinâmicos são reavaliados na execução. UI renderiza rota selecionada somente até o primeiro tile não explorado.

### Painéis v0.39.4

panel_ui.py reúne tema, cartões, texto limitado por largura, barras, botões, grade e paginação. dashboard_ui.py concentra Status Geral e Militar; navegação usa funções de cidade/seleção já existentes. policy_ui, religion_ui, trade_ui e diplomacy_ui reutilizam estilo e mantêm handlers anteriores. Nenhuma dependência gráfica adicional, nenhuma alteração intencional das regras.

### Líderes v0.39.5

leaders.py cataloga identidades e perfis, fornece modificadores ao Jogador e preferências aos seletores de pesquisa, produção e guerra. leader_art.py gera retratos por primitivas Pygame, com SHA-256 da identidade, sem consumir RNG da partida nem exigir imagens externas. Menu em quatro abas. ID do líder é opcional no save 4; sem ID, não há bônus retroativo. Auditoria inclui nome/ID. Nenhuma alteração de custo ou requisito de produção/pesquisa.

### Cidades-estado v0.39.6

city_states.py mantém influência por UID de civilização no objeto cidade-estado; pacto único contém patrono, tipo e turno inicial. Turn Manager processa influência, tributo e decisões CPU após comércio/manutenção/religião e antes da avaliação de vitória. Diplomacia chama hooks de guerra, sem recursão de defesa. Transferência usa siege.transferir_propriedade e reconcilia pactos. Integração transfere unidades preservando vínculos de carga, limpa acordos e mantém UID histórico integrado. Save 4 aceita campos opcionais e normaliza referências após carregar entidades. Auditoria verifica integridade e registra contagens. UI usa subpainel exclusivo.

### Demografia v0.39.7

urban.py concentra consumo, reserva, seleção de melhorias, crescimento, fome, felicidade e festivais. economy.py separa alimento bruto, consumo e saldo líquido; melhorias ativas/inativas. Cidade delega demografia ao motor. Game recalcula felicidade antes/depois de crescimento e conclusão de produção, e usa capacidade produtiva revisada após mudanças locais. AI prioriza alimento em déficit, celeiro, praça e festival. urban_ui.py fornece ações explícitas. Save 4 mantém campos opcionais de fome, contenção e festival; migração não altera cidades de saves novos nem resultados finais legados. Auditoria verifica reservas e prazos, registra indicadores urbanos.

### Diário e atividades v0.39.8

`diario.py` é independente de Pygame. Materializa avisos e crônicas (texto, turno, ano, categoria) e registra os acontecimentos selecionados através de um ouvinte wildcard do barramento. Os avisos pessoais entram pelo método do jogo e retêm `lido` e, quando presentes, os sprites de combate. Crônicas não são o log técnico completo: filtram povos não contatados e nomes/posições ocultos. Não alteram RNG nem regras. Diferença de capacidades tecnológicas pré/pós conclusão é calculada no fechamento de pesquisa, sem mutar a lista de tecnologias para inferir desbloqueios. `activities_ui.py` apresenta todas as três abas e a página de leitura. `savegame.py` mantém schema 4; `diario.inicializar` normaliza os campos e recria a assinatura após o load. A auditoria de save/load inclui os campos de leitura e histórico.

### Interface de unidades v0.39.9

`unit_view.py` deriva estado, sprites de pilhas, caminhos conhecidos e geometria retangular sem Pygame. `unit_ui.py` renderiza marcadores, rotas e ficha contextual; os comandos chamam os métodos existentes de Jogo. A viewport reserva área da ficha somente quando há seleção; trilhos de rolagem e mensagem usam retângulos independentes. `movement.proxima_manual` ignora a unidade atual e retorna None quando nenhuma alternativa está livre; nesse caso Jogo não altera seleção nem câmera. Seleção automática continua usando `movement.proxima`. Nenhum campo novo no save, pois todos os indicadores derivam das entidades persistidas.

### Planejamento urbano v0.39.10

`city_management.py` concentra validação, edição, restauração e avanço da fila; reutiliza `Cidade.iniciar_producao` e `ai_strategy.escolher_producao`. `city_management_ui.py` é o painel acessível pela cidade ou pela lista de cidades. O processamento de `Jogo._processar_cidade_turno` tenta iniciar apenas um projeto antes de avançar produção, após demografia e estabilidade. O save 4 recebe campos opcionais `fila_producao`, `fila_suspensa` e `governador`; os anteriores usam valores padrão.

### Visão urbana v0.39.11

`city_view.py` deriva modelos imutáveis para miniatura e vista própria do estado atual sem modificá-lo. `city_art.py` gera primitivas geométricas puras em coordenadas normalizadas e as rasteriza em superfícies Pygame; caches LRU limitados por assinatura visual e tamanho (256 miniaturas, 64 panoramas). `city_view_ui.py` usa o painel comum e inventários paginados. Mapa conserva filtro de visibilidade, rótulos e barras de resistência; Status Geral compartilha miniatura. Não há instrumentos de persistência novos, interferência no RNG ou dependência adicional.

### Automação e modernização v0.39.12

`worker_automation.py` utiliza candidatos e pontuação de `ai_strategy.py`, busca local com conjunto permitido/bloqueios extras e execução de `territory.py`. `turn_manager.py` executa após as rotas manuais do novo turno; `Unidade.automatizada` é opcional no save 4 e ignorada para unidades não elegíveis. O estado A participa de `unit_view` e exclui a unidade da seleção automática/Tab. Controle manual e combate desligam automação. `modernization.py` valida e altera o objeto existente com atributos de catálogo; `modernization_ui.py` solicita confirmação e `ai.py` compartilha o motor. A cadeia de modernizações é declarativa e independente de obsolescência.

### Comércio terrestre v0.39.13

trade.py centraliza BFS terrestre/explorada, bloqueios diplomáticos, rede local sem ciclos, estado de conexão, viagem, pagamento e contagem por civilização. Turn Manager realiza atualização local e pagamentos no fechamento global; capilaridade também reconciliada em novas fundações. O painel trade_ui.py e a camada trade_map_ui.py consultam os mesmos estados; carroças e linhas são arte procedural. Save 4 mantém rotas comerciais legadas e acrescenta rotas_locais, tipo, caminho e passo; valida referências e passos. Território não permite mais construção manual de estrada. Auditoria e vitória usam contagens comuns sem duplicar uma ligação doméstica.

### Identidade e circulação religiosa v0.39.14

religion.py separa fontes passivas, projeção e aplicação simultânea; comércio reutiliza trade.estado para reconhecer somente caravanas físicas ativas, deduplicando pares. Identidade e emblemas são derivados do registro de crença/fundador existente, sem alteração do schema 4. religion_art.py fornece geometria procedural compartilhada entre religion_ui.py e religion_map_ui.py; mapa restringe fluxos a cidades visíveis, painel prevê pressão apenas para cidades próprias. R alterna camada visual transitória. diário materializa mudanças de predomínio observáveis.

### Cultura v0.39.15

culture.py calcula produção, reserva, propostas simultâneas de aquisição territorial, pressão por UID e penalidade. Turn Manager processa cultura depois de religião e vínculos de estados e antes da vitória; economia lê o último snapshot para ajustar Lealdade. Cidade armazena cultura_total, cultura_reserva e pressao_cultural no save 4, defaults vazios, sem migração retroativa de território. siege.transferir_propriedade preserva patrimônio e limpa reserva/pressão. culture_ui.py apresenta dados locais e camada C (somente tiles/cidades visíveis), design vetorial do Monumento em assets.py e city_art.py. Auditoria registra produção, patrimônio e cidades sob pressão, valida limites. Eventos ON_BORDER_EXPANDED e ON_CULTURE_PRESSURE alimentam crônicas.

### Propostas diplomáticas v0.39.16

diplomatic_offers.py mantém fila limitada por remetente, ID determinístico UID:turno:tipo, prazo e última emissão. Turn Manager avalia depois dos contatos e diplomacia CPU-CPU no início do novo turno. Resposta por ID revalida os termos fixos e reutiliza diplomacy/city_states; acordos destinados ao humano exigem consentimento explícito, sem simular aceitação pela sua atitude. diplomacy_ui.py integra caixa e exame de termos; activities/diario exibem pendências, avisos e eventos ON_DIPLOMATIC_OFFER. Save 4 guarda propostas_diplomaticas e ultimas_propostas com normalização; legado vazio. Simular usa piloto explícito de aceitação conservadora. Auditoria verifica invariantes da fila.
