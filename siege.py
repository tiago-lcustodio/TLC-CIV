"""Cerco e conquista de cidades; regras compartilhadas por humano e IA."""
import combat
import diplomacy
from data import CONSTRUCOES
from events import ON_COMBAT_END, ON_CITY_CAPTURED

DURACAO_OCUPACAO=5
REPARO=10

def defesa_cidade(c):
    return 10+2*(c.populacao-1)+sum(
        CONSTRUCOES.get(n,{}).get('defesa_urbana',0) for n in set(c.construcoes))


def verificar(jogo,u,c):
    if u not in jogo.unidades or c not in jogo.cidades:
        return False,'Unidade ou cidade inexistente.'
    atacante=jogo.jogador_por_id(u.dono_id)
    defensor=jogo.jogador_por_id(c.dono_id)
    if not combat.hostis(jogo,u.dono_id,c.dono_id):
        return False,'Declare guerra antes de atacar a cidade.'
    if not combat.pode_atacar(u) or u.dominio!='terra' or u.movimento<=0:
        return False,'Requer unidade militar terrestre com movimento disponível.'
    if (c.x,c.y) not in atacante.visivel:
        return False,'Cidade fora da visão.'
    if not 1<=combat.distancia(u,c,getattr(jogo,'mundo',None))<=u.alcance:
        return False,'Cidade fora do alcance.'
    if any(o.dono_id!=u.dono_id for o in jogo.unidades_em(c.x,c.y)):
        return False,'Derrote primeiro a guarnição da cidade.'
    if atacante.tipo=='barbaro' and c.resistencia<=1:
        return False,'Bárbaros não conquistam cidades.'
    if combat.a_distancia(u) and c.resistencia<=1:
        return False,'Cidade vulnerável: use uma unidade corpo a corpo para conquistar.'
    return True,''


def prever(jogo,u,c):
    ok,motivo=verificar(jogo,u,c)
    if not ok: return None,motivo
    defesa=defesa_cidade(c)
    golpe=combat.dano(combat.forca_efetiva(jogo,u),defesa)
    contra=0 if combat.a_distancia(u) else min(u.vida,combat.dano(6,combat.defesa(jogo,u,False)))
    conquista=jogo.jogador_por_id(u.dono_id).tipo!='barbaro' and not combat.a_distancia(u) and golpe>=c.resistencia and contra<u.vida
    limite=c.resistencia if conquista else max(0,c.resistencia-1)
    return (min(golpe,limite),contra,conquista),''


def transferir_propriedade(jogo,c,novo):
    """Mantém a entidade, suas construções, território e melhorias."""
    antigo=jogo.jogador_por_id(c.dono_id)
    if antigo is novo: return antigo
    import trade
    trade.cancelar_cidade(jogo,c)
    if antigo:
        if c in antigo.cidades: antigo.cidades.remove(c)
        if antigo.capital_id==c.id:
            antigo.capital_id=antigo.cidades[0].id if antigo.cidades else None
    c.descartar_projetos()
    c.dono_id=novo.id
    c.lealdade=0
    c.cultura_reserva=0
    c.pressao_cultural={}
    c.em_revolta=False
    c.festival_ate=0
    c.conter_crescimento=False
    if c not in novo.cidades: novo.cidades.append(c)
    if novo.capital_id is None: novo.capital_id=c.id
    jogo._sincronizar_capitais()
    import city_states
    city_states.reconciliar(jogo)
    return antigo


def conquistar(jogo,u,c):
    novo=jogo.jogador_por_id(u.dono_id)
    antigo=transferir_propriedade(jogo,c,novo)
    c.felicidade=max(-4,c.felicidade-2)
    c.modificadores_temporarios=[]
    c.ocupacao_ate=jogo.turno+DURACAO_OCUPACAO
    c.dano_cerco=c.resistencia_max//2
    c.ultimo_ataque=jogo.turno
    u.x,u.y=c.x,c.y
    u.movimento=0
    u.cancelar_rota()
    u.fortificada=False
    jogo.eventos.emitir(ON_CITY_CAPTURED,jogo.turno,cidade_id=c.id,
                         antigo_dono=antigo.uid,novo_dono=novo.uid,
                         ocupacao_ate=c.ocupacao_ate)
    texto=f'{c.nome} conquistada por {novo.civilizacao}! Ocupação até T{c.ocupacao_ate}.'
    if novo.humano or antigo.humano: jogo.adicionar_notificacao(texto)
    if novo.humano: combat._som('cidade_ganha')
    elif antigo.humano: combat._som('cidade_perdida')
    return texto


def executar(jogo,u,c):
    resultado,motivo=prever(jogo,u,c)
    if resultado is None: return False,motivo
    if jogo.jogador_humano.id in (u.dono_id,c.dono_id):
        import audio
        audio.combate(jogo,u)
    golpe,contra,captura=resultado
    u.movimento=0
    u.fortificada=False
    u.cancelar_rota()
    c.dano_cerco+=golpe
    c.ultimo_ataque=jogo.turno
    u.vida-=contra
    dono=jogo.jogador_por_id(c.dono_id)
    texto=f'{combat.rotulo(jogo,u)} atacou {c.nome} ({dono.civilizacao}): {golpe} de dano urbano'
    if contra: texto+=f', recebeu {contra} PV'
    if u.vida<=0:
        combat.eliminar(jogo,u)
        texto+='; atacante eliminado.'
    else:
        u.experiencia+=2
        if captura: texto=conquistar(jogo,u,c)
    jogo.eventos.emitir(ON_COMBAT_END,jogo.turno,atacante_id=u.id,cidade_id=c.id,
                         dano=golpe,retaliacao=contra,capturada=captura)
    jogo.atualizar_visibilidade_todos()
    if not captura and jogo.jogador_humano.id in (u.dono_id,c.dono_id):
        jogo.adicionar_notificacao(texto)
    return True,texto


def reparar_cidades(jogo):
    # Um fechamento de turno sem ataques permite recuperar resistência.
    for c in getattr(jogo,'cidades',[]):
        if c.ultimo_ataque<jogo.turno and not c.ocupada(jogo.turno):
            c.dano_cerco=max(0,c.dano_cerco-REPARO)


def atacar_cidade_ia(jogo,jogador,u):
    if (not jogador.guerras and jogador.tipo!='barbaro') or not combat.pode_atacar(u): return False
    candidatos=[]
    for c in jogo.cidades:
        if c.dono_id==jogador.id or combat.distancia(u,c,getattr(jogo,'mundo',None))>u.alcance: continue
        resultado,_=prever(jogo,u,c)
        if resultado is None: continue
        golpe,contra,captura=resultado
        if contra>=u.vida: continue
        candidatos.append((100*int(captura)+golpe-contra,str(c.id),c))
    if not candidatos: return False
    return executar(jogo,u,max(candidatos,key=lambda t:(t[0],t[1]))[2])[0]
