"""Motor de pesquisa compartilhado pelo humano e pela IA, sem Pygame."""
import math
from data import TECNOLOGIAS, ERAS
from requirements import MotorRequisitos
from events import ON_TECH_RESEARCHED
from economy import estimar_turnos

RITMOS={
    'Rápido': {'Antiga':1.0,'Medieval':1.1,'Renascentista':1.2,'Industrial':1.3,'Contemporânea':1.4},
    'Padrão': {'Antiga':1.7,'Medieval':1.9,'Renascentista':2.1,'Industrial':2.3,'Contemporânea':2.5},
    'Épico': {'Antiga':2.5,'Medieval':2.8,'Renascentista':3.1,'Industrial':3.4,'Contemporânea':3.7},
}
COBERTURA_ERA=.65


def ritmo(jogo=None):
    return getattr(jogo,'configuracao',{}).get('ritmo_partida','Padrão') if jogo is not None else 'Rápido'


def custo_ciencia(nome,jogo=None):
    dados=TECNOLOGIAS[nome]
    if jogo is None:return dados['custo_ciencia']
    multiplicador=RITMOS.get(ritmo(jogo),RITMOS['Padrão'])[dados['era']]
    return int(math.ceil(dados['custo_ciencia']*multiplicador))


def progresso_era(jogador,era):
    catalogo=[n for n,d in TECNOLOGIAS.items() if d['era']==era]
    concluidas=sum(n in jogador.tecnologias for n in catalogo)
    return concluidas,len(catalogo)


def validar_catalogo(catalogo=None):
    catalogo = TECNOLOGIAS if catalogo is None else catalogo
    visitando, visitados = set(), set()

    def visitar(nome):
        if nome in visitando:
            raise ValueError(f'Ciclo de tecnologias: {nome}')
        if nome in visitados:
            return
        dados = catalogo.get(nome)
        if dados is None:
            raise ValueError(f'Tecnologia inexistente: {nome}')
        if dados.get('era') not in ERAS:
            raise ValueError(f'Era inválida: {nome}')
        custo = dados.get('custo_ciencia')
        if type(custo) is not int or custo < 0:
            raise ValueError(f'Custo inválido: {nome}')
        visitando.add(nome)
        deps = list(dados.get('pre_requisitos', []))
        deps += [r.get('id') for r in dados.get('requisitos', []) if r.get('tipo') == 'tecnologia']
        if dados.get('tecnologia'):
            deps.append(dados['tecnologia'])
        for dep in deps:
            visitar(dep)
            if ERAS.index(catalogo[dep]['era']) > ERAS.index(dados['era']):
                raise ValueError(f'Pré-requisito de era posterior: {nome} -> {dep}')
        visitando.remove(nome)
        visitados.add(nome)

    for nome in catalogo:
        visitar(nome)


def verificar_pesquisa(jogador, nome, jogo=None):
    if jogador.tipo != 'civilizacao':
        return False, 'Somente civilizações pesquisam nesta versão.'
    if not jogador.cidades:
        return False, 'Funde uma cidade antes de pesquisar.'
    dados = TECNOLOGIAS.get(nome)
    if dados is None:
        return False, 'Tecnologia desconhecida.'
    if nome in jogador.tecnologias:
        return False, 'Já pesquisada.'
    faltam = [n for n in dados.get('pre_requisitos', []) if n not in jogador.tecnologias]
    if faltam:
        return False, 'Requer: ' + ', '.join(faltam)
    if ERAS.index(dados['era']) > ERAS.index(jogador.era) + 1:
        return False, 'Requer avanço para a era anterior.'
    if ERAS.index(dados['era']) > ERAS.index(jogador.era):
        concluidas,total=progresso_era(jogador,jogador.era)
        minimo=math.ceil(total*COBERTURA_ERA)
        if concluidas<minimo:
            return False, f'Requer domínio da Era {jogador.era}: {concluidas}/{minimo} tecnologias.'
    return MotorRequisitos.verificar(dados, jogador, jogo=jogo)


def disponiveis(jogador, jogo=None):
    return [nome for nome in TECNOLOGIAS if verificar_pesquisa(jogador, nome, jogo)[0]]


def selecionar(jogador, nome, jogo=None):
    if nome is not None:
        ok, motivo = verificar_pesquisa(jogador, nome, jogo)
        if not ok:
            return False, motivo
    if jogador.pesquisa_atual == nome:
        return True, ''
    jogador.ciencia += max(0, jogador.progresso_pesquisa)
    jogador.definir_pesquisa(nome)
    return True, ''


def escolher_ia(jogador, jogo=None):
    import leaders
    import ai_quality
    import strategy
    if jogador.pesquisa_atual is not None:
        if verificar_pesquisa(jogador, jogador.pesquisa_atual, jogo)[0]:
            return jogador.pesquisa_atual
        selecionar(jogador, None, jogo)
    opcoes = disponiveis(jogador, jogo)
    if not opcoes:
        return None
    ordenadas=sorted(opcoes,key=lambda n:(strategy.prioridade_pesquisa(jogador,n,jogo)+leaders.prioridade_pesquisa(jogador,n),n))
    nome=ai_quality.escolher(jogo,jogador,ordenadas,critica=True)
    selecionar(jogador, nome, jogo)
    return nome


def estimativa(jogador, nome, taxa, jogo=None):
    investido = jogador.progresso_pesquisa if jogador.pesquisa_atual == nome else 0
    saldo = max(0, jogador.ciencia)
    restante = max(0, custo_ciencia(nome,jogo) - investido - saldo)
    eta = estimar_turnos(restante, 0, taxa)
    return max(1, eta) if eta is not None else None


def processar(jogador, turno, eventos=None, jogo=None):
    nome = jogador.pesquisa_atual
    if nome is None or not verificar_pesquisa(jogador, nome, jogo)[0]:
        return None
    dados = TECNOLOGIAS[nome]
    custo = custo_ciencia(nome,jogo)
    falta = max(0, custo - jogador.progresso_pesquisa)
    investimento = min(falta, max(0, jogador.ciencia))
    jogador.ciencia -= investimento
    jogador.progresso_pesquisa += investimento
    if jogador.progresso_pesquisa < custo:
        return None
    jogador.ciencia += jogador.progresso_pesquisa - custo
    era_anterior = jogador.era
    jogador.tecnologias.add(nome)
    if ERAS.index(dados['era']) > ERAS.index(jogador.era):
        jogador.era = dados['era']
    jogador.definir_pesquisa(None)
    if eventos is not None:
        eventos.emitir(ON_TECH_RESEARCHED, turno, jogador_id=jogador.id,
                       jogador_uid=jogador.uid, tecnologia=nome,
                       era_anterior=era_anterior, era=jogador.era)
    return nome
