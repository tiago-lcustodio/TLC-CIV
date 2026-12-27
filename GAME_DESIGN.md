# Game design — estado e direção

## Núcleo atual

Mapa procedural em grade com seed, terrenos, rios e recursos; exploração com fog of war; fundação e crescimento de cidades, território, estradas, melhorias, produção, transporte marítimo, cidades-Estado e bárbaros. O jogador tem ouro, ciência e fé globais; alimento, produção, felicidade e lealdade são locais à cidade. O calendário começa em 4000 a.C. A IA atual é limitada.

O catálogo contém Romanos, Egípcios, Gregos, Persas, Fenícios e Celtas; não há bônus exclusivos efetivos. Unidades iniciais: Colono, Guerreiro, Trabalhador e Galé. Construções iniciais: Templo e Muralha. A árvore tecnológica contém somente Conhecimento Inicial; a pesquisa e os desbloqueios ainda precisam ser integrados ao turno.

## Direção da Alpha

Explorar, expandir, desenvolver cidades, pesquisar, negociar, guerrear e terminar a partida. O jogo prevê cinco eras (Antiga, Medieval, Renascentista, Industrial e Contemporânea). Validar inicialmente uma partida curta em uma era, com vitória por conquista ou pontuação e limite de turnos configurável.

## Decisões a especificar antes de implementar

Economia: consumo e manutenção, déficit, produção bloqueada, revoltas, ciência acumulada versus investida e ordem dos efeitos. Pesquisa: custo, pré-requisitos, avanço de era, transferência de excedente, desbloqueio e obsolescência. Guerra: dano, captura, eliminação, fronteiras e paz. Comércio: elegibilidade, rotas, rendimento e interrupção. Pontuação e condições de fim: critérios e desempates.

## Interface

Legibilidade primeiro: textos sem sobreposição, contraste, cores e ícones consistentes, informações de estado e motivos de ações bloqueadas. Estética vetorial simples; preferir SVG como fonte e PNG transparente para sprites. Carregar assets uma vez e reutilizar. Não modificar regras em uma alteração visual.

## Regras econômicas adotadas na v0.23

- Produção local: pontos investidos por projeto; a taxa varia a cada turno. Uma fila por cidade; excedente descartado. Revolta pausa produção, mas os demais rendimentos atuais são preservados. Unidade pronta aguarda tile válido.
- Ouro: estoque global, saldo líquido = rendimentos menos manutenção de unidades, construções e melhorias territoriais. Custos atuais continuam zero. Déficit pode deixar tesouro negativo e impede gastos; sem penalidade adicional por enquanto.
- Alimento e crescimento mantêm os limiares cumulativos anteriores; consumo populacional, fome e rebalanceamento não foram introduzidos. Ciência e fé continuam sendo acumuladas; investimento de ciência será definido na v0.24.
- Save 4 conserva pontos investidos; versões anteriores estimam o progresso por taxa inicial e turnos transcorridos.

## Pesquisa tecnológica na v0.24

A ciência é global. Sem seleção, acumula livremente. Com pesquisa selecionada, o saldo disponível é investido no fechamento do turno, até o custo total; excedente permanece no estoque. Trocar ou pausar devolve o investimento. A pesquisa exige todos os pré-requisitos e não pode saltar eras. A IA usa o mesmo motor. A descoberta mais avançada define a era; o calendário não define automaticamente a era.

Catálogo inicial: Agricultura, Navegação, Cerimonial, Escrita, Organização Cívica, Reconhecimento, Cerâmica, Arco e Flecha, Metalurgia e Comércio formam o primeiro núcleo. A v0.40 amplia a Era Antiga com Montaria, Alvenaria, Filosofia, Moeda, Construção Naval, Táticas Militares e Engenharia. Saves anteriores conservam unidades, edifícios e produções existentes e têm a era normalizada para uma das cinco eras vigentes.

## Árvore tecnológica na v0.25

A pesquisa é inspecionada por cartões organizados em eras e ligados por pré-requisitos. Estados: concluída (verde), em pesquisa (azul), disponível (dourado), bloqueada (cinza), sempre acompanhados de texto. Selecionar um cartão não inicia pesquisa automaticamente; confirmar em Pesquisar. Pausar usa as mesmas regras da v0.24. O catálogo provisório de cinco tecnologias continua inalterado até a etapa de conteúdo da Era Antiga.

## Identidade visual v0.26

Estética vetorial plana, contornos escuros, cores naturais pouco saturadas e indicadores de propriedade com as cores já existentes. Tiles quadrados de 34 px; recursos naturais no canto superior direito, melhorias no inferior esquerdo, unidades e cidades ao centro; unidades sobre cidades usam marcador menor. Capitais com bandeira. A arte não muda movimentos, terreno, regras de visibilidade, produção ou pesquisa. Novos itens devem receber ilustração coerente com a família correspondente; refinamento visual adicional fica para 0.46–0.49.

## Conteúdo da Era Antiga v0.27

Reconhecimento (6 ciência, requer Conhecimento Inicial) libera Batedor (8 produção, 2 movimento); Cerâmica (10, Agricultura) libera Celeiro (16 produção, +2 alimento); Arco e Flecha (10, Reconhecimento) libera Arqueiro (18 produção, alcance 2 preparado); Metalurgia (14, Cerâmica) libera Lanceiro (18 produção) e Oficina (20 produção, +1 produção); Comércio (14, Escrita) libera Mercado (22 produção, +2 ouro). Escrita passa também a liberar Biblioteca (24 produção, +2 ciência). As demais regras e custos permanecem. Os atributos militares não representam combate funcional ainda. Organização Cívica mantém seus pré-requisitos anteriores para preservar saves; revisão do avanço de era fica para a expansão de conteúdo posterior. Valores de balanceamento provisórios.

## Melhorias territoriais v0.28

Fazenda e Pasto continuam disponíveis desde o início em terreno terrestre passável. Fazenda rende +1 alimento, mais bônus de Solo Fértil/Oásis e rio quando aplicáveis. Mina requer Metalurgia, rende +1 produção e mais +1 sobre Minério; Trabalhador pode construir em Grama ou Neve sob seus pés ou em Montanha adjacente visível. A montanha permanece intransitável. Galé pode instalar Barco de Pesca em Água Rasa de território próprio por 5 ouro, consumindo movimento restante; rende +1 alimento, mais +1 sobre Peixes. Não há pesca profunda nem nova unidade naval. Obras terrestres e estradas usam uma das três cargas do Trabalhador, sem custo de ouro. Melhorias são permanentes, sem substituição nesta versão; estradas coexistem com melhorias. Recursos naturais são bônus de rendimento, não estoques negociáveis. Valores provisórios; IA de obras fica na 0.29.

## IA civilizacional v0.29

Prioridades iniciais: colono quando houver população e local conhecido; trabalhador quando houver obras; oficina, biblioteca e celeiro; reserva militar proporcional às cidades; batedor e galé se útil; demais edifícios. A IA tem meta provisória de seis cidades, um colono por vez e até dois militares terrestres por cidade, descontando filas. Distância mínima de quatro tiles entre cidades é heurística de IA, não nova regra do humano. Colonos avaliam rendimentos, rios e recursos conhecidos. Trabalhadores preferem rendimento produtivo e alimentar. Batedores exploram fronteiras da área conhecida. Galés pescam nas águas próprias. Não há bônus econômicos novos nem combate. Pesquisa continua pelo menor custo disponível. O motor ainda não planeja estradas, escolta, travessia oceânica ou estratégia militar, e pode ficar ocioso quando não há alvos acessíveis. Revisar limites e prioridades depois de partidas longas.

## Combate v0.30

Ataque causa 30 × força/defesa efetiva, arredondado e limitado a 10–60 PV (força positiva). Defesa recebe +25% quando fortificada, +20% em cidade própria, +20% se houver Muralha e +10% na Neve, somados. Corpo a corpo tem retaliação simultânea quando o defensor é apto a atacar; arqueiros não sofrem retaliação ao atacar à distância. Ataque consome todo movimento e desfaz fortificação. Não há avanço automático no tile após vitória. Fortificação custa o movimento restante; um turno completo em repouso fortificado cura 15 PV. Experiência acumulada, sem promoções ainda. Unidades destruídas são removidas; carga de transporte destruído também. Acampamento desocupado pode ser desativado por unidade terrestre corpo a corpo adjacente, sem recompensa ou avanço automático. A IA só ataca alvos válidos, evitando trocas desfavoráveis. Bárbaros atacam após sua ativação. Guerra entre civilizações e cerco/captura de cidades ficam para versões seguintes. Valores são provisórios.

## Diplomacia v0.31

Contatos são recíprocos quando um povo detecta cidade ou unidade do outro. Atitude é direcional, de -100 a 100. Presente custa 10 ouro, transferido ao outro jogador, +15 atitude do destinatário, intervalo de 10 turnos por doador/destinatário. Fronteiras fechadas por padrão; destinatário cordial (+10) aceita acordo bilateral sem prazo. Encerramento requer ausência de unidades de ambos no território alheio. Cidades e unidades estrangeiras continuam bloqueando passagem. Bárbaros não negociam nem obedecem fronteiras. Unidade já dentro de fronteira fechada por expansão ou save legado pode circular no território correspondente até sair; não pode entrar novamente sem acordo. CPU negocia com CPU quando houver relação cordial ou, a cada 10 turnos, tesouro de pelo menos 30 para presente; não negocia automaticamente em nome do humano. Sem guerra, paz negociada ou comércio ainda. Valores sujeitos a balanceamento.

## Guerra e paz v0.32

Declaração unilateral contra povo conhecido e ativo: -60 atitude do alvo, -30 do agressor, cancela acordo de fronteiras. Guerra permite combate e entrada em território adversário, mas não em centros urbanos inimigos. Presentes e acordos bloqueados durante guerra. Após 5 turnos pode pedir paz; destinatário CPU aceita se seu poder militar não superar o proponente ou após 15 turnos. Poder militar soma força ponderada por vida, sem unidades embarcadas. Paz melhora atitude bilateral em 10, fecha fronteiras e impõe 10 turnos de trégua; tropas podem sair sem voltar a entrar. IA avalia vizinhos a cada 10 turnos a partir de T50: fronteiras fechadas geram -5 atitude mútua, CPU civilização sem guerra ativa pode declarar com atitude <=-20, poder >=30 e vantagem >=1,5. CPU-CPU encerra guerra após 15 turnos. Em guerra prioriza até 3 militares terrestres por cidade e pausa produção de novos colonos; busca inimigos visíveis. Não existe cerco, conquista, capitulação ou vitória militar ainda. Valores iniciais sujeitos a balanceamento.

## Cerco v0.33

Cidade tem resistência 100 + 20 por população além da primeira + 40 com Muralha; defesa 10 + 2 por população adicional + 5 com Muralha. Requer guerra, alvo visível, unidade militar terrestre com movimento e guarnição inimiga eliminada. Arqueiro reduz resistência até 1, sem retaliação; corpo a corpo recebe contra-ataque urbano de força 6 e conquista se sobreviver ao golpe final. Sem avanço de bárbaros ou galés em cidades terrestres. Reparo de 10 após fechamento sem ataque, fora de ocupação. Conquista mantém ID, população, edifícios, território, estradas e melhorias; redefine capital antiga, se necessário, e estabelece capital do conquistador se não houver. Cancela fila anterior, zera lealdade, reduz felicidade em 2 (piso -4 para não criar revolta permanente imediata), limpa efeitos temporários e restaura metade da resistência. Ocupação até T+5: metade de alimento, ouro, ciência e fé, sem produção ou ganho de lealdade. Não há saque, destruição urbana, escolha de anexação, expulsão de todas as tropas do território, rendição ou vitória automática nesta versão. Valores provisórios.

## Comércio v0.34 (histórico; substituído na v0.39.13)

Tecnologia Comércio e Mercado na origem permitem uma rota por cidade; exige destino estrangeiro explorado dentro de distância de Chebyshev 12, fronteiras abertas e cidades estáveis. Custo inicial 10 ouro, prazo 20 turnos, +3 ouro/turno à origem e +1 ao destino. Receita criada pelo comércio, não retirada do tesouro do parceiro. Não exige Mercado no destino. Acordo de fronteira é consentimento comercial prévio; não há nova negociação por rota. Revolta e ocupação suspendem pagamentos sem prolongar prazo. Guerra, fim do acordo, transferência de qualquer cidade ou perda de Mercado encerram sem devolução. CPU pode abrir uma rota por turno com tesouro >=20. Não há caravanas, rotas físicas, comércio de estoques nem saque de rotas nesta versão. Valores provisórios.

## Políticas v0.35

Uma orientação por civilização com cidade fundada. Adoção gratuita após tecnologia requerida; troca substitui a anterior e só é permitida dez turnos depois. Agrarismo (Agricultura): +1 alimento/cidade; Artesanato (Metalurgia): +1 produção/cidade; Patrocínio do saber (Escrita): +1 ciência/cidade; Mercantilismo (Comércio): +1 ouro/cidade; Tradição marcial (Arco e Flecha): +2 força e +1 defesa para unidades com tag militar; Cultos comunitários (Cerimonial): +1 fé/cidade. Bônus locais continuam sujeitos a ocupação e revolta conforme motor existente. IA escolhe após fechamento do turno, com preferência pela política atual; não escolhe pelo humano. Não há cultura, governo, constituição ou religião organizada nesta etapa. Valores provisórios.

## Governos v0.36

Organização tribal inicial, sem bônus, uma vaga; Monarquia (Organização Cívica + Cerimonial) duas vagas e +1 produção/cidade; Oligarquia (Organização Cívica + Arco e Flecha) duas vagas e +2 defesa militar; República (Organização Cívica + Comércio) duas vagas e +1 ouro/cidade. Valores provisórios. Mudança gratuita a cada 20 turnos, independente do intervalo de 10 turnos entre adoções de política. Pode retornar à organização tribal, mas deve escolher explicitamente uma política para manter se duas ativas. Políticas preservadas em transição de capacidade igual/maior, vagas novas são preenchidas respeitando intervalo normal. Não há anarquia, eleições ou sucessão. IA favorece Oligarquia em guerra, República com tesouro baixo e mantém preferência moderada pelo governo vigente. Cidades-estado e bárbaros não escolhem governos ou políticas.

## Religião v0.37

Cerimonial, Templo em cidade própria estável e 40 Fé permitem fundar uma religião por civilização, nome automático Tradição de [cidade]. Crença permanente, reutilizável por outras religiões: +1 alimento, produção, ciência, fé ou ouro/cidade seguidora. Fundação põe pressão 60 e reduz rivais à metade. Predominância exige maior pressão única >=10. Pontos 0–100 não são porcentagens. Difusão passiva por fontes estáveis em raio 5, +2 por fonte até +4 por religião, cidade sagrada +2; não predominantes perdem 1 por turno. Difusão ativa 20 Fé, +25 pressão própria e -10 rivais, uma por turno, Templo próprio estável seguidor em raio 8 e fronteiras abertas para cidade estrangeira explorada. Revolta/ocupação impedem difusão, bônus econômicos seguem penalidades existentes. Conquista não converte. IA prioriza primeiro Templo e cidades próprias não seguidoras. Sem missionários, nomes históricos fixos ou vitória religiosa ainda. Valores provisórios.

## Pontuação e encerramento v0.38

Pontos: 20/cidade, 10/população, 1/tile territorial único, 8/tecnologia descoberta exceto Conhecimento Inicial, 4/edifício, 3/melhoria válida por tile, 1/10 ouro (máx. 30, mínimo 0), 2/rota própria ativa, 1/5 força militar ponderada por PV (máx. 40, unidades embarcadas não contam), 4/cidade seguidora da religião fundada, inclusive estrangeira. Só civilizações concorrem; sem cidades e sem colonos vivos significa eliminação, mesmo com tropas remanescentes. Eliminadas têm 0 pontos e não ocupam posição. Empate recebe mesma posição e vitória compartilhada se primeiro lugar. Pontuação é global pública (sem revelar coordenadas). Ao concluir turno limite 50/100/150/200, maior pontuação entre viáveis vence; sem limite desativa este critério. Se houver rivais originais, última civilização viável vence por domínio. Humano eliminado perde mesmo se houver vários rivais ainda vivos. Modo solo não vence por domínio. Sem vitória científica/religiosa separada nesta versão. Resultado é congelado; não há continuação pós-jogo. Pesos e prazo experimentais, sujeitos a auditoria v0.39.

## Auditoria v0.39

Nenhuma mudança intencional de balanceamento. A campanha manual e o piloto automatizado são complementares. A referência automatizada conserva regras de humano, ação inicial e foco bárbaro, portanto não permite inferir equilíbrio simétrico entre CPUs. Pesos de pontuação, crescimento, economia, guerra, comércio e religião serão avaliados com dados observados antes da expansão das eras.

## Revisão 0.39.1

Produção-base 2/cidade e min(3,população//3) de bônus. Não altera custos nem pontuação. Guerreiro Bárbaro exclusivo de acampamentos: Fácil força 5 defesa 5, limite médio 1, ativação 40; Padrão 7/6, 2, 30; Difícil 10/8, 3, 20. Poucos limita a 1, Muitos a limite médio+1. Mantém escala de número de acampamentos. Não privilegia humano; aproximação global por distância, ataque exige visibilidade. Pode atacar cidades sem guarnição até 1 PV, não conquista. Combate entre unidades usa força vezes (0,5+0,5*vida/vida_max), dano central anterior vezes uniforme independente [0,8;1,2], limitado pela vida do alvo. Retaliação simultânea preservada, inclusive mortes duplas ocasionais. Cerco usa força efetiva, sem variação adicional. Novos valores experimentais.

## Gerenciamento v0.39.2

Um projeto ativo por cidade; pausar ou substituir preserva progresso por item sem transferência entre tipos. Cancelamento não gera produção extra. Colono exige população mínima no início e conclusão; consumo somente na conclusão, salvo custo pré-pago legado. Projetos não sobrevivem a troca de dono. Atividades são sugestões não obrigatórias, sem execução automática. Pesquisa e painéis internos exigem uma cidade própria; diplomacia/militar continuam acessíveis aos colonos. Movimentação persistente e seleção automática ficam na 0.39.3.

## Movimento v0.39.3

Ordens de deslocamento humano persistem enquanto houver passos restantes; X, espera, fortificação, ataque ou nova ordem válida cancelam/substituem a rota. Se obstáculo ou fronteira impedir o próximo passo, cancela e avisa, sem tentar combate ou recalcular automaticamente. Destino deve ser visível ou explorado; usa o caminho existente. Fortificação em cidade própria ao chegar é preservada entre turnos. Esperar consome movimento restante até a próxima rodada, sem bônus de defesa. Tab e seleção automática percorrem unidades próprias vivas, não embarcadas, não fortificadas, não aguardando, sem rota e com movimento disponível. Unidades com movimento residual continuam selecionadas. Nenhuma mudança de atributos ou custos de movimento.

## Interface v0.39.4

Painéis administrativos devem apresentar informações agrupadas, listas paginadas e atalhos sem impor ações. Status separa estoque, capacidade produtiva e médias locais. Militar mostra atributos base, PV, movimento, situação e coordenadas de unidades próprias; não revela inimigos ocultos. Pressão religiosa e humor diplomático são indicadores de estado, não porcentagens nem probabilidades. Cidades-estado recebem rótulo visual, mantendo as regras diplomáticas anteriores.

## Líderes v0.39.5

Cada civilização possui seis líderes a partir dos nomes existentes, um de cada perfil: Militarista +2 força militar; Construtor +1 produção/cidade; Expansionista +1 alimento/cidade; Comerciante +1 ouro/cidade; Erudito +1 ciência/cidade; Espiritual +1 fé/cidade (rendimentos por turno). Escolha permanente no início, CPUs sorteadas com RNG existente. IA ajusta pontuação de opções já válidas; pesquisa preferida recebe redução de 3 pontos no custo usado apenas para priorização, não no custo real. Critérios de guerra variam entre relação -15 e -35 e razão de força 1,35–1,8, mantendo demais requisitos. Sem bônus para cidades-estado e bárbaros. Retratos são arte estilizada de fantasia. Valores experimentais para segunda campanha.

## Cidades-estado v0.39.6

Influência 0–100, por par civilização/estado: +1 com fronteiras abertas e relação >=10, +1 se houver rota ativa entre ambos, -2 sem condições, zero na guerra. Presentes melhoram relação, não influência diretamente. Proteção 20/+30; vassalagem 50/+60 após 15 turnos de proteção; integração 85/+80 após 20 turnos de vassalagem. Todos exigem cidades próprias, contato, fronteiras abertas e paz de ambos. Integração adicionalmente exige Organização Cívica, fronteira ortogonal adjacente e todas as cidades do estado estáveis (sem revolta/ocupação, felicidade e lealdade não negativas). Proteção exclusiva implica declaração defensiva contra terceiro não bárbaro; respeita tréguas, sem cascata. Guerra ofensiva do estado rompe pacto. Renúncia perde 20 influência. Vassalo permanece independente, com tributo de 2 ouro pago se saldo suficiente, sem criação de ouro. Perda de cidades, guerra bilateral, fechamento de fronteiras ou colapso de relação/influência encerra vínculo. Integração definitiva transfere cidades, edifícios, território, melhorias e unidades, não transfere saldo global, elimina projetos antigos, preserva religião, lealdade inicial +10 e não impõe ocupação. Relações externas não são herdadas. Pontuação normal das entidades adquiridas, sem prêmio direto. Sem proteção automática contra bárbaros. IA pode firmar e integrar nas mesmas condições. Valores provisórios.

## Demografia v0.39.7

Consumo 2 por habitante/turno; alimento-base 3/cidade, mais terreno e modificadores. Crescimento paga 30+15*(pop−1), exige saldo positivo, felicidade >=0, sem contenção ou ocupação; limite populacional existente (51). Reserva máxima duas vezes custo do próximo nível; três turnos de déficit sem reserva reduzem um nível, mínimo 1. Um tile melhorado ativo por habitante; prioriza alimento até subsistência e depois soma de rendimentos. Inativos não produzem, mas permanecem no mapa e na pontuação de infraestrutura. Felicidade = 3 − min(8,max(0,pop−4)) + infraestrutura/políticas − 2 se fome − 3 em ocupação + 5 durante festival (limitada −10 a +15); revolta <=−5. Praça Pública: custo 18, Cerâmica, +3; Templo +1; Bem-estar cívico +2. Festival 15 ouro, duração 8, intervalo 12; pode ser realizado em revolta. Contenção não impede fome. IA e humano compartilham regras. Valores experimentais.

### Decisão para 0.39.13 (implementada)

Estradas deixam de ser melhorias manuais de trabalhadores. Rotas locais surgem automaticamente entre cidades próximas próprias com caminho terrestre viável; rotas distantes usam caravanas designadas, com geração progressiva de estrada ao longo da rota e respeito a fronteiras. Preservar estradas existentes e esclarecer comércio recebido/originado. Não implementado na 0.39.7.

## Atividades e diário v0.39.8

Pendências continuam derivadas do estado, nunca obrigatórias. A abertura automática é opcional e inicialmente desligada. Avisos pessoais ficam registrados com data e leitura, sem série de pop-ups; mensagens de primeiro contato mantêm as saudações. A aba Crônicas reúne a história observável dos povos conhecidos (inclui notícias de pesquisa, fundações, diplomacia, mudanças de governo, religião e acontecimentos humanos). O diário não retroage a acontecimentos de saves antigos nem mostra coordenadas ocultas. Limites: mil avisos (prioriza os não lidos) e três mil acontecimentos de crônica. A conclusão de pesquisa informa capacidades tecnológicas habilitadas, não uma garantia de que toda cidade ou tile possa utilizá-las imediatamente.

## Interface de unidades v0.39.9

A camada visual não altera movimentos ou ordens: cinco estados próprios indicados por glifos e cores, PV independente e prioridade visual em pilhas para a selecionada. Rotas próprias ativas permanecem visíveis mesmo sem seleção, desde que os tiles tenham sido explorados sem lacuna. Tab somente muda a seleção e a câmera para outra unidade livre. Ficha contextual inferior, central e compacta mostra atributos e ações permitidas; desaparece sem seleção e devolve espaço ao mapa. Ações estrangeiras não são oferecidas. Atalhos e save das ordens seguem as regras existentes.

## Planejamento urbano v0.39.10

Fila de até cinco projetos por cidade. A ordem manual precede o governador; requisitos são conferidos ao enfileirar e novamente no início. Uma entrada bloqueada não é ignorada. A automação inicia em cidade ociosa e estável, no processamento urbano, sem produção extra ou transferência de excedente. Suspensão mantém o projeto ativo; pausa explícita de projeto preserva pontos e suspende automação. Governador é somente de produção, desligado por padrão, com escolha pela estratégia existente da IA. Não administra outros sistemas nem concede bônus. A troca de proprietário limpa fila e preferências.

## Visão urbana v0.39.11

Quatro portes visuais derivados de população e três grupos de arquitetura: Antiga; Medieval/Renascentista; Industrial/Contemporânea. A muralha só aparece se construída; estilos visuais não alteram resistência ou defesa. A visão urbana da v0.39.17 representa os tiles territoriais reais, seus terrenos, melhorias, estradas, rendimentos e espaços vazios. Inventários das cidades próprias listam edifícios e guarnição. A evolução mecânica de muralhas por tecnologia será avaliada na expansão histórica.

## Automação e modernização v0.39.12

Automação humana é por Trabalhador e opcional, alternada com A; usa prioridades econômicas e busca local da IA, com restrição adicional a território próprio explorado e raio de segurança 2 de ameaças visíveis. Sem rota persistente entre turnos; replaneja e verifica visão a cada passo. Nenhuma carga extra, bônus, estrada automática ou ação naval. Controle manual e dano recebido desativam automação. O jogador pode reassumir em qualquer momento fora do processamento de turno.

Guerreiro → Lanceiro após Metalurgia é a primeira modernização: 15 ouro, cidade própria estável, movimento disponível, sem embarque/carga; identidade da unidade, XP, nível, efeitos e fração de PV são preservados. Gasta o movimento, encerra rota/fortificação, não cria outra entidade. O Guerreiro segue treinável como alternativa barata. A IA usa o mesmo motor com 20 ouro de reserva após o custo; valores iniciais experimentais.

## Comércio terrestre v0.39.13

Ligações locais próprias independem de tecnologia e Mercado: distância de Chebyshev até 5 e caminho de até 7 passos em terra explorada, sem território estrangeiro. Rede em floresta de menor alcance, sem ciclos redundantes; +1 ouro por ligação ativa por turno. Cada elo cria estrada imediatamente. Caravanas exigem Comércio e Mercado na origem, custo 10 ouro, distância até 12 e caminho explorado de até 18 passos. Destino próprio distante ou estrangeiro com fronteiras abertas; respeitam também fronteiras de terceiros. Uma caravana por Mercado e nenhum par interno duplicado. Avançam dois passos/turno e constroem estrada nesses passos. Pagamentos após chegada, por 20 turnos (+3 origem e +1 destino, total +4 se doméstica). Estabilidade e passagem condicionam atividade; bloqueios temporários suspendem sem compensação de prazo, guerra ou fim do acordo com o parceiro e transferência de cidade encerram. Não são unidades atacáveis ou controláveis; sem comércio naval ou de estoque. As estradas permanecem e o bônus preexistente de conexão à capital continua, separado da receita da rota. Todos os valores são provisórios para campanha auditada.

## Identidade e circulação de religiões v0.39.14

Uma religião por civilização, nome editável único de 1–28 caracteres, com emblema definido pela crença (Sol, Forja, Estrela, Chama ou Laço) e cor do fundador. Identidade permanece após conquista. Pressão continua sendo pontos independentes de 0–100, sem interpretação demográfica; maior valor único a partir de 10 define predomínio e bônus. Cada fechamento usa um snapshot de predomínio anterior: proximidade até 5 tiles +2 por cidade, máximo +4 por crença; cidade sagrada +2; caravanas terrestres ativas +2 por crença e cidade, nos dois sentidos (máximo +2 mesmo com várias rotas), inclusive após chegada no fechamento de comércio. Religiões não predominantes perdem 1; cidades em revolta ou ocupação congelam sua pressão e não difundem. A chegada de influência não produz cascata no mesmo fechamento. Rotas locais não duplicam proximidade e rotas legadas abstratas não difundem. Difusão ativa permanece 20 Fé e +25/−10 até 8 tiles; o painel lista destinos próprios ou atualmente visíveis. Sem missionários físicos, filiação da população, guerras religiosas ou novo requisito de tecnologia. Valores provisórios.

## Cultura e fronteiras v0.39.15

Cultura separa patrimônio cumulativo e reserva local (limite 40). Taxa base 1 + população/3 arredondada para baixo (máx. 3) + Monumento 2 + Templo/Biblioteca/Praça Pública 1 cada + Festival 2. Monumento custa 14 produção, sem tecnologia ou manutenção. Cidade em revolta ou ocupação não produz nem irradia cultura. Reserva adquire no máximo um tile neutro contíguo por fechamento: custo 8 + 2 × distância de Chebyshev, alcance máximo 6. Bloqueados centros de cidade, territórios existentes, água profunda, acampamentos ativos e tiles com unidade estrangeira. Propostas simultâneas priorizam menor distância; disputa por mesmo tile usa força cultural atenuada, empate entre povos mantém neutralidade nesse fechamento, perdedores podem tentar outro local. A primeira fundação mantém território inicial e save antigo conserva todos os tiles. Lealdade não expande mais raio; continua responsável pela secessão existente. Não há transferência de tiles já controlados por pressão cultural. Força cultural = taxa + min(6, patrimônio/20 inteiro); pressão por fonte = max(0, força + 6 − 2 × distância), alcance 6 e teto agregado 60 por povo. Rival com vantagem de pelo menos 5/12 sobre pressão própria reduz Lealdade em 1/2 no turno seguinte, sem penalidade durante ocupação/revolta. Patrimônio pertence à cidade e permanece após transferência; reserva e snapshot de pressão zeram. Não há vitória cultural ou pontuação direta, para não contar duas vezes expansão e edifícios. Valores experimentais.

## Iniciativas diplomáticas da IA v0.39.16

CPU pode iniciar propostas ao humano conhecido e ativo no preparo do turno. Paz após mínimo de 5 turnos em desvantagem militar (<80% da força rival), déficit de tesouro ou duração de 15 turnos (20 para militaristas). Paz mantém fronteiras fechadas e cria trégua de 10 turnos. Fronteiras abertas com atitude do proponente ≥0 (comerciante −5, militarista +10), sem trégua vigente. Pedido de ajuda se tesouro do proponente <5, humano ≥25 e relação não hostil; custa 10 ouro, melhora atitude do proponente +15. Presente se tesouro da CPU ≥30 e atitude entre −10 e +29, sem trégua; transfere 10 ouro, +15 atitude do humano e +5 da CPU. Cidades-estado podem solicitar proteção/vassalagem pelos requisitos existentes; integração permanece iniciativa explícita do humano. Propostas não vinculam até aceitação; requisitos e tesouros revalidados, recusa sem penalidade adicional, falta transitória de ouro permite esperar. Prazo 5 turnos, máximo 3 pendentes e uma nova a cada turno, intervalo 12 por remetente. Prioridade paz, vínculos, comércio/ajuda e presente, desempate por tempo desde última proposta/UID. O humano pode ignorar e continuar jogando. Negociações CPU-CPU, declaração de guerra unilateral e regras de pactos preservadas. Valores provisórios.

### Era Medieval v0.41

Feudalismo, Teologia, Escolástica, Guildas, Bestas, Fortificações, Cavalaria Pesada, Navegação Medieval e Administração Real formam a segunda era. Cinco linhas de unidades recebem continuidade e obsolescência explícita; a Coca permanece costeira, reservando navegação oceânica à Era Renascentista. Edifícios medievais exigem seus predecessores Antigos. Muralha e Castelo somam bônus declarativos de resistência/defesa. Três governos medievais abrem três vagas de política. Os valores permanecem experimentais até a integração das cinco eras.

### Era Renascentista v0.42

Humanismo, Imprensa, Bancos, Cartografia, Astronomia, Pólvora, Balística, Engenharia Naval, Exércitos Permanentes e Estado Centralizado formam a terceira era. Cinco linhas militares e navais continuam as unidades medievais; conhecer a tecnologia da sucessora torna a anterior obsoleta, e a modernização direta soma os custos das etapas puladas. A Caravela é o primeiro navio oceânico e atravessa Água Profunda, mantendo pesca e transporte de duas unidades terrestres. Teatro, Tipografia, Banco, Observatório, Fortaleza e Doca exigem infraestrutura anterior; Fortaleza soma 60 de resistência e 8 de defesa urbana. Cinco políticas cobrem cultura, ciência, economia, exército e marinha. Monarquia absoluta, República cívica e Império mercantil abrem quatro vagas de política. Custos e bônus permanecem experimentais até a integração das eras Industrial e Contemporânea.

### Era Industrial v0.43

Iluminismo, Máquina a Vapor, Industrialização, Ferrovias, Eletricidade, Medicina Moderna, Nacionalismo, Artilharia Industrial, Produção em Massa e Blindagem Naval formam a quarta era. As cinco linhas de unidades chegam a Fuzileiro, Metralhadora, Cavalaria Moderna, Artilharia e Encouraçado; este preserva navegação oceânica, pesca e transporte, com alcance naval 2. Ópera, Fábrica, Bolsa de Valores, Usina Elétrica, Hospital e Estaleiro exigem seus predecessores históricos. Ferrovias são representadas por +1 produção e +1 ouro por cidade como infraestrutura nacional abstrata: não criam trilhos no mapa nesta versão. Cinco políticas cobrem imprensa, capital, trabalho, mobilização e poder naval. Monarquia constitucional, República industrial e Estado nacional abrem cinco vagas. Custos e bônus permanecem experimentais até a integração da Era Contemporânea.

### Era Contemporânea v0.44

Combustão, Aviação, Comunicações de Massa, Computação, Medicina Avançada, Energia Nuclear, Guerra Moderna, Operações Especiais, Foguetes e Globalização formam a quinta e última era. As linhas militares terminam em Infantaria Mecanizada, Forças Especiais, Tanque e Artilharia de Foguetes; a linha naval termina no Cruzador, com navegação oceânica, pesca, transporte de duas unidades e alcance 3. Aviação é representada por infraestrutura aeroportuária e não introduz domínio aéreo nesta versão. Aeroporto, Centro de Mídia, Centro de Pesquisa, Hospital Moderno, Usina Nuclear e Centro Financeiro exigem seus predecessores. Cinco políticas cobrem bem-estar, economia, digitalização, indústria militar e defesa. Democracia liberal, Estado social e Tecnocracia abrem seis vagas. A progressão histórica está completa, mas custos e bônus ainda serão auditados na integração v0.45.

### Recursos estratégicos e diplomacia v0.45

Cavalos, Ferro, Carvão, Petróleo e Urânio são variantes raras do terreno. Cada recurso só fica visível após sua tecnologia de revelação e produz um item por turno quando está dentro do território de uma cidade e possui a melhoria exigida; fontes sobrepostas entre cidades contam uma vez. Os itens ficam no estoque global da civilização, acumulam sem limite e sobrevivem à perda posterior da fonte. Nesta etapa eles concedem o bônus local maior do tile e funcionam como bens diplomáticos; consumo por unidades fica reservado ao balanceamento posterior.

Trocas são transações atômicas e podem combinar ouro, tecnologias, mapas conhecidos e quantidades de recursos. O receptor precisa cumprir os pré-requisitos da tecnologia. Compartilhar mapa copia apenas os tiles explorados antes da operação, nunca a visão atual do parceiro. A interface inicial oferece troca recíproca de mapas com relação cordial (+10 dos dois lados), a tecnologia transferível de menor custo por 20 ouro e uma unidade de recurso disponível por 10 ouro; vendas exigem relação não hostil. Esses preços são provisórios e não constituem ainda um mercado dinâmico.

Acampamentos bárbaros podem ressurgir no máximo um por verificação, a cada oito turnos, apenas enquanto todas as civilizações ativas estão na Era Antiga. O local deve ser terrestre, neutro, desocupado, fora da visão civilizada e distante pelo menos cinco tiles de qualquer cidade. A densidade, a dificuldade e o tamanho do mapa limitam a quantidade simultânea. Depois que alguma civilização avança de era, não há novos acampamentos; os existentes permanecem.

### Agendas e dificuldade da IA v0.46

Cada civilização combina uma agenda coletiva permanente com a agenda de seu líder. Romanos valorizam ordem imperial; Egípcios, legado monumental; Gregos, primazia científica e cultural; Persas, expansão administrada; Fenícios, comércio marítimo; Celtas, autonomia dos clãs. O perfil do líder acrescenta uma inclinação militarista, construtora, expansionista, comerciante, erudita ou espiritual. Agendas são públicas também para líderes humanos, mas só servem como critério automático para a CPU. Não acrescentam bônus numéricos ao império.

A dificuldade mede a qualidade da decisão, não a quantidade de recursos. A CPU recebe a lista de ações válidas já limitada pelo próprio mapa explorado, tecnologias, tesouro e regras. No Fácil, pode omitir decisões não críticas e escolher entre alternativas inferiores; no Padrão, aproveita a maioria das oportunidades, normalmente escolhe a melhor e ocasionalmente a segunda; no Difícil, seleciona sempre a alternativa mais bem pontuada. Pesquisa e necessidades críticas continuam recebendo uma decisão em todos os níveis, embora Fácil e Padrão possam escolher uma alternativa menos eficiente. O mecanismo vale para pesquisa, produção, políticas, governos, ações militares/exploratórias, propostas e guerra. Não há visão do mapa oculto, desconto, produção extra ou modificação de combate para civilizações CPU. A força e frequência dos bárbaros continuam sendo uma configuração separada de desafio.

### Mapa e minimapa v0.47

O minimapa deriva do conhecimento explorado do jogador humano, não do estado completo do mundo. Tiles nunca vistos ficam ocultos; os já vistos permanecem registrados e os atualmente visíveis usam cores mais claras. Cidades estrangeiras só aparecem enquanto estão na visão atual, evitando revelar conquista ou destruição ocorrida sob a neblina. Unidades próprias e o retângulo aproximado da câmera completam a navegação; clicar reposiciona a câmera, sem explorar nada. Como mapas diplomáticos atualizam os tiles explorados, sua informação territorial surge automaticamente no minimapa.

Fronteiras usam apenas arestas externas do território conhecido: sombra escura e linha na cor do proprietário, com as duas cores recuadas nas divisas rivais. O hover do mapa nomeia as camadas que cruzam o tile e explicita sua convenção cromática: rios azuis, estradas marrons, ligações locais verdes, caravanas laranja, rotas suspensas cinza e trajetos de unidades amarelo/ciano. Rotas recebidas continuam limitadas à visão atual. Pequenos traços procedurais de água, deserto, grama, montanha e neve complementam o atlas sem alterar terreno, rendimento ou regra de movimento.

### Conselheiros v0.48

O Conselho possui seis áreas permanentes: Administração, Economia, Ciência, Militar, Diplomacia e Cultura e Fé. Cada personagem consulta somente o estado atual e o conhecimento legítimo do jogador humano para produzir orientações ordenadas por prioridade. Conselheiros não alteram rendimentos, não executam ações, não antecipam o mapa oculto e não conhecem decisões internas das civilizações rivais.

Na criação da partida, o jogador escolhe se as dicas automáticas ficam ligadas; o padrão é ligado. A mesma preferência pode ser alternada no Conselho e persiste no save. No início de um turno, o painel abre somente se existir ao menos uma orientação com prioridade 70 ou superior e destaca a área mais urgente. Desativar a abertura automática nunca oculta o Conselho nem suas seis consultas manuais. Retratos e símbolos são desenhados proceduralmente em Pygame e não constituem novos assets externos.

### Apresentação e áudio v0.50

A abertura separa Jogo simples, Jogo personalizado e Carregar partida. O modo simples aplica a configuração equilibrada padrão — mapa 36 × 36, três rivais, dificuldade Padrão e limite de 100 turnos — sem criar regras exclusivas. O personalizado usa o mesmo motor e expõe todas as escolhas existentes.

Paisagem, retrato e emblemas finais são vetoriais e procedurais. Música e efeitos também são sintetizados em tempo de execução com ondas, acordes e envelopes próprios; não há samples, músicas ou imagens externas novas. O áudio é apenas apresentação: não comunica informação secreta nem altera o tempo ou o resultado das ações. Indisponibilidade do mixer degrada silenciosamente para jogo sem som.

### Mundo cilíndrico v0.50.1

O mapa é limitado ao norte e ao sul, mas conecta as bordas leste e oeste. Coordenadas horizontais que atravessam a borda são normalizadas para a coluna oposta; distâncias usam o menor percurso horizontal. A regra vale para movimento e busca de caminhos, visão, combate e cerco, ocupação territorial, posicionamento da IA e dos bárbaros, comércio, influência cultural e difusão religiosa.

Estradas, rotas e fluxos que cruzam a emenda são desenhados como segmentos curtos nas duas bordas, nunca como uma diagonal sobre todo o mapa. O minimapa continua representando o mundo como uma faixa retangular e respeita a exploração individual. Não existe passagem norte–sul nem conexão entre os polos. O formato de save permanece 4 porque todas as posições armazenadas continuam canônicas dentro da largura do mapa.

### Acabamento de mundo e apresentação v0.50.2

Floresta é uma cobertura natural independente do terreno: ocorre em agrupamentos sobre Grama e Neve, preserva movimento e compatibilidade territorial e acrescenta +1 Produção ao rendimento básico. A densidade escolhida no início seleciona aproximadamente 10%, 20% ou 32% dos tiles elegíveis, com gerador próprio derivado da seed para não alterar as demais camadas aleatórias. Saves anteriores permanecem sem florestas retroativas; partidas novas persistem a camada explicitamente.

A grade urbana continua representando coordenadas e rendimentos reais. O tile central passa a conter a miniatura procedural da cidade, cujo porte, estilo histórico, telhados, bandeira e defesas derivam de população, era, civilização, capital e construções. Tiles vizinhos distinguem visualmente água, montanha, deserto, neve, floresta, recursos, melhorias e estradas.

O menu e as cinco eras possuem temas harmônicos procedurais diferentes. A troca ocorre no fechamento do turno em que a era do jogador muda, sem interromper regras ou salvar estado de áudio. Conselhos de prioridade alta recebem identificador estável; a exibição automática marca o conselho mostrado como lido, e a ação manual permite fazer o mesmo com qualquer orientação. O histórico persiste no save e afeta apenas a abertura automática.

### Escala e interface v0.50.3

O jogo oferece dez civilizações completas em identidade declarativa: seis líderes por povo, nomes urbanos, saudações, paleta visual e agenda coletiva. O conteúdo tecnológico e militar continua compartilhado nesta Alpha. A capacidade cresce com a área do mapa: 36×36 comporta até três rivais; 72×72, cinco; 144×144, sete; 288×288, nove. O mesmo limite é aplicado pela interface, pelo motor e pelo simulador. Pontos iniciais são gerados em grade proporcional às dimensões e todos os povos recebem sua unidade fundadora.

A geração permanece síncrona, mas uma tela de loading é renderizada e entregue ao sistema operacional antes do trabalho pesado. Com unidade selecionada, a ficha ocupa o lado esquerdo do rodapé e o minimapa o lado direito; sem seleção, o minimapa retorna ao mapa. Agendas só são atribuídas a civilizações: cidades-estado são apresentadas como independentes e bárbaros como clãs.

A trilha usa o canal reservado 0, enquanto efeitos utilizam o conjunto de canais não reservados. Volume da forma de onda e volume do canal são calibrados separadamente. A pendência “inimigo próximo” possui contexto formado pela unidade própria e pelo conjunto de hostis próximos; abrir Atividades marca esse contexto como visto. Ele é descartado quando a ameaça cessa, permitindo novo aviso apenas se a situação reaparecer.

### Orientação e trilha v0.50.4

O minimapa é uma referência espacial permanente no canto inferior direito, independentemente da seleção de unidades. A música procedural evita uma única textura genérica: cada era combina escala, andamento, baixo e percussão coerentes com sua atmosfera, sem reutilizar gravações externas.

### Trilha renderizada v0.50.5

A trilha principal passa a ser formada por seis composições OGG originais e determinísticas, renderizadas offline. Menu, Antiguidade, Medieval, Renascimento, Industrial e Contemporânea diferem em andamento, instrumentação sintetizada, desenho melódico e padrão rítmico. O motor mantém transição automática por era, repetição contínua e a composição procedural em tempo real como contingência, nunca como primeira escolha quando os arquivos estão disponíveis.

### Variação e controle v0.50.6

Cada composição possui seis movimentos de quatro compassos: introdução esparsa, exposição do tema, variação harmônica com dedilhado, respiro grave, clímax com contramelodia e reprise transformada. As camadas entram e saem para evitar a repetição contínua do mesmo motivo. Registros com autoabertura podem ser dispensados pelo restante do turno; pendências persistentes voltam somente na preparação do turno seguinte. O minimapa deixa de ter título externo, preservando espaço no rodapé.

### Ritmo histórico v0.51.0

Dificuldade define a qualidade decisória da IA; ritmo define separadamente o custo da pesquisa. Rápido se aproxima dos custos originais, Padrão aplica multiplicadores de 1,7 a 2,5 ao longo das eras e Épico, de 2,5 a 3,7. A progressão exige 65% do catálogo da era corrente antes de iniciar a seguinte. O calendário avança por faixas e nunca permanece anterior ao marco da era conquistada: Medieval 500, Renascentista 1400, Industrial 1750 e Contemporânea 1945.

Em novas partidas, o humano começa no centro e os adversários em um anel cuja distância cresce com a quantidade de civilizações, não com toda a extensão do mapa. Isso mantém espaço exterior para expansão, bárbaros e cidades-estado sem adiar o primeiro contato por dezenas de turnos. Batedores revelam raio 3; outras unidades preservam raio 2.

### Panorama urbano geográfico v0.51.1

A Visão urbana projeta dados do mapa real: território e primeiro anel explorado, terrenos, coberturas, recursos, melhorias, estradas e rotas. Estradas são ligadas apenas aos tiles vizinhos que realmente contêm estrada; rotas utilizam os pontos anterior e seguinte do caminho comercial. Tropas próprias sempre aparecem, enquanto estrangeiras dependem da visibilidade atual. O núcleo urbano agrega miniatura arquitetônica e ícones dos edifícios concluídos; futuras construções com tag de maravilha são destacadas sem exigir outra alteração da interface. O hover é explicativo e a projeção permanece estritamente de leitura, sem novos campos de save.


## 0.65.0 — Doutrinas, relações e objetivos

As preferências de povo e líder têm efeitos nas **decisões** da CPU. Pesquisa, produção, governo, políticas, expansão, comércio e seleção de alvos seguem a afinidade estratégica; dificuldade continua separada dos rendimentos. Exércitos precisam responder a ameaças reais, usar alvos visíveis e preservar reservas de recursos. A decisão de guerra usa relação, proximidade, força, personalidade, alianças e trégua. A paz depende da duração e do contexto militar.

Alianças defensivas exigem paz, fronteiras abertas, confiança mútua +30 e consentimento do humano quando receptor. Ataques de terceiros ativam defesa somente dos aliados diretos, sem cascata; compromissos incompatíveis podem romper o pacto. As relações exibem motivos contextuais. Na negociação, cada parte combina ouro, mapa, tecnologia e recurso estratégico; pré-requisitos e capacidade de estoque são verificados antes de qualquer transferências. IA explora oportunidades de troca, mantendo reserva de ouro.

As instituições alteram custos administrativos e de treinamento, alcance/duração e ouro do comércio, fé e difusão religiosa, cultura propagada por caravanas. A cultura internacional e a concorrência religiosa levam em conta influência efetiva, não só existência de edifícios. Recursos estratégicos ocultos só acrescentam bônus após descoberta.

**Condições de vitória** (todos os caminhos opcionais exigem estabilidade por cinco fechamentos, e aplicam as mesmas condições ao humano e à CPU):

- Científica: Contemporânea, 90% do catálogo pesquisado, Centro de Pesquisa.
- Cultural: Renascentista, patrimônio e produção cultural média, influência suficiente em pelo menos 60% das cidades rivais.
- Religiosa: Renascentista, religião fundada, dois terços das cidades e maioria em dois terços dos rivais.
- Econômica: Industrial, múltiplas caravanas estrangeiras e parceiros, renda externa, tesouro e saldo líquido positivo.
- Diplomática: Industrial, paz, alianças e confiança mútua com dois terços ou mais dos rivais, proteção de cidades-estado e parceiros comerciais.

O modo Clássico conserva domínio e pontos; esses dois permanecem como caminhos de encerramento nos demais modos. Todos os valores são sujeitos à homologação da campanha. A representação de aviação e energia permanece abstrata; não há nova linha aérea ou armamentos nucleares neste deploy.
