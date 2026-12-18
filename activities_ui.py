"""Central de atividades, caixa de avisos e crônicas da partida."""
import pygame
import activities
import diario
import tech_ui
import trade_ui
import policy_ui
import religion_ui
import diplomacy_ui

TABS = [('pendencias', 'Pendências'), ('avisos', 'Avisos'), ('cronicas', 'Crônicas')]
ICONES = {
    'unidade': ('unidade', 'Guerreiro'), 'combate': ('unidade', 'Guerreiro'),
    'cidade': ('cidade', 'Comum'), 'tecnologia': ('recurso', 'ciencia'),
    'politica': ('recurso', 'lealdade'), 'governo': ('cidade', 'Capital'),
    'religiao': ('recurso', 'fe'), 'economia': ('recurso', 'ouro'),
    'diplomacia': ('recurso', 'lealdade'), 'geral': ('recurso', 'producao'),
}


def abrir(jogo, aba='pendencias', linhas=None):
    jogo.modal='atividades'
    jogo.menu_aberto=None
    jogo.ativ_pagina=0
    jogo.ativ_acoes=[]
    jogo.ativ_aba=aba
    jogo.ativ_detalhe=None
    jogo.ativ_snapshot=list(linhas) if linhas is not None else (activities.listar(jogo) if aba=='pendencias' else None)
    if jogo.ativ_snapshot is not None: activities.marcar_contextos_lidos(jogo,jogo.ativ_snapshot)


def fechar(jogo):
    """Fecha de verdade e impede o autoabrir novamente durante o mesmo turno."""
    jogo.modal=None
    jogo.ativ_snapshot=None
    jogo._ativ_auto_pendente=False
    jogo._ativ_auto_suspenso_turno=jogo.turno


def _icone(jogo, item, x, y):
    categoria, nome = ICONES.get(item.get('tipo'), ICONES['geral'])
    if item.get('atacante'):
        categoria, nome = 'unidade', item['atacante']
    jogo.assets.desenhar(jogo.tela, categoria, nome, (x, y), 30)


def desenhar(jogo):
    w=min(850,jogo.largura_tela-30); h=min(650,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    pygame.draw.rect(jogo.tela,(48,52,59),r,border_radius=10)
    pygame.draw.rect(jogo.tela,jogo.jogador_humano.cor,r,1,border_radius=10)
    jogo.ativ_acoes=[]
    def botao(rect,t,acao,valor=None,ativo=True,cor=None):
        jogo.botao(rect,t,ativo,cor)
        if ativo: jogo.ativ_acoes.append((rect,acao,valor))
    def txt(t,x,y,fonte=None,largura=None,altura=38,cor=(230,230,230)):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,
                                    largura or w-36,1,y+altura)
    txt('Atividades e diário',r.x+18,r.y+10,jogo.fonte_grande,w-75)
    botao(pygame.Rect(r.right-45,r.y+12,30,30),'X','fechar')
    if h<290 or w<340:
        txt('Amplie a janela para consultar o diário.',r.x+18,r.y+60)
        return
    pendencias=jogo.ativ_snapshot if getattr(jogo,'ativ_snapshot',None) is not None else activities.listar(jogo)
    avisos=diario.nao_lidos(jogo)
    labels=(f'Pendências ({len(pendencias)})',f'Avisos ({avisos})','Crônicas')
    largura_aba=(w-40)//3
    for i,(aba,_) in enumerate(TABS):
        botao(pygame.Rect(r.x+16+i*(largura_aba+4),r.y+50,largura_aba,30),
              labels[i],'aba',aba,cor=(94,77,48) if jogo.ativ_aba==aba else None)

    if jogo.ativ_detalhe is not None:
        item=jogo.ativ_detalhe
        botao(pygame.Rect(r.x+16,r.y+91,86,28),'Voltar','voltar')
        txt(diario.data_texto(item),r.x+112,r.y+97,largura=w-140)
        y=r.y+135
        if item.get('atacante') and item.get('defensor'):
            jogo.assets.desenhar(jogo.tela,'unidade',item['atacante'],(r.x+20,y),32)
            jogo.assets.desenhar(jogo.tela,'unidade',item['defensor'],(r.x+70,y),32)
            y+=42
        linhas=[l for par in item['texto'].splitlines() for l in jogo.quebrar_texto(par,jogo.fonte,w-40)]
        passo=jogo.fonte.get_linesize()+4
        n=max(1,(r.bottom-54-y)//passo)
        ultima=max(0,(len(linhas)-1)//n)
        jogo.ativ_pagina=min(ultima,max(0,jogo.ativ_pagina))
        for linha in linhas[jogo.ativ_pagina*n:(jogo.ativ_pagina+1)*n]:
            jogo.tela.blit(jogo.fonte.render(linha,True,(235,235,235)),(r.x+20,y))
            y+=passo
    else:
        if jogo.ativ_aba=='pendencias':
            linhas=pendencias
            texto='Sugestões opcionais; o turno nunca exige resolvê-las.'
            botao(pygame.Rect(r.right-174,r.y+88,158,28),
                  'Autoabrir: '+('Sim' if jogo.ativ_auto else 'Não'),'auto')
            vazio='Nenhuma pendência detectada.'
        elif jogo.ativ_aba=='avisos':
            linhas=list(reversed(jogo.notificacoes))
            texto=f'{avisos} não lido(s) · {len(linhas)} registrado(s)'
            botao(pygame.Rect(r.right-174,r.y+88,158,28),'Marcar todos lidos','ler_todos',ativo=avisos>0)
            vazio='Nenhum aviso registrado.'
        else:
            linhas=list(reversed(jogo.cronicas))
            texto='Acontecimentos dos povos conhecidos; mais recentes primeiro.'
            vazio='Nenhuma crônica registrada nesta partida.'
        txt(texto,r.x+18,r.y+89,largura=w-200 if jogo.ativ_aba!='cronicas' else w-36,altura=40)
        y=r.y+132
        n=max(1,(h-180)//68)
        ultima=max(0,(len(linhas)-1)//n)
        jogo.ativ_pagina=min(ultima,max(0,jogo.ativ_pagina))
        for item in linhas[jogo.ativ_pagina*n:(jogo.ativ_pagina+1)*n]:
            pend=jogo.ativ_aba=='pendencias'
            novo=jogo.ativ_aba=='avisos' and not item['lido']
            pygame.draw.rect(jogo.tela,(78,73,55) if novo else (61,68,76),
                             (r.x+12,y,w-24,62),border_radius=5)
            _icone(jogo,item,r.x+18,y+16)
            if pend:
                titulo=item['titulo']; detalhe=item['detalhe']
            else:
                titulo=diario.data_texto(item)
                if jogo.ativ_aba=='avisos': titulo+=' · '+('Novo' if novo else 'Lido')
                detalhe=item['texto']
            txt(titulo,r.x+58,y+4,jogo.fonte_negrito,w-164,altura=19)
            txt(detalhe,r.x+58,y+25,largura=w-164,altura=35)
            botao(pygame.Rect(r.right-84,y+16,66,30),'Abrir' if pend else 'Ler',
                  'abrir' if pend else 'detalhe',item)
            y+=68
        if not linhas: txt(vazio,r.x+18,y)
    botao(pygame.Rect(r.x+18,r.bottom-38,40,26),'<','pagina',-1,jogo.ativ_pagina>0)
    botao(pygame.Rect(r.right-58,r.bottom-38,40,26),'>','pagina',1,jogo.ativ_pagina<ultima)
    s=jogo.fonte_pequena.render(f'{jogo.ativ_pagina+1}/{ultima+1}',True,(230,230,230))
    jogo.tela.blit(s,s.get_rect(center=(r.centerx,r.bottom-25)))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if jogo.ativ_detalhe is not None:
            jogo.ativ_detalhe=None; jogo.ativ_pagina=0
        else: fechar(jogo)
        return
    if e.type==pygame.MOUSEWHEEL:
        jogo.ativ_pagina=max(0,jogo.ativ_pagina-e.y); return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.ativ_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar':
            fechar(jogo)
        elif acao=='pagina': jogo.ativ_pagina=max(0,jogo.ativ_pagina+valor)
        elif acao=='aba':
            jogo.ativ_aba=valor; jogo.ativ_detalhe=None; jogo.ativ_pagina=0
            jogo.ativ_snapshot=activities.listar(jogo) if valor=='pendencias' else None
            if jogo.ativ_snapshot is not None: activities.marcar_contextos_lidos(jogo,jogo.ativ_snapshot)
        elif acao=='auto': jogo.ativ_auto=not jogo.ativ_auto
        elif acao=='ler_todos': diario.marcar_todos(jogo)
        elif acao=='voltar': jogo.ativ_detalhe=None; jogo.ativ_pagina=0
        elif acao=='detalhe':
            jogo.ativ_detalhe=valor; jogo.ativ_pagina=0
            if jogo.ativ_aba=='avisos': valor['lido']=True
        elif acao=='abrir':
            j=jogo.jogador_humano
            if valor['tipo']=='diplomacia':
                diplomacy_ui.abrir_propostas(jogo,valor['alvo'])
            elif valor['tipo']=='tecnologia' and j.cidades:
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
                    if jogo.ativ_auto: jogo._ativ_unidade_retorno=u.id
            if jogo.modal not in (None,'atividades') and jogo.ativ_auto:
                jogo._ativ_auto_pendente=True
        return
