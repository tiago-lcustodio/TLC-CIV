"""Configuração de bárbaros compartilhada pela criação e pelo carregamento."""
import math
from data import DIFICULDADES, DENSIDADES_BARBAROS


def limite_acampamento(perfil,dificuldade):
    meio=DIFICULDADES.get(dificuldade,DIFICULDADES['Padrão'])['limite_barbaros_medio']
    return {'Poucos':1,'Médio':meio,'Muitos':meio+1}.get(perfil,meio)


def configurar_unidade(u,jogador):
    if jogador.tipo=='barbaro' and u.tipo=='Guerreiro Bárbaro':
        cfg=DIFICULDADES.get(jogador.dificuldade,DIFICULDADES['Padrão'])
        u.forca=cfg['forca_barbara']
        u.defesa=cfg['defesa_barbara']
    return u


def tentar_ressurgimento(jogo):
    """Repõe no máximo um acampamento, somente enquanto todas as civilizações estão na Era Antiga."""
    civs=[j for j in jogo.jogadores if j.tipo=='civilizacao' and (j.cidades or j.unidades)]
    if not civs or any(j.era!='Antiga' for j in civs) or jogo.turno%8: return None
    barb=getattr(jogo,'jogador_barbaro',None)
    if barb is None: return None
    perfil=jogo.configuracao.get('densidade_barbaros','Médio')
    dif=jogo.configuracao.get('dificuldade','Padrão')
    base=DENSIDADES_BARBAROS.get(perfil,1.5)*DIFICULDADES.get(dif,DIFICULDADES['Padrão']).get('multiplicador_barbaros',1)
    limite=max(1,int(math.ceil(base*((jogo.mundo.largura*jogo.mundo.altura)**.5)/36)))
    if sum(a.ativo for a in jogo.acampamentos_barbaros)>=limite: return None
    ocupados={(c.x,c.y) for c in jogo.cidades}|{(u.x,u.y) for u in jogo.unidades if not u.esta_embarcada}
    territorios={p for c in jogo.cidades for p in c.tiles_territorio}
    visiveis=set().union(*(j.visivel for j in civs))
    candidatos=[]
    for y in range(jogo.mundo.altura):
        for x in range(jogo.mundo.largura):
            p=(x,y)
            if p in ocupados or p in territorios or p in visiveis or not jogo.mundo.passavel(x,y): continue
            if any(max(abs(x-c.x),abs(y-c.y))<5 for c in jogo.cidades): continue
            candidatos.append(p)
    if not candidatos: return None
    from entities import AcampamentoBarbaro, Unidade
    p=jogo.random.choice(candidatos)
    cfg=DIFICULDADES.get(dif,DIFICULDADES['Padrão'])
    camp=AcampamentoBarbaro(*p,barb.id,jogo.gerador_ids.novo('B'),
                            turno_agressividade=jogo.turno+cfg['turno_agressividade_barbaros'],
                            max_guerreiros=limite_acampamento(perfil,dif))
    jogo.acampamentos_barbaros.append(camp)
    u=configurar_unidade(Unidade('Guerreiro Bárbaro',*p,barb.id,jogo.gerador_ids.novo('U')),barb)
    u.origem_acampamento_id=camp.id
    jogo._adicionar_unidade(u,emitir_evento=False)
    return camp
