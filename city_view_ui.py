"""Vista ampliada das cidades próprias e inventários paginados."""
import pygame
import city_view as modelo
import city_art
import panel_ui as ui
from data import CONSTRUCOES

CORES_TERRENO={'Grama':(83,132,77),'Deserto':(188,151,82),'Neve':(196,211,218),
               'Montanha':(105,105,110),'Água Rasa':(57,122,157),'Água Profunda':(35,72,125),
               'Desconhecido':(75,75,78)}
SIGLAS={'Fazenda':'F','Mina':'M','Serraria':'S','Posto Comercial':'PC','Pastagem':'P'}
RECURSOS={'alimento':'A','producao':'P','ouro':'O','ciencia':'C','fe':'F'}

ABAS=(('edificios','Edifícios'),('territorio','Território'),('guarnicao','Guarnição'))

def abrir(jogo):
    if jogo.cidade_modal is None or jogo.cidade_modal.dono_id!=jogo.jogador_humano.id:
        return
    jogo.modal='vista_cidade'
    jogo.vista_acoes=[]
    jogo.vista_aba='edificios'
    jogo.vista_pagina=0

def linhas(v,aba):
    if aba=='edificios':
        return [('construcao',nome,nome) for nome in v.edificios]
    if aba=='territorio':
        return [('melhoria',t.melhoria or 'Vazio',
                 f'({t.x},{t.y}) {t.terreno} • {t.melhoria or "vazio"}'+
                 (' • floresta' if t.floresta else '')+(' • estrada' if t.estrada else '')+' • '+
                 (' '.join(f'{RECURSOS[k]}{q:+d}' for k,q in t.rendimentos) or 'sem rendimento'))
                for t in v.tiles]
    return [('unidade',nome,f'{nome} × {n}'+(' • fortificada' if fort else ' • não fortificada'))
            for nome,fort,n in v.guarnicao]

def _detalhar_terreno(tela,tr,t):
    """Leitura visual compacta do terreno real, sem substituir seus dados."""
    if t.terreno in ('Água Rasa','Água Profunda'):
        for yy in (tr.y+tr.height//3,tr.y+2*tr.height//3):
            pygame.draw.arc(tela,(130,195,220),(tr.x+4,yy,tr.width-8,6),3.2,6.1,1)
    elif t.terreno=='Montanha':
        pygame.draw.polygon(tela,(82,77,72),[(tr.left+4,tr.bottom-5),(tr.centerx,tr.top+5),(tr.right-4,tr.bottom-5)])
        pygame.draw.polygon(tela,(215,215,205),[(tr.centerx,tr.top+5),(tr.centerx-5,tr.top+14),(tr.centerx+5,tr.top+13)])
    elif t.terreno=='Deserto':
        pygame.draw.arc(tela,(218,183,105),(tr.x+4,tr.centery,tr.width-8,8),3.2,6.1,1)
    elif t.terreno=='Neve':
        pygame.draw.line(tela,(235,245,250),(tr.centerx,tr.top+5),(tr.centerx,tr.top+16),1)
        pygame.draw.line(tela,(235,245,250),(tr.centerx-5,tr.top+10),(tr.centerx+5,tr.top+10),1)
    if t.floresta:
        for px,py in ((.25,.54),(.5,.38),(.72,.58)):
            cx=tr.x+round(tr.width*px); cy=tr.y+round(tr.height*py)
            pygame.draw.rect(tela,(75,55,35),(cx-1,cy,3,max(3,tr.height//7)))
            pygame.draw.circle(tela,(29,91,47),(cx,cy),max(3,tr.width//9))

def _direcao(a,b,largura):
    dx=b[0]-a[0]
    if abs(dx)>1:dx=-1 if dx>0 else 1
    return max(-1,min(1,dx)),max(-1,min(1,b[1]-a[1]))

def _conexao(tela,tr,a,b,largura,cor,espessura=3):
    dx,dy=_direcao(a,b,largura); margem=2
    fim=(tr.centerx+dx*(tr.width//2-margem),tr.centery+dy*(tr.height//2-margem))
    pygame.draw.line(tela,(48,39,30),tr.center,fim,espessura+2)
    pygame.draw.line(tela,cor,tr.center,fim,espessura)

def _desenhar_melhoria(tela,tr,nome):
    cor=(242,226,178)
    if nome=='Fazenda':
        for i in range(3):
            y=tr.centery-8+i*6; pygame.draw.line(tela,(204,181,91),(tr.x+7,y),(tr.right-7,y+3),2)
    elif nome=='Mina':
        pygame.draw.polygon(tela,(82,73,67),[(tr.centerx-11,tr.centery+8),(tr.centerx,tr.centery-10),(tr.centerx+12,tr.centery+8)])
        pygame.draw.ellipse(tela,(30,29,30),(tr.centerx-5,tr.centery,10,9))
    elif nome=='Pastagem':
        pygame.draw.rect(tela,(204,181,126),(tr.x+7,tr.centery-8,tr.width-14,18),2)
        for x in (tr.x+12,tr.centerx,tr.right-12):pygame.draw.line(tela,(118,83,52),(x,tr.centery-10),(x,tr.centery+12),2)
    elif nome=='Barco de Pesca':
        pygame.draw.polygon(tela,(222,190,125),[(tr.centerx-12,tr.centery+4),(tr.centerx+12,tr.centery+4),(tr.centerx+7,tr.centery+10),(tr.centerx-7,tr.centery+10)])
        pygame.draw.line(tela,(235,229,202),(tr.centerx,tr.centery+3),(tr.centerx,tr.centery-10),2)
    elif nome:
        s=pygame.font.SysFont('arial',max(10,min(15,tr.width//4)),bold=True).render(SIGLAS.get(nome,nome[:2].upper()),True,cor)
        tela.blit(s,s.get_rect(center=(tr.centerx,tr.centery-2)))

def _desenhar_unidades(jogo,tr,t):
    if not t.unidades:return
    for i,u in enumerate(t.unidades[:3]):
        cx=tr.right-8-i*11; cy=tr.y+9
        pygame.draw.circle(jogo.tela,(25,26,29),(cx,cy),7)
        pygame.draw.circle(jogo.tela,u.cor,(cx,cy),6)
        if u.inimiga:pygame.draw.circle(jogo.tela,(232,76,65),(cx,cy),7,2)
        letra=jogo.fonte_mini.render(u.tipo[:1],True,(250,250,245)); jogo.tela.blit(letra,letra.get_rect(center=(cx,cy)))
    if len(t.unidades)>3:
        s=jogo.fonte_mini.render('+'+str(len(t.unidades)-3),True,(255,240,190)); jogo.tela.blit(s,(tr.right-22,tr.y+17))

def _tooltip_tile(jogo,t,rect_limite):
    linhas=[f'({t.x}, {t.y}) — {t.terreno}', 'Território da cidade' if t.territorio else 'Área vizinha explorada']
    if t.floresta:linhas.append('Floresta: +1 Produção')
    if t.variante:linhas.append('Recurso: '+t.variante)
    if t.melhoria:linhas.append('Melhoria: '+t.melhoria)
    if t.estrada:linhas.append(f'Estrada conectada em {len(t.conexoes_estrada)} direção(ões)')
    for rota in t.rotas:
        nome='Rota local' if rota.tipo=='local' else 'Rota de caravana'
        linhas.append(nome+' — '+rota.situacao)
    if t.rendimentos:linhas.append('Rendimento: '+'  '.join(f'{k.capitalize()} {q:+d}' for k,q in t.rendimentos))
    for u in t.unidades:
        lado='Própria' if u.propria else ('Inimiga' if u.inimiga else 'Estrangeira')
        linhas.append(f'{lado}: {u.tipo} ({u.civilizacao}) • {u.vida} PV'+(' • fortificada' if u.fortificada else ''))
    largura=min(390,max(jogo.fonte_pequena.size(s)[0] for s in linhas)+20); altura=12+len(linhas)*19
    pos=pygame.mouse.get_pos(); x=min(pos[0]+14,rect_limite.right-largura-6); y=min(pos[1]+16,rect_limite.bottom-altura-6)
    caixa=pygame.Rect(max(rect_limite.x+6,x),max(rect_limite.y+6,y),largura,altura)
    pygame.draw.rect(jogo.tela,(24,29,35),caixa,border_radius=6); pygame.draw.rect(jogo.tela,(202,171,102),caixa,1,border_radius=6)
    for i,linha in enumerate(linhas):jogo.tela.blit(jogo.fonte_pequena.render(linha,True,(238,239,236)),(caixa.x+10,caixa.y+7+i*19))

def desenhar(jogo):
    c=jogo.cidade_modal
    if c is None or c.dono_id!=jogo.jogador_humano.id:
        jogo.modal=None; jogo.cidade_modal=None; return
    v=modelo.descrever(jogo,c); m=v.miniatura
    w=min(1080,jogo.largura_tela-16); h=min(700,jogo.altura_tela-16)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    ui.painel(jogo,r,'status'); jogo.vista_acoes=[]
    x=r.x+16; util=w-32
    def botao(rect,t,a,valor=None,ativo=True,destaque=False):
        ui.botao(jogo,rect,t,ativo,destaque)
        if ativo: jogo.vista_acoes.append((rect,a,valor))
    botao(pygame.Rect(r.right-96,r.y+12,80,27),'Voltar','voltar')
    ui.texto(jogo,c.nome+' — Visão urbana',x,r.y+12,util-90,jogo.fonte_grande,ui.OURO)
    if w<560 or h<420:
        ui.texto(jogo,'Amplie a janela para consultar a visão urbana.',x,r.y+65,util)
        return
    y=r.y+58
    dono=jogo.jogador_humano
    ui.texto(jogo,f'{modelo.PORTES[m.porte]} • População {v.populacao} • {dono.era}'+(' • Capital' if m.capital else ''),x,y,util,jogo.fonte_negrito)
    ui.texto(jogo,f'{modelo.MURALHAS[m.muralha]} | Resistência {v.resistencia}/{v.resistencia_max}'+(' | Revolta' if v.revolta else ' | Ocupada' if v.ocupada else ''),x,y+23,util,cor=ui.ALERTA if v.revolta or v.ocupada else ui.SUAVE)
    ui.barra(jogo,pygame.Rect(x,y+43,util,7),v.resistencia,v.resistencia_max,ui.POSITIVO if v.resistencia==v.resistencia_max else ui.ALERTA)
    y+=62
    esquerda=(util*66)//100; direita=util-esquerda-12
    quadro=pygame.Rect(x,y,esquerda,r.bottom-y-44)
    ui.cartao(jogo,quadro)
    area=pygame.Rect(quadro.x+8,quadro.y+8,quadro.width-16,quadro.height-67)
    jogo.vista_tiles=[]
    if v.tiles:
        largura_mundo=jogo.mundo.largura
        def local(t):
            dx=(t.x-c.x+largura_mundo//2)%largura_mundo-largura_mundo//2
            return dx,t.y-c.y
        locais={id(t):local(t) for t in v.tiles}
        minx=min(p[0] for p in locais.values()); maxx=max(p[0] for p in locais.values())
        miny=min(p[1] for p in locais.values()); maxy=max(p[1] for p in locais.values())
        tam=max(24,min(92,area.width//max(1,maxx-minx+1),area.height//max(1,maxy-miny+1)))
        ox=area.centerx-((maxx-minx+1)*tam)//2; oy=area.centery-((maxy-miny+1)*tam)//2
        for t in v.tiles:
            lx,ly=locais[id(t)]; tr=pygame.Rect(ox+(lx-minx)*tam,oy+(ly-miny)*tam,tam-3,tam-3)
            pygame.draw.rect(jogo.tela,CORES_TERRENO.get(t.terreno,CORES_TERRENO['Desconhecido']),tr,border_radius=5)
            borda=ui.OURO if t.central else ((35,38,42) if t.territorio else (106,112,118))
            pygame.draw.rect(jogo.tela,borda,tr,3 if t.central else 1,border_radius=5)
            _detalhar_terreno(jogo.tela,tr,t)
            for p in t.conexoes_estrada:_conexao(jogo.tela,tr,(t.x,t.y),p,largura_mundo,(187,139,82),3)
            for rota in t.rotas:
                cor=(105,210,145) if rota.tipo=='local' else (245,190,72)
                if rota.situacao=='suspensa':cor=(154,147,140)
                for p in rota.conexoes:_conexao(jogo.tela,tr,(t.x,t.y),p,largura_mundo,cor,2)
            if t.central:
                tamanho=max(20,min(tr.width-15,tr.height-18))
                cidade=city_art.sprite(m,tamanho)
                jogo.tela.blit(cidade,cidade.get_rect(center=(tr.centerx,tr.centery-3)))
                for i,nome in enumerate(v.edificios[:8]):
                    lado=-1 if i%2==0 else 1; fila=i//2
                    px=tr.centerx+lado*(tr.width//2-10); py=tr.y+12+fila*15
                    jogo.assets.desenhar(jogo.tela,'construcao',nome,(px,py),12,centralizado=True)
                    if 'maravilha' in CONSTRUCOES.get(nome,{}).get('tags',[]):pygame.draw.circle(jogo.tela,ui.OURO,(px,py),8,2)
            elif t.melhoria:
                _desenhar_melhoria(jogo.tela,tr,t.melhoria)
            elif t.variante:
                s=jogo.fonte_mini.render(t.variante[:2].upper(),True,(250,236,174))
                jogo.tela.blit(s,s.get_rect(center=(tr.centerx,tr.centery-4)))
            rend=' '.join(f'{RECURSOS[k]}{q:+d}' for k,q in t.rendimentos)
            if rend:
                s=jogo.fonte_pequena.render(rend,True,(245,245,235)); jogo.tela.blit(s,s.get_rect(midbottom=(tr.centerx,tr.bottom-2)))
            _desenhar_unidades(jogo,tr,t); jogo.vista_tiles.append((tr,t))
    ui.texto(jogo,'Estradas marrons e rotas verdes/douradas seguem seus trajetos reais; contorno cinza = área vizinha.',quadro.x+8,quadro.bottom-48,quadro.width-16,cor=ui.SUAVE)
    ui.texto(jogo,'Passe o mouse pelos tiles para consultar terreno, melhorias, rendimentos, rotas e tropas.',quadro.x+8,quadro.bottom-27,quadro.width-16,cor=ui.SUAVE)
    rx=quadro.right+12
    for i,(aba,rot) in enumerate(ABAS):
        bw=direita//3
        botao(pygame.Rect(rx+i*bw,y,bw-2,27),rot,'aba',aba,destaque=aba==jogo.vista_aba)
    itens=linhas(v,jogo.vista_aba)
    cap=max(1,(quadro.height-68)//30)
    pag,ultima,faixa=ui.pagina(len(itens),cap,jogo.vista_pagina)
    jogo.vista_pagina=pag
    for i,(cat,nome,rot) in enumerate(itens[faixa]):
        yy=y+34+i*30
        ui.cartao(jogo,pygame.Rect(rx,yy,direita,27))
        icone=jogo.assets.desenhar(jogo.tela,cat,nome,(rx+4,yy+3),21)
        dx=29 if icone else 6
        ui.texto(jogo,rot,rx+dx,yy+5,direita-dx-4)
    if not itens:
        ui.texto(jogo,'Nenhum registro.',rx+4,y+43,direita-8,cor=ui.SUAVE)
    by=quadro.bottom-29
    botao(pygame.Rect(rx,by,34,25),'<','pagina',-1,pag>0)
    botao(pygame.Rect(rx+direita-34,by,34,25),'>','pagina',1,pag<ultima)
    ui.texto(jogo,f'{pag+1}/{ultima+1}',rx+42,by+5,direita-84)
    total=sum(n for _,_,n in v.guarnicao)
    fort=sum(n for _,f,n in v.guarnicao if f)
    ui.texto(jogo,f'{len(v.edificios)} edifício(s)  |  {sum(n for _,n in v.melhorias)} melhorias  |  {v.estradas} tiles de estrada  |  {total} unidades ({fort} fortificadas)',x,r.bottom-27,util,cor=ui.SUAVE)
    hover=next((t for tr,t in jogo.vista_tiles if tr.collidepoint(pygame.mouse.get_pos())),None)
    if hover:_tooltip_tile(jogo,hover,r)

def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        jogo.modal='cidade'; return
    if e.type==pygame.MOUSEWHEEL:
        jogo.vista_pagina=max(0,jogo.vista_pagina-e.y); return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.vista_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='voltar': jogo.modal='cidade'
        elif acao=='aba':
            jogo.vista_aba=valor; jogo.vista_pagina=0
        elif acao=='pagina': jogo.vista_pagina=max(0,jogo.vista_pagina+valor)
        return
