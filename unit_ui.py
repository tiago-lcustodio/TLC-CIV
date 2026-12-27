"""Ficha contextual e indicadores gráficos sobre unidades do jogador."""
import pygame
import preferences
import combat
import unit_view
import movement
import territory_ui
import modernization
import modernization_ui
from catalog import tem_tag


def texto_ajustado(jogo, texto, rect, fontes, cor=(235, 235, 235)):
    fonte = next((f for f in fontes if f.size(texto)[0] <= rect.width), fontes[-1])
    if fonte.size(texto)[0] > rect.width:
        while texto and fonte.size(texto + '…')[0] > rect.width:
            texto = texto[:-1]
        texto += '…'
    s = fonte.render(texto, True, cor)
    jogo.tela.blit(s, s.get_rect(midleft=(rect.x, rect.centery)))


def comandos(jogo):
    u = jogo.unidade_selecionada
    if u is None or jogo.unit_geometria['painel'] is None:
        return []
    livre = not jogo.processando_turno and jogo.resultado_partida is None
    itens = []
    if u.dono_id == jogo.jogador_humano.id and not u.esta_embarcada and u.vida > 0:
        movimento = u.movimento > movement.EPS
        itens.append(('Aguardar (G)', 'aguardar', livre and movimento))
        itens.append(('Fortificar (F)', 'fortificar', livre and movimento))
        if u.rota:
            itens.append(('Cancelar rota (X)', 'cancelar', livre))
        if u.tipo == 'Colono':
            itens.append(('Fundar Cidade (B)', 'fundar', livre and jogo.pode_fundar()))
        elif u.tipo=='Trabalhador' or tem_tag('unidade',u.tipo,'trabalho_naval'):
            itens.append(('Melhorias (B)', 'obras', livre))
            if u.tipo=='Trabalhador':
                itens.append(('Manual (A)' if u.automatizada else 'Automatizar (A)', 'automatizar', livre))
        if modernization.regra(u):
            itens.append(('Modernizar', 'modernizar', livre))
    itens.append(('Detalhes', 'detalhes', livre))
    return [(pygame.Rect(r), nome, acao, ativo)
            for r, (nome, acao, ativo) in zip(unit_view.botoes(jogo.unit_geometria['painel'], len(itens)), itens)]


def desenhar(jogo):
    u = jogo.unidade_selecionada
    painel = jogo.unit_geometria['painel']
    if u is None or painel is None:
        return
    r = pygame.Rect(painel)
    dono = jogo.jogador_por_id(u.dono_id)
    proprio = u.dono_id == jogo.jogador_humano.id
    pygame.draw.rect(jogo.tela, (40, 46, 54), r, border_radius=7)
    pygame.draw.rect(jogo.tela, dono.cor, r, 2, border_radius=7)
    restante=getattr(jogo,'unidade_flash_ate',0)-pygame.time.get_ticks()
    if restante>0 and not preferences.DADOS["movimento_reduzido"]:
        intensidade=80+int(90*abs(__import__('math').sin(restante/45)))
        brilho=pygame.Surface(r.size,pygame.SRCALPHA); brilho.fill((*dono.cor,intensidade))
        jogo.tela.blit(brilho,r.topleft)
    centro = (r.x + 27, r.y + 26)
    pygame.draw.circle(jogo.tela, dono.cor, centro, 19)
    if not jogo.assets.desenhar(jogo.tela, 'unidade', u.tipo, centro, 34, centralizado=True):
        s = jogo.fonte_negrito.render(u.marcador, True, (245, 245, 245))
        jogo.tela.blit(s, s.get_rect(center=centro))
    cor = unit_view.ESTADOS[unit_view.estado(u)][1] if proprio else (205, 211, 219)
    estado = unit_view.rotulo_estado(u) if proprio else 'Unidade estrangeira'
    variaveis = f'{u.tipo}  |  {dono.civilizacao}  |  {estado}'
    textos = (jogo.fonte_negrito, jogo.fonte_pequena, jogo.fonte_mini)
    texto_ajustado(jogo, variaveis, pygame.Rect(r.x + 53, r.y + 5, r.width - 63, 21), textos, cor)

    mov = (f'Mov {u.movimento:g}/{u.movimento_max:g}' if proprio else f'Mov máx {u.movimento_max:g}')
    # Atributos com modificadores civ/unidade, sem estimar dano do próximo ataque.
    forca = combat.atributo(jogo, u, 'forca')
    defesa = combat.atributo(jogo, u, 'defesa')
    detalhe = f'PV {u.vida}/{u.vida_max}  |  {mov}  |  Força {forca:g}  |  Defesa {defesa:g}  |  Alc. {u.alcance}'
    if proprio:
        if u.tipo == 'Trabalhador': detalhe += f'  |  Obras {u.melhorias_restantes}'
        if u.capacidade_transporte: detalhe += f'  |  Carga {len(u.carga)}/{u.capacidade_transporte}'
        if u.experiencia: detalhe += f'  |  XP {u.experiencia}'
    texto_ajustado(jogo, detalhe, pygame.Rect(r.x + 53, r.y + 27, r.width - 63, 20),
                   (jogo.fonte_pequena, jogo.fonte_mini))
    for rect, nome, _, ativo in comandos(jogo):
        texto = nome
        if jogo.fonte_pequena.size(texto)[0] > rect.width - 6:
            texto = texto.split(' (')[0]
        if jogo.fonte_pequena.size(texto)[0] > rect.width - 6:
            texto = {'Fortificar':'Defesa', 'Cancelar rota':'Cancelar', 'Fundar Cidade':'Fundar'}.get(texto, texto)
        jogo.botao(rect, texto, ativo)


def tratar_clique(jogo, pos):
    painel = jogo.unit_geometria['painel']
    if painel is None or not pygame.Rect(painel).collidepoint(pos):
        return False
    acertou_comando=False
    for rect, _, acao, ativo in comandos(jogo):
        if not ativo or not rect.collidepoint(pos):
            continue
        if acao == 'aguardar': jogo.aguardar_unidade()
        elif acao == 'fortificar': jogo.fortificar_unidade_selecionada()
        elif acao == 'cancelar': jogo.cancelar_rota_selecionada()
        elif acao == 'fundar': jogo.fundar_cidade()
        elif acao == 'obras': territory_ui.abrir(jogo)
        elif acao == 'automatizar': jogo.alternar_trabalhador_automatico()
        elif acao == 'modernizar': modernization_ui.abrir(jogo)
        elif acao == 'detalhes': jogo.abrir_ajuda_unidade(jogo.unidade_selecionada)
        acertou_comando=True
        break
    if not acertou_comando and jogo.unidade_selecionada:
        jogo.centralizar_camera(jogo.unidade_selecionada.x,jogo.unidade_selecionada.y)
        jogo.mensagem=f'{jogo.unidade_selecionada.tipo} centralizado no mapa.'
    return True


def desenhar_indicador(jogo, u, sx, sy):
    glifo, cor, _ = unit_view.ESTADOS[unit_view.estado(u)]
    centro = (sx + 7, sy + 7)
    pygame.draw.circle(jogo.tela, (25, 30, 36), centro, 7)
    pygame.draw.circle(jogo.tela, cor, centro, 6)
    s = jogo.fonte_mini.render(glifo, True, (24, 29, 35))
    jogo.tela.blit(s, s.get_rect(center=centro))


def desenhar_trajetorias(jogo, tamanho_tile):
    for u, pontos, destino_visivel in unit_view.trajetorias(jogo.jogador_humano,jogo.unidade_selecionada):
        selecionada = u is jogo.unidade_selecionada
        cor = (255, 221, 95) if selecionada else (121, 190, 199)
        def centro(p):
            x,y = jogo.tile_para_tela(*p)
            return x+tamanho_tile//2, y+tamanho_tile//2
        pts = [centro(p) for p in pontos]
        for a,b in zip(pts,pts[1:]):
            if selecionada:
                pygame.draw.line(jogo.tela,(36,36,38),a,b,4)
                pygame.draw.line(jogo.tela,cor,a,b,2)
            else:
                # Tracejado discreto em cada tile; desenho não toca o motor de movimento.
                for ini,fim in ((0.12,0.40),(0.58,0.85)):
                    p = tuple(round(x+(y-x)*ini) for x,y in zip(a,b))
                    q = tuple(round(x+(y-x)*fim) for x,y in zip(a,b))
                    pygame.draw.line(jogo.tela,(36,36,38),p,q,4)
                    pygame.draw.line(jogo.tela,cor,p,q,2)
            pygame.draw.circle(jogo.tela,cor,b,3 if selecionada else 2)
        if destino_visivel:
            x,y=pts[-1]
            # Marca a borda do tile, de modo que uma cidade no destino não a cubra.
            raio=tamanho_tile//2-3
            pygame.draw.rect(jogo.tela,(30,33,37),(x-raio,y-raio,2*raio+1,2*raio+1),3,border_radius=3)
            pygame.draw.rect(jogo.tela,cor,(x-raio,y-raio,2*raio+1,2*raio+1),1 if not selecionada else 2,border_radius=3)
