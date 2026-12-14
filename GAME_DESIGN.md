# Game design — estado e direção

## Núcleo atual

Mapa procedural em grade com seed, terrenos, rios e recursos; exploração com fog of war; fundação e crescimento de cidades, território, estradas, melhorias, produção, transporte marítimo, cidades-Estado e bárbaros. O jogador tem ouro, ciência e fé globais; alimento, produção, felicidade e lealdade são locais à cidade. O calendário começa em 4000 a.C. A IA atual é limitada.

O catálogo contém Romanos, Egípcios, Gregos, Persas, Fenícios e Celtas; não há bônus exclusivos efetivos. Unidades iniciais: Colono, Guerreiro, Trabalhador e Galé. Construções iniciais: Templo e Muralha. A árvore tecnológica contém somente Conhecimento Inicial; a pesquisa e os desbloqueios ainda precisam ser integrados ao turno.

## Direção da Alpha

Explorar, expandir, desenvolver cidades, pesquisar, negociar, guerrear e terminar a partida. O jogo prevê oito eras (Antiga, Clássica, Medieval, Renascimento, Industrial, Moderna, Atômica e Informação). Validar inicialmente uma partida curta em uma era, com vitória por conquista ou pontuação e limite de turnos configurável.

## Decisões a especificar antes de implementar

Economia: consumo e manutenção, déficit, produção bloqueada, revoltas, ciência acumulada versus investida e ordem dos efeitos. Pesquisa: custo, pré-requisitos, avanço de era, transferência de excedente, desbloqueio e obsolescência. Guerra: dano, captura, eliminação, fronteiras e paz. Comércio: elegibilidade, rotas, rendimento e interrupção. Pontuação e condições de fim: critérios e desempates.

## Interface

Legibilidade primeiro: textos sem sobreposição, contraste, cores e ícones consistentes, informações de estado e motivos de ações bloqueadas. Estética vetorial simples; preferir SVG como fonte e PNG transparente para sprites. Carregar assets uma vez e reutilizar. Não modificar regras em uma alteração visual.
