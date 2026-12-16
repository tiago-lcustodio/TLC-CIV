"""Recursos estratégicos: fontes territoriais, estoques e produção por turno."""
from collections import Counter
from data import RECURSOS_ESTRATEGICOS


def fontes(jogo,jogador):
    resultado=[]; vistos=set()
    for cidade in jogador.cidades:
        for tile in cidade.tiles_territorio:
            if tile in vistos: continue
            vistos.add(tile)
            variante=jogo.mundo.variante_em(*tile) or {}
            recurso=variante.get('recurso_estrategico')
            if recurso not in RECURSOS_ESTRATEGICOS: continue
            definicao=RECURSOS_ESTRATEGICOS[recurso]
            if definicao['tecnologia'] not in jogador.tecnologias: continue
            if jogo.mundo.melhoria_em(*tile)!=definicao['melhoria']: continue
            resultado.append((recurso,tile,cidade.id))
    return resultado


def producao(jogo,jogador):
    return Counter(r for r,_,_ in fontes(jogo,jogador))


def processar(jogo):
    for jogador in jogo.jogadores:
        if jogador.tipo=='barbaro': continue
        for recurso,quantidade in producao(jogo,jogador).items():
            jogador.recursos_estrategicos[recurso]=jogador.recursos_estrategicos.get(recurso,0)+quantidade


def transferir(origem,destino,recurso,quantidade):
    if recurso not in RECURSOS_ESTRATEGICOS or type(quantidade) is not int or quantidade<=0:
        return False
    if origem.recursos_estrategicos.get(recurso,0)<quantidade: return False
    origem.recursos_estrategicos[recurso]-=quantidade
    destino.recursos_estrategicos[recurso]=destino.recursos_estrategicos.get(recurso,0)+quantidade
    return True


def conhecidos(jogo,jogador):
    """Nunca revela fonte fora do mapa explorado nem antes da tecnologia."""
    saida=[]
    for tile,variante in jogo.mundo.variantes.items():
        recurso=variante.get('recurso_estrategico')
        if recurso and tile in jogador.explorado and RECURSOS_ESTRATEGICOS[recurso]['tecnologia'] in jogador.tecnologias:
            saida.append((recurso,tile))
    return sorted(saida)
