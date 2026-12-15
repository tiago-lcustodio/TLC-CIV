"""Vista ampliada das cidades próprias e inventários paginados."""
import pygame
import city_view as modelo
import city_art
import panel_ui as ui

ABAS=(('edificios','Edifícios'),('territorio','Território'),('guarnicao','Guarnição'))

def abrir(jogo):
    if jogo.cidade_modal is None or jogo.cidade_modal.dono_id!=jogo.jogador_humano.id:
        return
    jogo.modal='vista_cidade'
    jogo.vista_acoes=[]
    jogo.vista_aba='edificios'
    jogo.vista_pagina=0

def linhas(v,aba):
    if aba=='edificios':
        return [('construcao',nome,nome) for nome in v.edificios]
    if aba=='territorio':
        itens=[('melhoria',nome,f'{nome} × {n}') for nome,n in v.melhorias]
        if v.estradas: itens.append(('melhoria','Estrada',f'Estrada: {v.estradas} tiles'))
        return itens
    return [('unidade',nome,f'{nome} × {n}'+(' • fortificada' if fort else ' • não fortificada'))
            for nome,fort,n in v.guarnicao]

def desenhar(jogo):
    c=jogo.cidade_modal
    if c is None or c.dono_id!=jogo.jogador_humano.id:
        jogo.modal=None; jogo.cidade_modal=None; return
    v=modelo.descrever(jogo,c); m=v.miniatura
    w=min(930,jogo.largura_tela-24); h=min(610,jogo.altura_tela-24)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    ui.painel(jogo,r,'status'); jogo.vista_acoes=[]
    x=r.x+16; util=w-32
    def botao(rect,t,a,valor=None,ativo=True,destaque=False):
        ui.botao(jogo,rect,t,ativo,destaque)
        if ativo: jogo.vista_acoes.append((rect,a,valor))
    botao(pygame.Rect(r.right-96,r.y+12,80,27),'Voltar','voltar')
    ui.texto(jogo,c.nome+' — Visão urbana',x,r.y+12,util-90,jogo.fonte_grande,ui.OURO)
    if w<560 or h<420:
        ui.texto(jogo,'Amplie a janela para consultar a visão urbana.',x,r.y+65,util)
        return
    y=r.y+58
    dono=jogo.jogador_humano
    ui.texto(jogo,f'{modelo.PORTES[m.porte]} • População {v.populacao} • {dono.era}'+(' • Capital' if m.capital else ''),x,y,util,jogo.fonte_negrito)
    ui.texto(jogo,f'{modelo.MURALHAS[m.muralha]} | Resistência {v.resistencia}/{v.resistencia_max}'+(' | Revolta' if v.revolta else ' | Ocupada' if v.ocupada else ''),x,y+23,util,cor=ui.ALERTA if v.revolta or v.ocupada else ui.SUAVE)
    ui.barra(jogo,pygame.Rect(x,y+43,util,7),v.resistencia,v.resistencia_max,ui.POSITIVO if v.resistencia==v.resistencia_max else ui.ALERTA)
    y+=62
    esquerda=(util*56)//100; direita=util-esquerda-12
    quadro=pygame.Rect(x,y,esquerda,r.bottom-y-44)
    ui.cartao(jogo,quadro)
    aw=min(quadro.width-16,480); ah=int(aw*280/480)
    lim=quadro.height-65
    if ah>lim: ah=max(1,lim); aw=max(1,int(ah*480/280))
    pos=(quadro.centerx-aw//2,quadro.y+8)
    jogo.tela.blit(city_art.panorama(v,(aw,ah)),pos)
    ui.texto(jogo,'Vista esquemática — não representa cada tile.',quadro.x+8,quadro.bottom-48,quadro.width-16,cor=ui.SUAVE)
    ui.texto(jogo,'O porte e a muralha variam apenas visualmente.',quadro.x+8,quadro.bottom-27,quadro.width-16,cor=ui.SUAVE)
    rx=quadro.right+12
    for i,(aba,rot) in enumerate(ABAS):
        bw=direita//3
        botao(pygame.Rect(rx+i*bw,y,bw-2,27),rot,'aba',aba,destaque=aba==jogo.vista_aba)
    itens=linhas(v,jogo.vista_aba)
    cap=max(1,(quadro.height-68)//30)
    pag,ultima,faixa=ui.pagina(len(itens),cap,jogo.vista_pagina)
    jogo.vista_pagina=pag
    for i,(cat,nome,rot) in enumerate(itens[faixa]):
        yy=y+34+i*30
        ui.cartao(jogo,pygame.Rect(rx,yy,direita,27))
        icone=jogo.assets.desenhar(jogo.tela,cat,nome,(rx+4,yy+3),21)
        dx=29 if icone else 6
        ui.texto(jogo,rot,rx+dx,yy+5,direita-dx-4)
    if not itens:
        ui.texto(jogo,'Nenhum registro.',rx+4,y+43,direita-8,cor=ui.SUAVE)
    by=quadro.bottom-29
    botao(pygame.Rect(rx,by,34,25),'<','pagina',-1,pag>0)
    botao(pygame.Rect(rx+direita-34,by,34,25),'>','pagina',1,pag<ultima)
    ui.texto(jogo,f'{pag+1}/{ultima+1}',rx+42,by+5,direita-84)
    total=sum(n for _,_,n in v.guarnicao)
    fort=sum(n for _,f,n in v.guarnicao if f)
    ui.texto(jogo,f'{len(v.edificios)} edifício(s)  |  {sum(n for _,n in v.melhorias)} melhorias  |  {v.estradas} tiles de estrada  |  {total} unidades ({fort} fortificadas)',x,r.bottom-27,util,cor=ui.SUAVE)

def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal='cidade'; return
    if e.type==pygame.MOUSEWHEEL:
        jogo.vista_pagina=max(0,jogo.vista_pagina-e.y); return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.vista_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='voltar': jogo.modal='cidade'
        elif acao=='aba':
            jogo.vista_aba=valor; jogo.vista_pagina=0
        elif acao=='pagina': jogo.vista_pagina=max(0,jogo.vista_pagina+valor)
        return
