"""Camadas vetoriais de leitura do mapa: textura, fronteiras, minimapa e tooltip."""
import pygame
import preferences
from functools import lru_cache
import math
import map_view


def detalhe_terreno(jogo,terreno,rect,visivel=True):
    if not visivel:return
    x,y,w,h=rect
    if terreno in ('Água Rasa','Água Profunda'):
        cor=(139,202,232) if terreno=='Água Rasa' else (74,132,190)
        pygame.draw.arc(jogo.tela,cor,(x+5,y+8,10,5),3.25,6.05,1)
        pygame.draw.arc(jogo.tela,cor,(x+18,y+21,10,5),3.25,6.05,1)
    elif terreno=='Deserto':
        pygame.draw.arc(jogo.tela,(190,151,69),(x+5,y+15,w-10,9),3.25,6.05,1)
    elif terreno=='Grama':
        pygame.draw.line(jogo.tela,(47,118,58),(x+8,y+26),(x+10,y+21),1)
        pygame.draw.line(jogo.tela,(47,118,58),(x+10,y+26),(x+13,y+22),1)
    elif terreno=='Montanha':
        pygame.draw.lines(jogo.tela,(88,67,57),False,[(x+7,y+25),(x+16,y+10),(x+25,y+25)],2)
    elif terreno=='Neve':
        pygame.draw.line(jogo.tela,(174,199,215),(x+22,y+8),(x+22,y+18),1)
        pygame.draw.line(jogo.tela,(174,199,215),(x+17,y+13),(x+27,y+13),1)


@lru_cache(maxsize=32)
def _floresta(tamanho,visivel,variacao):
    w,h=tamanho;s=pygame.Surface(tamanho,pygame.SRCALPHA)
    tronco=(92,65,39) if visivel else (38,31,25)
    copa=(35,100,51) if visivel else (17,42,26)
    luz=(66,139,69) if visivel else (25,54,32)
    sombra=(23,63,37) if visivel else (12,31,19)
    for px,py,raio in ((.25,.42,5),(.52,.30,6),(.72,.63,5),(.38,.68,6)):
        cx=round(w*px)+(variacao%3-1);cy=round(h*py)
        pygame.draw.ellipse(s,(*sombra,130),(cx-5,cy+4,12,5))
        pygame.draw.rect(s,tronco,(cx-1,cy,3,8))
        pygame.draw.circle(s,sombra,(cx+1,cy+1),raio+1)
        pygame.draw.circle(s,copa,(cx,cy-1),raio)
        pygame.draw.circle(s,luz,(cx-2,cy-3),max(2,raio-3))
    return s


def floresta(jogo,rect,visivel=True):
    # Determinística no mundo, não muda com o deslocamento da câmera.
    x=(rect.x+getattr(jogo,'offset_x',0))//max(1,rect.width)
    y=(rect.y+getattr(jogo,'offset_y',0))//max(1,rect.height)
    jogo.tela.blit(_floresta(rect.size,visivel,(x*37+y*19)%4),rect.topleft)


def impacto(jogo,centro,restante,distancia=False):
    x,y=centro
    if preferences.DADOS['movimento_reduzido']:
        pygame.draw.circle(jogo.tela,(255,210,110),centro,13,2);return
    p=max(0,min(1,1-restante/520));raio=5+round(20*p)
    surf=pygame.Surface((60,60),pygame.SRCALPHA)
    pygame.draw.circle(surf,(255,210,110,int(220*(1-p))),(30,30),raio,2)
    for i in range(8):
        a=i*math.pi/4;d=6+16*p
        pygame.draw.line(surf,(255,230,170,int(220*(1-p))),(30+math.cos(a)*d,30+math.sin(a)*d),(30+math.cos(a)*(d+5),30+math.sin(a)*(d+5)),2)
    if distancia:
        pygame.draw.line(surf,(242,242,210,int(195*(1-p))),(17,11),(30,30),3)
    else:
        pygame.draw.line(surf,(255,246,221,int(195*(1-p))),(21,38),(39,19),3)
        pygame.draw.line(surf,(224,190,120,int(195*(1-p))),(21,20),(39,39),2)
    jogo.tela.blit(surf,(x-30,y-30))


def fronteiras(jogo,territorios):
    explorado=jogo.jogador_humano.explorado
    vw,vh=jogo.viewport.size; x0=max(0,jogo.offset_x//34-1);y0=max(0,jogo.offset_y//34-1)
    tiles=((x,y) for y in range(y0,min(jogo.mundo.altura,y0+vh//34+4)) for x in range(x0,min(jogo.mundo.largura,x0+vw//34+4)))
    alto=preferences.DADOS["alto_contraste"]
    for (x,y),lado,dono in map_view.bordas_territorio(territorios,explorado,jogo.mundo.largura,tiles):
        sx,sy=jogo.tile_para_tela(x,y); t=34; margem=2
        pontos={'N':((sx+margem,sy+margem),(sx+t-margem,sy+margem)),
                'S':((sx+margem,sy+t-margem),(sx+t-margem,sy+t-margem)),
                'O':((sx+margem,sy+margem),(sx+margem,sy+t-margem)),
                'L':((sx+t-margem,sy+margem),(sx+t-margem,sy+t-margem))}[lado]
        cor=jogo.jogador_por_id(dono).cor
        pygame.draw.line(jogo.tela,(15,17,20),*pontos,8 if alto else 6)
        if alto:pygame.draw.line(jogo.tela,(246,238,209),*pontos,6)
        pygame.draw.line(jogo.tela,cor,*pontos,3)


def desenhar_minimapa(jogo):
    j=jogo.jogador_humano; mundo=jogo.mundo
    painel=getattr(jogo,'unit_geometria',{}).get('painel')
    if painel:
        px,py,pw,ph=painel; disponivel=max(80,jogo.largura_tela-(px+pw)-14)
        largura=min(150,disponivel)
        r=pygame.Rect(jogo.largura_tela-largura-6,py+4,largura,max(52,ph-8))
    else:
        r=pygame.Rect(map_view.retangulo_minimapa(jogo.viewport,mundo.largura,mundo.altura))
    jogo.rect_minimapa=r
    pygame.draw.rect(jogo.tela,(17,22,28),r,border_radius=5)
    cores={'Grama':(61,121,67),'Deserto':(173,145,70),'Neve':(190,202,211),
           'Montanha':(105,82,67),'Água Rasa':(51,110,158),'Água Profunda':(27,59,108)}
    chave=(id(mundo),getattr(mundo,'seed',None),j.uid,len(j.explorado),mundo.largura,mundo.altura,r.size)
    cache=getattr(jogo,'_minimapa_cache',None)
    if not cache or cache[0]!=chave:
        base=pygame.Surface(r.size)
        base.fill((17,22,28))
        for x,y in j.explorado:
            x0=x*r.width//mundo.largura; x1=(x+1)*r.width//mundo.largura
            y0=y*r.height//mundo.altura; y1=(y+1)*r.height//mundo.altura
            cor=tuple(max(10,int(v*.48)) for v in cores.get(mundo.terreno(x,y),(70,70,70)))
            if hasattr(mundo,'floresta_em') and mundo.floresta_em(x,y): cor=(22,58,32)
            pygame.draw.rect(base,cor,(x0,y0,max(1,x1-x0),max(1,y1-y0)))
        jogo._minimapa_cache=(chave,base)
    jogo.tela.blit(jogo._minimapa_cache[1],r)
    # Visibilidade muda com movimento; redesenha só a faixa atualmente observada.
    for x,y in j.visivel:
        x0=r.x+x*r.width//mundo.largura; x1=r.x+(x+1)*r.width//mundo.largura
        y0=r.y+y*r.height//mundo.altura; y1=r.y+(y+1)*r.height//mundo.altura
        cor=(34,100,49) if hasattr(mundo,'floresta_em') and mundo.floresta_em(x,y) else cores.get(mundo.terreno(x,y),(70,70,70))
        pygame.draw.rect(jogo.tela,cor,(x0,y0,max(1,x1-x0),max(1,y1-y0)))
    for cidade in jogo.cidades:
        if (cidade.x,cidade.y) not in j.visivel:continue
        dono=jogo.jogador_por_id(cidade.dono_id)
        px=r.x+(cidade.x+.5)*r.width/mundo.largura; py=r.y+(cidade.y+.5)*r.height/mundo.altura
        pygame.draw.circle(jogo.tela,dono.cor,(round(px),round(py)),2)
    for unidade in j.unidades:
        if unidade.esta_embarcada:continue
        px=r.x+(unidade.x+.5)*r.width/mundo.largura; py=r.y+(unidade.y+.5)*r.height/mundo.altura
        pygame.draw.circle(jogo.tela,(245,235,170),(round(px),round(py)),1)
    vw=max(1,jogo.viewport.width); vh=max(1,jogo.viewport.height)
    mundo_px_w=mundo.largura*34; mundo_px_h=mundo.altura*34
    cx=r.x+round(jogo.offset_x/max(1,mundo_px_w)*r.width)
    cy=r.y+round(jogo.offset_y/max(1,mundo_px_h)*r.height)
    cw=max(4,round(min(vw,mundo_px_w)/max(1,mundo_px_w)*r.width))
    ch=max(4,round(min(vh,mundo_px_h)/max(1,mundo_px_h)*r.height))
    pygame.draw.rect(jogo.tela,(248,239,194),(cx,cy,min(cw,r.right-cx),min(ch,r.bottom-cy)),1)
    pygame.draw.rect(jogo.tela,(226,230,234),r,2,border_radius=5)


def clicar_minimapa(jogo,pos):
    r=getattr(jogo,'rect_minimapa',None)
    if not r or not r.collidepoint(pos):return False
    x,y=map_view.mundo_no_minimapa(pos,r,jogo.mundo.largura,jogo.mundo.altura)
    jogo.centralizar_camera(x,y)
    return True


def tooltip(jogo):
    pos=pygame.mouse.get_pos()
    if getattr(jogo,'rect_minimapa',None) and jogo.rect_minimapa.collidepoint(pos):return
    tile=jogo.tela_para_tile(pos)
    if tile is None or tile not in jogo.jogador_humano.explorado:return
    itens=map_view.linhas_no_tile(jogo,jogo.jogador_humano,tile)
    cidade=jogo.cidade_dona_tile(*tile)
    partes=[jogo.mundo.terreno(*tile)]
    if hasattr(jogo.mundo,'floresta_em') and jogo.mundo.floresta_em(*tile):partes.append('Floresta (+1 Produção)')
    if cidade:partes.append('Fronteira: '+jogo.jogador_por_id(cidade.dono_id).civilizacao)
    partes.extend(f'{nome} ({cor})' for nome,cor in itens)
    texto='  •  '.join(partes)
    limite=max(80,jogo.viewport.width-28)
    while texto and jogo.fonte_pequena.size(texto+'…')[0]>limite:texto=texto[:-1]
    if texto!=('  •  '.join(partes)):texto+='…'
    s=jogo.fonte_pequena.render(texto,True,(239,241,243))
    x=max(jogo.viewport.x+8,min(pos[0]+14,jogo.viewport.right-s.get_width()-18)); y=min(pos[1]+16,jogo.viewport.bottom-28)
    r=pygame.Rect(x-6,y-4,s.get_width()+12,s.get_height()+8)
    pygame.draw.rect(jogo.tela,(24,29,35),r,border_radius=4)
    pygame.draw.rect(jogo.tela,(98,111,122),r,1,border_radius=4)
    jogo.tela.blit(s,(x,y))
