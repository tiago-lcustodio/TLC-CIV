"""Demografia e administração urbana compartilhadas por humano e CPU."""
from modifiers import MotorModificadores

CONSUMO_POR_POP=2
FESTIVAL_CUSTO=15
FESTIVAL_DURACAO=8
FESTIVAL_INTERVALO=12

def custo_crescimento(populacao):
    return 30+15*(max(1,populacao)-1) if populacao<51 else None

def consumo(c):
    return CONSUMO_POR_POP*c.populacao

def limite_reserva(c):
    return 2*(custo_crescimento(c.populacao) or 780)

def selecionar_melhorias(candidatos,populacao,alimento_base):
    """Um tile melhorado por habitante. Prioriza subsistência e depois rendimento."""
    restantes=list(candidatos)
    ativos=[]
    alimento=alimento_base
    while restantes and len(ativos)<populacao:
        falta=alimento<CONSUMO_POR_POP*populacao+1
        i=max(range(len(restantes)),key=lambda i:(
            restantes[i][3].get('alimento',0) if falta else 0,
            sum(restantes[i][3].values()),restantes[i][3].get('producao',0),
            -restantes[i][1],-restantes[i][2]))
        item=restantes.pop(i)
        ativos.append(item)
        alimento+=item[3].get('alimento',0)
    return ativos,restantes

def componentes_felicidade(c,mods,turno):
    bonus=MotorModificadores.aplicar(0,'felicidade_por_turno',mods,'cidade')
    return {
        'Base':3,
        'Pressão populacional':-min(8,max(0,c.populacao-4)),
        'Infraestrutura e políticas':bonus,
        'Escassez de alimentos':-2 if c.turnos_fome else 0,
        'Ocupação militar':-3 if c.ocupada(turno) else 0,
        'Festival':5 if turno<c.festival_ate else 0,
    }

def felicidade(c,mods,turno):
    return max(-10,min(15,sum(componentes_felicidade(c,mods,turno).values())))

def avancar_demografia(c,saldo,permitir=True):
    """Saldo já líquido do consumo; apenas um nível por turno."""
    saldo=int(saldo)
    reserva=c.alimento+saldo
    c.turnos_fome=c.turnos_fome+1 if reserva<0 else 0
    c.alimento=max(0,reserva)
    cresceu=False
    if c.turnos_fome>=3 and c.populacao>1:
        c.populacao-=1
        c.turnos_fome=0
        c.dano_cerco=min(c.dano_cerco,c.resistencia_max-1)
    else:
        limite=custo_crescimento(c.populacao)
        if permitir and not c.conter_crescimento and c.felicidade>=0 and saldo>0 and limite is not None and c.alimento>=limite:
            c.alimento-=limite
            c.populacao+=1
            cresceu=True
    c.alimento=min(c.alimento,limite_reserva(c))
    return cresceu

def verificar_festival(jogo,j,c):
    if c.dono_id!=j.id or c not in j.cidades: return False,'Cidade não pertence ao jogador.'
    if jogo.turno<c.festival_disponivel: return False,f'Novo festival a partir de T{c.festival_disponivel}.'
    if j.ouro<FESTIVAL_CUSTO: return False,'Requer 15 ouro.'
    return True,''

def celebrar(jogo,j,c):
    ok,motivo=verificar_festival(jogo,j,c)
    if not ok: return False,motivo
    if not j.gastar_recurso_global('ouro',FESTIVAL_CUSTO): return False,'Ouro insuficiente.'
    c.festival_ate=jogo.turno+FESTIVAL_DURACAO
    c.festival_disponivel=jogo.turno+FESTIVAL_INTERVALO
    c.felicidade=felicidade(c,jogo.modificadores_cidade(c),jogo.turno)
    c.em_revolta=c.felicidade<=-5
    return True,f'{c.nome}: festival ativo até T{c.festival_ate}; felicidade {c.felicidade}.'

def carregar(c,raw,legado=False):
    c.turnos_fome=max(0,int(raw.get('turnos_fome',0)))
    c.conter_crescimento=bool(raw.get('conter_crescimento',False))
    c.festival_ate=max(0,int(raw.get('festival_ate',0)))
    c.festival_disponivel=max(c.festival_ate,int(raw.get('festival_disponivel',0)))
    c.alimento=max(0,int(c.alimento))
    # Migra reservas antigas apenas em partidas ainda em andamento.
    if legado: c.alimento=min(c.alimento,(custo_crescimento(c.populacao) or 780)-1)
