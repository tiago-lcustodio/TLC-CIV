TLC CIV v0.22 — Ajustes Pré-Tech

NOVIDADES PRINCIPAIS
- Bárbaros reequilibrados:
  * perfil Poucos: até 1 Guerreiro por acampamento;
  * perfil Médio: até 3 Guerreiros por acampamento;
  * perfil Muitos: até 5 Guerreiros por acampamento.
- Dificuldade agora afeta apenas a presença/ativação bárbara nesta etapa:
  * Fácil: menos acampamentos; perseguição externa a partir do turno 30;
  * Padrão: quantidade intermediária; perseguição a partir do turno 20;
  * Difícil: mais acampamentos; perseguição a partir do turno 10.
- Antes da ativação, Guerreiros bárbaros ficam territoriais, próximos ao acampamento.
- Duplo clique no tile de um acampamento abre help específico do Acampamento Bárbaro, mesmo se houver Guerreiro no tile.
- Acampamentos registram ID, turno de agressividade, limite inicial de Guerreiros e vínculo das unidades originadas ali.

FUNDAÇÃO PRÉ-TECH
- Conteúdo passa a aceitar tags genéricas (militar, civil, agricultura, naval etc.).
- Unidades, construções e melhorias possuem manutencao_ouro, atualmente zerada.
- Categoria de obsolescência/substituição criada. Todos os substitutos permanecem None até a Tech Tree definir novas unidades/construções.
- Novo catalog.py centraliza consultas de tags, manutenção e obsolescência.
- Jogador possui aliases explícitos tecnologia_em_pesquisa e ciencia_investida, além de métodos para definir pesquisa e investir ciência.
- Status Geral mostra manutenção preparada e estado da pesquisa.
- Help de unidade mostra tags e manutenção.

SAVE
- save_version = 3; game_version = 0.22.
- Saves das versões 1 e 2 continuam aceitos com valores-padrão para os novos campos.
- Save registra vínculo unidade-acampamento, turno de agressividade e limite de Guerreiros do acampamento.

CONTINUAÇÃO
A próxima etapa planejada é a Árvore Tecnológica, usando os ganchos de requisitos, desbloqueios, tags, pesquisa, modificadores e obsolescência já existentes.
