"""Qualidade das escolhas da CPU por dificuldade, sem alterar recursos ou atributos."""


def perfil(jogador):
    return {'Fácil':(.30,.22,4),'Padrão':(.78,.05,2),'Difícil':(1.0,0.0,1)}.get(
        jogador.dificuldade,(.78,.05,2))


def escolher(jogo,jogador,opcoes,critica=False):
    """Recebe opções da melhor para a pior e pode omitir decisões não críticas."""
    opcoes=list(opcoes)
    if not opcoes:return None
    acerto,omissao,janela=perfil(jogador)
    rng=getattr(jogo,'random',None)
    if rng is None or jogador.humano:return opcoes[0]
    if acerto>=1 and omissao<=0:return opcoes[0]
    if not critica and omissao and rng.random()<omissao:return None
    if len(opcoes)==1 or rng.random()<acerto:return opcoes[0]
    limite=min(len(opcoes),janela)
    if jogador.dificuldade=='Fácil' and len(opcoes)>2:
        inicio=max(1,len(opcoes)//2)
        return opcoes[rng.randrange(inicio,len(opcoes))]
    return opcoes[rng.randrange(1,limite)]


def aproveitar(jogo,jogador,critica=False):
    return escolher(jogo,jogador,[True],critica) is not None
