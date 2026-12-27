"""Relações assimétricas de cidades-estado; motor sem dependência gráfica."""
import diplomacy
import trade
from events import ON_DIPLOMACY

MAX_INFLUENCIA=100
REQUISITOS={'protecao':(20,30,0),'vassalagem':(50,60,15),'integracao':(85,80,20)}
TRIBUTO=2


def estados(jogo):
    return [j for j in jogo.jogadores if j.tipo=='cidade_estado' and j.cidades and not j.integrada_a]


def encontrar(jogo,uid):
    return next((j for j in jogo.jogadores if j.uid==uid),None)


def influencia(a,b):
    return b.influencia.get(a.uid,0)


def patrono(jogo,b):
    return encontrar(jogo,b.pacto_estado['patrono']) if b.pacto_estado else None


def situacao(jogo,b):
    if b.integrada_a: return 'Integrada'
    if not b.cidades: return 'Sem cidades'
    if not b.pacto_estado: return 'Independente'
    p=patrono(jogo,b)
    nome=p.civilizacao if p else '—'
    return ('Protegida por ' if b.pacto_estado['tipo']=='protecao' else 'Vassala de ')+nome


def _evento(jogo,b,a,acao,texto):
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao=acao,origem=a.uid if a else None,destino=b.uid)
    if a and a.humano: jogo.adicionar_notificacao(texto)
    return True,texto


def verificar(jogo,a,b,tipo):
    if tipo not in REQUISITOS or a.tipo!='civilizacao' or b.tipo!='cidade_estado' or b.integrada_a or not a.cidades or not b.cidades:
        return False,'Requer uma civilização e uma cidade-estado ativa.'
    if not diplomacy.conhecidos(a,b) or not diplomacy.fronteiras_abertas(a,b):
        return False,'Requer contato e fronteiras abertas.'
    if b.guerras or a.guerras:
        return False,'Requer paz de ambos os povos.'
    pacto=b.pacto_estado
    if tipo=='protecao' and pacto:
        return False,'Já existe um patrono exclusivo.'
    if tipo!='protecao' and (not pacto or pacto['patrono']!=a.uid or pacto['tipo']!=('protecao' if tipo=='vassalagem' else 'vassalagem')):
        return False,'Requer proteção própria.' if tipo=='vassalagem' else 'Requer vassalagem própria.'
    inf,hum,tempo=REQUISITOS[tipo]
    if influencia(a,b)<inf: return False,f'Requer {inf} de influência.'
    if b.humor_com(a.uid)<hum: return False,f'Requer relação +{hum}.'
    if pacto and jogo.turno-pacto['desde']<tempo: return False,f'Requer {tempo} turnos no vínculo atual.'
    if tipo=='integracao':
        if 'Organização Cívica' not in a.tecnologias: return False,'Requer Organização Cívica.'
        if not diplomacy.vizinhos(jogo,a,b): return False,'Requer fronteiras territoriais adjacentes.'
        if any(c.em_revolta or c.ocupada(jogo.turno) or c.felicidade<0 or c.lealdade<0 for c in b.cidades):
            return False,'Requer cidades estáveis, sem ocupação.'
    return True,''


def firmar(jogo,a,b,tipo):
    ok,motivo=verificar(jogo,a,b,tipo)
    if not ok: return False,motivo
    if tipo=='integracao': return integrar(jogo,a,b)
    b.pacto_estado={'patrono':a.uid,'tipo':tipo,'desde':jogo.turno}
    return _evento(jogo,b,a,tipo,f'{b.nome}: {situacao(jogo,b)}.')


def romper(jogo,b,motivo='Vínculo encerrado.'):
    a=patrono(jogo,b)
    if not b.pacto_estado: return False,'Não há vínculo ativo.'
    b.pacto_estado=None
    if a:
        b.influencia[a.uid]=max(0,influencia(a,b)-20)
    return _evento(jogo,b,a,'rompimento_estado',f'{b.nome}: {motivo}')


def renunciar(jogo,a,b):
    if not b.pacto_estado or b.pacto_estado['patrono']!=a.uid:
        return False,'Somente o patrono pode renunciar.'
    return romper(jogo,b,'Proteção/vassalagem encerrada pelo patrono.')


def reconciliar(jogo):
    for b in jogo.jogadores:
        if b.tipo!='cidade_estado' or not b.pacto_estado: continue
        a=patrono(jogo,b)
        if not a or a.tipo!='civilizacao' or not a.cidades or not b.cidades or b.integrada_a or not diplomacy.fronteiras_abertas(a,b):
            romper(jogo,b,'Vínculo perdido por mudança política ou territorial.')


def antes_guerra(jogo,a,b):
    # Traição direta ou iniciativa ofensiva da própria cidade-estado rompe vínculo.
    if a.tipo=='cidade_estado' and a.pacto_estado:
        romper(jogo,a,'O vínculo terminou por declaração ofensiva de guerra.')
    if b.tipo=='cidade_estado' and b.pacto_estado and b.pacto_estado['patrono']==a.uid:
        romper(jogo,b,'O patrono declarou guerra.')
    if a.tipo=='cidade_estado' and b.tipo=='civilizacao':
        a.influencia[b.uid]=0
    if b.tipo=='cidade_estado' and a.tipo=='civilizacao':
        b.influencia[a.uid]=0


def defender(jogo,agressor,b):
    if b.tipo!='cidade_estado' or not b.pacto_estado: return
    a=patrono(jogo,b)
    if not a or a is agressor or not a.cidades or agressor.tipo=='barbaro': return
    if diplomacy.em_guerra(a,agressor): return
    # Compromisso defensivo explícito. Respeita tréguas existentes.
    if diplomacy.tregua_restante(jogo,a,agressor):
        romper(jogo,b,'Patrono impedido de intervir por trégua vigente.')
        return
    if not diplomacy.conhecidos(a,agressor): diplomacy.registrar(jogo,a,agressor)
    ok,_=diplomacy.declarar_guerra(jogo,a,agressor,defesa_estado=True)
    if not ok: romper(jogo,b,'Patrono não pôde cumprir a defesa.')
    else: _evento(jogo,b,a,'defesa_estado',f'{a.civilizacao} entrou na guerra em defesa de {b.nome}.')


def integrar(jogo,a,b):
    ok,motivo=verificar(jogo,a,b,'integracao')
    if not ok: return False,motivo
    import siege
    # Retira vínculo antes da transferência para não gerar rompimento espúrio.
    b.pacto_estado=None
    cidades=list(b.cidades)
    for c in cidades:
        siege.transferir_propriedade(jogo,c,a)
        c.lealdade=10
    for u in list(b.unidades):
        b.unidades.remove(u)
        u.dono_id=a.id
        u.cancelar_rota()
        u.movimento=0
        if u not in a.unidades: a.unidades.append(u)
    # Tesouro e recursos globais não são apropriados. Registro histórico permanece.
    b.integrada_a=a.uid
    b.influencia.clear()
    for outro in jogo.jogadores:
        if outro is b: continue
        trade.cancelar_entre(jogo,b,outro)
        for campo in ('contatos_diplomaticos','fronteiras_abertas','aliancas'):
            getattr(outro,campo).discard(b.uid)
            getattr(b,campo).discard(outro.uid)
        for campo in ('guerras','treguas','humor_relacoes','ultimos_presentes','ultimas_trocas'):
            getattr(outro,campo).pop(b.uid,None)
            getattr(b,campo).pop(outro.uid,None)
    jogo.atualizar_visibilidade_todos()
    return _evento(jogo,b,a,'integracao_estado',f'{b.nome} integrou-se pacificamente aos {a.civilizacao}.')


def processar(jogo):
    """Uma chamada por fechamento global após comércio e manutenção."""
    reconciliar(jogo)
    civs=sorted((j for j in jogo.jogadores if j.tipo=='civilizacao' and j.cidades),key=lambda j:j.uid)
    for b in estados(jogo):
        for a in civs:
            if not diplomacy.conhecidos(a,b): continue
            atual=influencia(a,b)
            if diplomacy.em_guerra(a,b):
                novo=0
            elif diplomacy.fronteiras_abertas(a,b) and b.humor_com(a.uid)>=10:
                rota=any(r['parceiro']==b.uid and trade.estado(jogo,a,r)[0]=='ativa' for r in a.rotas_comerciais)
                rota=rota or any(r['parceiro']==a.uid and trade.estado(jogo,b,r)[0]=='ativa' for r in b.rotas_comerciais)
                novo=min(MAX_INFLUENCIA,atual+1+int(rota))
            else: novo=max(0,atual-2)
            if novo: b.influencia[a.uid]=novo
            else: b.influencia.pop(a.uid,None)
        a=patrono(jogo,b)
        if a and (b.humor_com(a.uid)<10 or influencia(a,b)==0):
            romper(jogo,b,'Vínculo perdido por falta de confiança e influência.')
            a=None
        if a and b.pacto_estado['tipo']=='vassalagem' and b.gastar_recurso_global('ouro',TRIBUTO):
            a.ouro+=TRIBUTO
        # A IA usa as mesmas regras e nunca assume compromissos pelo humano.
        if a:
            if not a.humano:
                firmar(jogo,a,b,'integracao' if b.pacto_estado['tipo']=='vassalagem' else 'vassalagem')
        else:
            candidatos=sorted((j for j in civs if not j.humano),key=lambda j:(-influencia(j,b),-b.humor_com(j.uid),j.uid))
            for j in candidatos:
                if firmar(jogo,j,b,'protecao')[0]: break


def normalizar(jogo):
    # Após carregar todas as entidades: descarta referências inexistentes sem emitir eventos.
    civs={j.uid:j for j in jogo.jogadores if j.tipo=='civilizacao'}
    for b in jogo.jogadores:
        if b.tipo!='cidade_estado': continue
        b.influencia={uid:v for uid,v in b.influencia.items() if uid in civs}
        if b.pacto_estado:
            a=civs.get(b.pacto_estado['patrono'])
            if not a or not a.cidades or not b.cidades or not diplomacy.fronteiras_abertas(a,b) or b.pacto_estado['desde']>jogo.turno:
                b.pacto_estado=None


def carregar(j,raw):
    if j.tipo!='cidade_estado': return
    dados=raw.get('influencia_estado',{})
    if isinstance(dados,dict):
        j.influencia={k:min(MAX_INFLUENCIA,v) for k,v in dados.items() if isinstance(k,str) and type(v) is int and v>0}
    p=raw.get('pacto_estado')
    if isinstance(p,dict) and p.get('tipo') in ('protecao','vassalagem') and isinstance(p.get('patrono'),str) and type(p.get('desde')) is int and p['desde']>=0:
        j.pacto_estado=dict(p)
    if isinstance(raw.get('integrada_a'),str):
        j.integrada_a=raw['integrada_a']; j.pacto_estado=None; j.influencia.clear()
