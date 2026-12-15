"""Painel de planejamento urbano: fila ordenável e governador opcional."""
import pygame
from data import UNIDADES, CONSTRUCOES
from economy import estimar_turnos
import city_management as gestao
import panel_ui as ui

def abrir(jogo):
    jogo.modal='gestao_cidade'
    jogo.gestao_acoes=[]
    jogo.gestao_categoria='unidade'
    jogo.gestao_pagina=0
    jogo.gestao_msg=''

def desenhar(jogo):
    c=jogo.cidade_modal
    j=jogo.jogador_humano
    w=min(850,jogo.largura_tela-24); h=min(545,jogo.altura_tela-24)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    ui.painel(jogo,r,'status')
    jogo.gestao_acoes=[]
    x=r.x+16; util=w-32
    def botao(rect,t,acao,valor=None,ativo=True,destaque=False):
        ui.botao(jogo,rect,t,ativo,destaque)
        if ativo: jogo.gestao_acoes.append((rect,acao,valor))
    botao(pygame.Rect(r.right-98,r.y+12,82,27),'Voltar','voltar')
    ui.texto(jogo,f'{c.nome} — Planejamento',x,r.y+12,util-90,jogo.fonte_grande,ui.OURO)
    if w<560 or h<430:
        ui.texto(jogo,'Amplie a janela para organizar a fila.',x,r.y+65,util)
        return
    rend=jogo.rendimentos_cidade(c)
    taxa=rend['producao']
    eta=estimar_turnos(c.custo_producao_atual,c.producao_investida,taxa) if c.producao_nome else None
    atual=(f'{c.producao_nome} • {c.producao_investida}/{c.custo_producao_atual} • '+
           ('aguarda conclusão' if eta==0 else 'paralisada' if eta is None else f'~{eta}t')) if c.producao_nome else 'Ociosa'
    if c.em_revolta or c.ocupada(jogo.turno): atual+=' • suspensa por instabilidade'
    ui.cartao(jogo,pygame.Rect(x,r.y+56,util,60))
    ui.texto(jogo,f'Produção atual: {atual}',x+10,r.y+62,util-20)
    ui.barra(jogo,pygame.Rect(x+10,r.y+86,util-20,7),c.producao_investida,c.custo_producao_atual,ui.POSITIVO)
    ui.texto(jogo,f'Produção {taxa:+d}/t  |  Alimento {rend["alimento"]:+d}/t  |  População {c.populacao}',x+10,r.y+96,util-20)
    cw=(util-12)//2; rx=x+cw+12
    y=r.y+126
    ui.texto(jogo,f'Fila ({len(c.fila_producao)}/{gestao.LIMITE_FILA})',x,y,cw,jogo.fonte_negrito)
    ui.texto(jogo,'Adicionar projeto',rx,y,cw,jogo.fonte_negrito)
    for i,(cat,nome) in enumerate(c.fila_producao):
        yy=y+28+i*30
        ui.cartao(jogo,pygame.Rect(x,yy,cw,27))
        ui.texto(jogo,f'{i+1}. {nome}',x+7,yy+5,cw-98)
        for off,rot,acao,ativo in [(0,'↑','subir',i>0),(30,'↓','descer',i<len(c.fila_producao)-1),(60,'X','remover',True)]:
            botao(pygame.Rect(x+cw-90+off,yy+1,27,25),rot,acao,i,ativo)
    if not c.fila_producao:
        ui.texto(jogo,'Nenhum projeto na fila.',x,y+34,cw,cor=ui.SUAVE)
    for i,(cat,label) in enumerate([('unidade','Unidades'),('construcao','Edifícios')]):
        botao(pygame.Rect(rx+i*(cw//2),y+24,cw//2-3,25),label,'categoria',cat,destaque=cat==jogo.gestao_categoria)
    cat=jogo.gestao_categoria
    nomes=[n for n,d in (UNIDADES if cat=='unidade' else CONSTRUCOES).items() if not d.get('somente_barbaros')]
    cap=max(1,min(5,(h-318)//25))
    pag,ultima,fatia=ui.pagina(len(nomes),cap,jogo.gestao_pagina)
    jogo.gestao_pagina=pag
    for i,nome in enumerate(nomes[fatia]):
        ok,motivo=gestao.verificar_fila(c,j,jogo,cat,nome)
        yy=y+54+i*25
        rect=pygame.Rect(rx,yy,cw,23)
        ui.botao(jogo,rect,('+ ' if ok else '— ')+nome,ok)
        # Bloqueados continuam consultáveis para explicar o requisito.
        jogo.gestao_acoes.append((rect,'adicionar',(cat,nome)))
    py=y+54+cap*25+2
    botao(pygame.Rect(rx,py,33,23),'<','pagina',-1,pag>0)
    botao(pygame.Rect(rx+cw-33,py,33,23),'>','pagina',1,pag<ultima)
    ui.texto(jogo,f'{pag+1}/{ultima+1}',rx+42,py+4,cw-82)
    by=r.bottom-94
    # Head-of-line reason remains visible even after reopening the panel.
    aviso=''
    if c.fila_producao and not c.producao_nome:
        cat,nome=c.fila_producao[0]
        ok,motivo=c.verificar_producao(cat,nome,j,jogo)
        if not ok: aviso=f'Fila bloqueada: {nome} — {motivo}'
    ui.texto(jogo,jogo.gestao_msg or aviso or 'A fila tem prioridade; o próximo projeto inicia no turno seguinte.',x,by-22,util,cor=ui.OURO if jogo.gestao_msg or aviso else ui.SUAVE)
    botao(pygame.Rect(x,by,cw,30),'Governador: '+('ligado' if c.governador else 'desligado'),'governador',destaque=c.governador)
    botao(pygame.Rect(rx,by,cw,30),'Retomar automação' if c.fila_suspensa else 'Suspender automação','suspender',destaque=c.fila_suspensa)
    ui.texto(jogo,'Governador escolhe produção apenas se ociosa e sem fila; não gasta ouro.',x,by+39,util,cor=ui.SUAVE)
    ui.texto(jogo,'Suspensão não interrompe obra ativa. Comandos manuais permanecem disponíveis.',x,by+57,util,cor=ui.SUAVE)

def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal='cidade'; return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    c=jogo.cidade_modal; j=jogo.jogador_humano
    for rect,acao,valor in jogo.gestao_acoes:
        if not rect.collidepoint(e.pos): continue
        jogo.gestao_msg=''
        if acao=='voltar': jogo.modal='cidade'
        elif c.dono_id!=j.id: return
        elif acao=='governador': c.governador=not c.governador
        elif acao=='suspender': c.fila_suspensa=not c.fila_suspensa
        elif acao=='categoria': jogo.gestao_categoria=valor; jogo.gestao_pagina=0
        elif acao=='pagina': jogo.gestao_pagina+=valor
        elif acao=='adicionar': _,jogo.gestao_msg=gestao.enfileirar(c,j,jogo,*valor)
        elif acao in ('subir','descer','remover'):
            gestao.editar(c,j,valor,{'subir':-1,'descer':1,'remover':None}[acao])
        return
