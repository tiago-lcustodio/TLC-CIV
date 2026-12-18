"""Catálogo declarativo de líderes e preferências estratégicas."""
from data import CIVILIZACOES

# Bônus compartilhados por humano e CPU; preferências alteram somente escolhas da IA.
PERFIS={
    'Militarista': {'efeito':'+2 força das unidades militares','atributo':'forca','valor':2,'tags':['militar'],
                   'producao':{'Guerreiro':24,'Lanceiro':24,'Arqueiro':24,'Muralha':18},
                   'tags_producao':{'militar':20,'defesa':12},'tags_pesquisa':{'militar':-3,'cerco':-2},
                   'pesquisa':['Reconhecimento','Arco e Flecha','Metalurgia'],'guerra':(-15,1.35)},
    'Construtor': {'efeito':'+1 produção por cidade/turno','atributo':'producao_por_turno','valor':1,
                   'producao':{'Trabalhador':22,'Oficina':24,'Muralha':12},
                   'tags_producao':{'trabalho':20,'producao':18,'cidade':5},'tags_pesquisa':{'construcao':-3},
                   'pesquisa':['Agricultura','Cerâmica','Metalurgia'],'guerra':(-25,1.65)},
    'Expansionista': {'efeito':'+1 alimento por cidade/turno','atributo':'alimento_por_turno','valor':1,
                   'producao':{'Colono':30,'Celeiro':22,'Batedor':18},
                   'tags_producao':{'expansao':28,'alimento':18,'reconhecimento':12},'tags_pesquisa':{'agricultura':-3},
                   'pesquisa':['Agricultura','Reconhecimento','Cerâmica'],'guerra':(-20,1.5)},
    'Comerciante': {'efeito':'+1 ouro por cidade/turno','atributo':'ouro_por_turno','valor':1,
                   'producao':{'Mercado':32,'Galé':18,'Oficina':10},
                   'tags_producao':{'ouro':25,'naval':10},'tags_pesquisa':{'economia':-3,'naval':-2},
                   'pesquisa':['Navegação','Escrita','Comércio'],'guerra':(-35,1.8)},
    'Erudito': {'efeito':'+1 ciência por cidade/turno','atributo':'ciencia_por_turno','valor':1,
                   'producao':{'Biblioteca':35,'Batedor':10},
                   'tags_producao':{'ciencia':30},'tags_pesquisa':{'ciencia':-3,'cultura':-1},
                   'pesquisa':['Agricultura','Escrita','Organização Cívica'],'guerra':(-30,1.7)},
    'Espiritual': {'efeito':'+1 fé por cidade/turno','atributo':'fe_por_turno','valor':1,
                   'producao':{'Templo':35,'Celeiro':10},
                   'tags_producao':{'religiao':30,'cultura':8},'tags_pesquisa':{'religiao':-3},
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
    'Chineses': ['Construtor','Militarista','Expansionista','Comerciante','Erudito','Espiritual'],
    'Indianos': ['Expansionista','Militarista','Construtor','Espiritual','Comerciante','Erudito'],
    'Japoneses': ['Militarista','Construtor','Expansionista','Comerciante','Erudito','Espiritual'],
    'Astecas': ['Expansionista','Militarista','Construtor','Comerciante','Erudito','Espiritual'],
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
    from data import UNIDADES, CONSTRUCOES
    import agendas
    p=perfil(j); dados=UNIDADES.get(nome,CONSTRUCOES.get(nome,{}))
    bonus=p.get('producao',{}).get(nome,0)
    return bonus+max((p.get('tags_producao',{}).get(t,0) for t in dados.get('tags',[])),default=0)+agendas.bonus_producao(j,dados)


def prioridade_pesquisa(j,nome):
    # Preferência moderada em relação ao custo, nunca altera pré-requisitos.
    from data import TECNOLOGIAS
    import agendas
    p=perfil(j); bonus=-3 if nome in p.get('pesquisa',[]) else 0
    bonus+=min((p.get('tags_pesquisa',{}).get(t,0) for t in TECNOLOGIAS.get(nome,{}).get('tags',[])),default=0)
    return bonus+agendas.prioridade_pesquisa(j,TECNOLOGIAS.get(nome,{}))


def limites_guerra(j):
    import agendas
    return agendas.ajustar_guerra(j,*perfil(j).get('guerra',(-20,1.5)))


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
