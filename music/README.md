# Partitura original — TLC-CIV 1.0

Onze temas instrumentais originais, pré-renderizados em OGG estéreo: o menu,
as cinco eras, diplomacia, cidades, combate, vitória e derrota. Cada composição
tem 4–6 movimentos, progressões e motivos próprios, alterações de andamento,
solista, contraponto, harmonia, baixo, dedilhado e duas camadas rítmicas.
Os instrumentos são sintetizados (sem samples, gravações ou melodias de terceiros).

| Contexto | Tema | Instrumentação predominante |
|---|---|---|
| Menu | Horizonte das civilizações | Trompa, violoncelo, piano e cordas |
| Antiga | Rios e primeiras muralhas | Flauta soprada, dulcimer, lira e tambores |
| Medieval | As estradas do reino | Flauta doce, rabeca, alaúde e coro |
| Renascentista | Cartas e oceanos | Oboé, violino, cravo e cordas |
| Industrial | Ferro, vapor e horizontes | Metais, clarinete, piano e percussão mecânica |
| Contemporânea | O mundo conectado | Sintetizadores, piano, mallets e pulso eletrônico |
| Diplomacia | Entre bandeiras | Clarinete, violino e cravo |
| Cidade | Praças e oficinas | Alaúde, flauta doce e mallets |
| Guerra | O peso das fronteiras | Metais, cordas graves, dulcimer e tambores |
| Vitória | O legado permanece | Trompa, violino, piano e coro |
| Derrota | Uma página na história | Violoncelo, oboé e piano |

A faixa da era é a referência no mapa. Diplomacia e administração são ativadas
somente após 4,5 segundos no contexto; a música de guerra acompanha combates
que envolvam o jogador por 45 segundos; mudança de era e resultado têm prioridade.
Crossfade de 1,6 segundo, decodificação em segundo plano, cache de duas faixas
e volume separado dos efeitos. A síntese simples antiga permanece como fallback.

O banco `efeitos.zip` contém 23 efeitos curtos OGG, incluindo cinco impactos
distintos de combate, cliques, produção, conquistas, pesquisa e modernização.

Para regenerar os assets (não necessário para jogar): instale NumPy e FFmpeg e
execute `python tools/generate_music.py` e `python tools/generate_effects.py`.
