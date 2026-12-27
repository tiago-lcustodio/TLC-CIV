"""Religião: crenças, fundação, pressão local e difusão."""
from data import CRENCAS, TECNOLOGIAS
from events import ON_RELIGION_FOUNDED, ON_RELIGION_SPREAD, ON_RELIGION_CHANGED
import diplomacy
import trade
import institutions

CUSTO_FUNDACAO=40
CUSTO_DIFUSAO=20
RAIO_PASSIVO=5
RAIO_ATIVO=8
LIMIAR=10
MAX_PRESSAO=100
MAX_NOME=28
EMBLEMAS=dict(zip(CRENCAS,('Sol','Forja','Estrela','Chama','Laço')))

def nome_padrao(jogo,j,c):
    nome=f'Tradição de {c.nome}'[:MAX_NOME]
    usados={r['nome'].casefold() for r in religioes(jogo).values()}
    if nome.casefold() not in usados: return nome
    suf=f' · {j.uid}'
    return nome[:MAX_NOME-len(suf)]+suf

def verificar_nome(jogo,nome):
    if not isinstance(nome,str) or not nome.strip() or len(nome.strip())>MAX_NOME or not all(x.isprintable() for x in nome):
        return False,'Digite um nome de 1 a 28 caracteres.'
    if any(nome.strip().casefold()==r['nome'].casefold() for r in religioes(jogo).values()):
        return False,'Esse nome religioso já existe.'
    return True,''

def identidade(jogo,uid):
    r=religioes(jogo).get(uid)
    j=next((j for j in jogo.jogadores if j.uid==uid),None)
    if not r or not j: return None
    # A cor da civilização de origem não muda quando a cidade é conquistada.
    return dict(nome=r['nome'],emblema=EMBLEMAS[r['crenca']],cor=tuple(j.cor),crenca=r['crenca'])

def conhecida(jogo,j,uid):
    if uid==j.uid: return True
    return uid in j.contatos_diplomaticos or any(
        uid in c.pressao_religiosa and (c.dono_id==j.id or (c.x,c.y) in j.visivel)
        for c in jogo.cidades)

def sagradas(jogo,c):
    return [uid for uid,r in religioes(jogo).items() if r['cidade_sagrada']==c.id]


def validar_catalogo():
    for nome,c in CRENCAS.items():
        if c['recurso'] not in ('alimento','producao','ciencia','fe','ouro') or c['bonus']<=0:
            raise ValueError(f'Crença inválida: {nome}')

def caracteristica(j):
    r=getattr(j,'religiao_fundada',None)
    return CRENCAS.get(r.get('crenca'),{}) if r else {}


def religioes(jogo):
    return {j.uid:j.religiao_fundada for j in jogo.jogadores if getattr(j,'religiao_fundada',None)}


def predominante(cidade):
    valores=sorted(((v,k) for k,v in cidade.pressao_religiosa.items() if v>=LIMIAR),reverse=True)
    if not valores or (len(valores)>1 and valores[0][0]==valores[1][0]): return None
    return valores[0][1]


def nome_religiao(jogo,uid):
    return religioes(jogo).get(uid,{}).get('nome','Sem religião predominante')


def bonus_cidade(jogo,cidade):
    registro=religioes(jogo).get(predominante(cidade))
    crenca=CRENCAS.get(registro['crenca']) if registro else None
    return {crenca['recurso']:crenca['bonus']} if crenca else {}


def estavel(jogo,c):
    return not c.em_revolta and not c.ocupada(jogo.turno)


def verificar_fundacao(jogo,j,c,crenca):
    if j.tipo!='civilizacao': return False,'Somente civilizações fundam religiões.'
    if j.religiao_fundada: return False,'Já fundou uma religião.'
    if crenca not in CRENCAS: return False,'Crença desconhecida.'
    if 'Cerimonial' not in j.tecnologias: return False,'Requer Cerimonial.'
    if c not in j.cidades or c.dono_id!=j.id: return False,'Escolha uma cidade própria.'
    if 'Templo' not in c.construcoes: return False,'Requer Templo na cidade.'
    if not estavel(jogo,c): return False,'Cidade em revolta ou ocupação.'
    if j.fe<CUSTO_FUNDACAO: return False,'Requer 40 de Fé.'
    return True,''


def _mudanca(jogo,c,anterior):
    atual=predominante(c)
    if atual!=anterior:
        jogo.eventos.emitir(ON_RELIGION_CHANGED,jogo.turno,cidade_id=c.id,anterior=anterior,atual=atual)
        dono=jogo.jogador_por_id(c.dono_id)
        if dono and dono.humano:
            jogo.adicionar_notificacao(f'{c.nome}: {nome_religiao(jogo,atual)}.')


def fundar(jogo,j,c,crenca,nome=None):
    ok,motivo=verificar_fundacao(jogo,j,c,crenca)
    if not ok: return False,motivo
    nome=nome_padrao(jogo,j,c) if nome is None else nome.strip() if isinstance(nome,str) else nome
    ok,motivo=verificar_nome(jogo,nome)
    if not ok: return False,motivo
    if not j.gastar_recurso_global('fe',CUSTO_FUNDACAO): return False,'Fé insuficiente.'
    anterior=predominante(c)
    r={'nome':nome, 'crenca':crenca,'cidade_sagrada':c.id,'turno':jogo.turno}
    j.religiao_fundada=r
    c.pressao_religiosa={k:v//2 for k,v in c.pressao_religiosa.items() if v//2>0}
    c.pressao_religiosa[j.uid]=60+CRENCAS[crenca].get('pressao_inicial',0)
    jogo.eventos.emitir(ON_RELIGION_FOUNDED,jogo.turno,jogador=j.uid,cidade_id=c.id,crenca=crenca,nome=r['nome'])
    _mudanca(jogo,c,anterior)
    return True,f'{r["nome"]} fundada em {c.nome}.'


def distancia(a,b,mundo=None):
    return mundo.distancia(a,b) if hasattr(mundo,'distancia') else max(abs(a.x-b.x),abs(a.y-b.y))


def origem_difusao(jogo,j,destino):
    mundo=getattr(jogo,'mundo',None)
    fontes=[c for c in j.cidades if c is not destino and 'Templo' in c.construcoes
            and estavel(jogo,c) and predominante(c)==j.uid
            and distancia(c,destino,mundo)<=RAIO_ATIVO+caracteristica(j).get('alcance',0)]
    return min(fontes,key=lambda c:(distancia(c,destino,mundo),str(c.id))) if fontes else None


def verificar_difusao(jogo,j,destino):
    if not j.religiao_fundada: return False,'Funde uma religião primeiro.'
    if destino not in jogo.cidades: return False,'Cidade inexistente.'
    if j.religiao_ultima_difusao==jogo.turno: return False,'Uma difusão por turno.'
    custo=max(5,CUSTO_DIFUSAO+caracteristica(j).get('custo_difusao',0)+institutions.efeito(j,'difusao_custo'))
    if j.fe<custo: return False,f'Requer {custo} de Fé.'
    if not estavel(jogo,destino): return False,'Cidade em revolta ou ocupação.'
    if destino.dono_id!=j.id:
        outro=jogo.jogador_por_id(destino.dono_id)
        if (destino.x,destino.y) not in j.explorado: return False,'Cidade não explorada.'
        if not diplomacy.fronteiras_abertas(j,outro): return False,'Requer fronteiras abertas.'
    if destino.pressao_religiosa.get(j.uid,0)>=MAX_PRESSAO: return False,'Influência máxima.'
    if origem_difusao(jogo,j,destino) is None: return False,'Requer Templo próprio seguidor da religião em até 8 tiles.'
    return True,''


def difundir(jogo,j,destino):
    ok,motivo=verificar_difusao(jogo,j,destino)
    if not ok: return False,motivo
    origem=origem_difusao(jogo,j,destino)
    custo=max(5,CUSTO_DIFUSAO+caracteristica(j).get('custo_difusao',0)+institutions.efeito(j,'difusao_custo'))
    if not j.gastar_recurso_global('fe',custo): return False,'Fé insuficiente.'
    anterior=predominante(destino)
    destino.pressao_religiosa=prever_difusao(j,destino)
    j.religiao_ultima_difusao=jogo.turno
    jogo.eventos.emitir(ON_RELIGION_SPREAD,jogo.turno,jogador=j.uid,origem=origem.id,destino=destino.id)
    _mudanca(jogo,destino,anterior)
    return True,f'Influência difundida em {destino.nome}.'


def prever_difusao(j,destino):
    valores={k:max(0,v-10) if k!=j.uid else v for k,v in destino.pressao_religiosa.items()}
    valores[j.uid]=min(MAX_PRESSAO,valores.get(j.uid,0)+25+caracteristica(j).get('difusao',0)+institutions.efeito(j,'difusao_ativa'))
    return {k:v for k,v in valores.items() if v>0}


def fontes_passivas(jogo):
    """Snapshot simultâneo: proximidade e caravanas efetivamente ativas."""
    registros=religioes(jogo)
    cidades=list(jogo.cidades)
    antes={c.id:predominante(c) for c in cidades}
    fontes=[c for c in cidades if antes[c.id] in registros and estavel(jogo,c)]
    entradas={c.id:[] for c in cidades}
    por_id={c.id:c for c in cidades}
    mundo=getattr(jogo,'mundo',None)
    for c in cidades:
        if not estavel(jogo,c): continue
        for f in fontes:
            if f is not c and distancia(f,c,mundo)<=RAIO_PASSIVO:
                entradas[c.id].append((antes[f.id],f.id,'proximidade'))
        for uid,r in registros.items():
            if r['cidade_sagrada']==c.id: entradas[c.id].append((uid,c.id,'sagrada'))
    cache={}
    pares=set()
    for j in jogo.jogadores:
        for r in j.rotas_comerciais:
            if r.get('tipo')!='caravana' or trade.estado(jogo,j,r,cache)[0]!='ativa': continue
            a,b=r['origem'],r['destino']
            par=tuple(sorted((a,b)))
            if par in pares: continue
            pares.add(par)
            for origem,destino in ((a,b),(b,a)):
                if origem in por_id and destino in entradas and antes.get(origem) in registros:
                    entradas[destino].append((antes[origem],origem,'caravana'))
    return entradas


def projecao(jogo,c,entradas=None):
    """Pressão prevista, com decomposição exata dos ganhos e decaimento."""
    if entradas is None: entradas=fontes_passivas(jogo).get(c.id,[])
    registros=religioes(jogo)
    anterior=predominante(c)
    resultado={}
    for uid in sorted((set(c.pressao_religiosa)|{e[0] for e in entradas}) & registros.keys()):
        atual=c.pressao_religiosa.get(uid,0)
        fontes=[(cid,tipo) for u,cid,tipo in entradas if u==uid]
        perto=min(4,2*sum(t=='proximidade' for _,t in fontes))
        comercio=min(2,2*sum(t=='caravana' for _,t in fontes))
        sagrada=2*sum(t=='sagrada' for _,t in fontes)
        concorrencia=sum(1 for u,_,tipo in entradas if u!=uid and tipo in ('proximidade','caravana'))
        perda=(0 if anterior==uid else 1)+min(2,concorrencia//2)
        futuro=max(0,min(MAX_PRESSAO,atual+perto+comercio+sagrada-perda)) if estavel(jogo,c) else atual
        resultado[uid]=dict(atual=atual,futuro=futuro,perto=perto,comercio=comercio,sagrada=sagrada,
                            perda=perda,fontes=fontes)
    return resultado


def processar(jogo):
    if not religioes(jogo): return
    cidades=list(jogo.cidades)
    antes={c.id:predominante(c) for c in cidades}
    entradas=fontes_passivas(jogo)
    novas={c.id:{uid:d['futuro'] for uid,d in projecao(jogo,c,entradas[c.id]).items() if d['futuro']>0}
           for c in cidades if estavel(jogo,c)}
    for c in cidades:
        if c.id in novas: c.pressao_religiosa=novas[c.id]
    for c in cidades:
        if c.id in novas: _mudanca(jogo,c,antes[c.id])


def escolher_crenca(j):
    import strategy
    if j.ouro<10:return 'Hospitalidade'
    if j.guerras:return 'Ofícios devocionais'
    return {'religiao':'Oferendas comunitárias','ciencia':'Tradição do conhecimento','ouro':'Hospitalidade',
            'militar':'Ofícios devocionais','expansao':'Colheitas sagradas','cultura':'Tradição do conhecimento'}.get(strategy.objetivo(j),'Colheitas sagradas')


def processar_cpu(jogo,jogadores=None,automatizado=False):
    for j in jogo.jogadores if jogadores is None else jogadores:
        if (j.humano and not automatizado) or j.tipo!='civilizacao' or not j.cidades: continue
        if not j.religiao_fundada:
            for c in sorted(j.cidades,key=lambda c:(not c.capital,str(c.id))):
                if fundar(jogo,j,c,escolher_crenca(j))[0]: break
            continue
        candidatos=[c for c in jogo.cidades if predominante(c)!=j.uid and verificar_difusao(jogo,j,c)[0]]
        if candidatos:
            import strategy
            import ai_quality
            def pontos(c):
                atual=c.pressao_religiosa.get(j.uid,0)
                futuro=prever_difusao(j,c)
                converte=futuro.get(j.uid,0)>=LIMIAR and futuro.get(j.uid,0)>max((v for k,v in futuro.items() if k!=j.uid),default=0)
                externo=c.dono_id!=j.id
                return 40*int(converte)+c.populacao*2+atual*.1+(16 if externo and strategy.objetivo(j)=='religiao' else 10 if not externo else 0)
            c=ai_quality.escolher(jogo,j,sorted(candidatos,key=lambda c:(-pontos(c),str(c.id))))
            if c is not None: difundir(jogo,j,c)


def carregar_fundacao(raw):
    if not isinstance(raw,dict) or raw.get('crenca') not in CRENCAS or not raw.get('cidade_sagrada'): return None
    return {'nome':str(raw.get('nome','Tradição religiosa')), 'crenca':raw['crenca'],
            'cidade_sagrada':raw['cidade_sagrada'], 'turno':int(raw.get('turno',0))}


def carregar_pressao(jogo,raw):
    registros=religioes(jogo)
    if not isinstance(raw,dict): return {}
    return {k:min(MAX_PRESSAO,v) for k,v in raw.items() if k in registros and type(v) is int and v>0}
