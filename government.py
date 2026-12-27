"""Formas de governo, vagas de política e transições explícitas."""
from data import GOVERNOS, TECNOLOGIAS
from requirements import MotorRequisitos
from events import ON_GOVERNMENT_CHANGED, ON_POLICY_CHANGED

INICIAL='Organização tribal'
INTERVALO_TROCA=20


def validar_catalogo():
    if INICIAL not in GOVERNOS:
        raise ValueError('Governo inicial ausente.')
    for nome,dados in GOVERNOS.items():
        if dados.get('nome')!=nome or type(dados.get('vagas')) is not int or dados['vagas']<1:
            raise ValueError(f'Governo inválido: {nome}')
        for req in dados.get('requisitos',[]):
            if req.get('tipo')!='tecnologia' or req.get('id') not in TECNOLOGIAS:
                raise ValueError(f'Requisito inválido: {nome}')


def vagas(jogador):
    if jogador.tipo!='civilizacao': return 0
    return GOVERNOS.get(jogador.governo,GOVERNOS[INICIAL])['vagas']


def restantes(jogo,jogador):
    anterior=jogador.governo_ultima_troca
    return 0 if anterior is None else max(0,anterior+INTERVALO_TROCA-jogo.turno)


def disponiveis(jogador,jogo=None):
    if jogador.tipo!='civilizacao': return []
    return [n for n,d in GOVERNOS.items() if MotorRequisitos.verificar(d,jogador,jogo)[0]]


def normalizar(jogador):
    if jogador.governo not in disponiveis(jogador):
        jogador.governo=INICIAL


def verificar(jogo,jogador,nome):
    if jogador.tipo!='civilizacao': return False,'Somente civilizações escolhem governos.'
    if nome not in GOVERNOS: return False,'Governo desconhecido.'
    if nome==jogador.governo: return False,'Governo já adotado.'
    if not jogador.cidades: return False,'Funde uma cidade primeiro.'
    ok,motivo=MotorRequisitos.verificar(GOVERNOS[nome],jogador,jogo)
    if not ok: return False,motivo
    espera=restantes(jogo,jogador)
    if espera: return False,f'Aguarde {espera} turno(s) para mudar de governo.'
    return True,''


def adotar(jogo,jogador,nome,manter=None):
    ok,motivo=verificar(jogo,jogador,nome)
    if not ok: return False,motivo
    antigas=set(jogador.politicas)
    novas=set(antigas)
    capacidade=GOVERNOS[nome]['vagas']
    if len(antigas)>capacidade:
        if manter is None:
            return False,f'Escolha {capacidade} política(s) para manter.'
        novas=set(manter)
        if not novas.issubset(antigas) or len(novas)!=capacidade:
            return False,'Seleção de políticas inválida.'
    anterior=jogador.governo
    jogador.governo=nome
    jogador.governo_ultima_troca=jogo.turno
    jogador.politicas=novas
    jogo.eventos.emitir(ON_GOVERNMENT_CHANGED,jogo.turno,jogador=jogador.uid,
                        governo=nome,anterior=anterior,politicas_removidas=sorted(antigas-novas))
    if antigas!=novas:
        jogo.eventos.emitir(ON_POLICY_CHANGED,jogo.turno,jogador=jogador.uid,
                            politica=None,anteriores=sorted(antigas),ativas=sorted(novas))
    return True,f'Governo adotado: {nome}.'


def escolher_ia(jogo,jogador,automatizado=False):
    import ai_quality
    import strategy
    if (jogador.humano and not automatizado) or jogador.tipo!='civilizacao' or not jogador.cidades or restantes(jogo,jogador):
        return False
    def pontuar(nome):
        d=GOVERNOS[nome]; pontos=3*d['vagas']
        if nome==INICIAL: return 0
        icone=d.get('icone')
        if icone=='lealdade': pontos+=8 if jogador.guerras else 3
        elif icone=='ouro': pontos+=8 if jogador.ouro<20 else 5
        elif icone=='producao': pontos+=6+(2 if jogador.guerras else 0)
        elif icone=='fe': pontos+=6 if jogador.religiao_fundada else 3
        elif icone=='ciencia': pontos+=5
        elif icone=='felicidade':
            pontos+=5+4*sum(c.felicidade<=0 for c in jogador.cidades)/max(1,len(jogador.cidades))
        if jogador.guerras and any('militar' in m.get('tags_alvo',[]) for m in d.get('modificadores',[])):
            pontos+=5
        return pontos+strategy.bonus_instituicao(jogador,d)
    opcoes=disponiveis(jogador,jogo)
    if not opcoes: return False
    ordenadas=sorted(opcoes,key=lambda n:(pontuar(n)+(2 if n==jogador.governo else 0),n),reverse=True)
    nome=ai_quality.escolher(jogo,jogador,ordenadas)
    if nome is None:return False
    if nome==jogador.governo: return False
    # Nenhum governo avançado atual reduz vagas em relação a outro.
    manter=sorted(jogador.politicas)[:GOVERNOS[nome]['vagas']]
    return adotar(jogo,jogador,nome,manter)[0]


def processar_cpu(jogo):
    for jogador in jogo.jogadores:
        escolher_ia(jogo,jogador)
