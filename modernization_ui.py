"""Prévia e confirmação de modernização, sem compras implícitas."""
import pygame
import modernization
import audio
import panel_ui as ui
from data import UNIDADES

def abrir(jogo):
    u=jogo.unidade_selecionada
    if u and u.dono_id==jogo.jogador_humano.id and modernization.regra(u):
        jogo.modal='modernizar'
        jogo.modernizar_acoes=[]
        jogo.modernizar_msg=''

def desenhar(jogo):
    u=jogo.unidade_selecionada
    r0=modernization.regra(u,jogo.jogador_humano) if u else None
    if not r0:
        jogo.modal=None; return
    w=min(630,jogo.largura_tela-24); h=min(370,jogo.altura_tela-24)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    ui.painel(jogo,r,'militar')
    jogo.modernizar_acoes=[]
    x=r.x+16; util=w-32
    def botao(rect,t,acao,ativo=True):
        ui.botao(jogo,rect,t,ativo,tema='militar')
        if ativo: jogo.modernizar_acoes.append((rect,acao))
    ui.texto(jogo,'Modernizar unidade',x,r.y+12,util-76,jogo.fonte_grande,ui.OURO)
    botao(pygame.Rect(r.right-84,r.y+12,68,27),'Voltar','voltar')
    if w<400 or h<320:
        ui.texto(jogo,'Amplie a janela para consultar a modernização.',x,r.y+65,util); return
    dest=r0['destino']; dados=UNIDADES[dest]; cw=(util-12)//2
    for i,(nome,forca,defesa,alcance) in enumerate(((u.tipo,u.forca,u.defesa,u.alcance),(dest,dados['forca'],dados['defesa'],dados['alcance']))):
        box=pygame.Rect(x+i*(cw+12),r.y+58,cw,101); ui.cartao(jogo,box)
        jogo.assets.desenhar(jogo.tela,'unidade',nome,(box.x+8,box.y+11),40)
        ui.texto(jogo,nome,box.x+54,box.y+10,cw-62,jogo.fonte_negrito)
        ui.texto(jogo,f'Força {forca} | Defesa {defesa}',box.x+8,box.y+60,cw-16)
        ui.texto(jogo,f'Alcance {alcance}',box.x+8,box.y+80,cw-16)
    j=jogo.jogador_humano
    ok,motivo=modernization.verificar(jogo,j,u)
    ui.texto(jogo,f'Tecnologia: {r0["tecnologia"]} | Custo: {r0["custo_ouro"]} ouro | Tesouro: {j.ouro}',x,r.y+173,util,cor=ui.OURO)
    from strategic_resources import descrever_custo
    insumos=descrever_custo(dest)
    ui.texto(jogo,('Insumos: '+insumos) if insumos else f'Preserva identidade, XP ({u.experiencia}), nível e proporção de PV.',x,r.y+195,util)
    ui.texto(jogo,'Consome o movimento restante, encerra rota e fortificação.',x,r.y+218,util,cor=ui.SUAVE)
    ui.texto(jogo,jogo.modernizar_msg or ('Pronta para modernizar.' if ok else motivo),x,r.y+245,util,cor=ui.POSITIVO if ok else ui.ALERTA)
    botao(pygame.Rect(x,r.bottom-43,util,29),f'Confirmar — {r0["custo_ouro"]} ouro','confirmar',ok)

def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal=None; return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao in jogo.modernizar_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='voltar': jogo.modal=None
        else:
            ok,texto=modernization.executar(jogo,jogo.jogador_humano,jogo.unidade_selecionada)
            jogo.modernizar_msg=jogo.mensagem=texto
            if ok:
                audio.efeito('upgrade')
                jogo.adicionar_notificacao(texto,'unidade')
                jogo.modal=None
        return
