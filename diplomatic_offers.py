"""Propostas da IA ao jogador: termos fixos, consentimento e expiração."""
import diplomacy
import city_states
import leaders
from events import ON_DIPLOMATIC_OFFER

VALIDADE=5
INTERVALO=12
MAX_PENDENTES=3
TIPOS={
    'alianca':('Aliança defensiva','Você e o proponente assumem defesa mútua contra ataques de terceiros. Não envolve guerras ofensivas; respeita tréguas.'),
    'paz':('Tratado de paz','Encerra a guerra, fecha fronteiras e cria trégua bilateral de 10 turnos.'),
    'fronteiras':('Fronteiras abertas','Permite passagem e comércio bilateral; sem custo imediato.'),
    'presente':('Presente de 10 ouro','Receba 10 ouro do proponente. A relação melhora em +15 para você e +5 para o proponente.'),
    'ajuda':('Pedido de 10 ouro','Transfira 10 ouro ao proponente. A atitude dele melhora em +15.'),
    'protecao':('Pedido de proteção','Você se torna patrono exclusivo e se compromete a defender a cidade-estado de guerra declarada por terceiros.'),
    'vassalagem':('Proposta de vassalagem','Proteção torna-se vassalagem: defesa continua e a cidade-estado paga até 2 ouro/turno.'),
}


def inicializar(jogo):
    jogo.propostas_diplomaticas=[]
    jogo.ultimas_propostas={}


def obter(jogo,uid):
    return next((j for j in jogo.jogadores if j.uid==uid),None)


def nome(j):
    return j.nome if j.tipo=='cidade_estado' else j.civilizacao


def registros(jogo):
    return getattr(jogo,'propostas_diplomaticas',[])


def pendentes(jogo):
    if getattr(jogo,'resultado_partida',None) is not None: return []
    return [r for r in registros(jogo) if jogo.turno<r['expira']]


def buscar(jogo,id):
    return next((r for r in registros(jogo) if r['id']==id),None)


def verificar(jogo,r):
    a=obter(jogo,r['origem']); h=obter(jogo,r['destino'])
    if getattr(jogo,'resultado_partida',None) is not None: return False,'Partida encerrada.'
    if not a or not h or a.humano or not h.humano or not diplomacy.conhecidos(a,h):
        return False,'Contato diplomático indisponível.'
    if jogo.turno>=r['expira']: return False,'Proposta expirada.'
    if not (a.cidades or a.unidades) or not (h.cidades or h.unidades):
        return False,'Um dos povos não possui entidades ativas.'
    tipo=r['tipo']
    if tipo=='paz': return diplomacy.pode_paz(jogo,a,h,consentimento_humano=True)
    if not a.cidades or not h.cidades: return False,'Requer cidades ativas de ambos os povos.'
    if diplomacy.em_guerra(a,h): return False,'Proposta inválida durante a guerra.'
    if tipo=='alianca': return diplomacy.verificar_alianca(jogo,a,h,consentimento_humano=True)
    if tipo=='fronteiras':
        if diplomacy.fronteiras_abertas(a,h): return False,'Acordo já está ativo.'
        return True,''
    if tipo=='presente': return diplomacy.pode_presentear(jogo,a,h)
    if tipo=='ajuda': return diplomacy.pode_presentear(jogo,h,a)
    if tipo in ('protecao','vassalagem'): return city_states.verificar(jogo,h,a,tipo)
    return False,'Tipo de proposta desconhecido.'


def criar_registro(jogo,a,h,tipo):
    return dict(id=f'{a.uid}:{jogo.turno}:{tipo}',origem=a.uid,destino=h.uid,tipo=tipo,
                turno=jogo.turno,expira=jogo.turno+VALIDADE)


def _evento(jogo,r,situacao,motivo=''):
    jogo.eventos.emitir(ON_DIPLOMATIC_OFFER,jogo.turno,
        proposta=r['id'],origem=r['origem'],destino=r['destino'],tipo_proposta=r['tipo'],situacao=situacao,motivo=motivo)


def _remover(jogo,r,situacao,motivo=''):
    jogo.propostas_diplomaticas.remove(r)
    _evento(jogo,r,situacao,motivo)


def responder(jogo,id,aceitar):
    """Única entrada de consentimento: recebe ID pendente, nunca termos livres."""
    r=buscar(jogo,id)
    if r is None: return False,'Proposta não está mais disponível.'
    if not isinstance(aceitar,bool): return False,'Decisão inválida.'
    if getattr(jogo,'resultado_partida',None) is not None: return False,'Partida encerrada.'
    if jogo.turno>=r['expira']:
        _remover(jogo,r,'expirada')
        return False,'Proposta expirada.'
    if not aceitar:
        _remover(jogo,r,'recusada')
        return True,'Proposta recusada. Nenhum acordo ou pagamento realizado.'
    ok,motivo=verificar(jogo,r)
    if not ok:
        # Falta de ouro pode ser corrigida antes da expiração; outras mudanças
        # estruturais serão retiradas na próxima avaliação.
        return False,motivo
    a=obter(jogo,r['origem']); h=obter(jogo,r['destino'])
    tipo=r['tipo']
    if tipo=='paz': ok,motivo=diplomacy.propor_paz(jogo,a,h,consentimento_humano=True)
    elif tipo=='alianca': ok,motivo=diplomacy.firmar_alianca(jogo,a,h,True)
    elif tipo=='fronteiras': ok,motivo=diplomacy.propor_fronteiras(jogo,a,h,consentimento_humano=True)
    elif tipo=='presente':
        ok,motivo=diplomacy.presentear(jogo,a,h)
        if ok:
            diplomacy.alterar_humor(a,h,5)
            motivo=f'10 ouro recebido de {nome(a)}.'
    elif tipo=='ajuda': ok,motivo=diplomacy.presentear(jogo,h,a)
    else: ok,motivo=city_states.firmar(jogo,h,a,tipo)
    if ok: _remover(jogo,r,'aceita')
    return ok,motivo


def _candidatos(jogo,a,h):
    """Heurísticas determinísticas, inclinações de líder e situação atual."""
    if not diplomacy.conhecidos(a,h): return []
    if diplomacy.em_guerra(a,h):
        dur=diplomacy.duracao_guerra(jogo,a,h)
        perfil=(leaders.do_jogador(a) or {}).get('perfil')
        if diplomacy.deseja_paz(jogo,a,h):
            return [(100,'paz')]
        return []
    if not a.cidades or not h.cidades: return []
    opcoes=[]
    humor=a.humor_com(h.uid)
    perfil=(leaders.do_jogador(a) or {}).get('perfil')
    if a.tipo=='civilizacao' and diplomacy.verificar_alianca(jogo,a,h,True)[0]:
        opcoes.append((82,'alianca'))
    if a.tipo=='cidade_estado':
        for tipo,prioridade in [('vassalagem',80),('protecao',85)]:
            if city_states.verificar(jogo,h,a,tipo)[0]: opcoes.append((prioridade,tipo))
    if not diplomacy.fronteiras_abertas(a,h) and not diplomacy.tregua_restante(jogo,a,h):
        limiar=10 if perfil=='Militarista' else -5 if perfil=='Comerciante' else 0
        if humor>=limiar and diplomacy.disposto_fronteiras(jogo,a,h): opcoes.append((65 if perfil=='Comerciante' else 55,'fronteiras'))
    if a.ouro<5 and h.ouro>=25 and humor>=0:
        opcoes.append((60,'ajuda'))
    if a.ouro>=30 and diplomacy.disposto_fronteiras(jogo,a,h) and -10<=humor<30 and not diplomacy.tregua_restante(jogo,a,h):
        opcoes.append((40,'presente'))
    return opcoes


def processar(jogo):
    import ai_quality
    h=getattr(jogo,'jogador_humano',None)
    if h is None or getattr(jogo,'resultado_partida',None) is not None: return
    if not hasattr(jogo,'propostas_diplomaticas'): inicializar(jogo)
    for r in list(registros(jogo)):
        if jogo.turno>=r['expira']:
            _remover(jogo,r,'expirada'); continue
        ok,motivo=verificar(jogo,r)
        if not ok and motivo!='Ouro insuficiente.':
            _remover(jogo,r,'retirada',motivo)
    if len(registros(jogo))>=MAX_PENDENTES or jogo.turno in jogo.ultimas_propostas.values(): return
    ocupados={r['origem'] for r in registros(jogo)}
    possiveis=[]
    for a in jogo.jogadores:
        if a.humano or a.uid in ocupados or jogo.turno-jogo.ultimas_propostas.get(a.uid,-INTERVALO)<INTERVALO: continue
        for prioridade,tipo in _candidatos(jogo,a,h):
            r=criar_registro(jogo,a,h,tipo)
            if verificar(jogo,r)[0]: possiveis.append((prioridade,jogo.ultimas_propostas.get(a.uid,-INTERVALO),a.uid,tipo,r))
    if not possiveis: return
    ordenadas=sorted(possiveis,key=lambda x:(-x[0],x[1],x[2],x[3]))
    proponente=obter(jogo,ordenadas[0][4]['origem'])
    escolha=ai_quality.escolher(jogo,proponente,ordenadas)
    if escolha is None:return
    _,_,_,_,r=escolha
    jogo.propostas_diplomaticas.append(r)
    jogo.ultimas_propostas[r['origem']]=jogo.turno
    _evento(jogo,r,'recebida')
    jogo.adicionar_notificacao(f'{nome(obter(jogo,r["origem"]))}: {TIPOS[r["tipo"]][0]}. Responda em Diplomacia até T{r["expira"]-1}.','diplomacia')


def carregar(jogo,raw):
    inicializar(jogo)
    uids={j.uid:j for j in jogo.jogadores}
    ult=raw.get('ultimas_propostas',{})
    if isinstance(ult,dict):
        jogo.ultimas_propostas={u:t for u,t in ult.items() if u in uids and not uids[u].humano and type(t) is int and 0<=t<=jogo.turno}
    lista=raw.get('propostas_diplomaticas',[])
    if not isinstance(lista,list): return
    origens=set()
    for r in lista:
        if not isinstance(r,dict): continue
        origem=r.get('origem'); dest=r.get('destino'); tipo=r.get('tipo'); t=r.get('turno')
        if not isinstance(origem,str) or not isinstance(dest,str) or not isinstance(tipo,str): continue
        if origem in origens or origem not in uids or dest not in uids or uids[origem].humano or not uids[dest].humano or tipo not in TIPOS: continue
        if type(t) is not int or not 0<=t<=jogo.turno<t+VALIDADE: continue
        if r.get('id')!=f'{origem}:{t}:{tipo}' or r.get('expira')!=t+VALIDADE: continue
        jogo.propostas_diplomaticas.append({k:r[k] for k in ('id','origem','destino','tipo','turno','expira')})
        jogo.ultimas_propostas[origem]=max(t,jogo.ultimas_propostas.get(origem,0))
        origens.add(origem)
        if len(origens)>=MAX_PENDENTES: break


def piloto(jogo):
    """Apenas o piloto explicitamente ativado consente em nome do humano."""
    for r in list(pendentes(jogo)):
        responder(jogo,r['id'],r['tipo'] in ('paz','fronteiras','presente','alianca'))
