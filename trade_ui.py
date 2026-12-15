"""Painel de economia e rotas comerciais, com paginação."""
import pygame
import trade


def abrir(jogo):
    jogo.trade_aba='rotas'
    jogo.trade_pagina=0
    jogo.trade_msg=''
    jogo.trade_acoes=[]


def desenhar(jogo):
    j=jogo.jogador_humano
    largura=min(880,jogo.largura_tela-30)
    altura=min(620,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(jogo.tela,(48,52,59),caixa,border_radius=10)
    x=caixa.x+18
    util=largura-36
    jogo.trade_acoes=[]
    def texto(t,y,w=None,cor=(225,225,225),fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+34)
    def botao(r,t,acao,valor=None,ativo=True):
        jogo.botao(r,t,ativo)
        if ativo: jogo.trade_acoes.append((r,acao,valor))
    botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    texto('Economia e comércio',caixa.y+12,util-45,(245,235,190),jogo.fonte_grande)
    if altura<350 or largura<350:
        texto('Amplie a janela para administrar as rotas.',caixa.y+60)
        return
    ganhos=trade.rendimentos(jogo).get(j.id,0)
    texto(f'Tesouro: {j.ouro} | Comércio: +{ganhos}/t | Manutenção: {jogo.custo_manutencao_jogador(j)}/t',caixa.y+57)
    texto(f'Saldo previsto: {jogo.taxas_civilizacao(j)["ouro"]:+d}/turno (inclui comércio)',caixa.y+81)
    for i,(aba,rotulo) in enumerate([('rotas','Minhas rotas'),('criar','Nova rota')]):
        botao(pygame.Rect(x+i*(util//2),caixa.y+111,util//2-4,30),rotulo,'aba',aba)
    registros=[]
    if jogo.trade_aba=='rotas':
        for dono in jogo.jogadores:
            for r in dono.rotas_comerciais:
                if dono is not j and r['parceiro']!=j.uid: continue
                situacao,motivo,_=trade.estado(jogo,dono,r)
                if situacao=='encerrada': continue
                a,b=jogo.cidade_por_id(r['origem']),jogo.cidade_por_id(r['destino'])
                ganho=trade.OURO_ORIGEM if dono is j else trade.OURO_DESTINO
                detalhe=f'{situacao.title()} | +{ganho if situacao=="ativa" else 0} ouro/t | {max(0,r["fim"]-jogo.turno)}t restantes'
                registros.append((f'{a.nome} → {b.nome}',detalhe if not motivo else detalhe+' | '+motivo,'cancelar',r,dono is j))
        vazio='Nenhuma rota comercial ativa ou suspensa.'
    else:
        for a,b in trade.candidatos(jogo,j):
            ok,motivo=trade.verificar(jogo,j,a,b)
            registros.append((f'{a.nome} → {b.nome}',f'+3 ouro/t por 20t | custo 10 ouro' if ok else motivo,'criar',(a.id,b.id),ok))
        vazio='Requer Comércio, Mercado e cidade estrangeira explorada em até 12 tiles.'
    linhas=max(1,(altura-225)//57)
    ultima=max(0,(len(registros)-1)//linhas)
    jogo.trade_pagina=min(ultima,max(0,jogo.trade_pagina))
    y=caixa.y+151
    for nome,detalhe,acao,valor,ok in registros[jogo.trade_pagina*linhas:(jogo.trade_pagina+1)*linhas]:
        texto(nome,y,util-105,fonte=jogo.fonte_negrito)
        texto(detalhe,y+21,util-105,cor=(190,220,190) if ok else (220,190,150))
        botao(pygame.Rect(caixa.right-112,y+5,94,30),'Criar' if acao=='criar' else 'Cancelar',acao,valor,ok)
        y+=57
    if not registros: texto(vazio,y)
    by=caixa.bottom-62
    botao(pygame.Rect(x,by,42,25),'<','pagina',-1,jogo.trade_pagina>0)
    botao(pygame.Rect(caixa.right-60,by,42,25),'>','pagina',1,jogo.trade_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.trade_pagina+1}/{ultima+1}',True,(225,225,225))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+12)))
    texto(jogo.trade_msg,caixa.bottom-31,cor=(245,210,150))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal=None
        return
    if e.type==pygame.MOUSEWHEEL:
        jogo.trade_pagina=max(0,jogo.trade_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.trade_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='aba':
            jogo.trade_aba=valor; jogo.trade_pagina=0; jogo.trade_msg=''
        elif acao=='pagina': jogo.trade_pagina=max(0,jogo.trade_pagina+valor)
        elif acao=='criar':
            a,b=(jogo.cidade_por_id(i) for i in valor)
            _,jogo.trade_msg=trade.criar(jogo,jogo.jogador_humano,a,b)
        elif acao=='cancelar':
            _,jogo.trade_msg=trade.cancelar(jogo,jogo.jogador_humano,valor)
        return
