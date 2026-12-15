"""Religião: identidade, difusão, diagnóstico por cidade e tradições conhecidas."""
import pygame
import panel_ui as ui
import religion
import religion_art
from data import CRENCAS


def abrir(jogo):
    jogo.rel_aba='fundar'
    jogo.rel_pagina=0
    jogo.rel_cidade=None
    jogo.rel_detalhe=None
    jogo.rel_nome=''
    jogo.rel_msg=''
    jogo.rel_acoes=[]


def cidades_conhecidas(jogo,j):
    return [c for c in jogo.cidades if c.dono_id==j.id or (c.x,c.y) in j.visivel]


def desenhar(jogo):
    j=jogo.jogador_humano
    largura=min(900,jogo.largura_tela-30)
    altura=min(650,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    destaque=ui.painel(jogo,caixa,'religiao')
    x=caixa.x+18; util=largura-36
    jogo.rel_acoes=[]
    def txt(t,y,w=None,cor=ui.TEXTO,fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+34)
    def botao(r,t,acao,valor=None,ativo=True):
        ui.botao(jogo,r,t,ativo,(acao=='aba' and valor==jogo.rel_aba) or (acao=='mapa' and getattr(jogo,'mapa_religiao',False)),'religiao')
        if ativo: jogo.rel_acoes.append((r,acao,valor))
    txt('Religião e Fé',caixa.y+12,util-170,(245,235,190),jogo.fonte_grande)
    botao(pygame.Rect(caixa.right-164,caixa.y+12,108,30),'Fluxos (R)','mapa')
    botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    if altura<390 or largura<420:
        txt('Amplie a janela para administrar a religião.',caixa.y+62)
        return
    for i,(aba,nome) in enumerate([('fundar','Minha religião'),('difundir','Difusão'),('cidades','Cidades'),('mundo','Religiões')]):
        botao(pygame.Rect(x+i*(util//4),caixa.y+51,util//4-4,30),nome,'aba',aba)
    r=j.religiao_fundada
    conhecidas=cidades_conhecidas(jogo,j)
    ui.cartao(jogo,pygame.Rect(x-3,caixa.y+85,util+6,32),destaque)
    if r: religion_art.desenhar(jogo.tela,(x+14,caixa.y+101),10,religion.identidade(jogo,j.uid))
    else: jogo.assets.desenhar(jogo.tela,'recurso','fe',(x+4,caixa.y+91),19)
    ui.texto(jogo,f'Fé: {j.fe} | {r["nome"] if r else "Nenhuma religião fundada"}',x+29,caixa.y+92,util-35,jogo.fonte_negrito,destaque)
    registros=[]
    inicio=caixa.y+158
    passo=66
    if jogo.rel_aba=='fundar':
        if r:
            sagrada=jogo.cidade_por_id(r['cidade_sagrada'])
            ui.cartao(jogo,pygame.Rect(x,caixa.y+124,util,98),destaque)
            religion_art.desenhar(jogo.tela,(x+29,caixa.y+164),21,religion.identidade(jogo,j.uid),True)
            ui.texto(jogo,r['nome'],x+60,caixa.y+132,util-70,jogo.fonte_negrito)
            ui.texto(jogo,f'Crença: {r["crenca"]} | {religion.EMBLEMAS[r["crenca"]]}',x+60,caixa.y+153,util-70)
            ui.texto(jogo,CRENCAS[r['crenca']]['efeito']+'/turno',x+60,caixa.y+174,util-70,cor=ui.POSITIVO)
            ui.texto(jogo,f'Cidade sagrada: {sagrada.nome if sagrada else "—"} | Turno {r["turno"]}',x+60,caixa.y+195,util-70,cor=ui.SUAVE)
            n=sum(religion.predominante(c)==j.uid for c in conhecidas)
            m=sum(religion.predominante(c)==j.uid for c in j.cidades)
            txt(f'Predominante em {m}/{len(j.cidades)} cidades próprias; {n} cidades próprias ou visíveis.',caixa.y+232)
            txt('Cidades próximas e caravanas ativas espalham pressão. O bônus vale na cidade seguidora, mesmo estrangeira.',caixa.y+270)
            txt('Use Fluxos (R) no mapa e Cidades para consultar a pressão e suas fontes.',caixa.y+311)
            return
        cidade=jogo.cidade_por_id(jogo.rel_cidade) if jogo.rel_cidade else None
        if cidade in j.cidades:
            txt(f'{cidade.nome}: edite o nome e escolha a crença (40 Fé).',caixa.y+120)
            ui.cartao(jogo,pygame.Rect(x,caixa.y+146,util,32),destaque)
            ui.texto(jogo,(jogo.rel_nome or 'Digite um nome')+' |',x+9,caixa.y+154,util-108,jogo.fonte_negrito)
            botao(pygame.Rect(caixa.right-102,caixa.y+148,82,28),'Limpar','limpar')
            inicio=caixa.y+188
            for nome,dados in CRENCAS.items():
                ok,motivo=religion.verificar_fundacao(jogo,j,cidade,nome)
                if ok: ok,motivo=religion.verificar_nome(jogo,jogo.rel_nome)
                ident=dict(cor=j.cor,emblema=religion.EMBLEMAS[nome])
                registros.append((nome,dados['efeito']+'/turno' if ok else motivo,'fundar',nome,ok,ident))
        else:
            txt('Escolha uma cidade própria com Templo (40 Fé).',caixa.y+122)
            for c in j.cidades:
                ok,motivo=religion.verificar_fundacao(jogo,j,c,next(iter(CRENCAS)))
                registros.append((c.nome,'Disponível' if ok else motivo,'cidade',c.id,ok,None))
    elif jogo.rel_aba=='difundir':
        txt('20 Fé: +25 pressão própria e −10 das rivais; uma ação/turno.',caixa.y+122)
        if r:
            for c in conhecidas:
                origem=religion.origem_difusao(jogo,j,c)
                if origem is None: continue
                ok,motivo=religion.verificar_difusao(jogo,j,c)
                atual=c.pressao_religiosa.get(j.uid,0)
                futuro=religion.prever_difusao(j,c).get(j.uid,0)
                registros.append((c.nome,f'{origem.nome} → {c.nome} | {atual} → {futuro}/100' if ok else motivo,'difundir',c.id,ok,religion.identidade(jogo,religion.predominante(c))))
    elif jogo.rel_aba=='mundo':
        txt('Religiões conhecidas | Contagem de cidades próprias ou visíveis.',caixa.y+122)
        for uid,reg in religion.religioes(jogo).items():
            if not religion.conhecida(jogo,j,uid): continue
            n=sum(religion.predominante(c)==uid for c in conhecidas)
            sagrada=next((c.nome for c in conhecidas if c.id==reg['cidade_sagrada']), 'não visível')
            registros.append((reg['nome'],f'{reg["crenca"]} · {n} cidades · Sagrada: {sagrada}',None,None,False,religion.identidade(jogo,uid)))
    else:
        c=next((c for c in conhecidas if c.id==jogo.rel_detalhe),None)
        if c is not None:
            txt(f'{c.nome} | {religion.nome_religiao(jogo,religion.predominante(c))}',caixa.y+122,util-80)
            botao(pygame.Rect(caixa.right-96,caixa.y+120,78,26),'Voltar','voltar')
            txt('Pressão (0–100), não população. Predomínio: maior valor único ≥10.',caixa.y+150)
            inicio=caixa.y+185
            proj=religion.projecao(jogo,c) if c.dono_id==j.id else {uid:dict(atual=v,futuro=v) for uid,v in c.pressao_religiosa.items()}
            for uid,d in sorted(proj.items(),key=lambda kv:(-kv[1]['atual'],kv[0])):
                ident=religion.identidade(jogo,uid)
                if not ident: continue
                detalhe=f'{d["atual"]}/100'
                if c.dono_id==j.id:
                    if religion.estavel(jogo,c):
                        detalhe+=f' → {d["futuro"]}/100 | perto +{d["perto"]}, comércio +{d["comercio"]}, sagrada +{d["sagrada"]}, perda −{d["perda"]}'
                    else: detalhe+=' | difusão suspensa'
                    nomes={f.id:f.nome for f in conhecidas}
                    fontes=sorted({nomes[cid] for cid,tipo in d['fontes'] if cid in nomes and cid!=c.id})
                    if fontes: detalhe+=' | Fontes: '+', '.join(fontes)
                registros.append((ident['nome'],detalhe,'pressao',d['atual'],False,ident))
            passo=98
        else:
            txt('Clique em Detalhes para ver influências e previsão nas cidades próprias.',caixa.y+122)
            for c in conhecidas:
                uid=religion.predominante(c)
                p=max(c.pressao_religiosa.values(),default=0)
                sagradas=religion.sagradas(jogo,c)
                detalhe=f'{religion.nome_religiao(jogo,uid)} | maior pressão {p}/100'
                if sagradas: detalhe+=' | cidade sagrada'
                registros.append((c.nome,detalhe,'detalhe',c.id,True,religion.identidade(jogo,uid)))
    linhas=max(1,(caixa.bottom-66-inicio)//passo)
    ultima=max(0,(len(registros)-1)//linhas)
    jogo.rel_pagina=min(ultima,max(0,jogo.rel_pagina))
    y=inicio
    for nome,detalhe,acao,valor,ok,ident in registros[jogo.rel_pagina*linhas:(jogo.rel_pagina+1)*linhas]:
        ui.cartao(jogo,pygame.Rect(x-3,y-3,util+6,passo-5),destaque if ok else None)
        desloc=30 if ident else 0
        if ident: religion_art.desenhar(jogo.tela,(x+15,y+16),11,ident)
        w=util-108 if acao and acao!='pressao' else util
        ui.texto(jogo,nome,x+6+desloc,y+2,w-12-desloc,jogo.fonte_negrito)
        jogo.desenhar_texto_quebrado(detalhe,jogo.fonte_pequena,ui.POSITIVO if ok else ui.SUAVE,x+6+desloc,y+23,w-12-desloc,0,y+(76 if acao=='pressao' else 59))
        if acao=='pressao':
            ui.barra(jogo,pygame.Rect(x+6,y+78,util-12,7),valor,100,ident['cor'])
        elif acao:
            botao(pygame.Rect(caixa.right-112,y+8,94,30),{'fundar':'Fundar','cidade':'Escolher','difundir':'Difundir','detalhe':'Detalhes'}[acao],acao,valor,ok)
        y+=passo
    if not registros: txt('Nenhuma influência ou opção disponível nesta aba.',y)
    by=caixa.bottom-62
    botao(pygame.Rect(x,by,42,25),'<','pagina',-1,jogo.rel_pagina>0)
    botao(pygame.Rect(caixa.right-60,by,42,25),'>','pagina',1,jogo.rel_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.rel_pagina+1}/{ultima+1}',True,ui.TEXTO)
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+12)))
    txt(jogo.rel_msg,caixa.bottom-30,cor=(245,210,150))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN:
        if e.key==pygame.K_ESCAPE:
            if jogo.rel_cidade or jogo.rel_detalhe:
                jogo.rel_cidade=None; jogo.rel_detalhe=None; jogo.rel_pagina=0
            else: jogo.modal=None
        elif jogo.rel_aba=='fundar' and jogo.rel_cidade:
            if e.key==pygame.K_BACKSPACE: jogo.rel_nome=jogo.rel_nome[:-1]
            elif e.key==pygame.K_a and getattr(e,'mod',0)&pygame.KMOD_CTRL: jogo.rel_nome=''
            elif getattr(e,'unicode','') and e.unicode.isprintable() and len(jogo.rel_nome)+len(e.unicode)<=religion.MAX_NOME:
                jogo.rel_nome+=e.unicode
        return
    if e.type==pygame.MOUSEWHEEL:
        jogo.rel_pagina=max(0,jogo.rel_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.rel_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='mapa':
            jogo.mapa_religiao=not getattr(jogo,'mapa_religiao',False); jogo.modal=None
            if jogo.mapa_religiao: jogo.mapa_cultura=False
        elif acao=='aba':
            jogo.rel_aba=valor; jogo.rel_pagina=0; jogo.rel_cidade=None; jogo.rel_detalhe=None; jogo.rel_msg=''
        elif acao=='limpar': jogo.rel_nome=''
        elif acao=='pagina': jogo.rel_pagina=max(0,jogo.rel_pagina+valor)
        elif acao=='cidade':
            jogo.rel_cidade=valor; jogo.rel_pagina=0
            jogo.rel_nome=religion.nome_padrao(jogo,jogo.jogador_humano,jogo.cidade_por_id(valor))
        elif acao=='detalhe':
            jogo.rel_detalhe=valor; jogo.rel_pagina=0
        elif acao=='voltar': jogo.rel_detalhe=None; jogo.rel_pagina=0
        elif acao=='fundar':
            ok,jogo.rel_msg=religion.fundar(jogo,jogo.jogador_humano,jogo.cidade_por_id(jogo.rel_cidade),valor,jogo.rel_nome)
            if ok: jogo.rel_cidade=None; jogo.rel_pagina=0
        elif acao=='difundir':
            _,jogo.rel_msg=religion.difundir(jogo,jogo.jogador_humano,jogo.cidade_por_id(valor))
        return
