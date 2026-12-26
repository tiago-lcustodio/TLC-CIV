"""Automação opcional do trabalhador humano, usando as regras de obras da IA."""
import ai_strategy as estrategia
import combat
import territory
from world import VIZINHOS_8

RAIO_SEGURANCA=2

def elegivel(jogador,u):
    return bool(u and u in jogador.unidades and u.dono_id==jogador.id
                and u.tipo=='Trabalhador' and u.vida>0 and not u.esta_embarcada and u.melhorias_restantes)

def carregar(jogador,u,valor):
    u.automatizada=valor is True and elegivel(jogador,u) and not u.fortificada and not u.aguardando and not u.rota

def ameacas(jogo,jogador):
    vis=jogador.visivel
    centros={(u.x,u.y) for u in jogo.unidades if u.vida>0 and not u.esta_embarcada
             and (u.x,u.y) in vis and combat.hostis(jogo,jogador.id,u.dono_id)}
    centros.update((c.x,c.y) for c in jogo.cidades
                   if (c.x,c.y) in vis and combat.hostis(jogo,jogador.id,c.dono_id))
    centros.update((a.x,a.y) for a in jogo.acampamentos_barbaros if a.ativo and (a.x,a.y) in vis)
    return {p for x,y in centros for dx in range(-RAIO_SEGURANCA,RAIO_SEGURANCA+1)
            for dy in range(-RAIO_SEGURANCA,RAIO_SEGURANCA+1)
            if (p:=jogo.mundo.normalizar(x+dx,y+dy)) is not None}

def executar_local(jogo,jogador,u,perigo):
    opcoes=[(estrategia.valor_obra(jogo,tile_tipo,p),tile_tipo,p)
            for tile_tipo,p,ok,_ in territory.opcoes(jogo,jogador,u)
            if ok and tile_tipo!='Estrada' and p not in perigo
            and estrategia.obra_justificada(jogo,jogador,tile_tipo,p)]
    if not opcoes: return None
    _,nome,p=max(opcoes)
    ok,texto=territory.executar(jogo,jogador,u,nome,p)
    return texto if ok else None

def _agir(jogo,jogador,u):
    if not u.automatizada or not elegivel(jogador,u):
        return ''
    if u.movimento<=0: return 'Aguardando movimento.'
    perigo=ameacas(jogo,jogador)
    origem=(u.x,u.y)
    if origem in perigo:
        return 'Automação pausada: ameaça visível próxima.'
    texto=executar_local(jogo,jogador,u,perigo)
    if texto: return texto
    proprios=set().union(*(jogo.territorio_cidade(c) for c in jogador.cidades))
    custos,pais=estrategia.mapa_local(jogo,jogador,u,permitidos=proprios,extras=perigo)
    candidatos=[]
    for nome,p in estrategia.alvos_obras(jogo,jogador):
        if p in perigo: continue
        posicoes=[p] if nome!='Mina' or jogo.mundo.terreno(*p)!='Montanha' else jogo.mundo.vizinhos(*p)
        for q in posicoes:
            if q in custos and custos[q]>0:
                candidatos.append((estrategia.valor_obra(jogo,nome,p)/(1+.4*custos[q]),-custos[q],q))
    if not candidatos: return 'Sem obra segura disponível.'
    # Cada passo revalida a segurança depois de atualizar a visão.
    alvo=max(candidatos)[-1]
    rota=[]; p=alvo
    while pais[p] is not None:
        rota.append(p); p=pais[p]
    u.definir_rota(list(reversed(rota)))
    while u.rota and u.movimento>0:
        p=u.rota[0]
        perigo=ameacas(jogo,jogador)
        if p in perigo or (u.x,u.y) in perigo: break
        custo=jogo.mundo.custo_movimento((u.x,u.y),p,u.dominio)
        if not u.mover_um_passo(custo): break
        jogo.atualizar_visibilidade_jogador(jogador)
    u.cancelar_rota()
    perigo=ameacas(jogo,jogador)
    if (u.x,u.y) in perigo: return 'Automação pausada: ameaça visível próxima.'
    if u.movimento>0:
        texto=executar_local(jogo,jogador,u,perigo)
        if texto: return texto
    return 'A caminho de uma melhoria segura.'

def agir(jogo,jogador,u):
    texto=_agir(jogo,jogador,u)
    if texto: u.automacao_status=texto
    return texto

def alternar(jogo,jogador,u):
    if not elegivel(jogador,u): return False,'Selecione um trabalhador próprio disponível.'
    if u.automatizada:
        u.automatizada=False; u.automacao_status=""; u.cancelar_rota()
        return True,'Trabalhador: controle manual retomado.'
    u.cancelar_rota(); u.fortificada=False; u.aguardando=False; u.automatizada=True
    texto=agir(jogo,jogador,u)
    return True,'Trabalhador automatizado. '+texto
