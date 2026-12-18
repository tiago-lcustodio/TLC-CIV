"""Tela estática apresentada antes das etapas pesadas de geração e carregamento."""
import pygame


def mostrar(tela,texto='GERANDO UM NOVO MUNDO'):
    w,h=tela.get_size()
    tela.fill((16,24,34))
    pygame.draw.circle(tela,(210,158,70),(w//2,max(75,h//3)),min(58,max(30,h//10)))
    pygame.draw.polygon(tela,(38,61,69),[(0,h*.63),(w*.25,h*.35),(w*.48,h*.63)])
    pygame.draw.polygon(tela,(29,47,58),[(w*.25,h*.66),(w*.62,h*.38),(w,h*.64),(w,h),(0,h)])
    titulo=pygame.font.SysFont('georgia',32,bold=True).render(texto,True,(242,225,178))
    subtitulo=pygame.font.SysFont('arial',17).render('Preparando mapa, povos, cidades e histórias…',True,(205,216,220))
    tela.blit(titulo,titulo.get_rect(center=(w//2,h//2+35)))
    tela.blit(subtitulo,subtitulo.get_rect(center=(w//2,h//2+76)))
    barra=pygame.Rect(max(30,w//2-180),h//2+112,min(360,w-60),8)
    pygame.draw.rect(tela,(43,55,65),barra,border_radius=4)
    for x in range(barra.x,barra.right,24):
        pygame.draw.rect(tela,(96,142,132),(x,barra.y,min(15,barra.right-x),barra.height),border_radius=4)
    pygame.display.flip()
    pygame.event.pump()
