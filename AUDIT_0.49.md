# Auditoria de integração — TLC-CIV 0.49.0

## Escopo

A versão 0.49 não introduz sistemas de jogo. Ela verifica a integração do conteúdo acumulado antes da Alpha 0.50: execução completa de turnos, três dificuldades, persistência, invariantes, interface Pygame e desempenho do motor real.

## Resultados automatizados

Foram executadas seis campanhas de 100 turnos em mapa 36 × 36, com três CPUs, duas seeds por dificuldade e checkpoint a cada 25 turnos. Todas terminaram por pontuação, sem exceções, falhas de integridade ou divergências de save/load.

| Dificuldade | Seed | Vencedor | Média por turno | Máximo | Checkpoints |
| --- | ---: | --- | ---: | ---: | ---: |
| Fácil | 12345 | Romanos (piloto) | 0,066 s | 0,222 s | 4/4 |
| Fácil | 23456 | Romanos (piloto) | 0,036 s | 0,117 s | 4/4 |
| Padrão | 12345 | Gregos | 0,120 s | 0,399 s | 4/4 |
| Padrão | 23456 | Persas | 0,103 s | 0,476 s | 4/4 |
| Difícil | 12345 | Persas | 0,113 s | 0,344 s | 4/4 |
| Difícil | 23456 | Persas | 0,114 s | 0,412 s | 4/4 |

Uma sétima campanha, Padrão e seed 34567, percorreu 150 turnos. Terminou normalmente por pontuação, com cinco checkpoints idênticos, média de 0,186 s/turno, mediana de 0,183 s e máximo de 0,501 s. As quatro civilizações permaneceram viáveis e alcançaram a progressão tecnológica completa.

O resultado não demonstra balanceamento definitivo: o piloto humano automatizado não reproduz todas as escolhas de uma pessoa. Ele confirma, porém, que as três ramificações de qualidade decisória funcionam sem bônus artificiais e que campanhas completas permanecem estáveis.

## Testes e correções

A suíte completa terminou com **339 testes aprovados**, sem falhas ou testes pulados. Três testes gráficos antigos dependiam de uma composição inicial de unidades que já não existe ou inicializavam apenas fontes, mas consultavam o mouse sem vídeo ativo. Os testes agora criam explicitamente as entidades necessárias e inicializam o Pygame completo, sem mudar a composição inicial da partida.

A comparação semântica de save/load agora inclui `conselheiros_auto`, além de `ativ_auto`, diário, mapa, RNG, entidades e sistemas diplomáticos. A auditoria também rejeita valores não booleanos nessas preferências. O schema de save permanece na versão 4.

## Conclusão

Não foram observados bloqueadores técnicos para a Alpha 0.50. Permanecem para homologação humana a clareza da interface durante uma campanha real e o balanceamento subjetivo das decisões, especialmente guerra, expansão e pontuação; esses aspectos não podem ser concluídos apenas pelo piloto automatizado.
