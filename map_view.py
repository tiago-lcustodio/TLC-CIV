"""Geometria e identificação sem Pygame para mapa, minimapa e fronteiras."""

LADOS={'N':(0,-1),'S':(0,1),'O':(-1,0),'L':(1,0)}


def bordas_territorio(territorios,explorado,largura=None,tiles=None):
    """Segmentos externos por tile; fronteiras rivais mantêm as duas cores em paralelo."""
    pares=sorted(territorios.items()) if tiles is None else ((p,territorios[p]) for p in tiles if p in territorios)
    for (x,y),dono in pares:
        if (x,y) not in explorado:continue
        for lado,(dx,dy) in LADOS.items():
            viz=((x+dx)%largura,y+dy) if largura else (x+dx,y+dy)
            if territorios.get(viz)!=dono:
                yield (x,y),lado,dono


def retangulo_minimapa(viewport,mundo_largura,mundo_altura):
    vw,vh=viewport[2],viewport[3]
    largura=max(112,min(190,vw//4))
    altura=max(72,min(130,round(largura*mundo_altura/max(1,mundo_largura))))
    # O mapa conhecido ocupa sempre o canto inferior direito, inclusive quando
    # não existe uma ficha de unidade aberta no rodapé.
    return viewport[0]+vw-largura-10,viewport[1]+vh-altura-10,largura,altura


def mundo_no_minimapa(pos,rect,largura,altura):
    x=max(0,min(largura-1,int((pos[0]-rect[0])*largura/max(1,rect[2]))))
    y=max(0,min(altura-1,int((pos[1]-rect[1])*altura/max(1,rect[3]))))
    return x,y


def linhas_no_tile(jogo,jogador,tile):
    """Rótulos somente de camadas que o jogador pode legitimamente enxergar."""
    if tile not in jogador.explorado:return []
    itens=[]
    if jogo.mundo.tile_adjacente_rio(*tile):itens.append(('Rio','azul'))
    if jogo.mundo.tem_estrada(*tile):itens.append(('Estrada','marrom'))
    import trade
    cache={}
    for dono,rota in trade.relacionadas(jogo,jogador):
        pontos=[tuple(p) for p in rota.get('caminho',[])]
        if tile not in pontos:continue
        situacao,_,_=trade.estado(jogo,dono,rota,cache)
        if situacao=='encerrada':continue
        if dono is not jogador and tile not in jogador.visivel:continue
        tipo='Rota comercial local' if rota.get('tipo')=='local' else 'Rota de caravana'
        cor='verde' if rota.get('tipo')=='local' else 'laranja'
        if situacao=='suspensa':tipo+=' suspensa'; cor='cinza'
        if (tipo,cor) not in itens:itens.append((tipo,cor))
    for unidade in jogador.unidades:
        if tile in unidade.rota:
            item=('Trajeto da unidade selecionada','amarelo') if unidade is getattr(jogo,'unidade_selecionada',None) else ('Trajeto de unidade','ciano')
            if item not in itens:itens.append(item)
    return itens
