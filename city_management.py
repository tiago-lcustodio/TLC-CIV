"""Fila urbana e governador de produção: sem interface ou bônus implícitos."""
from data import UNIDADES, CONSTRUCOES

LIMITE_FILA = 5

def carregar(c, dados):
    c.fila_producao = []
    itens = dados.get('fila_producao', [])
    if isinstance(itens, list):
        for p in itens:
            if not isinstance(p, (list, tuple)) or len(p) != 2:
                continue
            cat, nome = p
            if not isinstance(nome, str) or cat not in ('unidade', 'construcao'):
                continue
            item = (cat, nome)
            catalogo = UNIDADES if cat == 'unidade' else CONSTRUCOES
            if nome not in catalogo or catalogo[nome].get('somente_barbaros'):
                continue
            if cat == 'construcao' and (item in c.fila_producao or nome in c.construcoes):
                continue
            c.fila_producao.append(item)
            if len(c.fila_producao) == LIMITE_FILA:
                break
    c.fila_suspensa = dados.get('fila_suspensa') is True
    c.governador = dados.get('governador') is True

def verificar_fila(c, jogador, jogo, cat, nome):
    if c.dono_id != jogador.id:
        return False, 'Cidade de outro jogador.'
    if len(c.fila_producao) >= LIMITE_FILA:
        return False, 'Fila cheia.'
    if cat == 'construcao' and (cat, nome) in c.fila_producao:
        return False, 'Edifício já na fila.'
    return c.verificar_producao(cat, nome, jogador, jogo, permitir_unidade_ativa=True)

def enfileirar(c, jogador, jogo, cat, nome):
    ok, motivo = verificar_fila(c, jogador, jogo, cat, nome)
    if ok:
        c.fila_producao.append((cat, nome))
        return True, f'{nome} adicionado à fila.'
    return False, motivo

def editar(c, jogador, indice, deslocamento=None):
    if c.dono_id != jogador.id or not 0 <= indice < len(c.fila_producao):
        return False
    if deslocamento is None:
        c.fila_producao.pop(indice)
    else:
        alvo = indice + deslocamento
        if not 0 <= alvo < len(c.fila_producao):
            return False
        c.fila_producao[indice], c.fila_producao[alvo] = c.fila_producao[alvo], c.fila_producao[indice]
    return True

def proximo(jogo, jogador, c, taxa):
    """Inicia SOMENTE se ociosa, respeitando ordem e bloqueios; sem consumir produção."""
    if taxa<=0 or c.dono_id != jogador.id or c.producao_nome or c.fila_suspensa or c.em_revolta or c.ocupada(jogo.turno):
        return None
    if c.fila_producao:
        cat, nome = c.fila_producao[0]
        ok, _ = c.iniciar_producao(cat, nome, jogador, taxa, jogo)
        if ok:
            c.fila_producao.pop(0)
            return ('Fila', nome)
        return None
    if c.governador and jogador.humano:
        import ai_strategy
        escolha = ai_strategy.escolher_producao(jogo, jogador, c)
        if escolha and c.iniciar_producao(*escolha, jogador, taxa, jogo)[0]:
            return ('Governador', escolha[1])
    return None
