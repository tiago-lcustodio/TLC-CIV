"""Pontuação e encerramento da partida, sem dependência de Pygame."""
from data import TECNOLOGIAS
from events import ON_GAME_END
import religion
import trade
import victory_paths
from economy import melhorias_trabalhadas

LIMITE_PADRAO=100
PESOS={'cidades':12,'populacao':8,'territorio':1,'tecnologias':10,
       'edificios':3,'melhorias':2,'rotas':4,'religiao':5}
ROTULOS={'cidades':'Cidades','populacao':'População','territorio':'Território',
         'tecnologias':'Tecnologias','edificios':'Edifícios','melhorias':'Melhorias',
         'tesouro':'Tesouro','rotas':'Rotas comerciais','militar':'Força militar',
         'religiao':'Influência religiosa'}


def limite(jogo):
    return max(0,int(jogo.configuracao.get('limite_turnos',LIMITE_PADRAO)))


def concorrentes(jogo):
    return [j for j in jogo.jogadores if j.tipo=='civilizacao']


def viavel(j):
    return bool(j.cidades or any(u.tipo=='Colono' and u.vida>0 for u in j.unidades))


def componentes(jogo,j):
    tiles=set()
    melhorias=set()
    for c in j.cidades:
        territorio=set(jogo.territorio_cidade(c))
        tiles.update(territorio)
        melhorias.update((x,y) for _,x,y,_ in melhorias_trabalhadas(jogo,c)[0])
    unidades=sum(max(0,u.forca)*max(0,u.vida)/max(1,u.vida_max)
                 for u in j.unidades if u.alcance>0 and not u.esta_embarcada)
    contagens={
        'cidades':len(j.cidades),
        'populacao':sum(c.populacao for c in j.cidades),
        'territorio':len(tiles)//3,
        'tecnologias':len((j.tecnologias & TECNOLOGIAS.keys())-{'Conhecimento Inicial'}),
        'edificios':sum(len(set(c.construcoes)) for c in j.cidades),
        'melhorias':len(melhorias),
        'rotas':trade.contagens(jogo,j)['total'],
        'religiao':sum(religion.predominante(c)==j.uid for c in jogo.cidades) if j.religiao_fundada else 0,
    }
    pontos={k:v*PESOS[k] for k,v in contagens.items()}
    pontos['tesouro']=min(20,max(0,j.ouro)//25)
    pontos['militar']=min(40,int(unidades/5))
    return pontos


def classificacao(jogo):
    linhas=[]
    for j in concorrentes(jogo):
        ativa=viavel(j)
        pontos=componentes(jogo,j) if ativa else {k:0 for k in ROTULOS}
        linhas.append({'uid':j.uid,'nome':j.civilizacao,'ativa':ativa,
                       'pontos':sum(pontos.values()),'componentes':pontos,
                       'rotas_ativas':pontos['rotas']//PESOS['rotas']})
    linhas.sort(key=lambda l:(not l['ativa'],-l['pontos'],l['uid']))
    pos=0
    anterior=None
    for i,l in enumerate(linhas,1):
        if not l['ativa']:
            l['posicao']=None
        else:
            if l['pontos']!=anterior: pos=i
            l['posicao']=pos
            anterior=l['pontos']
    return linhas


def avaliar(jogo):
    """Avalia o estado após todos os jogadores concluírem o turno atual."""
    povos=concorrentes(jogo)
    vivos=[j for j in povos if viavel(j)]
    humano=jogo.jogador_humano
    if not viavel(humano):
        motivo='eliminacao'
        vencedores=[] # derrota do humano; o vencedor mundial ainda pode estar indefinido
        if len(vivos)==1: vencedores=[vivos[0].uid]
    elif len(povos)>1 and len(vivos)==1:
        motivo='dominio'
        vencedores=[humano.uid]
    elif (conquistas:=victory_paths.conquistas(jogo)):
        vencedores=sorted(conquistas)
        tipos={k for v in conquistas.values() for k in v}
        motivo=next(iter(tipos)) if len(tipos)==1 else 'objetivos'
    elif limite(jogo) and jogo.turno>=limite(jogo):
        motivo='pontuacao'
        linhas=[l for l in classificacao(jogo) if l['ativa']]
        vencedores=[l['uid'] for l in linhas if l['pontos']==linhas[0]['pontos']] if linhas else []
    else:
        return None
    ranking=classificacao(jogo)
    return {'turno':jogo.turno,'ano':jogo.calendario.ano,'motivo':motivo,
            'vencedores':vencedores,'vitoria':humano.uid in vencedores,
            'classificacao':ranking,'objetivos':victory_paths.conquistas(jogo)}


def encerrar_se_necessario(jogo):
    if jogo.resultado_partida is not None: return True
    victory_paths.atualizar(jogo)
    resultado=avaliar(jogo)
    if resultado is None: return False
    jogo.resultado_partida=resultado
    jogo.eventos.emitir(ON_GAME_END,jogo.turno,motivo=resultado['motivo'],
                         vencedores=list(resultado['vencedores']),vitoria=resultado['vitoria'])
    return True


def carregar_resultado(raw):
    if raw is None: return None
    if not isinstance(raw,dict) or raw.get('motivo') not in ('eliminacao','dominio','pontuacao','objetivos',*victory_paths.ROTULOS):
        raise ValueError('Resultado de partida inválido.')
    if not isinstance(raw.get('classificacao'),list) or not isinstance(raw.get('vencedores'),list):
        raise ValueError('Classificação final inválida.')
    if type(raw.get('vitoria')) is not bool or type(raw.get('turno')) is not int:
        raise ValueError('Resultado de partida incompleto.')
    for l in raw['classificacao']:
        if not isinstance(l,dict) or not all(k in l for k in ('uid','nome','ativa','pontos','componentes','posicao')):
            raise ValueError('Linha de classificação inválida.')
        if not isinstance(l['componentes'],dict): raise ValueError('Componentes inválidos.')
    return raw
