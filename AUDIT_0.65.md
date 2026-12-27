# Auditoria 0.65.0 — Deploy 1

## Conteúdo e cobertura

O catálogo permanece deliberadamente em cinco eras e dez civilizações. Revisão de cobertura por era (contagens incluem Conhecimento Inicial e Guerreiro Bárbaro):

| Era | Tecnologias | Unidades | Edifícios |
| --- | ---: | ---: | ---: |
| Antiga | 18 | 12 | 12 |
| Medieval | 9 | 5 | 5 |
| Renascentista | 10 | 5 | 6 |
| Industrial | 10 | 5 | 6 |
| Contemporânea | 10 | 5 | 6 |
| Total | 57 | 32 | 35 |

Há 16 governos e 29 políticas. As quatro eras posteriores à Antiga preservam cinco linhas militares (corpo a corpo, distância, cavalaria/mecanizada, cerco e naval). A aviação é representada pela infraestrutura, não por uma sexta classe de unidades. Urânio conserva utilidade como rendimento territorial e bem negociável, mas não é consumido em uma unidade ou usina. Não foram acrescentados sistemas nucleares, de aviação ou novas eras. O foco foi utilizar melhor os sistemas existentes e evitar ampliar escopo no fechamento da Alpha.

## Verificações

- Testes automatizados: 373 aprovados em SDL dummy (incluindo 10 testes dedicados à 0.65).
- As simulações usam o mesmo motor do jogo com piloto automatizado no jogador de referência, que não declara guerras ofensivas.
- Os caminhos de vitória são opcionais, simétricos e avaliados uma vez por fechamento global. Os novos progressos, propostas, pactos e intervalos de negociação são persistentes.
- Regressões: negociação bilateral inválida não transfere bens; capacidade e requisitos tecnológicos são respeitados; defesa não se propaga por alianças indiretas; trégua vigente não é quebrada automaticamente; bônus de recurso estratégico desconhecido não é aplicado.
- A auditoria também verifica reciprocidade de alianças, validade dos contadores de vitória, e compara estados salvo/carregado.
- A interface de negociação, relações e caminhos de vitória foi exercitada com Pygame em tela virtual de 1100×720.

## Campanhas automatizadas finais

| Seed | Mapa | Dificuldade | Turnos | Vitória | Falhas | Checkpoints |
| --- | --- | --- | ---: | --- | ---: | ---: |
| 525 | 72 | Difícil | 90 | pontuacao | 0 | 3 |
| 152 | 36 | Padrão | 150 | pontuacao | 0 | 7 |
| 753 | 36 | Padrão | 135 | cientifica | 0 | 6 |
| 927 | 36 | Padrão | 150 | pontuacao | 0 | 7 |

No conjunto: 8 declarações de guerra, 5 tratados de paz, 6 alianças e 118 trocas diplomáticas. Todos os 23 checkpoints foram equivalentes. As campanhas corroboram integridade e funcionamento, não comprovam equilíbrio competitivo.

## Homologação

Campanhas humanas em ritmos e tamanhos variados ainda são necessárias, especialmente para avaliar a frequência de guerras iniciadas militarmente, a vantagem relativa de vitórias estratégicas, o equilíbrio das instituições, o ritmo de eras e a legibilidade em resoluções distintas. Os testes não substituem essa etapa. O deploy 2 concentra apresentação e experiência; após ele, escopo congelado para a 1.0.
