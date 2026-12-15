# Arte do TLC-CIV

Atlas original v0.26, expandido na v0.27. A estética usa silhuetas simples, paleta natural, contorno escuro e elementos de alto contraste. Os sprites transparentes têm células de 64 × 64; os tiles cobrem sua célula inteira.

- `atlas.svg`: fonte vetorial editável, grupos nomeados por categoria/nome (elemento title).
- `atlas.png`: versão raster para uso no Pygame. 512 × 448 pixels, paleta com transparência.
- `atlas.json`: mapa de chaves para retângulos [x, y, largura, altura].

Para adicionar uma ilustração, use uma célula livre ou amplie o atlas, mantendo as dimensões e manifesto sincronizados. Use chave correspondente ao nome do catálogo (ex. unidade/Guerreiro). Cores de civilização são desenhadas pelo jogo, não embutidas na arte. Preserve a silhueta em tamanhos de 16 a 34 px e deixe margem nos sprites que não são terrenos.

Para reexportar o SVG após edição, use Inkscape ou, opcionalmente, CairoSVG (`python -m pip install cairosvg` em ambiente de desenvolvimento, fora das dependências do jogo). Exporte no tamanho do viewBox, mantendo transparência. Execute `python -m unittest discover -s tests -v` para validar integridade e cobertura. Não é preciso instalar ferramenta de SVG para jogar.

As ilustrações são originais do projeto, sem assets externos.

### Cidades procedurais (0.39.11)

A miniatura do mapa e a visão ampliada são desenhadas por `city_art.py` usando polígonos, retângulos, elipses e linhas vetoriais. `city_view.py` fornece os parâmetros derivados do jogo; a representação não interfere na partida. O atlas original permanece para os demais sprites e ícones e para fins de compatibilidade. Nenhum PNG novo é necessário.
