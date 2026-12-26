"""Lista paginada de produção urbana, independente do tamanho do catálogo."""
import pygame
from data import UNIDADES, CONSTRUCOES
from requirements import MotorRequisitos
from economy import estimar_turnos, custo_producao
import visual
from catalog import descrever
import trade_ui
import panel_ui as ui


def abrir(jogo):
    jogo.producao_categoria='unidade'
    jogo.producao_pagina=0
    jogo.producao_acoes=[]
    jogo.producao_mensagem=''


def desenhar(jogo,cidade,caixa,x,y,taxa):
    largura=max(1,min(280,caixa.width//2-45))
    jogo.producao_acoes=[]
    jogo._producao_hover=''
    categoria=getattr(jogo,'producao_categoria','unidade')
    catalogo=UNIDADES if categoria=='unidade' else CONSTRUCOES
    nomes=[n for n,d in catalogo.items() if not d.get('somente_barbaros')]
    for i,(cat,rotulo) in enumerate([('unidade','Unidades'),('construcao','Edifícios'),('caravana','Caravanas')]):
        rect=pygame.Rect(x+i*(largura//3),y,largura//3-3,27)
        jogo.botao(rect,rotulo,True,(86,105,126) if cat==categoria else None)
        jogo.producao_acoes.append((rect,'categoria',cat))
    # Espaço inferior reservado aos controles e ao motivo de bloqueio.
    if cidade.producao_nome:
        rect=pygame.Rect(x,y+32,largura,27)
        jogo.botao(rect,'Cancelar / pausar produção',True)
        jogo.producao_acoes.append((rect,'pausar',None))
        y+=34
    linhas=max(0,(caixa.bottom-y-122)//46)
    if linhas==0:
        return
    ultima=max(0,(len(nomes)-1)//linhas)
    pagina=min(ultima,max(0,jogo.producao_pagina))
    jogo.producao_pagina=pagina
    for i,nome in enumerate(nomes[pagina*linhas:(pagina+1)*linhas]):
        dados=catalogo[nome]
        ok,motivo=cidade.verificar_producao(categoria,nome,jogo.jogador_humano,jogo)
        investido=cidade.progresso_pausado(categoria,nome)
        custo=custo_producao(categoria,nome,jogo.jogador_humano)
        eta=estimar_turnos(custo,investido,taxa)
        ativa=(categoria,nome)==(cidade.producao_tipo,cidade.producao_nome)
        prefixo='Retomar ' if investido else ''
        label=f'{nome} — atual' if ativa else f'{prefixo}{nome} — {eta}t' if ok and eta is not None else f'{nome} — sem produção' if ok else f'{nome} — bloqueado'
        rect=pygame.Rect(x,y+32+i*46,largura,28)
        visual.botao_item(jogo,rect,label,ok,categoria,nome)
        jogo.producao_acoes.append((rect,'item',(categoria,nome,ok,motivo)))
        ui.texto(jogo,descrever(categoria,nome),x+4,rect.bottom+2,largura-8,cor=ui.SUAVE)
        if rect.collidepoint(pygame.mouse.get_pos()):
            jogo._producao_hover=f'Custo atual: {custo} produção. '+descrever(categoria,nome)
    by=caixa.bottom-62
    for dx,label,passo,ativo in [(0,'<',-1,pagina>0),(largura-35,'>',1,pagina<ultima)]:
        rect=pygame.Rect(x+dx,by,35,25)
        jogo.botao(rect,label,ativo)
        if ativo:
            jogo.producao_acoes.append((rect,'pagina',passo))
    surf=jogo.fonte_pequena.render(f'{pagina+1}/{ultima+1}',True,(225,225,225))
    jogo.tela.blit(surf,surf.get_rect(center=(x+largura//2,by+12)))
    if jogo._producao_hover:
        tip=pygame.Rect(x,caixa.bottom-108,largura,45)
        ui.cartao(jogo,tip)
        jogo.desenhar_texto_quebrado(jogo._producao_hover,jogo.fonte_pequena,ui.TEXTO,tip.x+5,tip.y+3,tip.width-10,0,tip.bottom-2)
    jogo.desenhar_texto_quebrado(getattr(jogo,'producao_mensagem',''),jogo.fonte_pequena,
                               (240,210,150),x,caixa.bottom-33,largura,0,caixa.bottom-5)


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal=None; jogo.cidade_modal=None
        return
    if e.type==pygame.MOUSEWHEEL:
        jogo.producao_pagina=max(0,jogo.producao_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1:
        return
    if jogo.rect_fechar_cidade.collidepoint(e.pos):
        jogo.modal=None; jogo.cidade_modal=None
        return
    for rect,acao,valor in getattr(jogo,'producao_acoes',[]):
        if not rect.collidepoint(e.pos):
            continue
        if acao=='categoria':
            if valor=='caravana':
                jogo.modal='economia'; trade_ui.abrir(jogo); jogo.trade_aba='criar'; return
            jogo.producao_categoria=valor
            jogo.producao_pagina=0
            jogo.producao_mensagem=''
        elif acao=='pausar':
            ok,jogo.producao_mensagem=jogo.cidade_modal.cancelar_producao(jogo.jogador_humano)
            if ok:
                jogo.cidade_modal.fila_suspensa=True
                jogo.producao_mensagem+=' Fila e governador suspensos.'
        elif acao=='pagina':
            jogo.producao_pagina=max(0,jogo.producao_pagina+valor)
        else:
            categoria,nome,ok,motivo=valor
            if ok:
                jogo.iniciar_producao(categoria,nome)
                jogo.producao_mensagem=jogo.mensagem
            else:
                jogo.producao_mensagem=motivo
        return
