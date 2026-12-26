"""Status Geral e Militar: indicadores, listas e atalhos, sem alterar regras."""
import pygame
import panel_ui as ui
import movement
import unit_view
import combat
import city_management_ui
import city_view
import city_art

RECURSOS_STATUS={'alimento':'Alimento','producao':'Produção','ouro':'Ouro',
                 'ciencia':'Ciência','fe':'Fé','lealdade':'Lealdade'}

def origem_recurso(jogo,jogador,recurso):
    """Resumo verificável da origem local e dos ajustes globais do indicador."""
    partes=[]
    for cidade in jogador.cidades:
        valor=jogo.rendimentos_cidade(cidade).get(recurso,0)
        partes.append(f'{cidade.nome}: {valor:+d}/t')
    if recurso=='ouro':
        from economy import custo_administrativo, custo_infraestrutura_ociosa
        admin=custo_administrativo(jogador)
        ociosa=custo_infraestrutura_ociosa(jogador)
        partes.append(f'Manutenção: -{jogo.custo_manutencao_jogador(jogador)-admin-ociosa}/t')
        if ociosa: partes.append(f'Infraestrutura ociosa: -{ociosa}/t')
        if admin: partes.append(f'Administração territorial: -{admin}/t')
        partes.append('Rotas e acordos já integram a taxa líquida quando ativos')
    return f'{RECURSOS_STATUS.get(recurso,recurso)} — '+(' • '.join(partes) if partes else 'nenhuma cidade')


def abrir(jogo,tema):
    jogo.modal='status_geral' if tema=='status' else 'militar'
    jogo.menu_aberto=None
    jogo.dash_aba='resumo' if tema=='status' else 'todas'
    jogo.dash_pagina=0
    jogo.dash_acoes=[]
    jogo.dash_dicas=[]


def filtro_unidades(j,aba):
    return [u for u in j.unidades if
            aba=='todas' or (aba=='livres' and movement.disponivel(u)) or
            (aba=='feridas' and u.vida<u.vida_max) or (aba=='rotas' and bool(u.rota))]


def estado_unidade(u):
    return unit_view.rotulo_estado(u)


def desenhar(jogo,tema):
    j=jogo.jogador_humano
    w=min(1040,jogo.largura_tela-30); h=min(700,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    cor=ui.painel(jogo,r,tema)
    jogo.dash_acoes=[]
    jogo.dash_dicas=[]
    x=r.x+18; util=w-36
    def txt(t,y,fonte=None,cor=ui.TEXTO): ui.texto(jogo,t,x,y,util,fonte,cor)
    def botao(rect,t,acao,valor=None,ativo=True,destaque=False):
        ui.botao(jogo,rect,t,ativo,destaque,tema)
        if ativo: jogo.dash_acoes.append((rect,acao,valor))
    def cards(itens,y,colunas):
        for rect,item in zip(ui.grade(pygame.Rect(x,y,util,0),len(itens),colunas,78),itens):
            rotulo,valor,detalhe,icone=item[:4]
            ui.indicador(jogo,rect,rotulo,valor,detalhe,icone,tema)
            if len(item)>4 and item[4]: jogo.dash_dicas.append((rect,item[4]))
        return y+((len(itens)+colunas-1)//colunas)*86
    def dica_hover():
        pos=pygame.mouse.get_pos()
        for rect,texto in jogo.dash_dicas:
            if not rect.collidepoint(pos): continue
            caixa=pygame.Rect(x,r.bottom-92,util,44)
            ui.cartao(jogo,caixa,cor)
            jogo.desenhar_texto_quebrado(texto,jogo.fonte_pequena,ui.TEXTO,caixa.x+9,caixa.y+6,caixa.width-18,2,caixa.bottom-4)
            break
    def paginar(total,cap):
        jogo.dash_pagina,ultima,faixa=ui.pagina(total,cap,jogo.dash_pagina)
        y=r.bottom-42
        botao(pygame.Rect(x,y,44,28),'<','pagina',-1,jogo.dash_pagina>0)
        botao(pygame.Rect(r.right-62,y,44,28),'>','pagina',1,jogo.dash_pagina<ultima)
        s=jogo.fonte_pequena.render(f'{jogo.dash_pagina+1}/{ultima+1}',True,ui.SUAVE)
        jogo.tela.blit(s,s.get_rect(center=(r.centerx,y+14)))
        return faixa
    ui.texto(jogo,'Status Geral' if tema=='status' else 'Comando militar',x,r.y+12,util-46,jogo.fonte_grande,cor)
    botao(pygame.Rect(r.right-45,r.y+10,30,30),'X','fechar')
    if w<480 or h<430:
        txt('Amplie a janela para consultar este painel.',r.y+65)
        return
    abas=[('resumo','Visão geral'),('cidades','Cidades'),('bonus','Bônus e efeitos'),('unidades','Unidades')] if tema=='status' else [('todas','Todas'),('livres','Disponíveis'),('feridas','Feridas'),('rotas','Em rota')]
    for i,(aba,nome) in enumerate(abas):
        aw=util//len(abas)
        botao(pygame.Rect(x+i*aw,r.y+59,aw-4,30),nome,'aba',aba,destaque=jogo.dash_aba==aba)
    y=r.y+101
    if tema=='status':
        cap=jogo.capital_jogador(j)
        txt(f'{j.civilizacao} • {j.lider_nome or "—"} | {j.era} | Turno {jogo.turno} — {jogo.calendario.texto}',y,jogo.fonte_negrito)
        y+=25
        if jogo.dash_aba=='resumo':
            estoque=jogo.totais_civilizacao(j); taxa=jogo.taxas_civilizacao(j)
            itens=[('Cidades',str(len(j.cidades)),f'Capital: {cap.nome if cap else "—"}',None),
                   ('População',str(sum(c.populacao for c in j.cidades)),f'{len(j.unidades)} unidade(s)',None),
                   ('Alimento',str(estoque['alimento']),f'{taxa["alimento"]:+d}/turno','alimento',origem_recurso(jogo,j,'alimento')),
                   ('Produção',f'{taxa["producao"]:+d}/t','Capacidade, não estoque','producao',origem_recurso(jogo,j,'producao')),
                   ('Ouro',str(estoque['ouro']),f'{taxa["ouro"]:+d}/t líquido','ouro',origem_recurso(jogo,j,'ouro')),
                   ('Ciência',str(estoque['ciencia']),f'{taxa["ciencia"]:+d}/turno','ciencia',origem_recurso(jogo,j,'ciencia')),
                   ('Fé',str(estoque['fe']),f'{taxa["fe"]:+d}/turno','fe',origem_recurso(jogo,j,'fe')),
                   ('Lealdade',str(estoque['lealdade']),f'{taxa["lealdade"]:+d}/turno','lealdade',origem_recurso(jogo,j,'lealdade')),
                   ('Felicidade',f'{jogo.felicidade_media(j):.1f}','Média local','felicidade','Média das cidades: '+ ' • '.join(f'{c.nome}: {c.felicidade}' for c in j.cidades))]
            colunas=3 if w<760 else 5
            # Paginação dos cartões também em janelas menores.
            capcards=max(colunas,((r.bottom-86-y)//86)*colunas)
            faixa=paginar(len(itens),capcards)
            y=cards(itens[faixa],y,colunas)
            if y+40<r.bottom-48:
                txt(f'Pesquisa: {j.tecnologia_em_pesquisa or "nenhuma"} | Investido: {j.ciencia_investida} | Manutenção: {jogo.custo_manutencao_jogador(j)}/t',y,cor=ui.SUAVE)
                txt(f'Governo: {j.governo} | Seed: {jogo.mundo.seed}',y+20,cor=ui.SUAVE)
            dica_hover()
            return
        if jogo.dash_aba=='unidades':
            from collections import Counter
            lista=sorted(Counter(u.tipo for u in j.unidades).items())
            for tipo,qtd in lista[paginar(len(lista),max(1,(r.bottom-54-y)//52))]:
                rect=pygame.Rect(x,y,util,46); ui.cartao(jogo,rect,cor)
                jogo.assets.desenhar(jogo.tela,'unidade',tipo,(x+10,y+5),35)
                ui.texto(jogo,f'{tipo} — {qtd}',x+55,y+13,util-170,jogo.fonte_negrito)
                botao(pygame.Rect(r.right-122,y+8,92,30),'Militar','militar')
                y+=52
            if not lista: txt('Nenhuma unidade.',y)
            return
        if jogo.dash_aba=='cidades':
            lista=j.cidades
            for c in lista[paginar(len(lista),max(1,(r.bottom-54-y)//116))]:
                rect=pygame.Rect(x,y,util,108); ui.cartao(jogo,rect,ui.ALERTA if c.em_revolta or c.ocupada(jogo.turno) else cor)
                jogo.tela.blit(city_art.sprite(city_view.miniatura(c,j),42),(x+8,y+7))
                ui.texto(jogo,c.nome+(' • Capital' if c.capital else ''),x+58,y+7,util-170,jogo.fonte_negrito)
                rend=jogo.rendimentos_cidade(c)
                ui.texto(jogo,f'Pop {c.populacao} | Resistência {c.resistencia}/{c.resistencia_max} | Felicidade {c.felicidade} | Lealdade {c.lealdade}',x+58,y+26,util-170,cor=ui.SUAVE)
                ui.texto(jogo,'Produção: '+(c.producao_nome or 'nenhuma')+(' | Revolta' if c.em_revolta else ' | Ocupada' if c.ocupada(jogo.turno) else ''),x+58,y+44,util-170)
                ui.texto(jogo,' · '.join(f'{n} {rend[k]:+d}' for k,n in [('alimento','Alim'),('producao','Prod'),('ouro','Ouro'),('ciencia','Ciên'),('fe','Fé')]),x+58,y+63,util-170,cor=ui.SUAVE)
                botao(pygame.Rect(r.right-112,y+12,82,27),'Abrir','cidade',c.id)
                botao(pygame.Rect(r.right-112,y+43,82,27),f'Fila ({len(c.fila_producao)})','fila_cidade',c.id)
                ui.texto(jogo,('Suspensa' if c.fila_suspensa else 'Gov. ativo' if c.governador else 'Manual'),r.right-112,y+79,82,cor=ui.SUAVE)
                ligacao='Capital' if c.capital else 'Conectada à capital' if jogo.cidade_conectada_capital(c) else 'Sem ligação viária'
                ui.texto(jogo,f'{c.id} | {ligacao} | Bacia: {jogo.mundo.cidade_na_bacia(c) or "—"}',x+58,y+82,util-170,cor=ui.SUAVE)
                y+=116
            if not lista: txt('Nenhuma cidade fundada.',y)
        else:
            lista=jogo.linhas_bonus_status(j) or ['Nenhum bônus ativo.']
            for linha in lista[paginar(len(lista),max(1,(r.bottom-54-y)//64))]:
                rect=pygame.Rect(x,y,util,57); ui.cartao(jogo,rect,cor)
                jogo.desenhar_texto_quebrado(linha,jogo.fonte_pequena,ui.TEXTO,x+12,y+8,util-24,2,y+53)
                y+=64
    else:
        unidades=j.unidades
        itens=[('Unidades',str(len(unidades)),'Inclui transportadas',None),
               ('Disponíveis',str(sum(movement.disponivel(u) for u in unidades)),'Aguardando ordens',None),
               ('Feridas',str(sum(u.vida<u.vida_max for u in unidades)),'PV abaixo do máximo',None),
               ('Em rota',str(sum(bool(u.rota) for u in unidades)),'Ordem persistente',None)]
        if w>=650 and h>=500:
            y=cards(itens,y,4)
        else:
            txt(' | '.join(f'{a}: {b}' for a,b,_,_ in itens),y,cor=ui.SUAVE); y+=27
        lista=filtro_unidades(j,jogo.dash_aba)
        for u in lista[paginar(len(lista),max(1,(r.bottom-54-y)//80))]:
            rect=pygame.Rect(x,y,util,73); ui.cartao(jogo,rect,ui.ALERTA if u.vida<u.vida_max else cor)
            jogo.assets.desenhar(jogo.tela,'unidade',u.tipo,(x+10,y+12),40)
            ui.texto(jogo,f'{u.tipo} • {u.id}',x+58,y+6,util-165,jogo.fonte_negrito)
            ui.texto(jogo,f'({u.x}, {u.y}) | {estado_unidade(u)} | Mov {u.movimento:g}/{u.movimento_max}',x+58,y+24,util-165,cor=ui.SUAVE)
            ui.barra(jogo,pygame.Rect(x+58,y+46,max(20,min(160,util-250)),7),u.vida,u.vida_max,ui.POSITIVO if u.vida>u.vida_max/2 else ui.ALERTA)
            ui.texto(jogo,f'{u.vida}/{u.vida_max} PV | F {u.forca} / D {u.defesa}',x+58+max(20,min(160,util-250))+7,y+41,util-260,cor=ui.SUAVE)
            botao(pygame.Rect(r.right-112,y+12,82,30),'Localizar','unidade',u.id,not u.esta_embarcada)
            y+=80
        if not lista: txt('Nenhuma unidade neste filtro.',y)


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: jogo.modal=None; return
    if e.type==pygame.MOUSEWHEEL: jogo.dash_pagina=max(0,jogo.dash_pagina-e.y); return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.dash_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='aba': jogo.dash_aba=valor; jogo.dash_pagina=0
        elif acao=='pagina': jogo.dash_pagina=max(0,jogo.dash_pagina+valor)
        elif acao=='militar': abrir(jogo,'militar')
        elif acao in ('cidade','fila_cidade'):
            c=jogo.cidade_por_id(valor)
            if c in jogo.jogador_humano.cidades:
                jogo.centralizar_camera(c.x,c.y); jogo.abrir_cidade(c)
                if acao=='fila_cidade': city_management_ui.abrir(jogo)
        elif acao=='unidade':
            u=jogo.unidade_por_id(valor)
            if u in jogo.jogador_humano.unidades and not u.esta_embarcada:
                jogo.modal=None; jogo.selecionar_unidade(u); jogo.centralizar_camera(u.x,u.y)
        return
