"""Tela estática apresentada antes das etapas pesadas de geração e carregamento."""
import pygame
import presentation


def mostrar(tela,texto='GERANDO UM NOVO MUNDO'):
    w,h=tela.get_size()
    tela.blit(presentation.panorama((w,h)),(0,0))
    presentation.logo(tela,(w//2,max(55,h//3)),min(48,max(28,h//9)))
    tamanho=32
    fonte=pygame.font.SysFont('georgia',tamanho,bold=True)
    while fonte.size(texto)[0]>w-32 and tamanho>14:
        tamanho-=1;fonte=pygame.font.SysFont('georgia',tamanho,bold=True)
    titulo=fonte.render(texto,True,(242,225,178))
    subtitulo=pygame.font.SysFont('arial',17).render('Preparando mapa, povos, cidades e histórias…',True,(205,216,220))
    tela.blit(titulo,titulo.get_rect(center=(w//2,h//2+35)))
    tela.blit(subtitulo,subtitulo.get_rect(center=(w//2,h//2+76)))
    barra=pygame.Rect(max(30,w//2-180),h//2+112,min(360,w-60),8)
    pygame.draw.rect(tela,(43,55,65),barra,border_radius=4)
    for x in range(barra.x,barra.right,24):
        pygame.draw.rect(tela,(96,142,132),(x,barra.y,min(15,barra.right-x),barra.height),border_radius=4)
    pygame.display.flip()
    pygame.event.pump()


def erro(tela,texto):
    """Erro de carregamento visível, sem ocultar o diagnóstico no terminal."""
    from ui_text import quebrar_texto
    relogio=pygame.time.Clock();fonte=pygame.font.SysFont('arial',18)
    while True:
        w,h=tela.get_size();tela.fill((23,31,40))
        linhas=quebrar_texto(texto,fonte,max(140,w-80))
        yy=max(36,(h-27*len(linhas))//2-30)
        for l in linhas[:max(1,(h-90)//27)]:
            s=fonte.render(l,True,(240,211,172));tela.blit(s,s.get_rect(center=(w//2,yy)));yy+=27
        s=fonte.render('Enter ou Esc para voltar ao menu',True,(220,229,232));tela.blit(s,s.get_rect(center=(w//2,h-42)))
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type==pygame.QUIT:return False
            if e.type==pygame.VIDEORESIZE:tela=pygame.display.set_mode(e.size,pygame.RESIZABLE)
            if e.type==pygame.KEYDOWN and e.key in (pygame.K_RETURN,pygame.K_ESCAPE):return True
        relogio.tick(30)
