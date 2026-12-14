"""Layout determinístico da árvore tecnológica, sem dependência gráfica."""
from data import ERAS
from research import validar_catalogo

LARGURA_NO = 180
ALTURA_NO = 88
PASSO_X = 240
PASSO_Y = 112
MARGEM = 20
TOPO = 48


def dependencias(dados):
    nomes = list(dados.get('pre_requisitos', []))
    nomes.extend(r.get('id') for r in dados.get('requisitos', [])
                 if r.get('tipo') == 'tecnologia')
    if dados.get('tecnologia'):
        nomes.append(dados['tecnologia'])
    return tuple(dict.fromkeys(nomes))


def gerar_layout(catalogo):
    validar_catalogo(catalogo)
    if not catalogo:
        return {'nos': {}, 'arestas': [], 'eras': [], 'largura': 0, 'altura': 0}
    niveis = {}

    def nivel(nome):
        if nome not in niveis:
            era = catalogo[nome]['era']
            anteriores = [nivel(dep) + 1 for dep in dependencias(catalogo[nome])
                          if catalogo[dep]['era'] == era]
            niveis[nome] = max(anteriores, default=0)
        return niveis[nome]

    colunas = []
    faixas = []
    for era in ERAS:
        nomes = [n for n, d in catalogo.items() if d['era'] == era]
        if not nomes:
            continue
        inicio = len(colunas)
        for profundidade in range(max(nivel(n) for n in nomes) + 1):
            colunas.append([n for n in nomes if nivel(n) == profundidade])
        faixas.append((era, MARGEM + inicio*PASSO_X,
                       (len(colunas)-inicio-1)*PASSO_X + LARGURA_NO))

    linhas = max(map(len, colunas))
    nos = {}
    coluna_de = {}
    for i, nomes in enumerate(colunas):
        # Centraliza cada coluna em relação à coluna mais alta.
        deslocamento = (linhas-len(nomes))*PASSO_Y//2
        for k, nome in enumerate(nomes):
            nos[nome] = (MARGEM+i*PASSO_X, TOPO+deslocamento+k*PASSO_Y,
                         LARGURA_NO, ALTURA_NO)
            coluna_de[nome] = i

    fundo = TOPO+(linhas-1)*PASSO_Y+ALTURA_NO
    arestas = []
    faixa_longa = 0
    for destino, dados in catalogo.items():
        dx, dy, dw, dh = nos[destino]
        for origem in dependencias(dados):
            ox, oy, ow, oh = nos[origem]
            a = (ox+ow, oy+oh//2)
            b = (dx, dy+dh//2)
            if coluna_de[destino] == coluna_de[origem]+1:
                meio = (a[0]+b[0])//2
                pontos = (a, (meio,a[1]), (meio,b[1]), b)
            else:
                # Arestas longas contornam as colunas intermediárias por baixo.
                faixa_longa += 1
                y = fundo+18+faixa_longa*12
                pontos = (a, (a[0]+18,a[1]), (a[0]+18,y),
                          (b[0]-18,y), (b[0]-18,b[1]), b)
            arestas.append((origem,destino,pontos))
    return {'nos': nos, 'arestas': arestas, 'eras': faixas,
            'largura': MARGEM*2+(len(colunas)-1)*PASSO_X+LARGURA_NO,
            'altura': fundo+MARGEM+(18+faixa_longa*12 if faixa_longa else 0)}


def limitar_scroll(x, y, largura, altura, layout):
    return (max(0,min(x,max(0,layout['largura']-largura))),
            max(0,min(y,max(0,layout['altura']-altura))))


def centralizar_no(nome, largura, altura, layout):
    x,y,w,h = layout['nos'][nome]
    return limitar_scroll(x+w//2-largura//2,y+h//2-altura//2,
                         largura,altura,layout)
