from data import UNIDADES, CONSTRUCOES, MELHORIAS, TECNOLOGIAS


CATALOGOS = {
    'unidade': UNIDADES,
    'construcao': CONSTRUCOES,
    'melhoria': MELHORIAS,
    'tecnologia': TECNOLOGIAS,
}


def definicao(tipo, nome):
    return CATALOGOS.get(tipo, {}).get(nome, {})


def tags_de(tipo, nome):
    return set(definicao(tipo, nome).get('tags', []))


def tem_tag(tipo, nome, tag):
    return tag in tags_de(tipo, nome)


def itens_com_tag(tipo, tag):
    return [nome for nome, dados in CATALOGOS.get(tipo, {}).items() if tag in dados.get('tags', [])]


def manutencao_ouro(tipo, nome):
    return int(definicao(tipo, nome).get('manutencao_ouro', 0) or 0)


def regra_obsolescencia(tipo, nome):
    return dict(definicao(tipo, nome).get('obsolescencia', {}) or {})


def substituto_de(tipo, nome):
    return regra_obsolescencia(tipo, nome).get('substituido_por')


def esta_obsoleto(tipo, nome, jogador):
    regra = regra_obsolescencia(tipo, nome)
    tecnologia = regra.get('tecnologia')
    substituto = regra.get('substituido_por')
    if not tecnologia or not substituto:
        return False
    return jogador.possui_tecnologia(tecnologia)
