"""Emblemas originais da religião, desenhados sem imagens externas."""
import pygame

def desenhar(tela,centro,raio,identidade,sagrada=False):
    x,y=centro
    cor=identidade['cor']
    claro=(250,242,213)
    pygame.draw.circle(tela,(32,27,43),centro,raio)
    pygame.draw.circle(tela,cor,centro,raio,2)
    if sagrada: pygame.draw.circle(tela,(246,204,94),centro,raio+2,1)
    r=max(2,raio-4)
    def p(a,b): return (x+round(a*r),y+round(b*r))
    simbolo=identidade['emblema']
    if simbolo=='Sol':
        pygame.draw.circle(tela,claro,centro,max(1,r//2))
        for a,b in ((1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)):
            pygame.draw.line(tela,claro,p(a*.7,b*.7),p(a,b),1)
    elif simbolo=='Forja':
        pygame.draw.polygon(tela,claro,[p(-1,-.6),p(1,-.6),p(.5,0),p(.2,0),p(.2,.65),p(.65,.85),p(-.65,.85),p(-.2,.65),p(-.2,0)])
    elif simbolo=='Estrela':
        pygame.draw.polygon(tela,claro,[p(0,-1),p(.3,-.3),p(1,0),p(.3,.3),p(0,1),p(-.3,.3),p(-1,0),p(-.3,-.3)])
    elif simbolo=='Chama':
        pygame.draw.polygon(tela,claro,[p(0,-1),p(.8,.1),p(.6,.8),p(0,1),p(-.7,.6),p(-.55,-.1),p(-.15,.2)])
    else:
        pygame.draw.circle(tela,claro,p(-.4,0),max(1,round(r*.55)),1)
        pygame.draw.circle(tela,claro,p(.4,0),max(1,round(r*.55)),1)
