# Changelog

## 1.0.1 — abertura TLC Software

- Identidade oficial do estúdio na abertura: logotipo original, “presents...” e título do jogo antes do menu. Pode pular por tecla ou clique.
- Mecânicas, músicas, efeitos, preferências e saves da 1.0.0 preservados.

## 1.0.0 — lançamento estável

- Onze composições originais com 4–6 movimentos, andamentos e arranjos distintos: menu, cinco eras, diplomacia, cidades, guerra, vitória e derrota.
- Banco de 23 efeitos sonoros originais, incluindo arco, corpo a corpo, armas de fogo, cerco e combate naval. Áudio de combate restrito a confrontos que envolvem o jogador.
- Transições de 1,6 s, decodificação assíncrona e mudança de contexto com atraso de 4,5 s para evitar reiniciar temas em consultas breves.
- Distribuição Windows 10/11 x64 com Inno Setup, teste de execução empacotada, instalação e desinstalação, publicação de release.
- Escopo de regras e schema de saves preservados após homologação da 0.90. Nome TLC-CIV mantido.

## 0.90.0 — Release candidate: Deploy 2

- Identidade visual centralizada, símbolo original do mundo e panorama histórico vetorial, menu inicial com seleção por teclado, ajuda direta, carregamento e encerramento ilustrados. Nome provisório mantido até decisão final.
- Guia interativo com sete etapas acompanhando a campanha; enciclopédia pesquisável com 193 fichas de tecnologias, unidades, construções, melhorias, governos, políticas, povos, crenças e recursos; referência de atalhos.
- Preferências persistentes para áudio geral, volume independente de música e efeitos, redução de flashes, alto contraste das fronteiras e abertura do guia.
- Novo tema original instrumental de menu (80 s em OGG); cinco temas de era preservados; crossfade, cache limitado e sons de pesquisa, mudança de era e acordos.
- Efeitos de floresta e batalha refinados; descarte de fronteiras e trechos de infraestrutura fora da área visível.
- Saves escritos atomicamente, mensagens legíveis de falha de carregamento, launcher Windows e script de empacotamento portátil via PyInstaller.
- Escopo de mecânicas congelado para a homologação final da 1.0.

## 0.65.0 Alpha — Deploy 1: profundidade estratégica

- Doutrinas combinam povo e líder; direcionam pesquisas, produção, instituições, expansão, defesa, ofensivas e comércio. Dificuldade continua baseada em decisões, sem alterar rendimentos da IA.
- Relações evoluem com comércio, fronteiras, religião, ambição, força e guerras; alianças defensivas explícitas e intervenções diretas, sem cascata de guerras.
- Negociação bilateral de ouro, mapas, tecnologias e insumos; preço contextual, requisitos, estoques e intervalo de cinco turnos; IA negocia entre si.
- Instituições afetam custos, alcance comercial, produção e influência; caravanas internacionais transportam prestígio e religiões disputam adeptos.
- Cinco vitórias adicionais (científica, cultural, religiosa, econômica e diplomática), disponíveis de forma seletiva ou simultânea. Metas visíveis na classificação, mantidas por cinco turnos consecutivos. Domínio e pontuação permanecem; saves antigos preservam modo clássico.
- Recursos estratégicos ocultos não revelam nome nem concedem bônus de melhorias antes da tecnologia.
- O equilíbrio dos objetivos e coeficientes permanece sujeito à campanha humana de homologação.

## 0.52.0 Alpha — economia, expansão e pontuação

- Colonos custam +25% da produção-base por cidade existente acima de duas, arredondado para cima. Projetos em andamento mantêm o custo contratado.
- Administração custa 1/3/6/10 ouro por turno com 3/4/5/6 cidades; a cada quatro melhorias excedentes à população de uma cidade, mais 1 ouro/turno. Mesmas regras para humano e IA.
- IA, governador e automação de trabalhadores preferem até população + 1 melhorias por cidade, com uma reserva extra para nova fonte estratégica. Controle manual permanece livre.
- Recursos estratégicos só são extraídos por melhorias efetivamente trabalhadas em cidades estáveis, com tecnologia correspondente. Capacidade por tipo: 8 + 2 por cidade. Estoques de saves anteriores não são cortados, apenas deixam de crescer enquanto acima do limite.
- Unidades especializadas consomem Ferro, Cavalos, Carvão e/ou Petróleo ao terminar produção ou modernização; há opções militares sem insumos raros. Projetos sem estoque aguardam, sem perder progresso. A IA considera os insumos comprometidos em outras cidades.
- Economia informa estoques, capacidade e potencial de extração; diplomacia verifica o saldo líquido antes de efetivar trocas. O painel de Status Geral discrimina os novos custos.
- Classificação valoriza tecnologia e comércio relativamente mais: 12/cidade, 8/habitante, 1/três tiles, 10/tecnologia, 3/edifício, 2/melhoria trabalhada, 4/rota e 5/cidade seguidora. Tesouro limitado a 20 pontos (1/25 ouro); força militar mantém o limite de 40.
- Expansões culturais, obras automatizadas e chegadas de deslocamentos são agrupadas por turno em Registros, preservando detalhes. Combate, produção e outros eventos importantes continuam individuais.
- Saves existentes seguem compatíveis; o resultado final de partidas já encerradas não é recalculado. Regras e coeficientes devem ser homologados em campanha humana.


## 0.51.2 Alpha — decisões, contexto e feedback

- Conselheiros agora apresentam no máximo uma orientação automática por turno, alternam áreas, explicam conceitos e só reiteram recomendações ainda pertinentes depois de um intervalo.
- Agendas civilizacionais pesam nas escolhas produtivas da IA em todas as dificuldades; a diplomacia explica agendas e mostra a tendência observada do jogador.
- Governos e crenças ganharam identidades mecânicas mais profundas, com custos, alcance e forças de difusão diferentes.
- Trocas de tecnologia e recursos mostram os dois lados e têm exigências ajustadas pela relação e pelo balanço de poder.
- Líderes refletem postura feliz, neutra ou hostil; o painel de unidade centraliza a seleção e pisca brevemente a cada troca.
- Produções concluídas recebem aviso próprio, som e explicação; recursos especiais estão destacados e continuam ocultos até a tecnologia apropriada.
- Acampamentos podem render ouro, ciência, mapa ou nada. Combates, capturas e modernizações ganharam sons próprios e animação visual breve.
- Arqueiros permanecem validados com alcance de dois tiles.

## 0.51.1 Alpha — panorama urbano geográfico

- Visão urbana ampliada para representar o território da cidade e o anel vizinho já explorado, sem furar o fog of war.
- Terrenos, florestas, recursos e Fazenda, Mina, Pastagem e Barco de Pesca recebem leitura vetorial direta em cada tile.
- Estradas marrons seguem as conexões reais entre tiles; rotas locais verdes e caravanas douradas acompanham seu caminho e situação.
- O centro combina arquitetura, porte, muralhas e até oito edifícios concluídos; construções marcadas como maravilha recebem destaque automático quando esse conteúdo existir.
- Tropas próprias, estrangeiras e inimigas visíveis aparecem no centro e nos tiles vizinhos, com civilização, PV e fortificação detalhados no hover.
- Tooltip por tile reúne coordenadas, terreno, pertencimento, cobertura, recurso, melhoria, rendimento, estrada, rotas e unidades.

## 0.51.0 Alpha — ritmo histórico e passagem de eras

- Nova opção independente de dificuldade: ritmo Rápido, Padrão ou Épico. O Padrão alonga a Antiguidade em 70% e aumenta progressivamente os custos posteriores para conter o crescimento da ciência urbana.
- Avançar para a era seguinte exige ao menos 65% das tecnologias da era atual, preservando caminhos diferentes sem permitir saltos históricos excessivos.
- Mudança de era recebe tela vetorial própria, anúncio “Uma nova era se inicia”, marco tecnológico, nova música e alinhamento do calendário ao período alcançado.
- Calendário recalibrado em cinco faixas históricas; saves anteriores assumem ritmo Padrão e conservam tecnologias e ciência investida.
- Civilizações começam em uma região proporcional ao número de povos, reduzindo as distâncias artificiais dos mapas grandes; Batedores passam a revelar raio 3.
- Árvore tecnológica, estimativas, IA e processamento utilizam o mesmo custo efetivo do ritmo escolhido.

## 0.50.6 Alpha — variações musicais e fluxo de registros

- As seis músicas passam por introdução, tema completo, variação harmônica, respiro, clímax com contramelodia e reprise, alternando dedilhados, baixos, percussão e densidade.
- Fechar Registros sempre encerra o painel no turno atual, mesmo com pendências; o autoabrir volta a apresentá-las somente no turno seguinte caso continuem sem solução.
- Removido o rótulo “Mapa conhecido”, que podia ficar cortado ou sobrepor a ficha inferior; o minimapa permanece funcional e fixo no canto.

## 0.50.5 Alpha — trilha sonora renderizada

- Seis composições instrumentais originais em OGG: menu, Antiguidade, Medieval, Renascimento, Industrial e Contemporânea.
- Arranjos em camadas com melodia, harmonia, baixo, percussão, panorama estéreo e reverberação; cada era possui instrumentação e andamento próprios.
- Reprodução contínua por arquivo, com emenda curta para looping e troca automática na mudança de era.
- Síntese procedural anterior preservada como fallback quando um arquivo de música estiver ausente ou inválido.
- Gerador determinístico incluído em `tools/generate_music.py`, permitindo reproduzir e evoluir as composições sem arquivos-fonte proprietários.

## 0.50.4 Alpha — orientação e identidade musical

- O minimapa permanece ancorado no canto inferior direito mesmo sem uma unidade selecionada.
- As trilhas procedurais ganharam melodias, baixos e ritmos próprios: Antiguidade tribal, Medieval modal, Renascimento dançante, Industrial mecânica e Contemporânea pulsante.
- O menu conserva uma peça mais lenta e solene; efeitos e música continuam em canais separados.

## 0.50.3 Alpha — escala do mundo e acabamento de interface

- Nova tela de loading aparece antes da geração de mundo ou restauração de save, mantendo feedback visual durante as etapas bloqueantes.
- O catálogo passa de seis para dez civilizações com Chineses, Indianos, Japoneses e Astecas; cada povo possui seis líderes, cidades, saudação, paleta e agenda própria.
- Mapas 36, 72, 144 e 288 permitem no máximo 3, 5, 7 e 9 CPUs. O posicionamento inicial passa a distribuir dinamicamente até dez civilizações, sem deixar jogadores sem Colono.
- O minimapa deixa o canto superior do mapa quando há unidade selecionada e ocupa o rodapé inferior direito, ao lado da ficha deslocada à esquerda.
- Cidades-estado são identificadas como independentes na diplomacia em vez de exibir “Agendas não definidas”.
- “Inimigo próximo” é mostrado uma vez por combinação de unidade e inimigos próximos. Ao entrar no painel, o contexto é considerado lido; só retorna depois que a ameaça desaparece e surge novamente.
- Música ganha volume útil e canal reservado, impedindo que efeitos ocupem ou silenciem a trilha. Menu e eras preservam seus temas distintos.
- Formato de save 4 preservado; contextos de ameaça lidos passam a ser persistidos. Metadado atualizado para 0.50.3.
- Validação: 353 testes, campanhas com checkpoints e criação real de mapa 288 com dez civilizações.

## 0.50.2 Alpha — acabamento final da campanha

- Menu preserva sua trilha própria e cada uma das cinco eras recebe um tema procedural original, trocado automaticamente quando o jogador avança historicamente.
- A visão urbana mostra a cidade no tile central; arquitetura, porte, capital e muralhas acompanham o estado real, enquanto terrenos vizinhos ganham leitura visual de água, relevo, recursos, melhorias e cobertura florestal.
- Florestas passam a ser cobertura natural agrupada sobre Grama e Neve, com +1 Produção. A criação personalizada oferece Poucas, Média ou Muitas; o Jogo simples usa Média.
- O mapa, o minimapa, o tooltip, a economia urbana, a auditoria e o save/load reconhecem a nova camada florestal.
- Cada conselho recebe identidade persistente. Uma orientação já exibida automaticamente ou marcada como lida continua acessível no Conselho, mas não volta a abrir sozinha.
- Formato de save 4 preservado; saves anteriores carregam sem florestas retroativas e sem histórico de conselhos. Metadado atualizado para 0.50.2.
- Validação automatizada ampliada para 350 testes.

## 0.50.1 Alpha — mundo cilíndrico

- As bordas leste e oeste do mapa agora se conectam; norte e sul permanecem limitados.
- Movimento, busca de caminhos, visão, alcance de combate e cerco usam a distância horizontal mais curta.
- IA, bárbaros, fundação de cidades, trabalhadores, territórios e recursos reconhecem corretamente a emenda do mundo.
- Comércio, religião e cultura podem atravessar a emenda; rotas e fluxos são desenhados junto às duas bordas, sem uma linha artificial cruzando todo o mapa.
- Contornos territoriais e estradas respeitam vizinhos do lado oposto, e o minimapa conserva a representação por jogador explorado.
- Formato de save 4 preservado; somente o metadado do jogo avança para 0.50.1.

## 0.50.0 Alpha — apresentação e identidade sonora

- Novo menu principal ilustrado com paisagem vetorial, retrato de líder e três entradas inequívocas: Jogo simples, Jogo personalizado e Carregar partida.
- Jogo simples cria imediatamente uma campanha equilibrada em mapa pequeno; Jogo personalizado preserva todas as escolhas de civilização, líder, dificuldade, mundo e regras.
- Tela de encerramento recebe figuras vetoriais distintas: louros, medalha e coroa para vitória; estandarte partido para derrota.
- Música ambiente original é sintetizada pelo código, com temas diferentes no menu e durante a campanha, sem arquivos de terceiros ou conteúdo protegido.
- Efeitos procedurais marcam cliques, confirmação, mudança de turno, fundação de cidade, combate, vitória e derrota. Falha ou ausência do dispositivo de áudio não impede o jogo.
- Som pode ser ligado ou desligado tanto no menu principal quanto no menu Jogo durante a campanha; a roda do mouse no menu principal ajusta o volume geral.
- Duas novas verificações cobrem a configuração do Jogo simples, síntese sonora e renderização dos emblemas finais. Suíte: 341 testes aprovados.
- Formato de save 4 preservado; metadado do jogo atualizado para 0.50.0.

## 0.49.0 — integração e estabilização final

- Auditoria completa executada em seis campanhas de 100 turnos, cobrindo Fácil, Padrão e Difícil, e uma campanha adicional de 150 turnos; nenhuma violação de integridade ou exceção.
- Vinte e nove checkpoints de save/load compararam estado, mapa, entidades, diplomacia, diário e preferências automáticas sem divergências.
- Preferência de abertura dos conselheiros passa a integrar explicitamente o snapshot semântico da auditoria; tipos inválidos de configurações automáticas também são detectados.
- Três testes gráficos antigos foram desacoplados de suposições obsoletas sobre as unidades iniciais e passam a inicializar corretamente o subsistema de vídeo.
- Consulta administrativa dos conselheiros deixa de recalcular duas vezes a mesma lista de atividades.
- Suíte completa: 339 testes aprovados, nenhum teste pulado e nenhuma falha. Campanha de 150 turnos: média de 0,186 s/turno, mediana de 0,183 s e máximo de 0,501 s no ambiente de auditoria.
- Formato de save 4 preservado; somente o metadado da versão do jogo avança para 0.49.0.

## 0.48.0 — conselheiros contextuais

- Conselho permanente com seis áreas: Administração, Economia, Ciência, Militar, Diplomacia e Cultura e Fé.
- Helena, Samira, Davi, Valéria, Artur e Nádia recebem retratos vetoriais procedurais e identidade visual própria por área.
- Recomendações são derivadas do estado real da campanha, ordenadas por prioridade e estritamente consultivas: não concedem bônus, não executam ações e não revelam o mapa oculto.
- Nova configuração de partida liga ou desliga as dicas automáticas no início do turno; a opção também pode ser alterada dentro do Conselho e persiste no save.
- Dicas automáticas só abrem quando existe uma orientação importante; todas as áreas continuam consultáveis manualmente quando a automação está desligada.
- Formato de save 4 preservado; saves anteriores assumem dicas ligadas, salvo configuração explícita em contrário.
- Validação: 335 testes aprovados; três testes gráficos antigos e alheios a esta entrega permanecem instáveis no ambiente sem janela real.

## 0.47.0 — minimapa e leitura visual do mundo

- Minimapa vetorial permanente baseado exclusivamente nos tiles explorados pelo jogador humano; neblina, terreno, cidades atualmente visíveis, unidades próprias e enquadramento da câmera possuem leitura distinta.
- Clique no minimapa centraliza a câmera sem revelar terreno. Mapas recebidos diplomaticamente aparecem naturalmente porque ampliam o mesmo conjunto de conhecimento explorado.
- Fronteiras territoriais passam de molduras repetidas em todos os tiles para contornos externos espessos, com sombra e cores paralelas nas divisas rivais.
- Tooltip sob o mouse identifica terreno, povo da fronteira, rio azul, estrada marrom, comércio local verde, caravana laranja, rota suspensa cinza e trajetos de unidade amarelo/ciano.
- Textura vetorial leve acrescenta ondas, dunas, vegetação, relevo e cristais aos terrenos sem substituir o atlas existente. Painéis comuns ganham profundidade e barra temática; ferramentas superiores passam a usar a identidade cromática de cada área.
- Nenhuma camada revela tiles desconhecidos, rotas estrangeiras fora da visão ou recursos estratégicos antes da tecnologia exigida.
- Suíte: 331 testes, 317 passaram, 14 pulados por ausência de Pygame; homologação gráfica pendente.

## 0.46.0 — agendas e qualidade de decisão da IA

- Cada povo recebe uma agenda civilizacional e cada perfil de líder uma agenda pessoal. As duas aparecem na preparação da partida, na diplomacia e no detalhamento de status, inclusive para o jogador humano.
- Agendas influenciam prioridades de produção, pesquisa e guerra da CPU; não concedem rendimentos, visão, unidades ou atributos adicionais.
- A dificuldade civilizacional deixa de possuir até mesmo a infraestrutura de bônus percentuais. Fácil pode perder oportunidades e escolher opções fracas; Padrão normalmente escolhe bem, mas admite a segunda alternativa e pequenas omissões; Difícil usa sempre a opção mais bem pontuada que conhece.
- Qualidade de decisão aplicada a produção urbana, pesquisa, políticas, governos, ações não civis das unidades, propostas diplomáticas e declarações de guerra. Colonos, trabalhadores e necessidades urbanas críticas não são abandonados aleatoriamente.
- Bárbaros preservam sua regulagem própria de ameaça por dificuldade; ela não é bônus da civilização CPU.
- Suíte: 326 testes, 312 passaram, 14 pulados por ausência de Pygame; homologação gráfica e de campanha pendente.

## 0.45.0 — recursos estratégicos e trocas diplomáticas

- Cavalos, Ferro, Carvão, Petróleo e Urânio surgem no mapa, são revelados por tecnologia e geram um item acumulável por fonte territorial corretamente melhorada a cada turno.
- O estoque estratégico persiste no save, aparece no painel de Economia e pode ser transferido sem criar ou perder itens.
- O motor diplomático faz propostas atômicas com ouro, tecnologias, mapas explorados e recursos. A interface oferece troca bilateral de mapas e compras diretas de tecnologia ou recurso, sujeitas à relação diplomática e aos pré-requisitos.
- Mapas compartilhados revelam somente tiles já explorados pelo parceiro; não compartilham sua visão atual. Tecnologias recebidas atualizam a era normalmente.
- Acampamentos bárbaros destruídos podem ressurgir a cada oito turnos somente enquanto todas as civilizações ativas permanecem na Era Antiga, respeitando limite, distância, território e visão.
- Suíte: 320 testes, 306 passaram, 14 pulados por ausência de Pygame; homologação gráfica pendente.

## 0.44.0 — Era Contemporânea

- Dez tecnologias contemporâneas conectam Combustão, Aviação, Comunicações de Massa, Computação, Medicina Avançada, Energia Nuclear, Guerra Moderna, Operações Especiais, Foguetes e Globalização; custo científico acumulado da era: 1.196.
- Infantaria Mecanizada, Forças Especiais, Tanque, Artilharia de Foguetes e Cruzador concluem as cinco linhas de unidades. Modernizações diretas desde a Era Antiga preservam a soma dos custos intermediários.
- Tanque recebe classe visual blindada própria; Cruzador mantém navegação oceânica, pesca, transporte de duas unidades e alcance naval 3.
- Aeroporto, Centro de Mídia, Centro de Pesquisa, Hospital Moderno, Usina Nuclear e Centro Financeiro prolongam cadeias urbanas existentes.
- Estado de bem-estar, Economia global, Revolução digital, Complexo industrial-militar e Defesa integrada; Democracia liberal, Estado social e Tecnocracia com seis vagas.
- IA, catálogo de produção, cultura urbana, árvore tecnológica, save e arte procedural incorporam a era final. A progressão completa soma 57 tecnologias e 2.998 pontos de ciência.
- Suíte: 316 testes, 302 passaram, 14 pulados por ausência de Pygame.

## 0.43.0 — Era Industrial

- Dez tecnologias industriais conectam Iluminismo, Máquina a Vapor, Industrialização, Ferrovias, Eletricidade, Medicina Moderna, Nacionalismo, Artilharia Industrial, Produção em Massa e Blindagem Naval; custo científico acumulado da era: 764.
- Fuzileiro, Metralhadora, Cavalaria Moderna, Artilharia e Encouraçado continuam as cinco linhas renascentistas, com obsolescência e modernização acumulada desde as unidades Antigas.
- Encouraçado mantém navegação oceânica, pesca, transporte de duas unidades e ganha ataque naval de alcance 2.
- Ópera, Fábrica, Bolsa de Valores, Usina Elétrica, Hospital e Estaleiro prolongam cadeias urbanas existentes. Ferrovias concedem bônus econômico nacional; trilhos físicos no mapa não são simulados nesta etapa.
- Liberdade de imprensa, Liberalismo econômico, Sindicalismo, Mobilização nacional e Supremacia naval; Monarquia constitucional, República industrial e Estado nacional com cinco vagas.
- IA reconhece unidades, políticas e governos industriais. Catálogo de produção, cultura urbana e arte procedural incorporam o novo conteúdo.
- Suíte: 310 testes, 296 passaram, 14 pulados por ausência de Pygame.

## 0.42.0 — Era Renascentista

- Dez tecnologias renascentistas conectam Humanismo, Imprensa, Bancos, Cartografia, Astronomia, Pólvora, Balística, Engenharia Naval, Exércitos Permanentes e Estado Centralizado; custo científico acumulado da era: 498.
- Mosqueteiro, Arcabuzeiro, Couraceiro, Canhão e Caravela continuam as cinco linhas medievais. A modernização resolve toda a cadeia e soma custos; unidades anteriores ficam obsoletas quando sua substituta é conhecida.
- A Caravela inaugura o domínio oceânico, atravessa Água Rasa e Água Profunda, preserva pesca e transporta duas unidades terrestres.
- Teatro, Tipografia, Banco, Observatório, Fortaleza e Doca prolongam cadeias urbanas existentes. Fortaleza concede +60 resistência e +8 defesa; Doca exige Porto e cidade costeira.
- Mecenato, Livre investigação, Companhias mercantis, Exército permanente e Doutrina oceânica; Monarquia absoluta, República cívica e Império mercantil com quatro vagas.
- IA reconhece o novo conteúdo por função, políticas e governos. Cultura, descrições de produção e miniaturas fortificadas incorporam os novos edifícios.
- `assets.py` consolidado com fallback procedural corrigido e desenhos próprios para o conteúdo renascentista, mantendo cache e atlas quando disponíveis.
- Suíte: 304 testes, 290 passaram, 14 pulados por ausência de Pygame.

## 0.41.0 — Era Medieval

- Nove tecnologias medievais em três linhas conectadas: sociedade/economia, conhecimento/religião e guerra/navegação; custo científico acumulado da era: 298.
- Homem de Armas, Besteiro, Cavaleiro, Trabuco e Coca, com modernização e obsolescência das cinco linhas Antigas correspondentes.
- Castelo, Universidade, Catedral, Salão das Guildas e Porto continuam cadeias urbanas reais, possuem manutenção e requisitos de edifício/costa.
- Resistência e defesa urbanas passam a ser declarativas: Muralha e Castelo contribuem mecanicamente e a arte urbana reconhece a fortificação superior.
- Vassalagem, Escolástica monástica, Privilégios das guildas e Código de cavalaria; Monarquia feudal, Teocracia e República mercantil com três vagas.
- IA de governos generalizada por vagas, perfil econômico e situação de guerra. Lealdade por tecnologia/governo passa pelo motor de modificadores.
- Arte vetorial procedural própria para os novos itens; embarcações medievais preservam pesca e transporte.
- Suíte: 298 testes, 284 passaram, 14 pulados por ausência de Pygame.

## 0.40.0 — cinco eras e Era Antiga ampliada

- Progressão compactada para Antiga, Medieval, Renascentista, Industrial e Contemporânea; migração transparente dos oito nomes de era usados por saves anteriores.
- Sete tecnologias Antigas novas: Montaria, Alvenaria, Filosofia, Moeda, Construção Naval, Táticas Militares e Engenharia. A árvore completa passa de 106 para 242 pontos de ciência.
- Cavalaria, Espadachim, Catapulta e Trirreme; cadeias Lanceiro → Espadachim e Galé → Trirreme. Embarcações modernizadas preservam a capacidade de pesca.
- Aqueduto, Academia, Casa da Moeda e Arena, com requisitos urbanos, manutenção e efeitos econômicos/culturais reais.
- Planejamento urbano, Debate público e Exército profissional ampliam políticas e usos de cultura, ciência e manutenção militar.
- IA de produção generalizada por funções, tags, necessidade e poder; preferências de líderes também reconhecem tags de conteúdo novo.
- Arte vetorial procedural para todas as novas unidades, construções e tecnologias. Estilos urbanos realinhados às cinco eras.
- Suíte: 292 testes, 278 passaram, 14 pulados por ausência de Pygame.

## 0.39.17 — clareza urbana e retorno da terceira campanha

- Sugestões de nomes de cidade por civilização na fundação, mantendo edição livre e validações existentes.
- Catálogo de produção com descrição de atributos, características, efeitos, custos e requisitos de unidades e edifícios.
- Visão urbana baseada nos tiles territoriais reais: posição, terreno, melhoria, estrada, rendimento combinado e identificação dos espaços vazios.
- Status Geral decompõe por cidade, ao passar o mouse, a origem de Alimento, Produção, Ouro, Ciência, Fé, Lealdade e Felicidade; Ouro também explicita manutenção.
- Autoabrir das Atividades ligado por padrão e reabertura enquanto houver pendências no turno. Conclusões de tecnologia apresentam os desbloqueios com detalhes.
- Produção e Economia explicam que Caravana não é unidade produzível: Comércio + Mercado habilitam o despacho da rota. Sem mudança de balanceamento nesta revisão.
- Suíte: 288 testes, 274 passaram, 14 pulados por ausência de Pygame.

## 0.39.16 — iniciativas diplomáticas da IA

- Caixa de propostas recebidas no painel Diplomacia, com examinar/aceitar/recusar/decidir depois, avisos, Pendências e crônicas.
- IA oferece paz, fronteiras abertas, presente, ajuda financeira e vínculos de proteção/vassalagem quando elegível; prioridades determinísticas por estratégia, perfil e estado. Consentimento humano explícito, revalidação no aceite e sem efeitos por recusa ou expiração.
- Validade 5 turnos, intervalo 12 por proponente, máximo 3 pendentes e uma nova por turno. Negociações CPU-CPU e guerras unilaterais existentes preservadas.
- Save 4 grava caixa e intervalos; piloto de auditoria responde somente quando explicitamente ativado. Auditoria verifica limites e registra pendências.
- Suíte: 288 testes, 274 passaram, 14 pulados por ausência de Pygame. Homologação gráfica e balanceamento em campanha pendentes.

## 0.39.15 — cultura, fronteiras e influência cultural (homologada em main)

- Cultura local com produção por população, edifícios e festivais; Monumento original (14 produção, +2 cultura) com arte vetorial procedural e prioridade IA.
- Expansão de um tile neutro contíguo por fechamento, custo crescente pela distância, disputa simultânea sem sobreposição ou captura de território estabelecido. Lealdade mantém função de estabilidade, sem expansão por anéis.
- Influência de cidades estáveis num raio de 6, pressão estrangeira com penalidade de Lealdade limitada a −2 por turno. Painel Cultura, camada C, diagnóstico urbano e crônicas.
- Saves 4 preservam território, inicializam cultura ausente e gravam patrimônio, reserva e pressão. Auditoria registra métricas e invariantes culturais. Corrige metadados da versão no save e tela Sobre.
- Suíte: 278 testes, 264 passaram, 14 pulados por ausência de Pygame. Homologação visual e balanceamento pendentes.

## 0.39.14 — identidade e difusão religiosa (homologada em main)

- Nome editável na fundação, cinco emblemas vetoriais originais definidos pela crença e cor do povo fundador. Marcadores de predomínio e cidade sagrada no mapa; camada R de fluxos visíveis.
- Religião: abas de fundação, difusão, diagnóstico por cidade e religiões conhecidas. Previsão de pressão própria, decomposição de ganhos/perdas, fontes observadas e prévia da difusão ativa.
- Caravana ativa transmite pressão bidirecional (+2 por religião e cidade/turno, limite agregado), sem efeito durante viagem ou suspensão. Difusão simultânea e regras anteriores de bônus preservadas.
- Crônicas registram mudanças religiosas visíveis e difusões próprias. Save 4 preservado, identidade derivada do registro existente.
- Suíte: 269 testes, 255 passaram, 14 pulados por ausência de Pygame. Homologação gráfica e balanceamento em campanha pendentes.

## 0.39.13 — comércio terrestre e caravanas (homologada em main)

- Rede local gratuita entre cidades próprias próximas, com estrada automática, caminho terrestre explorado, +1 ouro por ligação ativa e prevenção de ciclos redundantes.
- Caravanas internas ou internacionais despachadas pelo Mercado; custo 10 ouro, dois passos por turno, estrada progressiva, 20 turnos de renda após chegada (+3 origem, +1 destino). Bloqueios, fronteiras, ocupação e revoltas considerados.
- Painel econômico distingue rotas locais, caravanas e destinos disponíveis; mapa desenha trajetos e carroças respeitando exploração. Classificação e auditoria incluem conexões ativas, inclusive recebidas.
- Construção manual de estrada removida; estradas antigas e compatibilidade do save 4 preservadas. Rotas abstratas antigas continuam até vencimento.
- Suíte: 263 testes, 249 passaram, 14 pulados por ausência de Pygame. Homologação gráfica e balanceamento em campanha pendentes.

## 0.39.12 — automação de trabalhadores e modernização (homologada em main)

- A alterna automação por Trabalhador; ficha e marcador A, exclusão de Tab, ações imediatas e no início de turnos. Reutiliza busca da IA e regras territoriais, restritas a território próprio explorado e ameaças visíveis; sem estradas automáticas. Controle manual, embarque e dano recebido cancelam automação. A seta esquerda substitui A no movimento da câmera.
- Guerreiro → Lanceiro após Metalurgia por 15 ouro em cidade própria estável, com prévia e confirmação. Preserva ID, XP, nível, efeitos e proporção de vida; consome movimento e encerra rota/fortificação. Guerreiro permanece treinável. IA usa as mesmas condições mais reserva de 20 ouro.
- Save 4 mantém compatibilidade e adiciona flag de automação; modernização persiste pelo tipo existente.
- Suíte: 254 cadastrados, 240 passaram, 14 pulados por ausência de Pygame. Homologação gráfica pendente.

## 0.39.11 — visão vetorial urbana e muralhas (homologada em main)

- Miniaturas próprias de quatro portes, três períodos arquitetônicos, telhado conforme civilização e bandeira de capital; três estilos de muralha exclusivamente visual, condicionados ao edifício real. Rótulos, fog of war e resistência preservados.
- Visão urbana ampliada acessível na cidade: panorama procedural de casas, obras concluídas, melhorias e estradas, unidades presentes e sinais de dano. Listas paginadas de edifícios, território e guarnição, incluindo estado de fortificação. Inventários privados só de cidades próprias.
- Geometria pura e cache limitado de superfícies; sem novos assets externos, novas dependências, mudanças de balanceamento ou schema de save.
- Suíte: 242 cadastrados, 229 aprovados, 13 pulados por ausência de Pygame. Prévia geométrica conferida; homologação gráfica confirmada pelo mantenedor.

## 0.39.10 — planejamento urbano e governadores (homologada em main)

- Painel Fila / Gov. por cidade e atalho no Status Geral. Fila de até cinco projetos, reordenação, retirada, revalidação de requisitos e bloqueio explícito sem saltar entradas.
- Governador opcional de produção, desativado por padrão, usa prioridades da IA apenas em cidade ociosa sem fila. Sem gastos automáticos de ouro, alterações de crescimento, ordens de unidades ou bônus.
- Suspensão da automação, escolha manual prioritária, progresso pausado preservado e avisos de início automático. Nenhum processamento adicional de produção no mesmo turno.
- Save 4 com três campos opcionais; transferência limpa as preferências e fila. Suíte: 232 cadastrados, 220 passaram, 12 pulados por ausência de Pygame. Homologação gráfica confirmada pelo mantenedor.

## 0.39.9 — unidades e navegação no mapa (homologada em main)

- Marcadores de estado próprios, com glifos e cores; PV continua independente, sprite selecionado tem prioridade em pilhas. Trajetórias próprias sem seleção em tracejado azul, destaque amarelo da selecionada e contorno do destino explorado; filtro de Fog of War preservado.
- Tab/Próxima unidade não altera a seleção/câmera se não houver outra unidade livre; seleção automática original preservada.
- Ficha inferior compacta com sprite, estado, atributos, movimentos e comandos dependentes da unidade. Sem seleção, área retorna ao mapa. Barra superior volta aos dados gerais; mensagem e rolagem não ocultam tiles.
- Save 4 preservado, sem mudanças de balanceamento. Doze testes novos (incluindo duas integrações Pygame); 220 cadastrados, 209 passaram, 11 pulados por ausência de Pygame. Homologação gráfica pendente.

## 0.39.8 — central de atividades, avisos e crônicas

- Painel de três abas com ícones, contadores, abertura automática opcional (desativada por padrão), avisos não bloqueantes e leitura individual/coletiva. Atalho N para avisos e Diário na tela de resultado.
- Pesquisa concluída indica novas capacidades tecnológicas; condições de uso específicas continuam nos motores existentes. Crônicas derivadas do barramento registram fundações, pesquisas, guerras, paz, governo, religião, mudanças urbanas e outros marcos de povos conhecidos, sem posições ocultas.
- Save 4 preservado: campos opcionais para diário, leitura e preferência. Limites 1.000 avisos e 3.000 crônicas; priorizar avisos não lidos. Legados iniciam sem histórico retroativo.
- Dez testes novos, incluindo integração gráfica e save/load. Quatro testes antigos atualizados para as regras vigentes de pesquisa com cidade, sete políticas e consumo alimentar integral sob ocupação. Suíte: 208 cadastrados, 199 passaram, 9 pulados por ausência de Pygame; homologação gráfica pendente.

## 0.39.7 — demografia e estabilidade urbana

- Segunda campanha humana (Gregos, 646 pontos, dificuldade Padrão) motivou revisão de consumo, crescimento, exploração de melhorias e revoltas. Comparação exploratória com a primeira campanha (Romanos, 283 pontos, Fácil); condições diferentes impedem atribuição causal direta.
- Consumo de 2 alimentos/habitante por turno; crescimento paga reserva, no máximo um nível/turno, com saldo positivo, felicidade não negativa e sem ocupação. Fome persistente reduz população; reserva limitada. Um tile melhorado ativo por habitante, seleção automática com prioridade alimentar. Base de alimento 3.
- Felicidade recalculável; Praça Pública +3, Templo +1, política Bem-estar cívico +2; administração com contenção de crescimento e festival (15 ouro, +5 por 8 turnos, intervalo 12). IA prioriza alimento e usa festivais. Alertas de déficit/fome e painel de administração com balanço.
- Save 4 com campos opcionais; migração apenas de cidades legadas em partidas em andamento. Métricas de reservas, fome, felicidade e festivais. Novos testes de demografia e estabilidade. Balanceamento e execução da suíte pendentes de homologação.
- Roadmap estendido até 0.39.17 antes da expansão histórica. Decisão para 0.39.13: estradas automáticas em rotas locais e caravanas; retirar construção manual de estrada pelos trabalhadores. Ainda não implementado.

## 0.39.6 — relações com cidades-estado

- Influência bilateral assimétrica por convivência e comércio; estados independentes, protegidos, vassalos e integrados. Patrono exclusivo, proteção defensiva, tributo de vassalagem e integração pacífica com requisitos temporais, tecnológicos e territoriais.
- Painel especial na diplomacia, confirmação de integração, eventos de mudança e auditoria de vínculos. IA segue requisitos compartilhados; não aceita compromissos em nome do humano. Transferência preserva entidades, território e edifícios; limpa relações e rotas; sem ocupação nem saque. Vínculos encerram por perda de condições essenciais; guerra e tréguas respeitam regras anteriores.
- Save 4 com campos opcionais, métricas de protegidas/vassalas/integradas. Oito testes novos; execução e homologação pendentes.

## 0.39.5 — líderes e personalidades

- 36 líderes selecionáveis (seis por civilização), seis perfis estratégicos com bônus declarativos e prioridades da IA para produção, pesquisa e iniciativa de guerra. Mesmos requisitos, custos e bônus para humano e CPU.
- Retratos procedurais por primitivas vetoriais Pygame, determinísticos por identidade, com cache, roupas, adornos e feições variadas. Menu inicial em quatro abas, retratos na diplomacia e saudações, líder e bônus no Status Geral.
- Save 4 preservado; lider_id opcional e saves legados permanecem sem novos bônus. Métricas da auditoria incluem identidade do líder. Valores experimentais. Sete testes novos, execução e homologação pendentes.

## 0.39.4 — painéis administrativos

- Identidade visual compartilhada, cartões, abas destacadas, barras e ícones do atlas. Status Geral reorganizado em quatro abas paginadas, com acesso direto a cidades e painel militar. Militar passa de ajuda estática a lista interativa de unidades, filtros, PV, situação e localização.
- Economia apresenta quatro indicadores separados; Política destaca escolhas e vagas; Religião apresenta Fé, crença e pressão; Diplomacia mostra tipo de interlocutor, cor e relação. Ações, custos e requisitos continuam nos motores existentes. Retratos de líderes e novas relações com cidades-estado ficam para 0.39.5/0.39.6.
- Sem alteração de schema de save. Cinco testes adicionais de interface e layout, incluindo desenho dos seis painéis em superfície sem janela. Execução e homologação visual pendentes.

## 0.39.3 — movimentação e seleção de unidades

- Ordens humanas persistentes, inclusive quando o movimento do turno já acabou; continuação no começo do turno seguinte após ações dos adversários. Validação de cada passo e aviso de chegada/interrupção, sem ataque automático. Rota em amarelo nas áreas exploradas. Fortificação ao chegar em cidade própria.
- Seleção automática no início do turno e após esgotar ações; Tab e botão Próxima unidade, G/Aguardar, X/Cancelar rota; B também abre melhorias de Trabalhador/Galé. Unidades fortificadas, embarcadas, em rota ou aguardando não solicitam ordens. Embarques/desembarques não são automatizados.
- Save 4 com rota, fortificação pendente e espera opcionais. IA preserva planejamento por turno. Dez novos testes de movimento e seleção; execução e homologação gráfica pendentes.

## 0.39.2 — gerenciamento e atividades

- Produção pausável, substituição validada antes da mudança e retomada com investimento por item; população de colono consumida na conclusão. Saves legados preservam custo já pago; cancelamento devolve-o uma vez. Mudança de dono descarta projetos.
- Painel Atividades com contador, atalhos para cidades, pesquisa, política, governo, religião, economia e unidades. Abre após fundar primeira cidade; sugestões não bloqueiam turno. Avisos de conclusão indicam próxima ação, e pendências sinalizam danos, revolta, ocupação, instabilidade, déficit e inimigos visíveis próximos.
- Pesquisa requer cidade própria no motor; política, religião e economia também ficam bloqueadas na interface enquanto não houver cidades. Diplomacia e Militar permanecem acessíveis. Sem alteração intencional dos números de balanceamento da 0.39.1. Dez novos testes cadastrados; execução e homologação pendentes.

## 0.39.1 — revisão de balanceamento

- Produção-base 2 por cidade; +1 por três níveis de população (máximo +3), para humanos e IA. Pesos de pontuação e custos de produção preservados.
- Guerreiro Bárbaro exclusivo de acampamentos, reutiliza sprite do Guerreiro; força/defesa 5/5, 7/6, 10/8 e limites médios 1/2/3 conforme dificuldade. Ativação T40/T30/T20; seleção de alvos sem preferência pelo humano. Bárbaros podem danificar cidades até 1 PV, sem conquistar.
- Combate de unidades: força efetiva 50–100% conforme vida; variação independente ±20% no dano, RNG da partida; previsão determinística. Notificações identificam povos e papéis com sprites. Cerco usa força ponderada por vida, sem sorteio adicional nesta etapa.
- Save 4 preservado; guerreiros bárbaros legados são convertidos no carregamento, sem remover unidades existentes. Novos limites de acampamento e ativação valem para novas partidas. Balanceamento experimental; oito novos testes, execução e campanha pendentes.

## 0.39 — consolidação e auditoria (em homologação)

- Simulador sem janela com motor real, piloto automático, seeds explícitas, exportação CSV/JSON e medição de tempo de turno. Auditoria de invariantes, checkpoints opcionais de save/load e relatório de exceções.
- Seletores de governo, política, religião e comércio aceitam piloto explícito; caminho do jogo normal preservado. Nenhum rebalanceamento ou conteúdo novo. Sete testes novos, incluindo integração curta com Pygame. Execução local, jogatina humana e simulações longas pendentes.

## 0.38 — classificação e encerramento (homologada em main)

- Pontuação por cidades, população, território, tecnologias, edifícios, melhorias, tesouro, rotas, força militar e influência religiosa. Tesouro e força militar limitados na pontuação. Classificação compartilhada em caso de empate; eliminados não concorrem.
- Limite configurável de 50/100/150/200 turnos ou sem prazo. Vitória por pontuação ou última civilização viável; derrota humana sem cidades nem colonos vivos. Cidades-estado e bárbaros não concorrem. Resultado avaliado ao fechar turno antes de iniciar o próximo.
- Menu Classificação e tela final com composição de pontos, salvar resultado, nova partida e sair. Resultado persistido no save 4; partida finalizada não recebe ordens. Legados adotam limite 100 ou turno atual, o maior. Onze testes novos, incluindo encerramento antes do próximo turno e pontuação de rotas; homologação gráfica e execução pendentes.

## 0.37 — religião básica (homologada em main)

- Fundação com Cerimonial, Templo estável, 40 Fé e uma de cinco crenças. Uma religião por civilização, nome derivado da cidade sagrada e UID estável.
- Influência local 0–100; predominância única a partir de 10. Difusão passiva simultânea em raio 5 e ativa por 20 Fé, raio 8, uma ação por turno. Destino estrangeiro requer fronteiras abertas.
- Crenças concedem bônus econômicos locais mesmo após conquista. IA funda e difunde; prioriza primeiro Templo. Painel de religião e save 4 retrocompatível. Nove testes novos; execução e homologação pendentes.

## 0.36 — governos (homologada em main)

- Organização tribal inicial (uma vaga), Monarquia (+1 produção/cidade), Oligarquia (+2 defesa militar), República (+1 ouro/cidade); governos avançados têm duas vagas e requisitos tecnológicos. Mudança gratuita a cada 20 turnos.
- Políticas em múltiplas vagas, intervalo de 10 turnos preservado; substituição explícita e escolha da política mantida quando reduzir capacidade. Mudanças de governo preservam políticas compatíveis.
- Painel Política com abas Governos e Políticas, confirmação, requisitos e estado ativo; IA escolhe governo e políticas pelo mesmo motor. Save 4 com campos opcionais de governo; nove testes novos. Execução da suíte e homologação gráfica pendentes.

## 0.35 — políticas civilizacionais (homologada em main)

- Seis políticas desbloqueadas por tecnologias existentes: Agrarismo, Artesanato, Patrocínio do saber, Mercantilismo, Tradição marcial e Cultos comunitários. Uma política ativa, sem custo, intervalo de dez turnos.
- Bônus usam o motor de modificadores existente, inclusive força e defesa com tag militar. UI paginada com confirmação, requisitos e estado ativo; reutiliza ícones do atlas.
- IA prioriza crescimento, pesquisa, tesouro, produção ou força militar conforme situação, com preferência pela política em curso. Save 4 com último turno de troca opcional. Oito testes adicionados; execução da suíte e homologação gráfica pendentes.

## 0.34 — comércio internacional (homologada em main)

- Comércio e Mercado liberam uma rota abstrata por cidade de origem, com destino estrangeiro explorado em alcance 12 e fronteiras abertas. Investimento 10 ouro; prazo 20 turnos; rendimentos +3 origem e +1 destino por turno.
- Rendimentos globais processados uma vez por turno e incluídos no saldo previsto. Revolta e ocupação suspendem a rota; guerra, fim do acordo, conquista/secessão ou expiração encerram. Cancelamento sem reembolso.
- Painel Economia com rotas próprias/recebidas, paginação, criação e cancelamento. CPU cria rotas com as mesmas regras e reserva inicial de 20 ouro. Save 4 com campo opcional. Sem caravanas, rotas físicas ou transporte de mercadorias.
- Testes adicionados; homologação gráfica pendente.

## 0.33 — cerco e conquista (homologada em main)

- Resistência urbana escalada por população e muralha; ataque de unidades terrestres, guarnição prioritária, arqueiro reduz até 1 PV, corpo a corpo sobrevivente captura. Reparos após turno sem ataques.
- Transferência preserva identidade, território, edifícios e melhorias; redefine capitais, cancela produção antiga e aplica ocupação de cinco turnos, redução de felicidade e reinício de lealdade. Durante ocupação produção/lealdade zeradas e rendimentos econômicos pela metade.
- IA aproxima-se de cidades inimigas visíveis e usa o mesmo motor de cerco. Indicadores de resistência e ocupação no mapa e na cidade. Save 4 com campos opcionais. Sem vitória por conquista ainda.
- Nove testes novos cadastrados, incluindo rendimentos de ocupação e perda da última capital; execução e homologação pendentes.

## 0.32 — guerra e paz (homologada em main)

- Guerra bilateral por declaração unilateral confirmada no menu; cancela fronteiras abertas, reduz atitude e habilita combate e trânsito em território inimigo (exceto centros urbanos e ocupação).
- Paz negociável após cinco turnos; adversário superior pode recusar até 15 turnos. Trégua bilateral de dez turnos, fronteiras fechadas e saída de tropas sem reentrada. Sem conquista nesta etapa.
- IA considera rivalidade de vizinhos, poder militar, atitude e trégua para declarar guerra. Produção militar e aproximação de inimigos visíveis em guerra; CPU-CPU pode firmar paz automaticamente após 15 turnos. Humano não é obrigado a aceitar paz.
- Persistência opcional de guerras e tréguas no save 4. Testes novos; execução e homologação pendentes.

## 0.31 — diplomacia básica (homologada em main)

- Contatos recíprocos por detecção de cidades/unidades; IA também conhece outras IAs.
- Presentes de 10 ouro transferidos ao destinatário, +15 atitude (limite ±100), intervalo de 10 turnos. Acordo bilateral permanente de fronteiras abertas se destinatário tiver atitude >=10; encerramento sem tropas em territórios alheios.
- Fronteiras fechadas por padrão no movimento, planejamento da IA, nascimento e desembarque. Cidades e unidades estrangeiras continuam bloqueadas. Bárbaros ignoram fronteiras; unidades já em território fechado podem circular nele até sair, para compatibilidade com saves e expansão territorial.
- Painel paginado de contatos e negociação, IA negocia com outras IAs, sem aceitar em nome do humano. Novos campos opcionais no save 4. Guerra e conquista permanecem desabilitadas.
- Testes novos cadastrados; execução da suíte Python e homologação gráfica pendentes.

## 0.30 — combate (publicada em main)

- Motor combat.py compartilhado: ataque corpo a corpo e à distância, dano determinístico limitado, retaliação simultânea no corpo a corpo, fortificação, proteção urbana e de muralhas, cura em repouso e eliminação de unidades. Embarcação destruída perde a carga.
- Hostilidade entre bárbaros e demais jogadores; IA usa o motor de combate, mantendo a fase territorial dos bárbaros. Sem declaração de guerra, conquista de cidades ou promoções nesta etapa.
- Clique direito em alvo visível, tecla F para fortificar, PV no status e barras de vida no mapa; painel Militar funcional. Acampamentos desocupados podem ser desativados por unidade terrestre corpo a corpo.
- Rotas bloqueiam unidades e cidades estrangeiras e acampamentos hostis; desembarque e nascimento não atravessam esses bloqueios. Save 4 preservado.
- Testes de combate adicionados; execução Python e homologação gráfica pendentes.

## 0.29 — IA e expansão civilizacional (publicada em main)

- IA por prioridades, com produção de colonos, trabalhadores, edifícios, batedores, galés e reserva militar; contabiliza unidades em construção e existentes.
- Colonos fundam novas cidades em terreno explorado, ponderando alimento, produção, rios, recursos e distância. Meta provisória de seis cidades, distância mínima quatro para IA e um colono por vez.
- Trabalhadores e galés executam melhorias usando territory.executar, sem bônus ou recursos gratuitos. Batedores buscam áreas ainda não exploradas.
- Busca de caminhos local limitada a raio/custo 8; evita ocupação, acampamentos e território estrangeiro. Reservas militares tentam liberar espaços de produção. Bárbaros preservados.
- Humano e IA compartilham validação da fundação. Pesquisa mantém seleção de menor custo; sem combate, escolta, estradas automáticas ou colonização ultramarina nesta etapa.
- Sete testes novos cadastrados; execução da suíte e simulação prolongada pendentes. Save 4 preservado.

## 0.28 — melhorias territoriais (homologada em main)

- Mina funcional em Grama, Neve e Montanha, desbloqueada por Metalurgia; Trabalhador em terreno passável pode minerar montanha adjacente visível.
- Galé instala Barco de Pesca em Água Rasa própria por 5 ouro e movimento do turno; Navegação desbloqueia a melhoria. Pesca profunda fica para depois.
- Novo painel Melhorias com previsão de bônus, custo, coordenadas e razões de bloqueio. Fazenda, Pasto e Estrada preservados.
- Motor compartilhado territory.py valida propriedade, movimento, cargas, terreno, tecnologia, ocupação e custo. IA ainda não usa as obras automaticamente; etapa 0.29.
- Rendimentos não contam registros de melhoria duplicados ou incompatíveis com o mapa. Save 4 e arte existente preservados. Novos testes cadastrados; execução Python e homologação gráfica pendentes.

## 0.27 — conteúdo da Era Antiga I (homologada em main)

- Cinco tecnologias novas: Reconhecimento, Cerâmica, Arco e Flecha, Metalurgia e Comércio. Custos e dependências anteriores preservados.
- Três unidades novas: Batedor, Lanceiro e Arqueiro. Movimento, produção e atributos-base integrados; combate virá posteriormente.
- Quatro edifícios: Celeiro (+2 alimento), Oficina (+1 produção), Biblioteca (+2 ciência) e Mercado (+2 ouro), com efeitos locais por turno. Mercado ainda não cria rotas comerciais.
- Lista de produção paginada com categorias e motivo de bloqueio. IA continua usando catálogo e validação compartilhados.
- Doze ilustrações adicionadas ao atlas, agora com 49 sprites. Save 4 preservado. Cinco testes de conteúdo adicionados; testes dependentes do tamanho do catálogo atualizados. Execução da suíte e homologação gráfica pendentes.

## 0.26 — fundação visual (homologada em main)

- Atlas original com 37 ilustrações, SVG editável, PNG com transparência e manifesto JSON. Seis terrenos, quatro unidades, cidade, capital, acampamento, cinco recursos naturais, quatro melhorias, dois edifícios, sete indicadores e seis tecnologias.
- Gerenciador de assets carrega atlas uma vez, redimensiona e armazena sprites no cache; representação anterior como fallback.
- Arte integrada ao mapa, unidades, cidades, melhorias, recursos naturais, produção, barra de recursos e árvore tecnológica. Identificação de proprietário, seleção, exploração e névoa de guerra preservadas.
- Unidades em cidades usam marcador menor e deslocado; rótulos urbanos usam fundo escuro e borda da civilização. Barra de recursos se adapta à largura.
- Roadmap reorganizado para incluir etapa visual antes da expansão de conteúdo.
- Cinco testes de integridade e cache adicionados. Sem alteração das regras ou schema de save (4); atualizada apenas a versão do jogo. Homologação gráfica e execução da suíte Python pendentes.

## 0.25 — árvore tecnológica visual (homologada em main)

- Substituído painel provisório por grafo horizontal gerado a partir do catálogo, ordenado por eras e profundidade de dependências.
- Cartões com estado textual e cor, custo de ciência, progresso e previsão; painel de detalhes, seleção explícita e pausa. Conexões relacionadas ao cartão selecionado são destacadas.
- Rolagem horizontal/vertical, setas, roda, arraste, Home/End e controles de navegação; recorte do grafo para redimensionamento da janela.
- Extraído tech_layout.py, independente de Pygame, com sete testes automatizados de layout. Os sete e os nove testes de pesquisa passaram localmente. A interface gráfica exige homologação.
- Catálogo e regras de pesquisa permanecem os da 0.24. Formato de save 4 preservado; apenas metadado de versão atualizado.

## 0.24 — motor de pesquisa (homologada em main)

- Motor declarativo de pesquisa: validação de catálogo, pré-requisitos, consumo de ciência, evento de descoberta e avanço de era.
- Ciência livre permanece no estoque; o fechamento do turno investe pontos na pesquisa atual. Pausar ou trocar devolve o investimento. Uma conclusão por civilização por turno.
- IA seleciona tecnologias acessíveis pelo menor custo e utiliza o catálogo de produção com os mesmos requisitos do humano.
- Painel provisório de tecnologia com seleção, pausa, pré-requisitos, progresso e estimativa. Árvore visual fica para 0.25.
- Cinco tecnologias experimentais; Navegação libera Galé e Cerimonial libera Templo. Agricultura, Escrita e Organização Cívica concedem bônus; a última avança para a Era Clássica. Valores não definitivos.
- Requisitos e desbloqueios declarados aplicados à produção e à construção de melhorias. Projetos já iniciados em saves anteriores podem terminar normalmente.
- Formato de save 4 preservado; campos de pesquisa existentes reutilizados. Novos testes de pesquisa adicionados; execução integrada e interface precisam ser homologadas.

## 0.23 — economia, produção e turnos (homologada em main)

- Produção acumula pontos com a taxa real de cada turno, com previsão dinâmica. Excedente não passa para o próximo projeto.
- Revoltas pausam a produção; unidades prontas aguardam espaço livre sem perder o investimento.
- Manutenção de unidades, construções e melhorias é calculada no início do turno e debitada no fechamento; tesouro negativo registra déficit. Custos do catálogo permanecem zero para não alterar o balanceamento prematuramente.
- Rendimento líquido de ouro na barra e no status; menu Economia funcional como resumo contábil.
- Extraídos economy.py e turn_manager.py, preservando chamadas de Jogo e processamento incremental. Cidades transferidas não recebem dois processamentos no mesmo turno; novas civilizações surgidas por secessão agem a partir do próximo.
- Save v4 registra pontos investidos; saves 1–3 aceitos com estimativa do progresso antigo. Interface e restauração integral ainda precisam de homologação local.
- 16 testes de núcleo aprovados no ambiente de desenvolvimento.

## 0.22 — recuperação e consolidação (2026-12-14; homologada)

- Recuperado o snapshot original de setembro de 2026, preservado separadamente no commit acc4b92.
- Restaurados catálogo de tags, manutenção/obsolescência, preparação da pesquisa e rebalanceamento dos bárbaros.
- Restaurado formato de save 3; leitor aceita 1 e 2.
- Documentação inicial de arquitetura, regras e roadmap Alpha 0.50.
- Dependência pygame-ce e exclusão de arquivos locais do versionamento.
- Extraída a função de quebra de texto para ui_text.py, preservando a chamada em Jogo.
- Adicionados nove testes unitários básicos do núcleo (não substituem teste completo da partida).
- Homologação local informada pelo mantenedor; publicada em main.

## Histórico anterior

Consulte README.txt, o registro original recuperado da v0.22, e o histórico Git.
