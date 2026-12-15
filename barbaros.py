"""Configuração de bárbaros compartilhada pela criação e pelo carregamento."""
from data import DIFICULDADES


def limite_acampamento(perfil,dificuldade):
    meio=DIFICULDADES.get(dificuldade,DIFICULDADES['Padrão'])['limite_barbaros_medio']
    return {'Poucos':1,'Médio':meio,'Muitos':meio+1}.get(perfil,meio)


def configurar_unidade(u,jogador):
    if jogador.tipo=='barbaro' and u.tipo=='Guerreiro Bárbaro':
        cfg=DIFICULDADES.get(jogador.dificuldade,DIFICULDADES['Padrão'])
        u.forca=cfg['forca_barbara']
        u.defesa=cfg['defesa_barbara']
    return u
