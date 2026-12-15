# Auditoria geral de conteúdo — base da v0.40

Data de referência: 15/12/2026. Estado auditado: v0.39.17 homologada.

> Decisão posterior incorporada à v0.40: a progressão foi compactada de oito para cinco eras — Antiga, Medieval, Renascentista, Industrial e Contemporânea. A Era Clássica foi absorvida pela Antiga; Moderna, Atômica e Informação foram reunidas na Contemporânea.

## Diagnóstico executivo

O TLC-CIV já possui o ciclo sistêmico necessário para sustentar uma partida: fundação e gestão urbana, pesquisa, produção, exploração, combate e conquista, diplomacia, comércio, religião, cultura, governos, políticas, cidades-estado, pontuação, vitória/derrota e persistência. A lacuna principal já não é de sistemas, mas de progressão e variedade.

As oito eras existem no motor, porém o catálogo contém 11 tecnologias: 10 Antigas e apenas Organização Cívica na Era Clássica. Todas as oito unidades e todas as oito construções são Antigas. Não existe conteúdo Medieval, Renascentista, Industrial, Moderno, Atômico ou da Informação. Na terceira campanha experimental, todas as tecnologias foram concluídas por volta do turno 50; a segunda metade da partida deixou de oferecer progressão científica.

A expansão não deve começar apenas acrescentando itens. A produção da IA e as preferências dos líderes ainda citam nomes específicos do catálogo antigo. Conteúdo novo ficaria disponível ao humano, mas poderia ser pouco ou nada usado pela IA. A v0.40 deve primeiro tornar essas escolhas orientadas por tags, funções, era e obsolescência.

## Inventário atual

| Categoria | Quantidade | Distribuição e observação |
| --- | ---: | --- |
| Eras declaradas | 8 | Antiga até Informação |
| Tecnologias | 11 | 10 Antigas; 1 Clássica; 6 eras vazias |
| Custo científico total | 106 | 88 Antiga; 18 Clássica |
| Unidades | 8 | 7 treináveis e 1 bárbara; todas Antigas |
| Construções | 8 | Todas Antigas |
| Melhorias | 4 | Fazenda, Pasto, Mina e Barco de Pesca |
| Políticas | 7 | Todas ligadas a tecnologias Antigas |
| Governos | 4 | Tribal e três alternativas liberadas no mesmo patamar Clássico |
| Civilizações | 6 | Identidade nominal e visual; sem bônus ou conteúdo exclusivo próprio |
| Perfis de líderes | 6 | Bônus funcionais, mas genéricos e distribuídos entre todos os povos |
| Crenças | 5 | Uma escolha econômica simples por religião; sem evolução posterior |
| Condições de vitória | 2 | Domínio e pontuação por limite de turnos |

## Árvore tecnológica e ritmo

O núcleo Antigo é funcional e possui três linhas reconhecíveis: expansão/economia, religião/conhecimento e guerra/exploração. Entretanto, Organização Cívica exige somente Escrita e Navegação. É possível chegar à Era Clássica sem Reconhecimento, Cerâmica, Arco e Flecha, Metalurgia ou Comércio. Isso não é necessariamente um erro, mas exige que a futura árvore tenha caminhos alternativos intencionais e convergências claras.

Agricultura não desbloqueia Fazenda: a melhoria já está disponível desde o início. A tecnologia concede bônus global e política, portanto não está vazia mecanicamente, mas a associação temática é pouco intuitiva. Pasto e Fazenda têm o mesmo bônus básico e os mesmos terrenos; a Fazenda ganha sinergias com rio, Solo Fértil e Oásis, enquanto o Pasto não possui recurso ou função própria. Na prática, Pasto é conteúdo redundante ou incompleto.

Não há tecnologias sem efeito, considerando políticas e governos indiretos. Mesmo assim, a árvore termina abruptamente após Organização Cívica. O custo total de 106 pontos é pequeno para uma campanha de 100 turnos e confirma o resultado observado na campanha manual.

## Unidades e guerra

Os papéis atuais são suficientes para provar o sistema: Colono, Trabalhador, Batedor, Guerreiro, Lanceiro, Arqueiro e Galé. Faltam linhas evolutivas. Somente Guerreiro pode ser modernizado, tornando-se Lanceiro; os demais permanecem iguais até o encerramento da partida.

Não existem cavalaria, unidade de cerco produzível, infantaria de eras posteriores, artilharia, navios oceânicos, submarinos ou aviação. A Galé é simultaneamente embarcação militar, transporte e executora de pesca, mas não atravessa mar profundo. Assim, a progressão naval para após Navegação.

A modernização já é transacional e preserva identidade, experiência e vida proporcional. O motor suporta cadeias maiores, mas o conteúdo ainda não as utiliza. As futuras linhas devem evitar que cada era simplesmente acrescente unidades sem retirar relevância das anteriores.

## Cidades, edifícios e melhorias

O conjunto Antigo cobre alimento, produção, ciência, ouro, fé, felicidade, cultura e defesa. Depois disso, nenhuma cidade recebe novas decisões de infraestrutura. Uma cidade que construiu os oito edifícios concluiu todo o desenvolvimento edilício disponível.

Não há especializações urbanas, edifícios por cadeia, maravilhas ou projetos de fim de jogo. A fila e a preservação de progresso já suportam um catálogo maior, mas a IA seleciona edifícios por uma lista fixa de nomes. O sistema de arte urbana possui representação específica para os edifícios atuais e fallback vetorial genérico para novos edifícios.

As quatro melhorias territoriais não evoluem. Não há serraria, entreposto comercial territorial, irrigação avançada, ferrovia ou exploração própria de recursos de luxo/estratégicos. Os recursos de terreno atuais são variantes locais simples e não formam estoques estratégicos.

## Governo, políticas, cultura e religião

As sete políticas cobrem os recursos básicos e força militar, mas não há políticas novas depois da Era Antiga. Monarquia, Oligarquia e República surgem juntas a partir de Organização Cívica e continuam sendo as únicas alternativas durante todo o restante da história. Não existe motivo de conteúdo para rever o governo após essa escolha.

Cultura já expande fronteiras e produz pressão, porém seu conteúdo visível se resume principalmente ao Monumento, contribuições secundárias de alguns edifícios e Festival. Não há políticas culturais posteriores, edifícios especializados, patrimônio ou projetos que criem uma trajetória cultural distinta.

Religião funciona, espalha-se e interage com caravanas, mas permanece no estágio de fundação: cinco crenças de bônus econômico, Templo, difusão passiva/ativa e nenhuma evolução por era. Isso é suficiente para o núcleo, mas ainda não sustenta uma estratégia religiosa de longa duração.

Para 0.40–0.45, cultura e religião devem receber conteúdo que utilize os sistemas existentes. Novos subsistemas complexos, como unidades religiosas completas ou vitória religiosa separada, não são necessários para completar primeiro a progressão histórica.

## Economia, comércio e diplomacia

Mercado e Comércio habilitam caravanas, mas não há evolução para porto comercial, banco, companhia, ferrovia ou logística moderna. Ouro possui gastos em caravanas, festivais, pesca, presentes e modernização; toda manutenção catalogada de unidades, edifícios e melhorias está zerada. O tesouro pode acumular muito na segunda metade da campanha, como ocorreu na terceira campanha experimental.

Esse acúmulo não deve ser corrigido isoladamente antes do novo conteúdo. Unidades avançadas, modernizações, edifícios e ações de eras posteriores criarão novos usos para ouro. Depois disso, a economia poderá ser balanceada com dados de campanha.

A diplomacia possui relações, fronteiras, presentes, guerra, paz, propostas da IA e vínculos com cidades-estado. A lacuna é de conteúdo contextual: tecnologias, governos e eras posteriores quase não modificam as opções diplomáticas. Não é necessário criar outro painel; é preciso dar consequências aos conteúdos novos.

## Civilizações e líderes

As seis civilizações ainda são mecanicamente neutras: `unidade_especial`, `construcao_especial`, modificadores e desbloqueios estão vazios. A diferença mecânica vem dos líderes, por meio de seis perfis genéricos rotacionados entre os povos. Isso gera variação de campanha, mas não identidade civilizacional.

A identidade das civilizações deve vir depois de existir uma base histórica comum nas eras. Caso contrário, unidades e edifícios exclusivos serão definidos contra um catálogo ainda instável. A prioridade correta é: progressão comum, uso pela IA, e então substituições/exclusividades por civilização.

## Riscos técnicos da expansão

1. **IA de produção fixa:** `ai_strategy.py` oferece explicitamente Guerreiro, Lanceiro, Arqueiro e os oito edifícios atuais. Precisa escolher por função, força relativa, era, tags e necessidade.
2. **Preferências fixas de líderes:** `leaders.py` referencia tecnologias e itens Antigos pelo nome. Deve aceitar preferências por tags, mantendo exceções nominais apenas quando necessárias.
3. **Arte de unidades:** itens sem entrada no atlas não recebem sprite. A expansão precisa de arte vetorial/procedural ou aliases deliberados, nunca ícones invisíveis.
4. **Obsolescência quase vazia:** o motor existe, mas nenhum item é efetivamente ocultado por substituição. Cadeias novas devem declarar modernização e obsolescência de modo consistente.
5. **Árvore muito larga:** o layout é dinâmico, mas dezenas de tecnologias e arestas longas exigirão validação visual e talvez agrupamento por era.
6. **Documentação histórica desatualizada:** alguns trechos do GAME_DESIGN ainda descrevem estados anteriores de sistemas já implementados. Deve ser consolidado durante a expansão, sem confundi-lo com regra vigente.
7. **Auditoria gráfica indisponível neste ambiente:** a suíte lógica passa, mas Pygame não está instalado aqui. A simulação automatizada e 14 testes gráficos não puderam ser executados nesta auditoria; a terceira campanha manual permanece a principal evidência de ritmo.

## Critérios mínimos por era

Cada era nova deve entregar um pequeno conjunto coerente, não apenas tecnologias decorativas:

- ao menos três caminhos tecnológicos conectados: sociedade/economia, ciência/infraestrutura e guerra/exploração;
- pelo menos uma evolução militar terrestre e uma decisão econômica ou urbana relevante;
- conteúdo naval nas eras em que a navegação muda de alcance;
- pelo menos uma política nova e, quando historicamente adequado, um novo governo ou evolução governamental;
- um uso claro para ouro e uma escolha que altere prioridades de produção;
- IA capaz de pesquisar, produzir, modernizar e empregar o conteúdo;
- descrição, desbloqueio, arte legível, persistência e testes.

Não é necessário que todas as eras tenham o mesmo número de itens. É preferível uma era com quatro decisões significativas a uma era com dez tecnologias sem consequência.

## Sequência recomendada para 0.40–0.45

### 0.40 — infraestrutura de conteúdo e Era Antiga ampliada

Generalizar decisões da IA, preferências de líderes, cadeias de modernização/obsolescência e representação visual. Em seguida, ampliar a Era Antiga, que absorve o conteúdo Clássico, como prova do novo modelo.

### 0.41 — Era Medieval

Introduzir arqueiros evoluídos, fortificações e novas formas de governo, cultura, religião e comércio usando os sistemas existentes.

### 0.42 — Era Renascentista

Introduzir navegação oceânica, imprensa, pólvora, bancos e expansão comercial.

### 0.43 — Era Industrial

Industrialização urbana, ferrovia/logística, infantaria, artilharia e navios modernos.

### 0.44 — Era Contemporânea

Completar a árvore com aviação, blindados, energia avançada, comunicações, computação e projetos finais.

### 0.45 — identidade, integração e ritmo do conteúdo

Conceder identidade própria às civilizações e auditar uso real pela IA, frequência dos itens, duração das eras, tesouro, modernizações e variedade de estratégias.

## Decisão imediata recomendada

A primeira implementação da 0.40 generaliza a IA e o pipeline visual e amplia uma Era Antiga jogável. Depois que esse modelo estiver homologado, ele poderá ser replicado nas quatro eras posteriores com risco muito menor.
