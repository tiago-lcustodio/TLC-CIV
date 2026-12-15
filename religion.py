"""Religião: crenças, fundação, pressão local e difusão."""
from data import CRENCAS, TECNOLOGIAS
from events import ON_RELIGION_FOUNDED, ON_RELIGION_SPREAD, ON_RELIGION_CHANGED
import diplomacy

CUSTO_FUNDACAO=40
CUSTO_DIFUSAO=20
RAIO_PASSIVO=5
RAIO_ATIVO=8
LIMIAR=10
MAX_PRESSAO=100


def validar_catalogo():
    for nome,c in CRENCAS.items():
        if c['recurso'] not in ('alimento','producao','ciencia','fe','ouro') or c['bonus']<=0:
            raise ValueError(f'Crença inválida: {nome}')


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


def fundar(jogo,j,c,crenca):
    ok,motivo=verificar_fundacao(jogo,j,c,crenca)
    if not ok: return False,motivo
    if not j.gastar_recurso_global('fe',CUSTO_FUNDACAO): return False,'Fé insuficiente.'
    anterior=predominante(c)
    r={'nome':f'Tradição de {c.nome}', 'crenca':crenca,'cidade_sagrada':c.id,'turno':jogo.turno}
    j.religiao_fundada=r
    c.pressao_religiosa={k:v//2 for k,v in c.pressao_religiosa.items() if v//2>0}
    c.pressao_religiosa[j.uid]=60
    jogo.eventos.emitir(ON_RELIGION_FOUNDED,jogo.turno,jogador=j.uid,cidade_id=c.id,crenca=crenca,nome=r['nome'])
    _mudanca(jogo,c,anterior)
    return True,f'{r["nome"]} fundada em {c.nome}.'


def distancia(a,b):
    return max(abs(a.x-b.x),abs(a.y-b.y))


def origem_difusao(jogo,j,destino):
    fontes=[c for c in j.cidades if c is not destino and 'Templo' in c.construcoes
            and estavel(jogo,c) and predominante(c)==j.uid and distancia(c,destino)<=RAIO_ATIVO]
    return min(fontes,key=lambda c:(distancia(c,destino),str(c.id))) if fontes else None


def verificar_difusao(jogo,j,destino):
    if not j.religiao_fundada: return False,'Funde uma religião primeiro.'
    if destino not in jogo.cidades: return False,'Cidade inexistente.'
    if j.religiao_ultima_difusao==jogo.turno: return False,'Uma difusão por turno.'
    if j.fe<CUSTO_DIFUSAO: return False,'Requer 20 de Fé.'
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
    if not j.gastar_recurso_global('fe',CUSTO_DIFUSAO): return False,'Fé insuficiente.'
    anterior=predominante(destino)
    destino.pressao_religiosa={k:max(0,v-10) if k!=j.uid else v for k,v in destino.pressao_religiosa.items()}
    destino.pressao_religiosa[j.uid]=min(MAX_PRESSAO,destino.pressao_religiosa.get(j.uid,0)+25)
    destino.pressao_religiosa={k:v for k,v in destino.pressao_religiosa.items() if v>0}
    j.religiao_ultima_difusao=jogo.turno
    jogo.eventos.emitir(ON_RELIGION_SPREAD,jogo.turno,jogador=j.uid,origem=origem.id,destino=destino.id)
    _mudanca(jogo,destino,anterior)
    return True,f'Influência difundida em {destino.nome}.'


def processar(jogo):
    registros=religioes(jogo)
    if not registros: return
    cidades=list(getattr(jogo,'cidades',[]))
    antes={c.id:predominante(c) for c in cidades}
    fontes=[(c,antes[c.id]) for c in cidades if antes[c.id] in registros and estavel(jogo,c)]
    novas={}
    for c in cidades:
        if not estavel(jogo,c): continue
        ganhos={}
        for fonte,uid in fontes:
            if fonte is not c and distancia(fonte,c)<=RAIO_PASSIVO:
                ganhos[uid]=min(4,ganhos.get(uid,0)+2)
        for uid,r in registros.items():
            if r['cidade_sagrada']==c.id: ganhos[uid]=ganhos.get(uid,0)+2
        valores={}
        for uid in sorted((set(c.pressao_religiosa)|set(ganhos)) & registros.keys()):
            v=c.pressao_religiosa.get(uid,0)+ganhos.get(uid,0)-(0 if uid==antes[c.id] else 1)
            if v>0: valores[uid]=min(MAX_PRESSAO,v)
        novas[c.id]=valores
    for c in cidades:
        if c.id in novas: c.pressao_religiosa=novas[c.id]
    for c in cidades:
        if c.id in novas: _mudanca(jogo,c,antes[c.id])


def escolher_crenca(j):
    if j.ouro<10: return 'Hospitalidade'
    if set(TECNOLOGIAS)-j.tecnologias: return 'Tradição do conhecimento'
    if j.guerras: return 'Ofícios devocionais'
    return 'Colheitas sagradas'


def processar_cpu(jogo,jogadores=None,automatizado=False):
    for j in jogo.jogadores if jogadores is None else jogadores:
        if (j.humano and not automatizado) or j.tipo!='civilizacao' or not j.cidades: continue
        if not j.religiao_fundada:
            for c in sorted(j.cidades,key=lambda c:(not c.capital,str(c.id))):
                if fundar(jogo,j,c,escolher_crenca(j))[0]: break
            continue
        candidatos=[c for c in jogo.cidades if predominante(c)!=j.uid and verificar_difusao(jogo,j,c)[0]]
        if candidatos:
            c=min(candidatos,key=lambda c:(c.dono_id!=j.id,-c.pressao_religiosa.get(j.uid,0),str(c.id)))
            difundir(jogo,j,c)


def carregar_fundacao(raw):
    if not isinstance(raw,dict) or raw.get('crenca') not in CRENCAS or not raw.get('cidade_sagrada'): return None
    return {'nome':str(raw.get('nome','Tradição religiosa')), 'crenca':raw['crenca'],
            'cidade_sagrada':raw['cidade_sagrada'], 'turno':int(raw.get('turno',0))}


def carregar_pressao(jogo,raw):
    registros=religioes(jogo)
    if not isinstance(raw,dict): return {}
    return {k:min(MAX_PRESSAO,v) for k,v in raw.items() if k in registros and type(v) is int and v>0}
