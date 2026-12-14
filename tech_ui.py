"""Painel provisório de pesquisa; a árvore gráfica virá na v0.25."""
import pygame
from data import TECNOLOGIAS
from requirements import MotorRequisitos
import research


def abrir(jogo):
    jogo.tech_pagina = 0
    jogo.tech_mensagem = ''
    jogo.tech_acoes = []


def desenhar(jogo):
    j = jogo.jogador_humano
    taxa = jogo.taxas_civilizacao(j)['ciencia']
    largura = min(800, jogo.largura_tela - 30)
    altura = min(610, jogo.altura_tela - 30)
    caixa = pygame.Rect((jogo.largura_tela-largura)//2, (jogo.altura_tela-altura)//2, largura, altura)
    pygame.draw.rect(jogo.tela, (48,52,59), caixa, border_radius=10)
    pygame.draw.rect(jogo.tela, j.cor, caixa, 2, border_radius=10)
    x = caixa.x + 18
    limite = caixa.bottom - 64
    jogo.desenhar_texto_quebrado('Tecnologia — Pesquisa', jogo.fonte_grande, (245,235,190), x, caixa.y+15, largura-36, 1, caixa.y+45)
    jogo.desenhar_texto_quebrado(f'Era {j.era} | Ciência livre: {j.ciencia} | +{taxa}/turno', jogo.fonte, (225,225,225), x, caixa.y+50, largura-36, 1, caixa.y+75)
    atual = j.pesquisa_atual
    dados = TECNOLOGIAS.get(atual, {})
    texto = f'Em pesquisa: {atual} ({j.progresso_pesquisa}/{dados.get("custo_ciencia", "?")})' if atual else 'Nenhuma pesquisa selecionada. A ciência permanece em estoque.'
    jogo.desenhar_texto_quebrado(texto, jogo.fonte_pequena, (200,220,240), x, caixa.y+78, largura-36, 1, caixa.y+108)

    nomes = list(TECNOLOGIAS)
    por_pagina = max(1, (altura-194)//62)
    ultima = max(0, (len(nomes)-1)//por_pagina)
    jogo.tech_pagina = min(ultima, max(0, getattr(jogo, 'tech_pagina', 0)))
    inicio = jogo.tech_pagina * por_pagina
    jogo.tech_acoes = []
    y = caixa.y + 112
    for nome in nomes[inicio:inicio+por_pagina]:
        dados = TECNOLOGIAS[nome]
        ok, motivo = research.verificar_pesquisa(j, nome, jogo)
        concluida = nome in j.tecnologias
        selecionada = nome == atual
        estado = 'Concluída' if concluida else ('Em pesquisa' if selecionada else ('Disponível' if ok else 'Bloqueada'))
        rect = pygame.Rect(x, y, largura-36, 58)
        pygame.draw.rect(jogo.tela, (57,64,73) if ok else (43,47,53), rect, border_radius=5)
        if selecionada:
            pygame.draw.rect(jogo.tela, (120,180,235), rect, 2, border_radius=5)
        info = f'{nome} | {dados["era"]} | {dados["custo_ciencia"]} ciência'
        jogo.desenhar_texto_quebrado(info, jogo.fonte_negrito, (230,230,230), x+8, y+4, largura-52, 0, y+23)
        desbloqueios = sorted(n for _, n in MotorRequisitos.desbloqueios_da_fonte(dados) if n)
        efeitos = [f'{m.get("atributo", "")} {m.get("valor", 0):+g}' for m in dados.get('modificadores', [])]
        if ok:
            eta = research.estimativa(j, nome, taxa)
            detalhe = estado + (' | ~'+str(eta)+' turno(s)' if eta is not None else ' | Sem ciência por turno')
        else:
            detalhe = estado + ('' if concluida else ' | '+motivo)
        jogo.desenhar_texto_quebrado(detalhe, jogo.fonte_pequena, (170,220,180) if concluida or ok else (200,185,165), x+8, y+23, largura-52, 0, y+41)
        efeitos_txt = ', '.join(desbloqueios+efeitos)
        if efeitos_txt:
            jogo.desenhar_texto_quebrado('Efeito: '+efeitos_txt, jogo.fonte_mini, (205,210,220), x+8, y+41, largura-52, 0, y+57)
        jogo.tech_acoes.append((rect, 'selecionar', nome))
        y += 62

    mensagem = getattr(jogo, 'tech_mensagem', '')
    jogo.desenhar_texto_quebrado(mensagem, jogo.fonte_pequena, (245,210,150), x, limite-2, largura-36, 0, caixa.bottom-37)
    by = caixa.bottom-35
    for bx, bw, label, acao, valor, ativo in [
        (x, 66, '<', 'pagina', -1, jogo.tech_pagina>0),
        (x+72, 66, '>', 'pagina', 1, jogo.tech_pagina<ultima),
        (caixa.centerx-55, 110, 'Pausar', 'selecionar', None, atual is not None),
        (caixa.right-105, 87, 'Fechar', 'fechar', None, True),
    ]:
        rect=pygame.Rect(bx,by,bw,27)
        jogo.botao(rect,label,ativo)
        if ativo:
            jogo.tech_acoes.append((rect,acao,valor))


def tratar_evento(jogo, evento):
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        jogo.modal = None
        return
    if evento.type == pygame.MOUSEWHEEL:
        jogo.tech_pagina = max(0, jogo.tech_pagina - evento.y)
        return
    if evento.type != pygame.MOUSEBUTTONDOWN or evento.button != 1:
        return
    for rect, acao, valor in getattr(jogo, 'tech_acoes', []):
        if not rect.collidepoint(evento.pos):
            continue
        if acao == 'fechar':
            jogo.modal = None
        elif acao == 'pagina':
            jogo.tech_pagina = max(0, jogo.tech_pagina + valor)
        else:
            ok, motivo = research.selecionar(jogo.jogador_humano, valor, jogo)
            jogo.tech_mensagem = ('Pesquisa selecionada: '+valor if valor else 'Pesquisa pausada; ciência devolvida ao estoque.') if ok else motivo
        break
