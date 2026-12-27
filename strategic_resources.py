"""Recursos estratégicos: fontes territoriais, estoques e produção por turno."""
from collections import Counter
from data import RECURSOS_ESTRATEGICOS


# Nem toda unidade depende de insumos raros: deve haver opções alternativas
# em cada era, mesmo para uma civilização sem jazidas.
CUSTOS_UNIDADES={
    'Cavalaria':{'Cavalos':1}, 'Espadachim':{'Ferro':1},
    'Cavaleiro':{'Cavalos':1,'Ferro':1}, 'Couraceiro':{'Cavalos':2},
    'Canhão':{'Ferro':1}, 'Cavalaria Moderna':{'Petróleo':1},
    'Artilharia':{'Carvão':1},
    'Tanque':{'Petróleo':2,'Ferro':1},
    'Artilharia de Foguetes':{'Petróleo':1},
}


def custo_unidade(nome):
    return CUSTOS_UNIDADES.get(nome,{})


def descrever_custo(nome):
    return ', '.join(f'{q} {r}' for r,q in custo_unidade(nome).items())


def verificar_unidade(jogador,nome):
    for r,q in custo_unidade(nome).items():
        if jogador.recursos_estrategicos.get(r,0)<q:
            return False,f'Requer {q} {r} (estoque: {jogador.recursos_estrategicos.get(r,0)}).'
    return True,''


def consumir_unidade(jogador,nome):
    if not verificar_unidade(jogador,nome)[0]: return False
    for r,q in custo_unidade(nome).items():
        jogador.recursos_estrategicos[r]-=q
    return True


def saldo_livre_planejamento(jogador,recurso):
    reservado=sum(custo_unidade(c.producao_nome).get(recurso,0)
                  for c in jogador.cidades if c.producao_tipo=='unidade')
    return jogador.recursos_estrategicos.get(recurso,0)-reservado


def capacidade(jogador):
    """Limite por tipo de recurso, não por estoque total."""
    return 8+2*len(jogador.cidades)


def permite_saldo(jogador,recurso,saldo):
    atual=jogador.recursos_estrategicos.get(recurso,0)
    # Estoques legados acima do limite são preservados, mas não podem crescer.
    return 0<=saldo<=max(atual,capacidade(jogador))


def fontes(jogo,jogador):
    from economy import melhorias_trabalhadas
    resultado=[]; vistos=set()
    for cidade in jogador.cidades:
        if cidade.em_revolta or cidade.ocupada(jogo.turno): continue
        for tipo,x,y,_ in melhorias_trabalhadas(jogo,cidade)[0]:
            tile=(x,y)
            if tile in vistos: continue
            vistos.add(tile)
            variante=jogo.mundo.variante_em(*tile) or {}
            recurso=variante.get('recurso_estrategico')
            if recurso not in RECURSOS_ESTRATEGICOS: continue
            definicao=RECURSOS_ESTRATEGICOS[recurso]
            if definicao['tecnologia'] not in jogador.tecnologias: continue
            if tipo!=definicao['melhoria']: continue
            resultado.append((recurso,tile,cidade.id))
    return resultado


def producao(jogo,jogador):
    return Counter(r for r,_,_ in fontes(jogo,jogador))


def processar(jogo):
    for jogador in jogo.jogadores:
        if jogador.tipo=='barbaro': continue
        for recurso,quantidade in producao(jogo,jogador).items():
            atual=jogador.recursos_estrategicos.get(recurso,0)
            jogador.recursos_estrategicos[recurso]=atual+min(quantidade,max(0,capacidade(jogador)-atual))


def transferir(origem,destino,recurso,quantidade):
    if origem is destino or recurso not in RECURSOS_ESTRATEGICOS or type(quantidade) is not int or quantidade<=0:
        return False
    if origem.recursos_estrategicos.get(recurso,0)<quantidade: return False
    if not permite_saldo(destino,recurso,destino.recursos_estrategicos.get(recurso,0)+quantidade): return False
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


def variante_conhecida(mundo,jogador,x,y):
    """Recursos estratégicos ocultos não aparecem nem concedem bônus."""
    obter=getattr(mundo,'variante_em',None)
    variante=obter(x,y) if obter else None
    if variante and jogador is not None:
        requisito=RECURSOS_ESTRATEGICOS.get(variante.get('recurso_estrategico'),{}).get('tecnologia')
        if requisito and requisito not in jogador.tecnologias: return None
    return variante


def filtrar_bonus(mundo,jogador,x,y,melhoria,resultado):
    bonus,fontes=resultado
    obter=getattr(mundo,'variante_em',None)
    variante=obter(x,y) if obter else None
    if variante and not variante_conhecida(mundo,jogador,x,y) and melhoria in variante.get('melhorias_ativadoras',[]):
        bonus=dict(bonus)
        for k,v in variante.get('modificadores',{}).items(): bonus[k]=bonus.get(k,0)-v
        fontes=[f for f in fontes if f!=variante['nome']]
    return bonus,fontes
