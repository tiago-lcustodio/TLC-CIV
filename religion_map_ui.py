"""Camada de difusão: só apresenta cidades atualmente visíveis."""
import pygame
import religion
import religion_art

def desenhar_fluxos(jogo,tamanho):
    if not getattr(jogo,'mapa_religiao',False): return
    vis=jogo.jogador_humano.visivel
    cidades={c.id:c for c in jogo.cidades if (c.x,c.y) in vis}
    if not cidades or not religion.religioes(jogo): return
    for cid,entradas in religion.fontes_passivas(jogo).items():
        if cid not in cidades: continue
        for uid,origem,tipo in entradas:
            if origem==cid or origem not in cidades: continue
            identidade=religion.identidade(jogo,uid)
            if not identidade: continue
            a,b=cidades[origem],cidades[cid]
            x,y=jogo.tile_para_tela(a.x,a.y); xx,yy=jogo.tile_para_tela(b.x,b.y)
            repeticoes=[(x,y,xx,yy)]
            if abs(a.x-b.x)>jogo.mundo.largura//2:
                largura=jogo.mundo.largura*tamanho
                xx2=xx-largura if a.x<b.x else xx+largura
                repeticoes=[(x,y,xx2,yy),(x+(largura if a.x<b.x else -largura),y,xx,yy)]
            for x,y,xx,yy in repeticoes:
                _desenhar_fluxo(jogo,tamanho,identidade,tipo,x,y,xx,yy)


def _desenhar_fluxo(jogo,tamanho,identidade,tipo,x,y,xx,yy):
    dx,dy=xx-x,yy-y
    # Deslocamento lateral permite distinguir influências em ambos os sentidos.
    escala=max(1,(dx*dx+dy*dy)**.5)
    x+=tamanho//2-4*dy/escala; y+=tamanho//2+4*dx/escala
    cor=identidade['cor']
    for inicio,fim in ((.20,.32),(.42,.54),(.64,.76)):
        p=(round(x+dx*inicio),round(y+dy*inicio)); q=(round(x+dx*fim),round(y+dy*fim))
        pygame.draw.line(jogo.tela,(35,29,43),p,q,5 if tipo=='caravana' else 4)
        pygame.draw.line(jogo.tela,cor,p,q,3 if tipo=='caravana' else 2)
    px,py=x+dx*.79,y+dy*.79
    ux,uy=dx/escala,dy/escala
    pygame.draw.polygon(jogo.tela,cor,[(round(a),round(b)) for a,b in [(px,py),(px-7*ux+4*uy,py-7*uy-4*ux),(px-7*ux-4*uy,py-7*uy+4*ux)]])

def desenhar_cidade(jogo,c,sx,sy):
    uid=religion.predominante(c)
    sagradas=religion.sagradas(jogo,c)
    if not uid and not sagradas: return
    identidade=religion.identidade(jogo,uid or sagradas[0])
    if identidade:
        religion_art.desenhar(jogo.tela,(sx+6,sy+24),8,identidade,(uid or sagradas[0]) in sagradas)
    # Se a cidade sagrada mudou de crença, conservar o marcador separado.
    outra=next((s for s in sagradas if s!=uid),None)
    if uid and outra:
        religion_art.desenhar(jogo.tela,(sx+20,sy+24),6,religion.identidade(jogo,outra),True)
