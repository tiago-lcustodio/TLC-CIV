"""Catálogo declarativo de líderes e preferências estratégicas."""
from data import CIVILIZACOES

# Bônus compartilhados por humano e CPU; preferências alteram somente escolhas da IA.
PERFIS={
    'Militarista': {'efeito':'+2 força das unidades militares','atributo':'forca','valor':2,'tags':['militar'],
                   'producao':{'Guerreiro':24,'Lanceiro':24,'Arqueiro':24,'Muralha':18},
                   'pesquisa':['Reconhecimento','Arco e Flecha','Metalurgia'],'guerra':(-15,1.35)},
    'Construtor': {'efeito':'+1 produção por cidade/turno','atributo':'producao_por_turno','valor':1,
                   'producao':{'Trabalhador':22,'Oficina':24,'Muralha':12},
                   'pesquisa':['Agricultura','Cerâmica','Metalurgia'],'guerra':(-25,1.65)},
    'Expansionista': {'efeito':'+1 alimento por cidade/turno','atributo':'alimento_por_turno','valor':1,
                   'producao':{'Colono':30,'Celeiro':22,'Batedor':18},
                   'pesquisa':['Agricultura','Reconhecimento','Cerâmica'],'guerra':(-20,1.5)},
    'Comerciante': {'efeito':'+1 ouro por cidade/turno','atributo':'ouro_por_turno','valor':1,
                   'producao':{'Mercado':32,'Galé':18,'Oficina':10},
                   'pesquisa':['Navegação','Escrita','Comércio'],'guerra':(-35,1.8)},
    'Erudito': {'efeito':'+1 ciência por cidade/turno','atributo':'ciencia_por_turno','valor':1,
                   'producao':{'Biblioteca':35,'Batedor':10},
                   'pesquisa':['Agricultura','Escrita','Organização Cívica'],'guerra':(-30,1.7)},
    'Espiritual': {'efeito':'+1 fé por cidade/turno','atributo':'fe_por_turno','valor':1,
                   'producao':{'Templo':35,'Celeiro':10},
                   'pesquisa':['Cerimonial','Escrita','Organização Cívica'],'guerra':(-30,1.7)},
}

# Ordem corresponde aos seis nomes já cadastrados por povo.
ORDEM={
    'Romanos': ['Militarista','Construtor','Expansionista','Comerciante','Erudito','Espiritual'],
    'Egípcios': ['Construtor','Militarista','Expansionista','Espiritual','Erudito','Comerciante'],
    'Gregos': ['Expansionista','Erudito','Militarista','Comerciante','Espiritual','Construtor'],
    'Persas': ['Expansionista','Construtor','Militarista','Comerciante','Erudito','Espiritual'],
    'Fenícios': ['Comerciante','Construtor','Militarista','Expansionista','Espiritual','Erudito'],
    'Celtas': ['Espiritual','Militarista','Construtor','Expansionista','Comerciante','Erudito'],
}
LIDERES={}
for civ,dados in CIVILIZACOES.items():
    nomes=[(n,g) for g,k in [('M','lideres_m'),('F','lideres_f')] for n in dados[k]]
    for i,((nome,genero),perfil) in enumerate(zip(nomes,ORDEM[civ])):
        chave=f'{civ}:{nome}'
        LIDERES[chave]={'id':chave,'civilizacao':civ,'nome':nome,'genero':genero,'perfil':perfil}


def opcoes(civ):
    return [d for d in LIDERES.values() if d['civilizacao']==civ]


def obter(civ,chave):
    d=LIDERES.get(chave)
    return d if d and d['civilizacao']==civ else None


def do_jogador(j):
    if j.tipo!='civilizacao': return None
    return obter(j.civilizacao,getattr(j,'lider_id',None))


def perfil(j):
    d=do_jogador(j)
    return PERFIS[d['perfil']] if d else {}


def modificadores(j):
    p=perfil(j)
    if not p: return []
    mod={'atributo':p['atributo'],'valor':p['valor'],'operacao':'somar',
         'escopo':'unidade' if p.get('tags') else 'jogador','origem':'líder'}
    if p.get('tags'): mod['tags_alvo']=list(p['tags'])
    return [mod]


def bonus_prioridade(j,nome):
    return perfil(j).get('producao',{}).get(nome,0)


def prioridade_pesquisa(j,nome):
    # Preferência moderada em relação ao custo, nunca altera pré-requisitos.
    return -3 if nome in perfil(j).get('pesquisa',[]) else 0


def limites_guerra(j):
    return perfil(j).get('guerra',(-20,1.5))


def descricao(j):
    d=do_jogador(j)
    return f"{d['perfil']} | {PERFIS[d['perfil']]['efeito']}" if d else 'Sem bônus de líder'


def validar_catalogo():
    for civ,dados in CIVILIZACOES.items():
        escolhas=opcoes(civ)
        esperados=set(dados['lideres_m']+dados['lideres_f'])
        if {d['nome'] for d in escolhas}!=esperados or len(escolhas)!=len(esperados):
            raise ValueError(f'Catálogo incompleto: {civ}')
        if len({d['perfil'] for d in escolhas})!=len(escolhas):
            raise ValueError(f'Perfis duplicados: {civ}')
