"""Comércio terrestre: conexões locais gratuitas e caravanas com trajeto real."""
from collections import deque
import diplomacy
import institutions
from events import ON_TRADE
from world import VIZINHOS_8

CUSTO_ROTA=10
DURACAO_ROTA=20
ALCANCE_ROTA=12
LIMITE_CAMINHO=18
LIMITE_MAXIMO=42
ALCANCE_LOCAL=5
LIMITE_LOCAL=7
PASSOS_CARAVANA=2
OURO_ORIGEM=3
OURO_DESTINO=1
OURO_LOCAL=1

def alcance(j):
    if 'Globalização' in j.tecnologias:return 28
    if 'Ferrovias' in j.tecnologias:return 22
    if 'Cartografia' in j.tecnologias:return 17
    return ALCANCE_ROTA


def limite_caminho(j):
    return min(LIMITE_MAXIMO,alcance(j)*3//2)


def custo_rota(j):
    return max(5,CUSTO_ROTA+institutions.efeito(j,'caravana_custo'))


def duracao_rota(j):
    return 30 if 'Globalização' in j.tecnologias else 25 if 'Cartografia' in j.tecnologias else DURACAO_ROTA


def renda_externa(j):
    return max(1,OURO_ORIGEM+max(-1,min(3,institutions.efeito(j,'comercio_externo'))))


def distancia(a,b,mundo=None):
    if hasattr(mundo,'distancia'): return mundo.distancia(a,b)
    ax,ay=(a.x,a.y) if hasattr(a,'x') else a
    bx,by=(b.x,b.y) if hasattr(b,'x') else b
    return max(abs(ax-bx),abs(ay-by))

def _vizinhos(mundo,x,y):
    return mundo.vizinhos(x,y) if hasattr(mundo,'vizinhos') else [(x+dx,y+dy) for dx,dy in VIZINHOS_8 if mundo.dentro(x+dx,y+dy)]

def _adjacentes(mundo,a,b):
    return mundo.adjacentes(a,b) if hasattr(mundo,'adjacentes') else max(abs(a[0]-b[0]),abs(a[1]-b[1]))==1

def _manhattan(mundo,a,b):
    dx=abs(a[0]-b[0])
    if hasattr(mundo,'largura'): dx=min(dx,mundo.largura-dx)
    return dx+abs(a[1]-b[1])

def _ocupada(c,jogo):
    return c.em_revolta or c.ocupada(jogo.turno)

def _par(a,b):
    return tuple(sorted((a,b)))

def bloqueios(jogo,j,local=False):
    """Comerciantes não usam território de guerra, mesmo que tropas possam."""
    pontos=set()
    for c in jogo.cidades:
        if c.dono_id==j.id: continue
        outro=jogo.jogador_por_id(c.dono_id)
        if local or not diplomacy.fronteiras_abertas(j,outro):
            pontos.update(jogo.territorio_cidade(c))
            pontos.add((c.x,c.y))
    pontos.update((a.x,a.y) for a in getattr(jogo,'acampamentos_barbaros',[]) if a.ativo and (a.x,a.y) in j.visivel)
    return pontos

def caminho(jogo,j,a,b,limite,local=False,impedidos=None):
    """BFS limitada por passos, apenas terreno terrestre explorado."""
    origem=(a.x,a.y); destino=(b.x,b.y)
    bloqueados=bloqueios(jogo,j,local) if impedidos is None else impedidos
    if destino in bloqueados or destino not in j.explorado: return []
    pais={origem:None}; fila=deque([(origem,0)])
    while fila:
        p,d=fila.popleft()
        if p==destino:
            rota=[]
            while p is not None:
                rota.append(p); p=pais[p]
            return list(reversed(rota))
        if d>=limite: continue
        # Prefere passos diretamente voltados ao destino em empates.
        viz=_vizinhos(jogo.mundo,*p)
        viz.sort(key=lambda q:(distancia(q,destino,jogo.mundo),_manhattan(jogo.mundo,q,destino),q))
        for q in viz:
            if q in pais or q in bloqueados or q not in j.explorado or not jogo.mundo.passavel(*q): continue
            pais[q]=p; fila.append((q,d+1))
    return []

def _trajeto(rota):
    return [tuple(p) for p in rota.get('caminho',[])]

def _caminho_valido(jogo,j,rota,a,b,local=False,impedidos=None):
    pts=_trajeto(rota)
    if len(pts)<2 or pts[0]!=(a.x,a.y) or pts[-1]!=(b.x,b.y): return False
    if impedidos is None: impedidos=bloqueios(jogo,j,local)
    return all(p not in impedidos and p in j.explorado and jogo.mundo.passavel(*p) for p in pts) and all(
        _adjacentes(jogo.mundo,x,y) for x,y in zip(pts,pts[1:]))

def estado(jogo,j,rota,cache=None):
    """Estado compartilhado por painel, economia, auditoria e pontuação."""
    a=jogo.cidade_por_id(rota['origem'])
    b=jogo.cidade_por_id(rota['destino'])
    tipo=rota.get('tipo','legada')
    local=tipo=='local'
    if not local and jogo.turno>=rota['fim']:
        return 'encerrada','Prazo concluído.',None
    if a is None or b is None or a.dono_id!=j.id or (not local and 'Mercado' not in a.construcoes):
        return 'encerrada','Origem perdida ou sem Mercado.',None
    outro=jogo.jogador_por_id(b.dono_id)
    if outro is None or outro.uid!=rota['parceiro'] or (local and outro.id!=j.id):
        return 'encerrada','Destino mudou de proprietário.',None
    if outro.id!=j.id and not diplomacy.fronteiras_abertas(j,outro):
        return 'encerrada','Fronteiras fechadas ou guerra.',None
    if _ocupada(a,jogo) or _ocupada(b,jogo):
        return 'suspensa','Cidade em revolta ou ocupação.',outro
    if tipo in ('local','caravana'):
        impedidos=None
        if cache is not None:
            chave=(j.id,local)
            if chave not in cache: cache[chave]=bloqueios(jogo,j,local)
            impedidos=cache[chave]
        if not _caminho_valido(jogo,j,rota,a,b,local,impedidos):
            return 'suspensa','Trajeto comercial bloqueado.',outro
    if tipo=='caravana' and rota['passo']<len(rota['caminho'])-1:
        return 'em_viagem','Construindo estrada.',outro
    return 'ativa','',outro

def _evento(jogo,j,r,acao,motivo=None):
    dados=dict(acao=acao,jogador=j.uid,origem=r['origem'],destino=r['destino'])
    if motivo: dados['motivo']=motivo
    jogo.eventos.emitir(ON_TRADE,jogo.turno,**dados)

def _estrada(jogo,pontos):
    for p in pontos:
        jogo.mundo.construir_estrada(*p)

def sincronizar_locais(jogo,jogadores=None):
    """Floresta de ligações curtas: evita multiplicar receita por ciclos."""
    # Testes isolados e saves antigos podem não ter mapa completo.
    if not hasattr(getattr(jogo,'mundo',None),'passavel'): return
    for j in jogo.jogadores if jogadores is None else jogadores:
        if j.tipo=='barbaro': continue
        cidades=sorted(j.cidades,key=lambda c:c.id)
        antigos={_par(r['origem'],r['destino']):r for r in j.rotas_locais}
        impedidos=bloqueios(jogo,j,True)
        pagos={_par(r['origem'],r['destino']) for r in j.rotas_comerciais if r['parceiro']==j.uid and estado(jogo,j,r)[0]!='encerrada'}
        opcoes=[]
        for i,a in enumerate(cidades):
            for b in cidades[i+1:]:
                if distancia(a,b,jogo.mundo)>ALCANCE_LOCAL or _par(a.id,b.id) in pagos: continue
                pts=caminho(jogo,j,a,b,LIMITE_LOCAL,True,impedidos)
                if pts: opcoes.append((len(pts),a.id,b.id,pts,a,b))
        pais={c.id:c.id for c in cidades}
        def raiz(p):
            while pais[p]!=p: p=pais[p]
            return p
        novas=[]
        for _,aid,bid,pts,a,b in sorted(opcoes,key=lambda p:p[:3]):
            ra,rb=raiz(aid),raiz(bid)
            if ra==rb: continue
            pais[ra]=rb
            r=dict(tipo='local',origem=aid,destino=bid,parceiro=j.uid,caminho=[list(p) for p in pts])
            novas.append(r)
            if not _ocupada(a,jogo) and not _ocupada(b,jogo):
                _estrada(jogo,pts)
            if _par(aid,bid) not in antigos:
                _evento(jogo,j,r,'local criada')
        j.rotas_locais=novas

def verificar(jogo,j,a,b):
    if a is None or b is None or a is b or a not in j.cidades or a.dono_id!=j.id:
        return False,'Selecione uma cidade própria e outro destino.'
    if j.tipo=='barbaro': return False,'Bárbaros não fazem comércio.'
    if 'Comércio' not in j.tecnologias or 'Mercado' not in a.construcoes:
        return False,'Requer Comércio e Mercado na origem.'
    if (b.x,b.y) not in j.explorado: return False,'Destino ainda não explorado.'
    outro=jogo.jogador_por_id(b.dono_id)
    if outro is None or (outro is not j and not diplomacy.fronteiras_abertas(j,outro)):
        return False,'Requer acordo bilateral de fronteiras abertas.'
    if _ocupada(a,jogo) or _ocupada(b,jogo): return False,'Cidade em revolta ou ocupação.'
    if distancia(a,b,jogo.mundo)>alcance(j): return False,f'Destino além de {alcance(j)} quadrados.'
    if outro is j and distancia(a,b,jogo.mundo)<=ALCANCE_LOCAL and caminho(jogo,j,a,b,LIMITE_LOCAL,True):
        return False,'Cidades próximas usam comércio local automático.'
    if any(r['origem']==a.id and estado(jogo,j,r)[0]!='encerrada' for r in j.rotas_comerciais):
        return False,'O Mercado desta cidade já possui uma caravana.'
    if outro is j and any(_par(r['origem'],r['destino'])==_par(a.id,b.id) and estado(jogo,j,r)[0]!='encerrada' for r in j.rotas_comerciais):
        return False,'Já existe caravana entre essas cidades.'
    if j.ouro<custo_rota(j): return False,f'Requer {custo_rota(j)} ouro para iniciar.'
    if not caminho(jogo,j,a,b,limite_caminho(j)): return False,'Sem trajeto terrestre explorado e permitido.'
    return True,''

def criar(jogo,j,a,b):
    ok,motivo=verificar(jogo,j,a,b)
    if not ok: return False,motivo
    pts=caminho(jogo,j,a,b,limite_caminho(j))
    outro=jogo.jogador_por_id(b.dono_id)
    if not j.gastar_recurso_global('ouro',custo_rota(j)): return False,'Ouro insuficiente.'
    viagem=(len(pts)-1+PASSOS_CARAVANA-1)//PASSOS_CARAVANA
    r=dict(tipo='caravana',origem=a.id,destino=b.id,parceiro=outro.uid,
           inicio=jogo.turno,fim=jogo.turno+viagem+duracao_rota(j),
           caminho=[list(p) for p in pts],passo=0)
    j.rotas_comerciais.append(r)
    _estrada(jogo,pts[:1])
    _evento(jogo,j,r,'caravana despachada')
    return True,f'Caravana {a.nome} — {b.nome}: ~{viagem}t de viagem.'

def cancelar(jogo,j,rota,motivo='Cancelada pelo jogador.'):
    if rota not in j.rotas_comerciais: return False,'Rota inexistente.'
    j.rotas_comerciais.remove(rota)
    _evento(jogo,j,rota,'encerrada',motivo)
    return True,motivo

def cancelar_entre(jogo,a,b):
    for j,outro in ((a,b),(b,a)):
        for r in list(j.rotas_comerciais):
            if r['parceiro']==outro.uid: cancelar(jogo,j,r,'Acordo comercial interrompido por mudança diplomática.')

def cancelar_cidade(jogo,cidade):
    for j in jogo.jogadores:
        for r in list(j.rotas_comerciais):
            if cidade.id in (r['origem'],r['destino']): cancelar(jogo,j,r,'Cidade mudou de proprietário.')
        j.rotas_locais=[r for r in j.rotas_locais if cidade.id not in (r['origem'],r['destino'])]

def relacionadas(jogo,j):
    for r in j.rotas_locais:
        yield j,r
    for dono in jogo.jogadores:
        for r in dono.rotas_comerciais:
            if dono is j or r['parceiro']==j.uid: yield dono,r

def ganho(j,dono,r):
    if r.get('tipo')=='local': return OURO_LOCAL
    if dono is j: return OURO_ORIGEM+OURO_DESTINO if r['parceiro']==j.uid else renda_externa(j)
    return OURO_DESTINO

def contagens(jogo,j):
    d=dict(locais=0,internas=0,enviadas=0,recebidas=0,em_viagem=0,total=0)
    cache={}
    for dono,r in relacionadas(jogo,j):
        situacao,_,_=estado(jogo,dono,r,cache)
        if situacao=='em_viagem': d['em_viagem']+=1
        if situacao!='ativa': continue
        chave='locais' if r.get('tipo')=='local' else 'internas' if dono is j and r['parceiro']==j.uid else 'enviadas' if dono is j else 'recebidas'
        d[chave]+=1; d['total']+=1
    return d

def rendimentos(jogo):
    ganhos={}; cache={}
    for j in jogo.jogadores:
        for r in j.rotas_locais+j.rotas_comerciais:
            situacao,_,outro=estado(jogo,j,r,cache)
            if situacao!='ativa': continue
            if r.get('tipo')=='local':
                ganhos[j.id]=ganhos.get(j.id,0)+OURO_LOCAL
            else:
                ganhos[j.id]=ganhos.get(j.id,0)+ganho(j,j,r)
                if outro is not j: ganhos[outro.id]=ganhos.get(outro.id,0)+ganho(outro,j,r)
    return ganhos

def processar(jogo):
    sincronizar_locais(jogo)
    ganhos=rendimentos(jogo)
    for j in jogo.jogadores:
        j.ouro+=ganhos.get(j.id,0)
        for r in list(j.rotas_comerciais):
            situacao,motivo,_=estado(jogo,j,r)
            if situacao=='encerrada':
                cancelar(jogo,j,r,motivo)
            elif situacao=='em_viagem':
                antes=r['passo']; r['passo']=min(len(r['caminho'])-1,antes+PASSOS_CARAVANA)
                _estrada(jogo,_trajeto(r)[antes:r['passo']+1])
                if r['passo']==len(r['caminho'])-1:
                    r['fim']=jogo.turno+1+duracao_rota(j)
                    _evento(jogo,j,r,'caravana chegou')

def candidatos(jogo,j):
    for a in j.cidades:
        if 'Mercado' not in a.construcoes: continue
        for b in jogo.cidades:
            if a is b or (b.x,b.y) not in j.explorado or distancia(a,b,jogo.mundo)>alcance(j): continue
            if b.dono_id!=j.id and not diplomacy.conhecidos(j,jogo.jogador_por_id(b.dono_id)): continue
            yield a,b

def processar_cpu(jogo,jogadores=None,automatizado=False):
    for j in jogo.jogadores if jogadores is None else jogadores:
        if (j.humano and not automatizado) or j.tipo=='barbaro' or j.ouro<20 or 'Comércio' not in j.tecnologias: continue
        import strategy
        import ai_quality
        if not ai_quality.aproveitar(jogo,j):continue
        def prioridade(par):
            a,b=par
            outro=jogo.jogador_por_id(b.dono_id)
            externa=outro is not j
            novos=externa and not any(r['parceiro']==outro.uid for r in j.rotas_comerciais)
            return (int(externa)*10+int(novos)*8+int(externa and diplomacy.aliados(j,outro))*5
                    +int(externa and strategy.objetivo(j)=='ouro')*4-distancia(a,b,jogo.mundo)*.3)
        for a,b in sorted(candidatos(jogo,j),key=lambda par:(-prioridade(par),str(par[0].id),str(par[1].id))):
            if criar(jogo,j,a,b)[0]:break

def carregar_rotas(raw,local=False,mundo=None):
    """Sanitiza campos novos; registros legados retêm renda e prazo."""
    saida=[]
    if not isinstance(raw,list): return saida
    for r in raw:
        if not isinstance(r,dict) or not all(isinstance(r.get(k),str) for k in ('origem','destino','parceiro')) or r['origem']==r['destino']: continue
        if not local and not all(type(r.get(k)) is int for k in ('inicio','fim')): continue
        tipo=r.get('tipo','legada')
        if local and tipo!='local' or not local and tipo not in ('legada','caravana'): continue
        if tipo!='legada':
            pts=r.get('caminho')
            if not isinstance(pts,list) or not 2<=len(pts)<=LIMITE_MAXIMO+1 or not all(isinstance(p,(list,tuple)) and len(p)==2 and all(type(n) is int for n in p) for p in pts): continue
            pontos=[tuple(p) for p in pts]
            adjacentes=(lambda a,b:_adjacentes(mundo,a,b)) if mundo else (lambda a,b:max(abs(a[0]-b[0]),abs(a[1]-b[1]))==1)
            if len(set(pontos))!=len(pontos) or any(not adjacentes(a,b) for a,b in zip(pontos,pontos[1:])): continue
            if local and len(pontos)>LIMITE_LOCAL+1: continue
            if tipo=='caravana' and (type(r.get('passo')) is not int or not 0<=r['passo']<len(pts)): continue
        saida.append(dict(r))
    return saida
