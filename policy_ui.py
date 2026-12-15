"""Governo e políticas: interface paginada, escolhas explícitas."""
import pygame
import panel_ui as ui
from data import POLITICAS, GOVERNOS
import policy
import government


def abrir(jogo):
    jogo.pol_aba='governo'
    jogo.pol_pagina=0
    jogo.pol_msg=''
    jogo.pol_confirmar=None
    jogo.pol_acoes=[]


def desenhar(jogo):
    j=jogo.jogador_humano
    largura=min(900,jogo.largura_tela-30)
    altura=min(650,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    destaque=ui.painel(jogo,caixa,'politica')
    x=caixa.x+18
    util=largura-36
    jogo.pol_acoes=[]
    def texto(t,y,w=None,cor=(225,225,225),fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+30)
    def botao(r,t,acao,valor=None,ativo=True):
        ui.botao(jogo,r,t,ativo,acao=='aba' and valor==jogo.pol_aba,'politica')
        if ativo: jogo.pol_acoes.append((r,acao,valor))
    botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    texto('Governo e políticas',caixa.y+12,util-40,(245,235,190),jogo.fonte_grande)
    if altura<415 or largura<420:
        texto('Amplie a janela para administrar governo e políticas.',caixa.y+60)
        return
    for i,(aba,nome) in enumerate([('governo','Governos'),('politica','Políticas')]):
        botao(pygame.Rect(x+i*(util//2),caixa.y+50,util//2-4,29),nome,'aba',aba)
    ativa=', '.join(sorted(j.politicas)) or 'Nenhuma'
    ui.cartao(jogo,pygame.Rect(x-3,caixa.y+84,util+6,47),destaque)
    texto(f'{j.governo} | Políticas: {len(j.politicas)}/{policy.vagas(j)}',caixa.y+88,cor=ui.POSITIVO)
    texto(f'Ativas: {ativa}',caixa.y+110)
    if jogo.pol_confirmar:
        if altura<450:
            texto('Amplie a janela para confirmar a escolha.',caixa.y+150)
            botao(pygame.Rect(x,caixa.bottom-48,util,30),'Cancelar','cancelar')
            return
        categoria,nome=jogo.pol_confirmar
        catalogo=GOVERNOS if categoria=='governo' else POLITICAS
        texto(f'Confirmar: {nome}',caixa.y+151,cor=(245,210,150),fonte=jogo.fonte_negrito)
        texto(catalogo[nome]['efeito'],caixa.y+181)
        y=caixa.y+215
        if categoria=='governo' and len(j.politicas)>catalogo[nome]['vagas']:
            texto('Escolha a política que será mantida:',y)
            for i,pol in enumerate(sorted(j.politicas)):
                botao(pygame.Rect(x,y+30+i*36,util,31),f'Manter {pol}','adotar_governo',(nome,[pol]))
        elif categoria=='politica' and len(j.politicas)>=policy.vagas(j):
            texto('Escolha a política que será substituída:',y)
            for i,pol in enumerate(sorted(j.politicas)):
                botao(pygame.Rect(x,y+30+i*36,util,31),f'Substituir {pol}','adotar_politica',(nome,pol))
        else:
            botao(pygame.Rect(x,y,util,34),'Confirmar adoção','adotar_governo' if categoria=='governo' else 'adotar_politica',(nome,None))
        botao(pygame.Rect(x,caixa.bottom-48,util,30),'Cancelar','cancelar')
        return
    governo=jogo.pol_aba=='governo'
    catalogo=GOVERNOS if governo else POLITICAS
    motor=government if governo else policy
    espera=motor.restantes(jogo,j)
    texto(f'Próxima mudança em {espera} turno(s).' if espera else 'Mudança disponível (gratuita).',caixa.y+134)
    nomes=list(catalogo)
    linhas=max(1,(altura-238)//80)
    ultima=max(0,(len(nomes)-1)//linhas)
    jogo.pol_pagina=min(ultima,max(0,jogo.pol_pagina))
    y=caixa.y+164
    for nome in nomes[jogo.pol_pagina*linhas:(jogo.pol_pagina+1)*linhas]:
        dados=catalogo[nome]
        ok,motivo=motor.verificar(jogo,j,nome)
        adotado=nome==j.governo if governo else nome in j.politicas
        ui.cartao(jogo,pygame.Rect(x,y,util,74),ui.POSITIVO if adotado else destaque if ok else None)
        jogo.assets.desenhar(jogo.tela,'recurso',dados['icone'],(x+5,y+5),26)
        titulo=jogo.fonte_negrito.render(nome,True,(235,238,232))
        clip=jogo.tela.get_clip()
        jogo.tela.set_clip(clip.clip(pygame.Rect(x+34,y+3,max(1,util-150),24)))
        jogo.tela.blit(titulo,(x+34,y+5))
        jogo.tela.set_clip(clip)
        efeito=f"{dados['vagas']} vaga(s) | {dados['efeito']}" if governo else dados['efeito']
        texto(efeito,y+28,util-105)
        requisitos=', '.join(r['id'] for r in dados.get('requisitos',[])) if governo else dados['tecnologia']
        detalhe='Ativo' if adotado else ('Requer: '+requisitos if requisitos else 'Disponível') if ok else motivo
        texto(detalhe,y+49,util-105,(180,225,190) if adotado or ok else (230,190,150))
        botao(pygame.Rect(caixa.right-113,y+14,88,30),'Ativo' if adotado else 'Adotar','confirmar',(jogo.pol_aba,nome),ok)
        y+=80
    by=caixa.bottom-57
    botao(pygame.Rect(x,by,42,25),'<','pagina',-1,jogo.pol_pagina>0)
    botao(pygame.Rect(caixa.right-60,by,42,25),'>','pagina',1,jogo.pol_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.pol_pagina+1}/{ultima+1}',True,(225,225,225))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+12)))
    texto(jogo.pol_msg,caixa.bottom-28,cor=(245,210,150))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if jogo.pol_confirmar: jogo.pol_confirmar=None
        else: jogo.modal=None
        return
    if e.type==pygame.MOUSEWHEEL and not jogo.pol_confirmar:
        jogo.pol_pagina=max(0,jogo.pol_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.pol_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='aba':
            jogo.pol_aba=valor; jogo.pol_pagina=0; jogo.pol_msg=''; jogo.pol_confirmar=None
        elif acao=='pagina': jogo.pol_pagina=max(0,jogo.pol_pagina+valor)
        elif acao=='confirmar': jogo.pol_confirmar=valor
        elif acao=='cancelar': jogo.pol_confirmar=None
        elif acao in ('adotar_governo','adotar_politica'):
            fn=government.adotar if acao=='adotar_governo' else policy.adotar
            _,jogo.pol_msg=fn(jogo,jogo.jogador_humano,*valor)
            jogo.pol_confirmar=None
        return
