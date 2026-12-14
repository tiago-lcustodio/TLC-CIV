"""Interface paginada de contatos e acordos."""
import pygame
import diplomacy
from players import Jogador


def abrir(jogo):
    jogo.dip_pagina=0
    jogo.dip_foco=None
    jogo.dip_msg=''
    jogo.dip_confirmar=False
    jogo.dip_acoes=[]


def desenhar(jogo):
    largura=min(860,jogo.largura_tela-40)
    altura=min(620,jogo.altura_tela-40)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(jogo.tela,(47,51,58),caixa,border_radius=10)
    j=jogo.jogador_humano
    x=caixa.x+20
    util=caixa.width-40
    jogo.dip_acoes=[]
    def txt(s,y,fonte=None,cor=(225,225,225),limite=None):
        jogo.desenhar_texto_quebrado(s,fonte or jogo.fonte_pequena,cor,x,y,util if limite is None else limite,0,y+27)
    def botao(rect,label,acao,valor=None,ativo=True):
        jogo.botao(rect,label,ativo)
        if ativo: jogo.dip_acoes.append((rect,acao,valor))
    txt('Diplomacia',caixa.y+15,jogo.fonte_grande,(245,235,190),util-55)
    botao(pygame.Rect(caixa.right-48,caixa.y+12,30,30),'X','fechar')
    outro=jogo.jogador_por_uid(jogo.dip_foco) if jogo.dip_foco else None
    if outro and diplomacy.conhecidos(j,outro):
        if altura<480 or largura<340:
            txt('Amplie a janela para negociar.',caixa.y+70)
            botao(pygame.Rect(x,caixa.bottom-47,120,30),'Voltar','voltar')
            return
        txt(outro.nome if outro.tipo=='cidade_estado' else outro.civilizacao,caixa.y+62,jogo.fonte_grande)
        txt(f'Líder: {outro.lider_nome or "—"}',caixa.y+99)
        humor=outro.humor_com(j.uid)
        txt(f'Relação conosco: {Jogador.texto_humor(humor)} ({humor:+d})',caixa.y+125)
        guerra=diplomacy.em_guerra(j,outro)
        txt(diplomacy.estado(j,outro),caixa.y+151,cor=(240,140,125) if guerra else (180,220,190))
        tregua=diplomacy.tregua_restante(jogo,j,outro)
        txt(f'Tesouro: {j.ouro} ouro | Trégua: {tregua} turno(s)' if tregua else f'Tesouro: {j.ouro} ouro',caixa.y+177)
        y=caixa.y+205
        if guerra:
            txt(f'Guerra há {diplomacy.duracao_guerra(jogo,j,outro)} turno(s).',y)
            botao(pygame.Rect(x,y+33,util,32),'Propor tratado de paz','paz',outro.uid)
            txt('Paz restaura fronteiras fechadas e impõe trégua de 10 turnos.',y+70)
        elif jogo.dip_confirmar:
            txt('Confirmar declaração? Acordos de fronteira serão cancelados.',y,cor=(240,150,130))
            botao(pygame.Rect(x,y+34,util,32),'Confirmar declaração de guerra','guerra',outro.uid)
            botao(pygame.Rect(x,y+73,util,32),'Cancelar','cancelar')
        else:
            ok,motivo=diplomacy.pode_presentear(jogo,j,outro)
            botao(pygame.Rect(x,y,util,30),'Enviar presente (10 ouro, +15 relação)','presente',outro.uid,ok)
            if not ok: txt(motivo,y+31,cor=(230,190,140))
            ativo=diplomacy.fronteiras_abertas(j,outro)
            botao(pygame.Rect(x,y+53,util,30),'Encerrar acordo' if ativo else 'Propor fronteiras abertas','encerrar' if ativo else 'propor',outro.uid)
            pode,_=diplomacy.pode_declarar(jogo,j,outro)
            botao(pygame.Rect(x,y+91,util,30),'Declarar guerra','confirmar',outro.uid,pode)
        txt(jogo.dip_msg,y+126,cor=(245,210,150))
        botao(pygame.Rect(x,caixa.bottom-47,120,30),'Voltar','voltar')
        return
    txt('Povos encontrados | Fronteiras fechadas por padrão.',caixa.y+57)
    contatos=jogo.contatos_diplomacia_humano()
    linhas=max(1,(altura-155)//61)
    ultima=max(0,(len(contatos)-1)//linhas)
    jogo.dip_pagina=min(ultima,max(0,jogo.dip_pagina))
    y=caixa.y+91
    for outro in contatos[jogo.dip_pagina*linhas:(jogo.dip_pagina+1)*linhas]:
        nome=outro.nome if outro.tipo=='cidade_estado' else outro.civilizacao
        humor=outro.humor_com(j.uid)
        txt(f'{nome} — {Jogador.texto_humor(humor)} ({humor:+d})',y,jogo.fonte_negrito,limite=util-135)
        txt(diplomacy.estado(j,outro),y+23,limite=util-135)
        botao(pygame.Rect(caixa.right-132,y+5,110,30),'Conversar','foco',outro.uid)
        y+=61
    if not contatos: txt('Nenhum contato diplomático ainda.',y)
    by=caixa.bottom-45
    botao(pygame.Rect(x,by,50,28),'<','pagina',-1,jogo.dip_pagina>0)
    botao(pygame.Rect(caixa.right-70,by,50,28),'>','pagina',1,jogo.dip_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.dip_pagina+1}/{ultima+1}',True,(220,220,220))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+14)))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if jogo.dip_confirmar: jogo.dip_confirmar=False
        elif jogo.dip_foco: jogo.dip_foco=None; jogo.dip_msg=''
        else: jogo.modal=None
        return
    if e.type==pygame.MOUSEWHEEL and not jogo.dip_foco:
        jogo.dip_pagina=max(0,jogo.dip_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.dip_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='voltar': jogo.dip_foco=None; jogo.dip_msg=''; jogo.dip_confirmar=False
        elif acao=='pagina': jogo.dip_pagina=max(0,jogo.dip_pagina+valor)
        elif acao=='foco': jogo.dip_foco=valor; jogo.dip_msg=''; jogo.dip_confirmar=False
        elif acao=='confirmar': jogo.dip_confirmar=True; jogo.dip_msg=''
        elif acao=='cancelar': jogo.dip_confirmar=False
        else:
            outro=jogo.jogador_por_uid(valor)
            fn={'presente':diplomacy.presentear,'propor':diplomacy.propor_fronteiras,'encerrar':diplomacy.encerrar_fronteiras,'guerra':diplomacy.declarar_guerra,'paz':diplomacy.propor_paz}[acao]
            _,jogo.dip_msg=fn(jogo,jogo.jogador_humano,outro)
            jogo.dip_confirmar=False
        return
