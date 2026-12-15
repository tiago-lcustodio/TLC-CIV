"""Painel de religião paginado."""
import pygame
import panel_ui as ui
from data import CRENCAS
import religion


def abrir(jogo):
    jogo.rel_aba='fundar'
    jogo.rel_pagina=0
    jogo.rel_cidade=None
    jogo.rel_msg=''
    jogo.rel_acoes=[]


def desenhar(jogo):
    j=jogo.jogador_humano
    largura=min(900,jogo.largura_tela-30)
    altura=min(650,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    destaque=ui.painel(jogo,caixa,'religiao')
    x=caixa.x+18; util=largura-36
    jogo.rel_acoes=[]
    def txt(t,y,w=None,cor=(225,225,225),fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+36)
    def botao(r,t,acao,valor=None,ativo=True):
        ui.botao(jogo,r,t,ativo,acao=='aba' and valor==jogo.rel_aba,'religiao')
        if ativo: jogo.rel_acoes.append((r,acao,valor))
    txt('Religião e Fé',caixa.y+12,util-44,(245,235,190),jogo.fonte_grande)
    botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    if altura<390 or largura<420:
        txt('Amplie a janela para administrar a religião.',caixa.y+62)
        return
    for i,(aba,nome) in enumerate([('fundar','Minha religião'),('difundir','Difusão'),('cidades','Cidades')]):
        botao(pygame.Rect(x+i*(util//3),caixa.y+51,util//3-4,30),nome,'aba',aba)
    r=j.religiao_fundada
    ui.cartao(jogo,pygame.Rect(x-3,caixa.y+85,util+6,32),destaque)
    jogo.assets.desenhar(jogo.tela,'recurso','fe',(x+4,caixa.y+91),19)
    ui.texto(jogo,f'Fé: {j.fe} | {r["nome"] if r else "Nenhuma religião fundada"}',x+29,caixa.y+92,util-35,jogo.fonte_negrito,destaque)
    registros=[]
    if jogo.rel_aba=='fundar':
        if r:
            sagrada=jogo.cidade_por_id(r['cidade_sagrada'])
            ui.cartao(jogo,pygame.Rect(x,caixa.y+124,util,78),destaque)
            jogo.assets.desenhar(jogo.tela,'recurso',CRENCAS[r['crenca']]['recurso'],(x+9,caixa.y+138),28)
            ui.texto(jogo,f'Crença: {r["crenca"]}',x+46,caixa.y+132,util-56,jogo.fonte_negrito)
            ui.texto(jogo,CRENCAS[r['crenca']]['efeito']+'/turno',x+46,caixa.y+154,util-56,cor=ui.POSITIVO)
            ui.texto(jogo,f'Cidade sagrada: {sagrada.nome if sagrada else "—"}',x+46,caixa.y+176,util-56,cor=ui.SUAVE)
            txt('Uma religião por civilização. A cidade sagrada mantém sua identidade após conquista.',caixa.y+207)
            txt('A difusão passiva ocorre entre cidades próximas; a aba Difusão permite gastar Fé.',caixa.y+252)
            txt(jogo.rel_msg,caixa.bottom-35,cor=(245,210,150))
            return
        cidade=jogo.cidade_por_id(jogo.rel_cidade) if jogo.rel_cidade else None
        if cidade in j.cidades:
            txt(f'Escolha uma crença permanente para {cidade.nome} (40 Fé).',caixa.y+122)
            for nome,dados in CRENCAS.items():
                ok,motivo=religion.verificar_fundacao(jogo,j,cidade,nome)
                registros.append((nome,dados['efeito']+'/turno' if ok else motivo,'fundar',nome,ok))
        else:
            txt('Escolha uma cidade própria com Templo (40 Fé).',caixa.y+122)
            for c in j.cidades:
                ok,motivo=religion.verificar_fundacao(jogo,j,c,next(iter(CRENCAS)))
                registros.append((c.nome,'Disponível' if ok else motivo,'cidade',c.id,ok))
    elif jogo.rel_aba=='difundir':
        txt('20 Fé por difusão; uma vez por turno, alcance 8 tiles.',caixa.y+122)
        if r:
            for c in jogo.cidades:
                if c.dono_id!=j.id and (c.x,c.y) not in j.explorado: continue
                origem=religion.origem_difusao(jogo,j,c)
                if origem is None: continue
                ok,motivo=religion.verificar_difusao(jogo,j,c)
                registros.append((c.nome,f'Influência {c.pressao_religiosa.get(j.uid,0)}/100 | {origem.nome}' if ok else motivo,'difundir',c.id,ok))
    else:
        txt('Cidades próprias ou visíveis | Barra: maior pressão (não porcentagem).',caixa.y+122)
        for c in jogo.cidades:
            if c.dono_id!=j.id and (c.x,c.y) not in j.visivel: continue
            nome=religion.nome_religiao(jogo,religion.predominante(c))
            detalhe=', '.join(f'{religion.nome_religiao(jogo,k)}: {v}' for k,v in sorted(c.pressao_religiosa.items(),key=lambda kv:-kv[1])) or 'Sem influência'
            registros.append((f'{c.nome} — {nome}',detalhe,None,c,False))
    passo=76 if jogo.rel_aba=='cidades' else 59
    linhas=max(1,(altura-226)//passo)
    ultima=max(0,(len(registros)-1)//linhas)
    jogo.rel_pagina=min(ultima,max(0,jogo.rel_pagina))
    y=caixa.y+158
    for nome,detalhe,acao,valor,ok in registros[jogo.rel_pagina*linhas:(jogo.rel_pagina+1)*linhas]:
        ui.cartao(jogo,pygame.Rect(x-3,y-3,util+6,passo-5),destaque if ok else None)
        w=util-115 if acao else util
        ui.texto(jogo,nome,x+6,y+2,w-12,jogo.fonte_negrito)
        jogo.desenhar_texto_quebrado(detalhe,jogo.fonte_pequena,ui.POSITIVO if ok else ui.SUAVE,x+6,y+23,w-12,0,y+50)
        if acao:
            botao(pygame.Rect(caixa.right-112,y+8,94,30),{'fundar':'Fundar','cidade':'Escolher','difundir':'Difundir'}[acao],acao,valor,ok)
        if jogo.rel_aba=='cidades' and valor is not None:
            uid=religion.predominante(valor)
            pressao=valor.pressao_religiosa.get(uid,0) if uid else max(valor.pressao_religiosa.values(),default=0)
            ui.barra(jogo,pygame.Rect(x+6,y+55,util-80,6),pressao,100,destaque)
            ui.texto(jogo,f'{pressao}/100',x+util-66,y+48,62,cor=ui.SUAVE)
        y+=passo
    if not registros: txt('Nenhuma opção disponível nesta aba.',y)
    by=caixa.bottom-62
    botao(pygame.Rect(x,by,42,25),'<','pagina',-1,jogo.rel_pagina>0)
    botao(pygame.Rect(caixa.right-60,by,42,25),'>','pagina',1,jogo.rel_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.rel_pagina+1}/{ultima+1}',True,(225,225,225))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+12)))
    txt(jogo.rel_msg,caixa.bottom-30,cor=(245,210,150))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if jogo.rel_cidade:
            jogo.rel_cidade=None; jogo.rel_pagina=0
        else: jogo.modal=None
        return
    if e.type==pygame.MOUSEWHEEL:
        jogo.rel_pagina=max(0,jogo.rel_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.rel_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='aba':
            jogo.rel_aba=valor; jogo.rel_pagina=0; jogo.rel_cidade=None; jogo.rel_msg=''
        elif acao=='pagina': jogo.rel_pagina=max(0,jogo.rel_pagina+valor)
        elif acao=='cidade': jogo.rel_cidade=valor; jogo.rel_pagina=0
        elif acao=='fundar':
            ok,jogo.rel_msg=religion.fundar(jogo,jogo.jogador_humano,jogo.cidade_por_id(jogo.rel_cidade),valor)
            if ok: jogo.rel_cidade=None; jogo.rel_pagina=0
        elif acao=='difundir':
            _,jogo.rel_msg=religion.difundir(jogo,jogo.jogador_humano,jogo.cidade_por_id(valor))
        return
