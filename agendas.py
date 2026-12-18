"""Agendas declarativas de civilizações e líderes; preferências, nunca bônus de rendimento."""

AGENDAS_CIVILIZACAO={
    'Romanos': {'nome':'Ordem imperial','descricao':'Valoriza cidades estruturadas, defesa e poder militar.',
                'producao':{'cidade':10,'producao':8,'defesa':8,'militar':5},'pesquisa':{'construcao':-2,'militar':-1},'guerra':(-3,-.05)},
    'Egípcios': {'nome':'Legado monumental','descricao':'Prioriza construção, cultura e religião duradouras.',
                 'producao':{'producao':9,'cultura':10,'religiao':7},'pesquisa':{'construcao':-2,'religiao':-2},'guerra':(4,.10)},
    'Gregos': {'nome':'Primazia helênica','descricao':'Busca liderança em ciência, cultura e debate cívico.',
               'producao':{'ciencia':12,'cultura':9},'pesquisa':{'ciencia':-3,'cultura':-2},'guerra':(3,.08)},
    'Persas': {'nome':'Estradas do reino','descricao':'Favorece expansão territorial, administração e comércio.',
               'producao':{'expansao':11,'ouro':8,'cidade':6},'pesquisa':{'economia':-2,'construcao':-1},'guerra':(-2,-.04)},
    'Fenícios': {'nome':'Horizonte mercantil','descricao':'Procura portos, navegação, rotas e relações comerciais.',
                 'producao':{'ouro':13,'naval':12},'pesquisa':{'economia':-3,'naval':-3},'guerra':(7,.12)},
    'Celtas': {'nome':'Liberdade dos clãs','descricao':'Defende autonomia, tradição espiritual e força territorial.',
               'producao':{'religiao':10,'militar':8,'alimento':5},'pesquisa':{'religiao':-3,'militar':-1},'guerra':(-4,-.06)},
    'Chineses': {'nome':'Mandato e continuidade','descricao':'Valoriza administração, ciência e infraestrutura duradoura.',
                 'producao':{'cidade':9,'ciencia':8,'producao':8},'pesquisa':{'ciencia':-2,'construcao':-2},'guerra':(2,.05)},
    'Indianos': {'nome':'Pluralidade dos reinos','descricao':'Favorece crescimento, espiritualidade e convivência diplomática.',
                 'producao':{'alimento':10,'religiao':9,'cultura':7},'pesquisa':{'religiao':-2,'agricultura':-2},'guerra':(7,.12)},
    'Japoneses': {'nome':'Disciplina insular','descricao':'Combina defesa, desenvolvimento costeiro e força militar precisa.',
                  'producao':{'defesa':10,'naval':8,'militar':8},'pesquisa':{'militar':-2,'naval':-2},'guerra':(-3,-.04)},
    'Astecas': {'nome':'Coração do altiplano','descricao':'Procura expansão, produção alimentar e superioridade militar.',
                'producao':{'expansao':10,'militar':10,'alimento':7},'pesquisa':{'militar':-2,'agricultura':-1},'guerra':(-8,-.10)},
}

AGENDAS_LIDER={
    'Militarista': ('Supremacia estratégica','Respeita força e explora fraquezas militares.'),
    'Construtor': ('Obras de prestígio','Prefere infraestrutura e cidades produtivas.'),
    'Expansionista': ('Fronteiras vivas','Procura terras disponíveis e novas cidades.'),
    'Comerciante': ('Portas abertas','Favorece paz, tesouro, comércio e acordos.'),
    'Erudito': ('Razão e descoberta','Prioriza pesquisa e admira povos avançados.'),
    'Espiritual': ('Guardiã da tradição','Valoriza fé, cultura e coesão social.'),
}


def civilizacao(jogador):
    return AGENDAS_CIVILIZACAO.get(jogador.civilizacao,{}) if jogador.tipo=='civilizacao' else {}


def lider(jogador):
    import leaders
    d=leaders.do_jogador(jogador)
    perfil=d.get('perfil') if d else None
    nome,descricao=AGENDAS_LIDER.get(perfil,('Sem agenda','Nenhuma preferência definida.'))
    return {'nome':nome,'descricao':descricao,'perfil':perfil} if perfil else {}


def bonus_producao(jogador,dados):
    pesos=civilizacao(jogador).get('producao',{})
    return max((pesos.get(t,0) for t in dados.get('tags',[])),default=0)


def prioridade_pesquisa(jogador,dados):
    pesos=civilizacao(jogador).get('pesquisa',{})
    return min((pesos.get(t,0) for t in dados.get('tags',[])),default=0)


def ajustar_guerra(jogador,humor,razao):
    dh,dr=civilizacao(jogador).get('guerra',(0,0))
    return humor+dh,max(1.15,razao+dr)


def resumo(jogador):
    if jogador.tipo=='cidade_estado':return 'Cidade-estado independente'
    if jogador.tipo=='barbaro':return 'Clãs bárbaros'
    c=civilizacao(jogador); l=lider(jogador)
    if not c or not l:return 'Agendas não definidas'
    return f"{c['nome']} • {l['nome']}"


def detalhes(jogador):
    c=civilizacao(jogador); l=lider(jogador)
    return [f"Civilização — {c['nome']}: {c['descricao']}",
            f"Líder — {l['nome']}: {l['descricao']}"] if c and l else []

def agenda_jogador(jogador):
    """Identidade escolhida + tendência observável, sem conceder bônus oculto."""
    base=civilizacao(jogador).get('nome','Identidade própria')
    militares=sum(1 for u in jogador.unidades if getattr(u,'forca',0)>0)
    cidades=len(jogador.cidades); rotas=len(jogador.rotas_comerciais)
    if jogador.guerras: estilo='beligerante'
    elif rotas>=2: estilo='mercantil'
    elif cidades>=4: estilo='expansionista'
    elif militares>max(2,cidades*2): estilo='militar'
    elif getattr(jogador,'religiao_fundada',None): estilo='espiritual'
    else: estilo='adaptável'
    return f'{base} • conduta {estilo}'


def validar_catalogo():
    from data import CIVILIZACOES
    import leaders
    if set(AGENDAS_CIVILIZACAO)!=set(CIVILIZACOES):
        raise ValueError('Agendas civilizacionais incompletas.')
    perfis={d['perfil'] for d in leaders.LIDERES.values()}
    if set(AGENDAS_LIDER)!=perfis:
        raise ValueError('Agendas de líder incompletas.')
