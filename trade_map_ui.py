"""Rotas comerciais visíveis e caravanas vetoriais, sem interações militares."""
import pygame
import trade

def desenhar(jogo,tamanho):
    j=jogo.jogador_humano
    cache={}
    for dono,r in trade.relacionadas(jogo,j):
        if 'caminho' not in r: continue
        situacao,_,_=trade.estado(jogo,dono,r,cache)
        if situacao=='encerrada': continue
        pts=[tuple(p) for p in r['caminho']]
        cor=(119,203,148) if r.get('tipo')=='local' else (238,194,88)
        if situacao=='suspensa': cor=(164,151,143)
        def centro(p):
            x,y=jogo.tile_para_tela(*p); return (x+tamanho//2,y+tamanho//2)
        def trechos(a,b):
            pa,pb=centro(a),centro(b)
            if abs(a[0]-b[0])<=1:return [(pa,pb)]
            largura=jogo.mundo.largura*tamanho
            if a[0]==0: pb=(pb[0]-largura,pb[1]); return [(pa,pb),((pa[0]+largura,pa[1]),centro(b))]
            pb=(pb[0]+largura,pb[1]); return [(pa,pb),((pa[0]-largura,pa[1]),centro(b))]
        for a,b in zip(pts,pts[1:]):
            if a not in j.explorado or b not in j.explorado: continue
            # Incoming routes expose only parts visible to the recipient.
            if dono is not j and (a not in j.visivel or b not in j.visivel): continue
            for (x,y),(xx,yy) in trechos(a,b):
                for ini,fim in ((.12,.38),(.62,.88)):
                    p=(round(x+(xx-x)*ini),round(y+(yy-y)*ini))
                    q=(round(x+(xx-x)*fim),round(y+(yy-y)*fim))
                    pygame.draw.line(jogo.tela,(45,43,34),p,q,4)
                    pygame.draw.line(jogo.tela,cor,p,q,2)
        if r.get('tipo')=='caravana' and r.get('passo',0)<len(pts)-1:
            p=pts[r['passo']]
            if p not in j.visivel: continue
            x,y=centro(p); y+=6
            # Carro coberto original, separado das unidades militares.
            pygame.draw.rect(jogo.tela,(50,42,31),(x-9,y-7,18,12),border_radius=3)
            pygame.draw.rect(jogo.tela,(176,126,74),(x-8,y-2,16,6))
            pygame.draw.ellipse(jogo.tela,(237,215,156),(x-8,y-9,16,11))
            pygame.draw.line(jogo.tela,dono.cor,(x-6,y-3),(x+6,y-3),2)
            for dx in (-5,5):
                pygame.draw.circle(jogo.tela,(38,33,30),(x+dx,y+5),3)
                pygame.draw.circle(jogo.tela,(202,159,86),(x+dx,y+5),1)
