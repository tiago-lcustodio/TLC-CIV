"""Painel de cultura e camada de fronteiras, sem revelar cidades ocultas."""
import pygame
import culture
import panel_ui as ui


def abrir(jogo):
    jogo.cult_pagina=0
    jogo.cult_acoes=[]
    jogo.cult_aba='cidades'
    jogo.modal='cultura'


def nome_povo(jogo,uid):
    h=jogo.jogador_humano
    j=next((j for j in jogo.jogadores if j.uid==uid),None)
    if j is None or (j is not h and uid not in h.contatos_diplomaticos): return 'Povo desconhecido'
    return j.civilizacao


def desenhar(jogo):
    h=jogo.jogador_humano
    w=min(860,jogo.largura_tela-30); altura=min(650,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-altura)//2,w,altura)
    cor=ui.painel(jogo,r,'cultura')
    x=r.x+18; util=w-36
    jogo.cult_acoes=[]
    def txt(t,y,fonte=None,cor=ui.TEXTO):
        ui.texto(jogo,t,x,y,util,fonte,cor)
    def botao(rect,t,acao,valor=None,ativo=True,destaque=False):
        ui.botao(jogo,rect,t,ativo,destaque,'cultura')
        if ativo: jogo.cult_acoes.append((rect,acao,valor))
    ui.texto(jogo,'Cultura e fronteiras',x,r.y+12,util-160,jogo.fonte_grande,cor)
    botao(pygame.Rect(r.right-165,r.y+10,108,30),'Mapa (C)','mapa',destaque=getattr(jogo,'mapa_cultura',False))
    botao(pygame.Rect(r.right-45,r.y+10,30,30),'X','fechar')
    if w<425 or altura<385:
        txt('Amplie a janela para consultar cultura.',r.y+65); return
    for i,(aba,nome) in enumerate([('cidades','Minhas cidades'),('influencia','Influência cultural')]):
        botao(pygame.Rect(x+i*(util//2),r.y+58,util//2-4,30),nome,'aba',aba,destaque=jogo.cult_aba==aba)
    total=sum(c.cultura_total for c in h.cidades)
    taxa=sum(culture.taxa(jogo,c) for c in h.cidades)
    txt(f'Cultura produzida: {total} | +{taxa}/turno | Reserva local para expansão',r.y+101,jogo.fonte_negrito)
    txt('Monumento +2; Templo, Biblioteca e Praça +1; Festival +2.',r.y+126,cor=ui.SUAVE)
    if jogo.cult_aba=='cidades':
        cidades=list(h.cidades)
        passo=93
    else:
        cidades=[c for c in jogo.cidades if c.dono_id==h.id or (c.x,c.y) in h.visivel]
        passo=88
    y=r.y+151
    cap=max(1,(r.bottom-47-y)//passo)
    jogo.cult_pagina,ultima,faixa=ui.pagina(len(cidades),cap,jogo.cult_pagina)
    for c in cidades[faixa]:
        ui.cartao(jogo,pygame.Rect(x,y,util,passo-5),cor)
        dono=next(j for j in jogo.jogadores if j.id==c.dono_id)
        ui.texto(jogo,f'{c.nome} · {dono.civilizacao}',x+9,y+6,util-112,jogo.fonte_negrito)
        botao(pygame.Rect(r.right-100,y+8,78,26),'Localizar','localizar',c.id)
        if jogo.cult_aba=='cidades':
            p=culture.proximo(jogo,c); custo=culture.custo(c,p) if p else 0
            detalhe=f'+{culture.taxa(jogo,c)}/t | Reserva {c.cultura_reserva} | Patrimônio {c.cultura_total}'
            ui.texto(jogo,detalhe,x+9,y+27,util-22)
            fontes=', '.join(f'{k} +{v}' for k,v in culture.componentes(jogo,c).items() if v)
            ui.texto(jogo,fontes,x+9,y+46,util-22,cor=ui.SUAVE)
            rotulo=f'Alvo possível {p}: {c.cultura_reserva}/{custo}' if p else 'Sem tile neutro contíguo disponível'
            ui.texto(jogo,rotulo,x+9,y+65,util-22,cor=ui.SUAVE)
            if custo: ui.barra(jogo,pygame.Rect(x+9,y+82,util-20,4),c.cultura_reserva,custo,cor)
        else:
            p,uid=culture.pressao(jogo,c)
            propria=c.pressao_cultural.get(dono.uid,0)
            linhas=' · '.join(f'{nome_povo(jogo,u)} {v}' for u,v in sorted(c.pressao_cultural.items(),key=lambda kv:-kv[1]))
            ui.texto(jogo,linhas or 'Pressão ainda não calculada',x+9,y+28,util-22)
            ui.texto(jogo,f'Pressão própria {propria} | Rival: {nome_povo(jogo,uid) if uid else "—"}',x+9,y+47,util-22,cor=ui.SUAVE)
            ui.texto(jogo,'Cultura suspensa por instabilidade' if c.em_revolta or c.ocupada(jogo.turno) else f'Lealdade: −{p}/turno por pressão cultural' if p else 'Sem penalidade cultural',x+9,y+65,util-22,cor=ui.ALERTA if p else ui.POSITIVO)
        y+=passo
    if not cidades: txt('Nenhuma cidade disponível.',y)
    by=r.bottom-38
    botao(pygame.Rect(x,by,42,26),'<','pagina',-1,jogo.cult_pagina>0)
    botao(pygame.Rect(r.right-60,by,42,26),'>','pagina',1,jogo.cult_pagina<ultima)
    s=jogo.fonte_pequena.render(f'{jogo.cult_pagina+1}/{ultima+1}',True,ui.SUAVE)
    jogo.tela.blit(s,s.get_rect(center=(r.centerx,by+13)))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: jogo.modal=None; return
    if e.type==pygame.MOUSEWHEEL:
        jogo.cult_pagina=max(0,jogo.cult_pagina-e.y); return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.cult_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='mapa':
            jogo.mapa_cultura=not getattr(jogo,'mapa_cultura',False)
            if jogo.mapa_cultura: jogo.mapa_religiao=False
            jogo.modal=None
        elif acao=='aba': jogo.cult_aba=valor; jogo.cult_pagina=0
        elif acao=='pagina': jogo.cult_pagina=max(0,jogo.cult_pagina+valor)
        elif acao=='localizar':
            c=jogo.cidade_por_id(valor)
            if c: jogo.centralizar_camera(c.x,c.y); jogo.modal=None
        return


def desenhar_mapa(jogo,tamanho):
    if not getattr(jogo,'mapa_cultura',False): return
    h=jogo.jogador_humano
    ocupados=culture.ocupacoes(jogo)
    for c in h.cidades:
        p=next(iter(culture.candidatos(jogo,c,ocupados)),None)
        if p is None or p not in h.visivel: continue
        x,y=jogo.tile_para_tela(*p)
        pygame.draw.rect(jogo.tela,(244,192,109),(x+3,y+3,tamanho-6,tamanho-6),3,border_radius=4)
        pygame.draw.circle(jogo.tela,(244,192,109),(x+tamanho//2,y+tamanho//2),4)
    for c in jogo.cidades:
        if (c.x,c.y) not in h.visivel: continue
        p,_=culture.pressao(jogo,c)
        if p:
            x,y=jogo.tile_para_tela(c.x,c.y)
            pygame.draw.rect(jogo.tela,(236,117,89),(x+1,y+1,tamanho-2,tamanho-2),3,border_radius=4)
    legenda=jogo.fonte_pequena.render('Cultura · ouro: possível expansão | vermelho: pressão rival | C: ocultar',True,(245,233,219))
    x,y=jogo.viewport.x+8,jogo.viewport.y+8
    pygame.draw.rect(jogo.tela,(39,31,29),(x,y,legenda.get_width()+12,legenda.get_height()+8),border_radius=4)
    jogo.tela.blit(legenda,(x+6,y+4))
