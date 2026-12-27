"""Cultura local, expansão gradual e influência simultânea entre cidades."""
from collections import defaultdict
from events import ON_BORDER_EXPANDED, ON_CULTURE_PRESSURE
from world import VIZINHOS_8
from modifiers import MotorModificadores

RAIO_MAX=6
RAIO_INFLUENCIA=6
RESERVA_MAX=40
BONUS_EDIFICIOS={'Monumento':2,'Templo':1,'Biblioteca':1,'Praça Pública':1,'Arena':1,'Academia':1,
                 'Universidade':2,'Catedral':2,'Salão das Guildas':1,
                 'Teatro':3,'Tipografia':3,'Observatório':1,'Ópera':5,'Centro de Mídia':6}


def distancia(c,p,mundo=None):
    return mundo.distancia(c,p) if hasattr(mundo,'distancia') else max(abs(c.x-p[0]),abs(c.y-p[1]))


def _vizinhos(mundo,x,y):
    return mundo.vizinhos(x,y) if hasattr(mundo,'vizinhos') else [(x+dx,y+dy) for dx,dy in VIZINHOS_8]


def componentes(jogo,c):
    partes={'Base':1,'População':min(3,c.populacao//3),
            **{n:v for n,v in BONUS_EDIFICIOS.items() if n in c.construcoes},
            'Festival':2 if jogo.turno<c.festival_ate else 0}
    localizar=getattr(jogo,'jogador_por_id',None)
    j=localizar(c.dono_id) if localizar else next((p for p in getattr(jogo,'jogadores',[]) if p.id==c.dono_id),None)
    if j:
        bonus=MotorModificadores.aplicar(0,'cultura_por_turno',j.modificadores(),'jogador',
                                         {'jogador':j,'cidade':c,'jogo':jogo})
        if bonus: partes['Políticas']=bonus
    return partes


def taxa(jogo,c):
    return 0 if c.em_revolta or c.ocupada(jogo.turno) else sum(componentes(jogo,c).values())


def forca(jogo,c):
    t=taxa(jogo,c)
    return t+min(6,c.cultura_total//20) if t else 0


def influencia(jogo,c,p):
    d=distancia(c,p,getattr(jogo,'mundo',None)); f=forca(jogo,c)
    return max(0,f+6-2*d) if f and d<=RAIO_INFLUENCIA else 0


def custo(c,p,mundo=None):
    return 8+2*distancia(c,p,mundo)


def ocupacoes(jogo):
    return {p:c for c in jogo.cidades for p in c.tiles_territorio}


def candidatos(jogo,c,ocupados=None,unidades=None,acampamentos=None):
    """Só terreno neutro contíguo, nunca centro de cidade/território de outro."""
    if ocupados is None: ocupados=ocupacoes(jogo)
    if unidades is None:
        unidades=defaultdict(set)
        for u in getattr(jogo,'unidades',[]):
            if not u.esta_embarcada: unidades[u.x,u.y].add(u.dono_id)
    if acampamentos is None: acampamentos={(a.x,a.y) for a in getattr(jogo,'acampamentos_barbaros',[]) if a.ativo}
    periferia={p for x,y in c.tiles_territorio for p in _vizinhos(jogo.mundo,x,y)}
    centros={(b.x,b.y) for b in jogo.cidades}
    return sorted((p for p in periferia if p not in ocupados and p not in centros and p not in acampamentos
                   and jogo.mundo.dentro(*p) and distancia(c,p,jogo.mundo)<=RAIO_MAX
                   and jogo.mundo.terreno(*p)!='Água Profunda'
                   and not (unidades.get(p,set())-{c.dono_id})),
                  key=lambda p:(distancia(c,p,jogo.mundo),p))


def proximo(jogo,c):
    return next(iter(candidatos(jogo,c)),None)


def pressao(jogo,c):
    """Snapshot da pressão usado na economia do turno seguinte."""
    j=next((j for j in jogo.jogadores if j.id==c.dono_id),None)
    vals=c.pressao_cultural
    if j is None: return 0,None
    rivais=sorted(((v,k) for k,v in vals.items() if k!=j.uid),reverse=True)
    if not rivais: return 0,None
    v,uid=rivais[0]
    delta=v-vals.get(j.uid,0)
    penalidade=2 if delta>=12 else 1 if delta>=5 else 0
    if c.em_revolta or c.ocupada(jogo.turno): penalidade=0
    return penalidade,uid


def saldo_lealdade(jogo,c):
    if not getattr(c,'pressao_cultural',{}): return 0
    if c.em_revolta or c.ocupada(jogo.turno): return 0
    return -pressao(jogo,c)[0]


def processar(jogo):
    cidades=list(getattr(jogo,'cidades',[]))
    if not cidades: return
    jogadores={j.id:j for j in jogo.jogadores if j.tipo!='barbaro'}
    cidades=[c for c in cidades if c.dono_id in jogadores]
    # Produção simultânea, antes de propostas, sem efeito da ordem de jogadores.
    for c in cidades:
        t=taxa(jogo,c)
        c.cultura_total+=t
        c.cultura_reserva=min(RESERVA_MAX,c.cultura_reserva+t)
    ocupados=ocupacoes(jogo)
    unidades=defaultdict(set)
    for u in getattr(jogo,'unidades',[]):
        if not u.esta_embarcada: unidades[u.x,u.y].add(u.dono_id)
    acampamentos={(a.x,a.y) for a in getattr(jogo,'acampamentos_barbaros',[]) if a.ativo}
    opcoes={}
    for c in cidades:
        if not taxa(jogo,c) or c.cultura_reserva<10: continue
        opcoes[c]=[p for p in candidatos(jogo,c,ocupados,unidades,acampamentos) if c.cultura_reserva>=custo(c,p,jogo.mundo)]
    ganhos=[]
    indisponiveis=set()
    # Cada cidade conquista no máximo um tile; perdedores tentam alternativas.
    # Empates entre povos bloqueiam somente aquele tile neste fechamento.
    while opcoes:
        propostas=defaultdict(list)
        for c,pts in list(opcoes.items()):
            p=next((p for p in pts if p not in indisponiveis),None)
            if p is None: opcoes.pop(c)
            else: propostas[p].append(c)
        if not propostas: break
        for p,lista in sorted(propostas.items()):
            indisponiveis.add(p)
            pesos=[(influencia(jogo,c,p),c) for c in lista]
            maior=max(v for v,_ in pesos)
            melhores=[c for v,c in pesos if v==maior]
            if len({c.dono_id for c in melhores})>1: continue
            c=min(melhores,key=lambda c:str(c.id))
            ganhos.append((c,p))
            opcoes.pop(c)
    for c,p in ganhos:
        c.cultura_reserva-=custo(c,p,jogo.mundo)
        c.tiles_territorio.add(p)
        c.raio_territorio=max(c.raio_territorio,distancia(c,p,jogo.mundo))
        jogo.eventos.emitir(ON_BORDER_EXPANDED,jogo.turno,cidade_id=c.id,raio=c.raio_territorio,novos_tiles=1,tile=p,causa='cultura')
        if jogadores[c.dono_id].humano:
            import diario
            diario.avisar_rotina(jogo,'fronteiras',f'{c.nome}: cultura ampliou a fronteira em {p}.','cidade')
    # A pressão reflete a produção local + patrimônio, atenuada pela distância.
    novas={}
    for c in cidades:
        valores=defaultdict(int)
        for fonte in cidades:
            v=influencia(jogo,fonte,(c.x,c.y))
            if v:
                uid=jogadores[fonte.dono_id].uid
                valores[uid]=min(60,valores[uid]+v)
        novas[c.id]=dict(valores)
    # Caravanas internacionais transportam prestígio de ambas as cidades,
    # sem multiplicá-lo por rotas duplicadas. Instituições especializadas ampliam o efeito.
    import trade
    import institutions
    cache={}; pares=set(); por_id={c.id:c for c in cidades}
    for dono in jogadores.values():
        for r in dono.rotas_comerciais:
            if r.get('parceiro')==dono.uid or trade.estado(jogo,dono,r,cache)[0]!='ativa':continue
            par=tuple(sorted((r['origem'],r['destino'])))
            if par in pares:continue
            pares.add(par)
            if not all(i in por_id for i in par):continue
            for origem,destino in ((par[0],par[1]),(par[1],par[0])):
                c0=por_id[origem]; j0=jogadores[c0.dono_id]
                bonus=min(12,taxa(jogo,c0)//2+max(0,institutions.efeito(j0,'cultura_rota')))
                if bonus>0: novas[destino][j0.uid]=min(60,novas[destino].get(j0.uid,0)+bonus)
    for c in cidades:
        anterior=pressao(jogo,c)
        c.pressao_cultural=novas[c.id]
        atual=pressao(jogo,c)
        if atual[0] and atual!=anterior:
            jogo.eventos.emitir(ON_CULTURE_PRESSURE,jogo.turno,cidade_id=c.id,origem=atual[1],penalidade=atual[0])
            if jogadores[c.dono_id].humano:
                jogo.adicionar_notificacao(f'{c.nome}: pressão cultural rival, −{atual[0]} Lealdade/turno.','cidade')


def carregar(jogo,c,raw):
    # Saves antigos não ganham cultura acumulada fictícia nem perdem tiles.
    def inteiro(v,limite=None):
        v=max(0,v) if type(v) is int else 0
        return min(v,limite) if limite is not None else v
    c.cultura_total=inteiro(raw.get('cultura_total'))
    c.cultura_reserva=min(c.cultura_total,inteiro(raw.get('cultura_reserva'),RESERVA_MAX))
    uids={j.uid for j in jogo.jogadores if j.tipo!='barbaro'}
    vals=raw.get('pressao_cultural',{})
    c.pressao_cultural={uid:min(60,v) for uid,v in vals.items() if uid in uids and type(v) is int and v>0} if isinstance(vals,dict) else {}
