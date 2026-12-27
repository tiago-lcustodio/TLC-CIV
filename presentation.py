"""Ilustrações vetoriais originais em cache; camadas da história e identidade."""
import math
import random
from functools import lru_cache
import pygame

OURO=(231,195,117)
MARFIM=(248,234,199)
FUNDO=(19,29,38)


def logo(tela,centro,raio=39):
    x,y=centro
    pygame.draw.circle(tela,(23,39,49),centro,raio)
    pygame.draw.circle(tela,OURO,centro,raio,2)
    pygame.draw.ellipse(tela,(111,174,172),(x-raio*.46,y-raio+4,raio*.92,2*(raio-4)),2)
    pygame.draw.ellipse(tela,(111,174,172),(x-raio+3,y-raio*.42,2*(raio-3),raio*.84),2)
    pygame.draw.line(tela,(111,174,172),(x-raio+3,y),(x+raio-3,y),1)
    # Horizonte em degraus, de povoado a metrópole, sobre o globo.
    for i,(altura,largura) in enumerate(((.22,.31),(.43,.27),(.62,.24))):
        xx=x-raio*.59+i*raio*.39; yy=y+raio*.47-raio*altura
        pygame.draw.rect(tela,OURO,(xx,yy,raio*largura,raio*altura))
        pygame.draw.rect(tela,(38,55,62),(xx+raio*.07,yy+raio*.08,raio*.07,raio*.09))
    pygame.draw.arc(tela,MARFIM,(x-raio-5,y-raio-5,2*raio+10,2*raio+10),.12,2.75,2)


@lru_cache(maxsize=8)
def panorama(tamanho,desfecho='neutro'):
    """Pintura procedural em camadas, sem assets de jogos externos."""
    w,h=tamanho; s=pygame.Surface(tamanho)
    frio=desfecho=='derrota'
    topo=(31,42,55) if not frio else (38,38,55)
    horizonte=(192,143,92) if not frio else (111,102,116)
    for y in range(h):
        t=min(1,y/max(1,h*.75))
        cor=tuple(round(a+(b-a)*t) for a,b in zip(topo,horizonte))
        pygame.draw.line(s,cor,(0,y),(w,y))
    sol=(int(.76*w),int(.25*h)); r=max(18,min(w,h)//8)
    pygame.draw.circle(s,(225,183,105) if not frio else (167,154,150),sol,r)
    rng=random.Random(467)
    for camada,(base,cor,amp) in enumerate(((.52,(94,104,105),.16),(.64,(59,79,84),.20),(.74,(32,58,68),.13))):
        pts=[(0,h)]
        for i in range(15):
            x=w*i/14; y=h*(base-rng.uniform(0,amp))
            pts.append((x,y))
        pts+=[(w,h)]
        pygame.draw.polygon(s,cor,pts)
    pygame.draw.polygon(s,(39,86,100),[(0,h*.78),(w*.22,h*.68),(w*.53,h*.85),(w*.9,h*.69),(w,h*.74),(w,h),(0,h)])
    for i in range(22):
        yy=int(h*(.74+i*.012)); xx=rng.randrange(max(1,w))
        pygame.draw.line(s,(76,119,122),(xx,yy),(min(w,xx+rng.randrange(12,74)),yy),1)
    # Silhuetas arquitetônicas em cinco estágios, com escala e posição consistentes.
    base=int(h*.69); largura=max(9,w//44)
    for i in range(20):
        x=int(w*(.025+i*.049)); alt=int(h*(.045+rng.random()*.12)*(1+i*.025))
        cor=(23,38,46) if i<10 else (28,43,51)
        rect=pygame.Rect(x,base-alt,largura,alt)
        pygame.draw.rect(s,cor,rect)
        if i<6:
            pygame.draw.polygon(s,cor,[(x-3,rect.y),(x+largura//2,rect.y-largura//2),(x+largura+3,rect.y)])
        elif i<12:
            pygame.draw.rect(s,cor,(x+largura//3,rect.y-largura//2,largura//3,largura//2))
        elif i<16:
            pygame.draw.rect(s,cor,(x+largura//4,rect.y-20,max(3,largura//4),20))
        else:
            pygame.draw.line(s,cor,(rect.centerx,rect.y-13),(rect.centerx,rect.y),2)
        for yy in range(rect.y+9,base-5,10):
            for xx in range(rect.x+4,rect.right-3,8):
                if rng.random()<.65:pygame.draw.rect(s,(164,138,90),(xx,yy,3,3))
    pygame.draw.polygon(s,(19,32,40),[(0,h*.88),(w*.17,h*.78),(w*.34,h*.92),(w*.75,h*.85),(w,h*.92),(w,h),(0,h)])
    # Vinheta suave para manter a leitura sobre a ilustração.
    sombra=pygame.Surface(tamanho,pygame.SRCALPHA)
    for y in range(h):
        alpha=int(115*abs(2*y/max(1,h)-1)**1.6)
        pygame.draw.line(sombra,(7,14,20,alpha),(0,y),(w,y))
    s.blit(sombra,(0,0))
    return s


def simbolo(tela,centro,tipo,cor=OURO):
    x,y=centro
    pygame.draw.circle(tela,(26,43,51),centro,23)
    pygame.draw.circle(tela,cor,centro,23,1)
    if tipo=='rapido':
        pygame.draw.polygon(tela,cor,[(x-7,y-12),(x+13,y),(x-7,y+12)])
    elif tipo=='personalizado':
        for i,des in enumerate((-7,5,-3)):
            xx=x-10+10*i;pygame.draw.line(tela,cor,(xx,y-12),(xx,y+12),2)
            pygame.draw.circle(tela,cor,(xx,y+des),4)
    elif tipo=='carregar':
        pygame.draw.rect(tela,cor,(x-12,y-10,24,20),2,border_radius=3)
        pygame.draw.line(tela,cor,(x,y-7),(x,y+5),2)
        pygame.draw.lines(tela,cor,False,[(x-5,y),(x,y+5),(x+5,y)],2)
    elif tipo=='ajuda':
        pygame.draw.rect(tela,cor,(x-13,y-10,26,20),2,border_radius=2)
        pygame.draw.line(tela,cor,(x,y-10),(x,y+10),2)
    else:
        pygame.draw.circle(tela,cor,centro,12,2);pygame.draw.circle(tela,cor,centro,4)
        for i in range(8):
            a=i*math.pi/4;pygame.draw.line(tela,cor,(x+12*math.cos(a),y+12*math.sin(a)),(x+16*math.cos(a),y+16*math.sin(a)),3)
