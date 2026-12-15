"""Interface paginada para escolha da política civilizacional."""
import pygame
from data import POLITICAS
import policy


def abrir(jogo):
    jogo.pol_pagina=0
    jogo.pol_msg=''
    jogo.pol_confirmar=None
    jogo.pol_acoes=[]


def desenhar(jogo):
    j=jogo.jogador_humano
    largura=min(860,jogo.largura_tela-30)
    altura=min(640,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(jogo.tela,(48,52,59),caixa,border_radius=10)
    x=caixa.x+18
    util=largura-36
    jogo.pol_acoes=[]
    def texto(t,y,w=None,cor=(225,225,225),fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+30)
    def botao(r,t,acao,valor=None,ativo=True):
        jogo.botao(r,t,ativo)
        if ativo: jogo.pol_acoes.append((r,acao,valor))
    botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    texto('Políticas civilizacionais',caixa.y+12,util-40,(245,235,190),jogo.fonte_grande)
    if altura<350 or largura<390:
        texto('Amplie a janela para administrar políticas.',caixa.y+60)
        return
    ativa=', '.join(sorted(j.politicas)) or 'Nenhuma'
    espera=policy.restantes(jogo,j)
    texto(f'Política ativa: {ativa} | {len(j.politicas)}/{policy.vagas(j)} vaga',caixa.y+55,cor=(180,225,190))
    texto(f'Próxima troca em {espera} turno(s).' if espera else 'Uma política ativa; adoção gratuita, troca disponível.',caixa.y+80)
    if jogo.pol_confirmar:
        nome=jogo.pol_confirmar
        texto(f'Adotar {nome}? A política atual será substituída.',caixa.y+124,cor=(245,210,150))
        texto(POLITICAS[nome]['efeito'],caixa.y+160)
        botao(pygame.Rect(x,caixa.y+200,util,34),'Confirmar adoção','adotar',nome)
        botao(pygame.Rect(x,caixa.y+245,util,34),'Cancelar','cancelar')
        return
    nomes=list(POLITICAS)
    linhas=max(1,(altura-190)//73)
    ultima=max(0,(len(nomes)-1)//linhas)
    jogo.pol_pagina=min(ultima,max(0,jogo.pol_pagina))
    y=caixa.y+113
    for nome in nomes[jogo.pol_pagina*linhas:(jogo.pol_pagina+1)*linhas]:
        dados=POLITICAS[nome]
        ok,motivo=policy.verificar(jogo,j,nome)
        pygame.draw.rect(jogo.tela,(61,68,76),pygame.Rect(x,y,util,67),border_radius=5)
        jogo.assets.desenhar(jogo.tela,'recurso',dados['icone'],(x+5,y+5),26)
        titulo=jogo.fonte_negrito.render(nome,True,(235,238,232))
        clip=jogo.tela.get_clip()
        jogo.tela.set_clip(clip.clip(pygame.Rect(x+34,y+3,max(1,util-150),24)))
        jogo.tela.blit(titulo,(x+34,y+5))
        jogo.tela.set_clip(clip)
        texto(dados['efeito'],y+28,util-112)
        texto('Ativa' if nome in j.politicas else f'Requer: {dados["tecnologia"]}' if ok else motivo,y+47,util-112,(180,225,190) if nome in j.politicas or ok else (230,190,150))
        botao(pygame.Rect(caixa.right-113,y+14,88,30),'Ativa' if nome in j.politicas else 'Adotar','confirmar',nome,ok)
        y+=73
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
        elif acao=='pagina': jogo.pol_pagina=max(0,jogo.pol_pagina+valor)
        elif acao=='confirmar': jogo.pol_confirmar=valor
        elif acao=='cancelar': jogo.pol_confirmar=None
        elif acao=='adotar':
            _,jogo.pol_msg=policy.adotar(jogo,jogo.jogador_humano,valor)
            jogo.pol_confirmar=None
        return
