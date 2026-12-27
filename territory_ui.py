"""Painel de obras e previsão dos rendimentos."""
import pygame
import territory
from data import MELHORIAS
import visual

ROTULOS={'alimento':'alimento','producao':'produção','ouro':'ouro','ciencia':'ciência','fe':'fé'}


def abrir(jogo):
    jogo.obras_pagina=0
    jogo.obras_mensagem=''
    jogo.obras_acoes=[]
    jogo.modal='obras'


def desenhar(jogo):
    u=jogo.unidade_selecionada
    largura=min(660,jogo.largura_tela-30)
    altura=min(560,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(jogo.tela,(48,52,59),caixa,border_radius=10)
    x=caixa.x+18
    util=caixa.width-36
    jogo.obras_acoes=[]
    fechar=pygame.Rect(caixa.right-84,caixa.y+12,66,28)
    jogo.botao(fechar,'Fechar')
    jogo.obras_acoes.append((fechar,'fechar',None))
    jogo.desenhar_texto_quebrado('Melhorias territoriais',jogo.fonte_grande,(245,235,190),x,caixa.y+12,util-75,0,caixa.y+46)
    if u is None:
        return
    j=jogo.jogador_humano
    resumo=f'{u.tipo} ({u.x}, {u.y}) | Ouro: {j.ouro}'
    if u.tipo=='Trabalhador':
        resumo+=f' | Obras restantes: {u.melhorias_restantes}'
    jogo.desenhar_texto_quebrado(resumo,jogo.fonte_pequena,(220,220,225),x,caixa.y+52,util,0,caixa.y+77)
    opcoes=territory.opcoes(jogo,j,u)
    linhas=max(1,(altura-148)//60)
    ultima=max(0,(len(opcoes)-1)//linhas)
    pagina=min(ultima,max(0,jogo.obras_pagina))
    jogo.obras_pagina=pagina
    y=caixa.y+80
    for tipo,tile,ok,motivo in opcoes[pagina*linhas:(pagina+1)*linhas]:
        rect=pygame.Rect(x,y,util,28)
        nome=f'{tipo} — ({tile[0]}, {tile[1]})'
        if tipo!='Estrada':
            visual.botao_item(jogo,rect,nome,ok,'melhoria',tipo)
        else:
            jogo.botao(rect,nome,ok)
        if ok and tipo!='Estrada':
            from strategic_resources import filtrar_bonus
            bonus,fontes=filtrar_bonus(jogo.mundo,j,*tile,tipo,jogo.mundo.prever_bonus_melhoria(*tile,tipo))
            detalhe=', '.join(f'{v:+d} {ROTULOS.get(k,k)}/t' for k,v in bonus.items() if v)
            custo=MELHORIAS[tipo].get('custo_ouro',0)
            if custo: detalhe+=f' | Custo: {custo} ouro'
            if len(fontes)>1: detalhe+=' | '+', '.join(fontes[1:])
        elif ok:
            detalhe='Movimento facilitado; conexão à capital pode gerar bônus.'
        else:
            detalhe=motivo
        jogo.desenhar_texto_quebrado(detalhe,jogo.fonte_pequena,(205,225,202) if ok else (235,194,145),x+4,y+30,util-8,0,y+59)
        jogo.obras_acoes.append((rect,'obra',(tipo,tile)))
        y+=60
    by=caixa.bottom-54
    for dx,label,passo,ativo in [(0,'<',-1,pagina>0),(util-42,'>',1,pagina<ultima)]:
        rect=pygame.Rect(x+dx,by,42,24)
        jogo.botao(rect,label,ativo)
        if ativo: jogo.obras_acoes.append((rect,'pagina',passo))
    surf=jogo.fonte_pequena.render(f'{pagina+1}/{ultima+1}',True,(225,225,225))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+12)))
    jogo.desenhar_texto_quebrado(jogo.obras_mensagem,jogo.fonte_pequena,(245,210,150),x,caixa.bottom-25,util,0,caixa.bottom-4)


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal=None
        return
    if e.type==pygame.MOUSEWHEEL:
        jogo.obras_pagina=max(0,jogo.obras_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1:
        return
    for rect,acao,valor in jogo.obras_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar':
            jogo.modal=None
        elif acao=='pagina':
            jogo.obras_pagina=max(0,jogo.obras_pagina+valor)
        else:
            ok,motivo=territory.executar(jogo,jogo.jogador_humano,jogo.unidade_selecionada,*valor)
            jogo.mensagem=motivo
            jogo.obras_mensagem=motivo
            if ok:
                if jogo.unidade_selecionada: jogo.unidade_selecionada.automatizada=False
                jogo.modal=None
        return
