"""Rotas comerciais abstratas, sem unidades ou dependências gráficas."""
import diplomacy
from events import ON_TRADE

CUSTO_ROTA=10
DURACAO_ROTA=20
ALCANCE_ROTA=12
OURO_ORIGEM=3
OURO_DESTINO=1


def distancia(a,b):
    return max(abs(a.x-b.x),abs(a.y-b.y))


def _ocupada(c,jogo):
    return c.em_revolta or c.ocupada(jogo.turno)


def estado(jogo,j,rota):
    """Retorna (estado, motivo, destino). Invalidez encerra; suspensão não paga."""
    a=jogo.cidade_por_id(rota['origem'])
    b=jogo.cidade_por_id(rota['destino'])
    if jogo.turno>=rota['fim']:
        return 'encerrada','Prazo concluído.',None
    if a is None or b is None or a.dono_id!=j.id or 'Mercado' not in a.construcoes:
        return 'encerrada','Origem perdida ou sem Mercado.',None
    outro=jogo.jogador_por_id(b.dono_id)
    if outro is None or outro.uid!=rota['parceiro'] or outro.id==j.id:
        return 'encerrada','Destino mudou de proprietário.',None
    if not diplomacy.fronteiras_abertas(j,outro):
        return 'encerrada','Fronteiras fechadas ou guerra.',None
    if _ocupada(a,jogo) or _ocupada(b,jogo):
        return 'suspensa','Cidade em revolta ou ocupação.',outro
    return 'ativa','',outro


def verificar(jogo,j,a,b):
    if a is None or b is None or a not in j.cidades or a.dono_id!=j.id:
        return False,'Selecione uma cidade própria e um destino.'
    if j.tipo=='barbaro' or b.dono_id==j.id:
        return False,'A rota deve ser internacional.'
    if 'Comércio' not in j.tecnologias or 'Mercado' not in a.construcoes:
        return False,'Requer Comércio e Mercado na origem.'
    if (b.x,b.y) not in j.explorado:
        return False,'Destino ainda não explorado.'
    outro=jogo.jogador_por_id(b.dono_id)
    if not diplomacy.fronteiras_abertas(j,outro):
        return False,'Requer acordo bilateral de fronteiras abertas.'
    if _ocupada(a,jogo) or _ocupada(b,jogo):
        return False,'Cidade em revolta ou ocupação.'
    if distancia(a,b)>ALCANCE_ROTA:
        return False,'Destino além de 12 quadrados.'
    if any(r['origem']==a.id and estado(jogo,j,r)[0]!='encerrada' for r in j.rotas_comerciais):
        return False,'O Mercado desta cidade já possui uma rota.'
    if j.ouro<CUSTO_ROTA:
        return False,'Requer 10 ouro para iniciar.'
    return True,''


def criar(jogo,j,a,b):
    ok,motivo=verificar(jogo,j,a,b)
    if not ok: return False,motivo
    outro=jogo.jogador_por_id(b.dono_id)
    if not j.gastar_recurso_global('ouro',CUSTO_ROTA):
        return False,'Ouro insuficiente.'
    rota={'origem':a.id,'destino':b.id,'parceiro':outro.uid,
          'inicio':jogo.turno,'fim':jogo.turno+DURACAO_ROTA}
    j.rotas_comerciais.append(rota)
    jogo.eventos.emitir(ON_TRADE,jogo.turno,acao='criada',jogador=j.uid,**rota)
    return True,f'Rota {a.nome} — {b.nome} criada até T{rota["fim"]}.'


def cancelar(jogo,j,rota,motivo='Cancelada pelo jogador.'):
    if rota not in j.rotas_comerciais: return False,'Rota inexistente.'
    j.rotas_comerciais.remove(rota)
    jogo.eventos.emitir(ON_TRADE,jogo.turno,acao='encerrada',jogador=j.uid,
                         origem=rota['origem'],destino=rota['destino'],motivo=motivo)
    return True,motivo


def cancelar_entre(jogo,a,b):
    for j,outro in ((a,b),(b,a)):
        for r in list(j.rotas_comerciais):
            if r['parceiro']==outro.uid:
                cancelar(jogo,j,r,'Acordo comercial interrompido por mudança diplomática.')


def cancelar_cidade(jogo,cidade):
    for j in jogo.jogadores:
        for r in list(j.rotas_comerciais):
            if cidade.id in (r['origem'],r['destino']):
                cancelar(jogo,j,r,'Cidade mudou de proprietário.')


def rendimentos(jogo):
    """Projeção de ouro global para cada jogador, sem alterar o estado."""
    ganhos={}
    for j in jogo.jogadores:
        for r in j.rotas_comerciais:
            situacao,_,outro=estado(jogo,j,r)
            if situacao=='ativa':
                ganhos[j.id]=ganhos.get(j.id,0)+OURO_ORIGEM
                ganhos[outro.id]=ganhos.get(outro.id,0)+OURO_DESTINO
    return ganhos


def processar(jogo):
    # Uma chamada por fechamento global, não uma por cidade.
    ganhos=rendimentos(jogo)
    for j in jogo.jogadores:
        j.ouro+=ganhos.get(j.id,0)
        for r in list(j.rotas_comerciais):
            situacao,motivo,_=estado(jogo,j,r)
            if situacao=='encerrada':
                cancelar(jogo,j,r,motivo)


def candidatos(jogo,j):
    for a in j.cidades:
        if 'Mercado' not in a.construcoes: continue
        for b in jogo.cidades:
            if b.dono_id==j.id or (b.x,b.y) not in j.explorado or distancia(a,b)>ALCANCE_ROTA:
                continue
            if not diplomacy.conhecidos(j,jogo.jogador_por_id(b.dono_id)): continue
            yield a,b


def processar_cpu(jogo,jogadores=None,automatizado=False):
    # O jogo normal nunca decide pelo humano. O piloto de testes é explícito.
    for j in jogo.jogadores if jogadores is None else jogadores:
        if (j.humano and not automatizado) or j.tipo=='barbaro' or j.ouro<20 or 'Comércio' not in j.tecnologias:
            continue
        for a,b in candidatos(jogo,j):
            if criar(jogo,j,a,b)[0]: break
