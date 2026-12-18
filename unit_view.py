"""Estado visual e geometria da interface de unidades, independentes do Pygame."""
import movement

# Cor + glifo: distinguíveis também sem a percepção da cor.
ESTADOS = {
    'auto': ('A', (118, 205, 151), 'Automatizada'),
    'livre': ('!', (238, 197, 86), 'Aguardando ordens'),
    'rota': ('>', (105, 208, 224), 'Em rota'),
    'fortificada': ('F', (132, 173, 245), 'Fortificada'),
    'espera': ('Z', (167, 166, 190), 'Aguardando'),
    'esgotada': ('-', (161, 164, 169), 'Movimento esgotado'),
    'embarcada': ('E', (160, 190, 211), 'Embarcada'),
    'inativa': ('-', (161, 164, 169), 'Inativa'),
}


def estado(u):
    if u.vida <= 0: return 'inativa'
    if u.esta_embarcada: return 'embarcada'
    if u.fortificada: return 'fortificada'
    if u.aguardando: return 'espera'
    if getattr(u,'automatizada',False): return 'auto'
    if u.rota: return 'rota'
    return 'livre' if movement.disponivel(u) else 'esgotada'


def rotulo_estado(u):
    codigo = estado(u)
    rotulo = ESTADOS[codigo][2]
    if codigo=='auto' and getattr(u,'automacao_status','').startswith('Automação pausada'):
        return 'Automatizada: ameaça próxima'
    return f'{rotulo}: {len(u.rota)} passo(s)' if codigo == 'rota' else rotulo


def sprites_visiveis(unidades, visivel, selecionada=None):
    """Em pilha o sprite selecionado prevalece; nunca mescla indicadores/PV."""
    topo = {}
    for u in unidades:
        p = (u.x, u.y)
        if u.vida <= 0 or u.esta_embarcada or p not in visivel:
            continue
        if p not in topo or topo[p] is not selecionada:
            topo[p] = u
    return list(topo.values())


def trajetorias(jogador, selecionada=None):
    """Rotas próprias, sem revelar o trecho cujo terreno ainda não foi explorado.

    Rotas não selecionadas vêm primeiro; a selecionada tem prioridade de desenho.
    O terceiro campo informa se o destino final (não apenas o último ponto visível)
    está no trecho revelado.
    """
    for u in sorted(jogador.unidades, key=lambda u: u is selecionada):
        if u.dono_id != jogador.id or estado(u) != 'rota':
            continue
        origem = (u.x, u.y)
        if origem not in jogador.explorado:
            continue
        pontos = [origem]
        for p in u.rota:
            if p not in jogador.explorado:
                break
            pontos.append(p)
        if len(pontos) > 1:
            yield u, pontos, len(pontos) == len(u.rota) + 1


ALTURA_PAINEL = 84
ALTURA_MENSAGEM = 28
LARGURA_ROLAGEM = 14


def geometria(largura, altura, topo, selecionada):
    """Retângulos inteiros (x,y,w,h), sem sobrepor mapa, rolagem e rodapé.

    Se a janela for excepcionalmente pequena, omite a ficha contextual,
    preservando o mapa e os atalhos. A ficha reaparece ao redimensionar.
    """
    painel_ativo = selecionada and largura >= 360 and altura >= topo + 220
    mensagem_h = min(ALTURA_MENSAGEM, max(0, altura - topo - LARGURA_ROLAGEM - 1))
    reservado = ALTURA_PAINEL + 8 if painel_ativo else 0
    mapa_w = max(1, largura - LARGURA_ROLAGEM)
    mapa_h = max(1, altura - topo - LARGURA_ROLAGEM - mensagem_h - reservado)
    fundo_mapa = topo + mapa_h
    painel = None
    if painel_ativo:
        # Ficha à esquerda; reserva lateral direita para o minimapa.
        w = min(700, max(190, largura - 160))
        painel = (8, fundo_mapa + LARGURA_ROLAGEM + 4, w, ALTURA_PAINEL)
    return {
        'mapa': (0, topo, mapa_w, mapa_h),
        'horizontal': (0, fundo_mapa, mapa_w, LARGURA_ROLAGEM),
        'vertical': (mapa_w, topo, LARGURA_ROLAGEM, mapa_h),
        'painel': painel,
        'mensagem': (0, altura - mensagem_h, largura, mensagem_h),
    }


def botoes(painel, quantidade):
    """Botões distribuidos horizontalmente, sempre dentro da ficha."""
    if painel is None or quantidade <= 0:
        return []
    x, y, w, h = painel
    largura = w - 16
    return [(x + 8 + i * largura // quantidade, y + h - 30,
             (i + 1) * largura // quantidade - i * largura // quantidade - 4, 24)
            for i in range(quantidade)]
