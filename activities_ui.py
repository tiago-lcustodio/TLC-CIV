"""Painel de atividades: atalhos opcionais para os sistemas existentes."""
import pygame
import activities
import tech_ui
import trade_ui
import policy_ui
import religion_ui


def abrir(jogo):
    jogo.modal='atividades'
    jogo.menu_aberto=None
    jogo.ativ_pagina=0
    jogo.ativ_acoes=[]


def desenhar(jogo):
    linhas=activities.listar(jogo)
    w=min(840,jogo.largura_tela-30); h=min(620,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    pygame.draw.rect(jogo.tela,(48,52,59),r,border_radius=10)
    jogo.ativ_acoes=[]
    def botao(rect,t,acao,valor=None,ativo=True):
        jogo.botao(rect,t,ativo)
        if ativo: jogo.ativ_acoes.append((rect,acao,valor))
    def txt(t,y,fonte=None,largura=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,(230,230,230),r.x+18,y,largura or w-36,1,y+40)
    txt(f'Atividades pendentes ({len(linhas)})',r.y+12,jogo.fonte_grande,w-70)
    botao(pygame.Rect(r.right-45,r.y+12,30,30),'X','fechar')
    txt('Sugestões opcionais. Você pode avançar o turno sem resolvê-las.',r.y+55)
    if h<240 or w<340:
        txt('Amplie a janela para consultar as atividades.',r.y+100)
        return
    n=max(1,(h-150)//62)
    ultima=max(0,(len(linhas)-1)//n)
    jogo.ativ_pagina=min(ultima,max(0,jogo.ativ_pagina))
    y=r.y+94
    for item in linhas[jogo.ativ_pagina*n:(jogo.ativ_pagina+1)*n]:
        pygame.draw.rect(jogo.tela,(61,68,76),(r.x+12,y,w-24,56),border_radius=5)
        txt(item['titulo'],y+4,jogo.fonte_negrito,w-125)
        txt(item['detalhe'],y+25,largura=w-125)
        botao(pygame.Rect(r.right-90,y+13,72,30),'Abrir','abrir',item)
        y+=62
    if not linhas: txt('Nenhuma pendência detectada.',y)
    botao(pygame.Rect(r.x+18,r.bottom-40,40,26),'<','pagina',-1,jogo.ativ_pagina>0)
    botao(pygame.Rect(r.right-58,r.bottom-40,40,26),'>','pagina',1,jogo.ativ_pagina<ultima)
    s=jogo.fonte_pequena.render(f'{jogo.ativ_pagina+1}/{ultima+1}',True,(230,230,230))
    jogo.tela.blit(s,s.get_rect(center=(r.centerx,r.bottom-27)))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal=None; return
    if e.type==pygame.MOUSEWHEEL:
        jogo.ativ_pagina=max(0,jogo.ativ_pagina-e.y); return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.ativ_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='pagina': jogo.ativ_pagina=max(0,jogo.ativ_pagina+valor)
        elif acao=='abrir':
            j=jogo.jogador_humano
            if valor['tipo']=='tecnologia' and j.cidades:
                jogo.modal='tecnologia'; tech_ui.abrir(jogo)
                if valor['alvo']: jogo.tech_foco=valor['alvo']
            elif valor['tipo'] in ('politica','governo') and j.cidades:
                jogo.modal='politica'; policy_ui.abrir(jogo)
                jogo.pol_aba=valor['tipo']
            elif valor['tipo']=='religiao' and j.cidades:
                jogo.modal='religiao'; religion_ui.abrir(jogo)
            elif valor['tipo']=='economia' and j.cidades:
                jogo.modal='economia'; trade_ui.abrir(jogo)
            elif valor['tipo']=='cidade':
                c=jogo.cidade_por_id(valor['alvo'])
                if c in j.cidades:
                    jogo.centralizar_camera(c.x,c.y); jogo.abrir_cidade(c)
            elif valor['tipo']=='unidade':
                u=next((u for u in j.unidades if u.id==valor['alvo']),None)
                if u:
                    jogo.modal=None; jogo.selecionar_unidade(u); jogo.centralizar_camera(u.x,u.y)
        return
