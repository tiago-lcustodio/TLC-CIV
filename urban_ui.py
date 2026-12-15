"""Administração urbana: projeções e medidas de recuperação."""
import pygame
import panel_ui as ui
import urban

def abrir(jogo):
    jogo.modal='administracao'
    jogo.urban_msg=''
    jogo.urban_acoes=[]

def desenhar(jogo):
    c=jogo.cidade_modal
    w=min(760,jogo.largura_tela-30); h=min(570,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    ui.painel(jogo,r,'status')
    jogo.urban_acoes=[]
    x=r.x+20; util=w-40
    def txt(t,y,cor=ui.TEXTO,fonte=None):
        ui.texto(jogo,t,x,y,util,fonte,cor)
    def botao(rect,t,acao,ativo=True):
        ui.botao(jogo,rect,t,ativo,tema='status')
        if ativo: jogo.urban_acoes.append((rect,acao))
    txt(f'{c.nome} — Administração',r.y+12,ui.OURO,jogo.fonte_grande)
    botao(pygame.Rect(x,r.bottom-40,110,28),'Voltar','voltar')
    if h<440 or w<420:
        txt('Amplie a janela para consultar a administração.',r.y+60)
        return
    rend=jogo.rendimentos_cidade(c)
    txt(f'População {c.populacao} | Reserva {c.alimento}/{c.limite_proxima_populacao() or "máx."}',r.y+62)
    txt(f'Alimento: {rend["alimento_bruto"]} bruto − {rend["consumo_alimento"]} consumo = {rend["alimento"]:+d}/t',r.y+84)
    txt(f'Melhorias exploradas: {rend["melhorias_ativas"]} | Inativas: {rend["melhorias_inativas"]}',r.y+106)
    txt(f'Felicidade prevista: {rend["felicidade"]} | {"EM REVOLTA" if c.em_revolta else "Estável"}',r.y+137,ui.ALERTA if c.em_revolta else ui.POSITIVO,jogo.fonte_negrito)
    componentes=urban.componentes_felicidade(c,jogo.modificadores_cidade(c),jogo.turno)
    for i,(nome,valor) in enumerate(componentes.items()):
        txt(f'{nome}: {valor:+d}',r.y+164+i*18)
    y=r.y+280
    ok,motivo=urban.verificar_festival(jogo,jogo.jogador_humano,c)
    botao(pygame.Rect(x,y,util,28),'Realizar festival — 15 ouro, +5 felicidade por 8 turnos','festival',ok)
    txt(motivo if not ok else 'Disponível inclusive durante revoltas.',y+30,ui.SUAVE)
    botao(pygame.Rect(x,y+49,util,28),'Retomar crescimento' if c.conter_crescimento else 'Conter crescimento populacional','crescimento')
    if h>=490:
        txt('Praça Pública (+3), Templo (+1) e Bem-estar cívico (+2).',y+82,ui.SUAVE)
        txt(jogo.urban_msg,y+104,ui.OURO)

def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: jogo.modal='cidade'; return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao in jogo.urban_acoes:
        if not rect.collidepoint(e.pos): continue
        c=jogo.cidade_modal
        if acao=='voltar': jogo.modal='cidade'
        elif acao=='crescimento':
            c.conter_crescimento=not c.conter_crescimento
            jogo.urban_msg='Preferência de crescimento atualizada.'
        elif acao=='festival':
            _,jogo.urban_msg=urban.celebrar(jogo,jogo.jogador_humano,c)
        return
