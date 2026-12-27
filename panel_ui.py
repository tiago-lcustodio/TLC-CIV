"""Identidade visual comum dos painéis administrativos."""
import pygame

FUNDO=(29,35,43)
CARTAO=(43,51,61)
BORDA=(72,84,96)
TEXTO=(232,236,239)
SUAVE=(176,190,202)
OURO=(231,202,133)
POSITIVO=(151,211,168)
ALERTA=(236,169,132)
TEMAS={'status':(119,174,200),'politica':(211,177,108),'religiao':(184,150,219),
       'cultura':(221,158,102),'economia':(208,188,109),'diplomacia':(113,190,181),'militar':(205,136,125)}


def painel(jogo,caixa,tema):
    cor=TEMAS[tema]
    sombra=caixa.move(4,5)
    pygame.draw.rect(jogo.tela,(13,17,21),sombra,border_radius=11)
    pygame.draw.rect(jogo.tela,FUNDO,caixa,border_radius=10)
    pygame.draw.rect(jogo.tela,BORDA,caixa,1,border_radius=10)
    pygame.draw.rect(jogo.tela,CARTAO,(caixa.x+1,caixa.y+1,caixa.width-2,48),border_top_left_radius=9,border_top_right_radius=9)
    pygame.draw.rect(jogo.tela,cor,(caixa.x+1,caixa.y+1,5,46),border_top_left_radius=9)
    pygame.draw.line(jogo.tela,cor,(caixa.x+15,caixa.y+47),(caixa.right-15,caixa.y+47),2)
    return cor


def cartao(jogo,rect,cor=None):
    pygame.draw.rect(jogo.tela,CARTAO,rect,border_radius=6)
    pygame.draw.rect(jogo.tela,BORDA,rect,1,border_radius=6)
    if cor:
        pygame.draw.rect(jogo.tela,cor,(rect.x+1,rect.y+5,3,max(1,rect.height-10)),border_radius=2)


def texto(jogo,valor,x,y,largura,fonte=None,cor=TEXTO):
    """Uma linha com elipse; não vaza para outros cartões."""
    fonte=fonte or jogo.fonte_pequena
    valor=str(valor)
    if largura<=0: return
    if fonte.size(valor)[0]>largura:
        while valor and fonte.size(valor+'…')[0]>largura: valor=valor[:-1]
        valor=valor+'…' if valor else ''
    jogo.tela.blit(fonte.render(valor,True,cor),(x,y))


def barra(jogo,rect,valor,maximo,cor):
    pygame.draw.rect(jogo.tela,(22,28,34),rect,border_radius=3)
    w=int(rect.width*max(0,min(1,valor/maximo))) if maximo>0 else 0
    if w: pygame.draw.rect(jogo.tela,cor,(rect.x,rect.y,w,rect.height),border_radius=3)


def botao(jogo,rect,rotulo,ativo=True,destaque=False,tema='status'):
    cor=TEMAS[tema] if destaque and ativo else (61,76,89) if ativo else (39,45,53)
    hover=ativo and rect.collidepoint(pygame.mouse.get_pos())
    if hover and not destaque:cor=tuple(min(255,c+14) for c in cor)
    pygame.draw.rect(jogo.tela,cor,rect,border_radius=5)
    pygame.draw.rect(jogo.tela,TEMAS[tema] if hover else BORDA,rect,1,border_radius=5)
    fonte=jogo.fonte_pequena
    valor=str(rotulo)
    while valor and fonte.size(valor)[0]>rect.width-8: valor=valor[:-1]
    surf=fonte.render(valor,True,(25,34,42) if destaque and ativo else TEXTO if ativo else (132,144,153))
    jogo.tela.blit(surf,surf.get_rect(center=rect.center))


def indicador(jogo,rect,rotulo,valor,detalhe='',icone=None,tema='status'):
    cartao(jogo,rect)
    x=rect.x+10
    if icone:
        jogo.assets.desenhar(jogo.tela,'recurso',icone,(x,rect.y+9),20)
        x+=25
    texto(jogo,rotulo,x,rect.y+8,rect.right-x-8,cor=SUAVE)
    texto(jogo,valor,rect.x+10,rect.y+26,rect.width-20,jogo.fonte_grande,TEMAS[tema])
    if detalhe: texto(jogo,detalhe,rect.x+10,rect.y+56,rect.width-20,cor=SUAVE)


def grade(rect,quantidade,colunas,altura,gap=8):
    """Retângulos alinhados, sem depender da resolução ou de fontes."""
    largura=(rect.width-(colunas-1)*gap)//colunas
    if largura<=0 or altura<=0: return []
    return [pygame.Rect(rect.x+(i%colunas)*(largura+gap),rect.y+(i//colunas)*(altura+gap),largura,altura)
            for i in range(quantidade)]


def pagina(total,capacidade,atual):
    capacidade=max(1,capacidade)
    ultima=max(0,(total-1)//capacidade)
    atual=max(0,min(ultima,atual))
    return atual,ultima,slice(atual*capacidade,(atual+1)*capacidade)
