"""Classificação durante a partida e resultado final."""
import pygame
import victory
import activities_ui


def abrir(jogo):
    jogo.ranking_pagina=0
    jogo.ranking_foco=jogo.jogador_humano.uid
    jogo.ranking_acoes=[]
    jogo.ranking_msg=''


def desenhar(jogo):
    final=jogo.resultado_partida
    linhas=final['classificacao'] if final else victory.classificacao(jogo)
    largura=min(940,jogo.largura_tela-30)
    altura=min(660,jogo.altura_tela-30)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(jogo.tela,(48,52,59),caixa,border_radius=10)
    x=caixa.x+18; util=largura-36
    jogo.ranking_acoes=[]
    def txt(t,y,w=None,cor=(225,225,225),fonte=None):
        jogo.desenhar_texto_quebrado(t,fonte or jogo.fonte_pequena,cor,x,y,util if w is None else w,0,y+36)
    def botao(r,t,acao,valor=None,ativo=True):
        jogo.botao(r,t,ativo)
        if ativo: jogo.ranking_acoes.append((r,acao,valor))
    titulo='Classificação das civilizações'
    if final:
        titulo='Vitória compartilhada!' if final['vitoria'] and len(final['vencedores'])>1 else ('Vitória!' if final['vitoria'] else 'Derrota')
    txt(titulo,caixa.y+12,util-45,(245,235,190),jogo.fonte_grande)
    if not final:
        botao(pygame.Rect(caixa.right-45,caixa.y+12,30,30),'X','fechar')
    if final:
        motivo={'eliminacao':'Civilização sem cidades nem colonos.',
                'dominio':'Última civilização viável.',
                'pontuacao':'Limite de turnos atingido.'}[final['motivo']]
        txt(f'{motivo} | Turno {final["turno"]}',caixa.y+50)
        vencedores=[l['nome'] for l in linhas if l['uid'] in final['vencedores']]
        txt('Vencedor(es): '+(', '.join(vencedores) if vencedores else 'indefinido(s)'),caixa.y+79,cor=(180,225,190))
    else:
        limite=victory.limite(jogo)
        txt(f'Turno {jogo.turno} / {limite}' if limite else f'Turno {jogo.turno} | Sem limite de turnos',caixa.y+50)
        txt('Vitória por pontuação no prazo ou por eliminação dos rivais.',caixa.y+79)
    rodape=caixa.bottom-48
    if final:
        for i,(nome,acao) in enumerate([('Salvar resultado','salvar'),('Diário','diario'),('Nova partida','novo'),('Sair','sair')]):
            botao(pygame.Rect(x+i*(util//4),rodape,util//4-4,31),nome,acao)
    else:
        botao(pygame.Rect(x,rodape,110,31),'Fechar','fechar')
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


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if not jogo.resultado_partida: jogo.modal=None
        return None
    if e.type==pygame.MOUSEWHEEL:
        jogo.ranking_pagina=max(0,jogo.ranking_pagina-e.y)
        return None
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return None
    for rect,acao,valor in jogo.ranking_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar' and not jogo.resultado_partida: jogo.modal=None
        elif acao=='pagina': jogo.ranking_pagina=max(0,jogo.ranking_pagina+valor)
        elif acao=='foco': jogo.ranking_foco=valor
        elif acao=='diario': activities_ui.abrir(jogo,'cronicas')
        elif acao=='salvar':
            jogo.ranking_msg='Resultado salvo.' if jogo.salvar_partida() else 'Falha ao salvar.'
        elif acao in ('novo','sair') and jogo.resultado_partida: return acao
        return None
    return None
