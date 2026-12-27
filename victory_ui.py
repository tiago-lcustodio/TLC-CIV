"""Classificação durante a partida e resultado final."""
import pygame
import presentation
import victory
import victory_paths
import activities_ui


def _emblema(jogo,centro,vitoria):
    """Figura final vetorial: louros e sol na vitória; estandarte partido na derrota."""
    x,y=centro
    if vitoria:
        pygame.draw.circle(jogo.tela,(91,66,34),(x,y),35)
        pygame.draw.circle(jogo.tela,(224,181,75),(x,y),29,4)
        for lado in (-1,1):
            pontos=[]
            for i in range(6):
                px=x+lado*(42+i*4); py=y+28-i*11; pontos.append((px,py))
                pygame.draw.ellipse(jogo.tela,(91,145,79),(px-8 if lado<0 else px,py-6,12,7))
            if len(pontos)>1:pygame.draw.lines(jogo.tela,(159,184,91),False,pontos,3)
        pygame.draw.polygon(jogo.tela,(241,207,103),[(x-20,y+7),(x-25,y-8),(x-10,y),(x,y-16),(x+10,y),(x+25,y-8),(x+20,y+7)])
    else:
        pygame.draw.circle(jogo.tela,(69,55,57),(x,y),37)
        pygame.draw.line(jogo.tela,(184,177,160),(x-18,y-34),(x+5,y+35),5)
        pygame.draw.polygon(jogo.tela,(135,58,54),[(x-15,y-29),(x+28,y-17),(x+2,y+4)],0)
        pygame.draw.line(jogo.tela,(226,176,84),(x-28,y+31),(x+30,y-30),4)
        pygame.draw.line(jogo.tela,(226,176,84),(x-30,y-28),(x+27,y+33),4)


def abrir(jogo):
    jogo.ranking_pagina=0
    jogo.ranking_foco=jogo.jogador_humano.uid
    jogo.ranking_acoes=[]
    jogo.ranking_msg=''
    jogo.ranking_caminhos=False
    jogo.ranking_caminho_pagina=0


def desenhar(jogo):
    final=jogo.resultado_partida
    linhas=final['classificacao'] if final else victory.classificacao(jogo)
    largura=min(940,jogo.largura_tela-30)
    altura=min(660,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(jogo.tela,(35,43,53),caixa,border_radius=10)
    if final and largura>300:
        banner=pygame.Rect(caixa.x+2,caixa.y+2,caixa.width-4,105)
        jogo.tela.blit(presentation.panorama(banner.size,'vitoria' if final['vitoria'] else 'derrota'),banner)
        sombra=pygame.Surface(banner.size,pygame.SRCALPHA);sombra.fill((12,18,27,155));jogo.tela.blit(sombra,banner)
    pygame.draw.rect(jogo.tela,(103,121,135),caixa,1,border_radius=10)
    x=caixa.x+18; util=largura-36
    jogo.ranking_acoes=[]
    def txt(t,y,w=None,cor=(225,225,225),fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+36)
    def botao(r,t,acao,valor=None,ativo=True):
        jogo.botao(r,t,ativo)
        if ativo: jogo.ranking_acoes.append((r,acao,valor))
    if not final and getattr(jogo,'ranking_caminhos',False):
        desenhar_caminhos(jogo,caixa,botao)
        return
    titulo='Classificação das civilizações'
    if final:
        titulo='Vitória compartilhada!' if final['vitoria'] and len(final['vencedores'])>1 else ('Vitória!' if final['vitoria'] else 'Derrota')
    txt(titulo,caixa.y+12,util-140,(245,235,190),jogo.fonte_grande)
    if final:_emblema(jogo,(caixa.right-74,caixa.y+65),final['vitoria'])
    if not final:
        botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    if final:
        motivo={'eliminacao':'Civilização sem cidades nem colonos.',
                'dominio':'Última civilização viável.',
                'pontuacao':'Limite de turnos atingido.',
                'objetivos':'Múltiplos caminhos concluídos.',
                **{k:'Vitória '+v.lower()+' — objetivo sustentado.' for k,v in victory_paths.ROTULOS.items()}}[final['motivo']]
        txt(f'{motivo} | Turno {final["turno"]}',caixa.y+50)
        vencedores=[l['nome'] for l in linhas if l['uid'] in final['vencedores']]
        txt('Vencedor(es): '+(', '.join(vencedores) if vencedores else 'indefinido(s)'),caixa.y+79,cor=(180,225,190))
    else:
        limite=victory.limite(jogo)
        txt(f'Turno {jogo.turno} / {limite}' if limite else f'Turno {jogo.turno} | Sem limite de turnos',caixa.y+50)
        txt('Vitórias estratégicas, domínio ou pontos no prazo.' if victory_paths.habilitadas(jogo) else 'Vitória por pontuação no prazo ou por eliminação dos rivais.',caixa.y+79)
    rodape=caixa.bottom-48
    if final:
        for i,(nome,acao) in enumerate([('Salvar resultado','salvar'),('Diário','diario'),('Nova partida','novo'),('Sair','sair')]):
            botao(pygame.Rect(x+i*(util//4),rodape,util//4-4,31),nome,acao)
    else:
        botao(pygame.Rect(x,rodape,110,31),'Fechar','fechar')
        if victory_paths.habilitadas(jogo): botao(pygame.Rect(x+120,rodape,180,31),'Caminhos de vitória','caminhos')
    if altura<400 or largura<400:
        txt('Amplie a janela para consultar a classificação.',caixa.y+120)
        return
    # A seleção mostra componentes sem expor posição de cidades ou tropas.
    linhas_pagina=max(1,min(4,(altura-365)//42))
    ultima=max(0,(len(linhas)-1)//linhas_pagina)
    jogo.ranking_pagina=min(ultima,max(0,jogo.ranking_pagina))
    y=caixa.y+115
    maxp=max(1,max((l['pontos'] for l in linhas),default=1))
    for l in linhas[jogo.ranking_pagina*linhas_pagina:(jogo.ranking_pagina+1)*linhas_pagina]:
        nome=l['nome']
        pos=f"{l['posicao']}º" if l['ativa'] else 'Eliminada'
        txt(f'{pos}  {nome} — {l["pontos"]} pts',y,util-100,fonte=jogo.fonte_negrito)
        pygame.draw.rect(jogo.tela,(64,67,73),(x,y+21,max(1,util-112),7),border_radius=3)
        if l['pontos']:
            pygame.draw.rect(jogo.tela,(114,160,193),(x,y+21,max(1,int((util-112)*l['pontos']/maxp)),7),border_radius=3)
        botao(pygame.Rect(caixa.right-100,y,82,29),'Detalhes','foco',l['uid'])
        y+=42
    botao(pygame.Rect(x,y,42,25),'<','pagina',-1,jogo.ranking_pagina>0)
    botao(pygame.Rect(caixa.right-60,y,42,25),'>','pagina',1,jogo.ranking_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.ranking_pagina+1}/{ultima+1}',True,(225,225,225))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,y+12)))
    y+=32
    foco=next((l for l in linhas if l['uid']==jogo.ranking_foco),None)
    if foco:
        txt('Composição — '+foco['nome'],y,fonte=jogo.fonte_negrito)
        y+=23
        itens=list(victory.ROTULOS.items())
        colw=util//2
        for i,(k,rotulo) in enumerate(itens):
            yy=y+(i//2)*19
            if yy+18>rodape-22: break
            label=f'{rotulo}: {foco["componentes"].get(k,0)} pts'
            if k=='rotas' and 'rotas_ativas' in foco:
                label=f'Rotas: {foco["rotas_ativas"]} ({foco["componentes"].get(k,0)} pts)'
            surf=jogo.fonte_pequena.render(label,True,(220,225,220))
            jogo.tela.blit(surf,(x+(i%2)*colw,yy))
    if jogo.ranking_msg:
        txt(jogo.ranking_msg,rodape-22,cor=(245,210,150))


def desenhar_caminhos(jogo,caixa,botao):
    x=caixa.x+18; util=caixa.width-36
    def txt(t,y,fonte=None,cor=(225,225,225)):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util,0,y+38)
    txt('Caminhos de vitória',caixa.y+14,jogo.fonte_grande,(245,235,190))
    dados=list(victory_paths.objetivos(jogo,jogo.jogador_humano).items())
    if not dados:
        txt('Modo clássico: domínio ou pontuação.',caixa.y+65)
    else:
        i=min(len(dados)-1,max(0,jogo.ranking_caminho_pagina)); jogo.ranking_caminho_pagina=i
        k,d=dados[i]
        txt(f'{victory_paths.ROTULOS[k]} — {d["sequencia"]}/{victory_paths.DURACAO} turnos consecutivos',caixa.y+59,jogo.fonte_negrito)
        txt('Todos os requisitos devem permanecer cumpridos em cada fechamento.',caixa.y+85)
        y=caixa.y+122
        for c in d['criterios']:
            txt(f'{"✓" if c["ok"] else "○"} {c["nome"]}: {c["atual"]}/{c["meta"]}',y,cor=(165,224,177) if c['ok'] else (224,200,150))
            y+=26
        botao(pygame.Rect(x,caixa.bottom-90,48,28),'‹','pagina_caminho',-1,i>0)
        botao(pygame.Rect(caixa.right-66,caixa.bottom-90,48,28),'›','pagina_caminho',1,i<len(dados)-1)
        txt(f'{i+1}/{len(dados)}',caixa.bottom-84)
    botao(pygame.Rect(x,caixa.bottom-45,160,30),'Voltar à classificação','voltar_caminhos')


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if getattr(jogo,'ranking_caminhos',False): jogo.ranking_caminhos=False
        elif not jogo.resultado_partida: jogo.modal=None
        return None
    if e.type==pygame.MOUSEWHEEL:
        jogo.ranking_pagina=max(0,jogo.ranking_pagina-e.y)
        return None
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return None
    for rect,acao,valor in jogo.ranking_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar' and not jogo.resultado_partida: jogo.modal=None
        elif acao=='caminhos': jogo.ranking_caminhos=True
        elif acao=='voltar_caminhos': jogo.ranking_caminhos=False
        elif acao=='pagina_caminho': jogo.ranking_caminho_pagina=max(0,jogo.ranking_caminho_pagina+valor)
        elif acao=='pagina': jogo.ranking_pagina=max(0,jogo.ranking_pagina+valor)
        elif acao=='foco': jogo.ranking_foco=valor
        elif acao=='diario': activities_ui.abrir(jogo,'cronicas')
        elif acao=='salvar':
            jogo.ranking_msg='Resultado salvo.' if jogo.salvar_partida() else 'Falha ao salvar.'
        elif acao in ('novo','sair') and jogo.resultado_partida: return acao
        return None
    return None
