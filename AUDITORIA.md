# Protocolo de homologação — v0.39.1

## Campanha manual na main v0.39.1

Sugestão: mapa 36×36, dificuldade Padrão, três rivais, 100 turnos, seed anotada. Jogue normalmente; não é necessário tentar todas as mecânicas se a estratégia não exigir. Preserve saves intermediários com cópia do arquivo `tlc_civ_save.json` fora do repositório.

| Momento | Registrar |
|---|---|
| Início | Seed, civilização, mapa, dificuldade e rivais |
| A cada 10–20 turnos | Cidades, população, pontuação, tesouro, pesquisa, unidades, tempo percebido de processamento |
| Evento significativo | Guerra, conquista, revolta, fronteiras, comércio, governo, religião; turno e contexto |
| Problema | Turno, passos para reproduzir, screenshot ou traceback, save imediatamente anterior |
| Final | Resultado, turno, classificação, estratégia, aspectos divertidos e frustrantes |

Avalie também a legibilidade de menus, tempos de resposta, comportamento da IA, exploração, escolhas significativas e coerência das regras. Guarde observações de equilíbrio separadas de bugs reproduzíveis.

## Campanhas automatizadas na dev v0.39

1. Smoke: `python simular.py --seeds 12345 --turnos 10 --checkpoint 5`.
2. Campanha: `python simular.py --seeds 12345 --turnos 100 --checkpoint 25`.
3. Lote exploratório: `python simular.py --seeds 12345 23456 34567 --turnos 100 --checkpoint 25`.

A simulação mantém o jogador de referência identificado como humano, usa piloto automático e não declara guerras ofensivas por ele. As IAs continuam podendo declará-las; bárbaros agora procuram alvos de todos os povos sem preferência pelo humano. Não interpretar taxas de vitória como comparação simétrica ou evidência de equilíbrio. O piloto não reproduz escolhas de um jogador humano.

Inspecione `resumo.json` (falhas, resultado, tempo), `metricas.csv` (evolução) e `eventos.json` (sequência de eventos). `lote.json` reúne os resumos. Os checkpoints verificam campos essenciais, incluindo mapa persistente e estado do gerador aleatório, excluindo visibilidade/exploração recalculadas e estruturas derivadas de rios; não são prova de equivalência integral nem teste de determinismo após retomada. A auditoria de invariantes sinaliza suspeitas e não modifica o estado. Duração do turno não inclui renderização, escrita de relatórios ou checkpoint; não equivale a FPS.

## Critérios para avançar à v0.40

- Campanha humana concluída ou bloqueadores reproduzidos e corrigidos.
- Suíte de testes sem falhas; campanha curta e pelo menos uma simulação completa sem exceções ou violações de integridade não explicadas.
- Save/load validado durante campanha e após resultado.
- Registrar problemas de balanceamento; distinguir anomalia de estratégia deliberada.
- Priorizar falhas de integração antes de expandir tecnologias e eras.

Não foram executadas campanhas nesta entrega. Preencher conclusões com os resultados reais, sem inventar métricas.
