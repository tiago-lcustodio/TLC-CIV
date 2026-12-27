"""Políticas civilizacionais: regras, efeitos declarativos e escolhas da IA."""
from data import POLITICAS, TECNOLOGIAS, UNIDADES
from requirements import MotorRequisitos
from events import ON_POLICY_CHANGED
import government

INTERVALO_TROCA = 10


def validar_catalogo():
    for nome,dados in POLITICAS.items():
        if dados.get('nome')!=nome or dados.get('tecnologia') not in TECNOLOGIAS:
            raise ValueError(f'Política inválida: {nome}')
        if not dados.get('modificadores'):
            raise ValueError(f'Política sem efeito: {nome}')


def vagas(jogador):
    return government.vagas(jogador)


def restantes(jogo,jogador):
    anterior=jogador.politica_ultima_troca
    return 0 if anterior is None else max(0,anterior+INTERVALO_TROCA-jogo.turno)


def disponiveis(jogador,jogo=None):
    if jogador.tipo!='civilizacao':
        return []
    return [n for n,d in POLITICAS.items() if MotorRequisitos.verificar(d,jogador,jogo)[0]]


def verificar(jogo,jogador,nome):
    if jogador.tipo!='civilizacao':
        return False,'Somente civilizações adotam políticas.'
    if nome not in POLITICAS:
        return False,'Política desconhecida.'
    if nome in jogador.politicas:
        return False,'Política já ativa.'
    if not jogador.cidades:
        return False,'Funde uma cidade primeiro.'
    ok,motivo=MotorRequisitos.verificar(POLITICAS[nome],jogador,jogo)
    if not ok: return False,motivo
    espera=restantes(jogo,jogador)
    if espera:
        return False,f'Aguarde {espera} turno(s) para trocar de política.'
    return True,''


def adotar(jogo,jogador,nome,substituir=None):
    ok,motivo=verificar(jogo,jogador,nome)
    if not ok: return False,motivo
    anteriores=sorted(jogador.politicas)
    novas=set(jogador.politicas)
    if len(novas)>=vagas(jogador):
        if substituir is None and len(novas)==1:
            substituir=next(iter(novas))
        if substituir not in novas:
            return False,'Escolha qual política ativa substituir.'
        novas.remove(substituir)
    elif substituir is not None:
        return False,'Há vaga livre; não é necessário substituir.'
    novas.add(nome)
    if len(novas)>vagas(jogador):
        return False,'Limite de políticas excedido.'
    jogador.politicas=novas
    jogador.politica_ultima_troca=jogo.turno
    jogo.eventos.emitir(ON_POLICY_CHANGED,jogo.turno,jogador=jogador.uid,
                        politica=nome,anteriores=anteriores,ativas=sorted(novas))
    return True,f'Política adotada: {nome}.'


def normalizar(jogador):
    """Saves anteriores começam sem política; não acumula políticas inválidas."""
    permitidas=set(disponiveis(jogador))
    jogador.politicas=set(sorted(jogador.politicas & permitidas)[:vagas(jogador)])


def pontuacoes(jogo,jogador):
    nc=len(jogador.cidades)
    militares=sum(1 for u in jogador.unidades
                  if 'militar' in UNIDADES.get(u.tipo,{}).get('tags',[]) and u.alcance>0)
    pesquisando=bool(set(TECNOLOGIAS)-jogador.tecnologias)
    cidades_pequenas=sum(c.populacao<3 for c in jogador.cidades)
    em_guerra=bool(jogador.guerras)
    pontos={
        'Agrarismo': 6+2*cidades_pequenas/max(1,nc),
        'Artesanato': 8+(2 if em_guerra else 0),
        'Patrocínio do saber': 9 if pesquisando else 2,
        'Mercantilismo': 7+(5 if jogador.ouro<10 else 0),
        'Tradição marcial': 14 if em_guerra and militares else 3,
        'Cultos comunitários': 2,
        'Bem-estar cívico': 3+15*sum(c.felicidade<0 for c in jogador.cidades)/max(1,nc),
        'Planejamento urbano':8+3*sum(c.felicidade<=0 for c in jogador.cidades)/max(1,nc),
        'Debate público':10 if pesquisando else 3,
        'Exército profissional':12 if em_guerra and militares else 4,
        'Vassalagem':11+(3 if em_guerra else 0),
        'Escolástica monástica':11 if pesquisando else 6,
        'Privilégios das guildas':10+(5 if jogador.ouro<20 else 0),
        'Código de cavalaria':13 if em_guerra and militares else 5,
        'Mecenato':9+4*sum(c.felicidade<=0 for c in jogador.cidades)/max(1,nc),
        'Livre investigação':13 if pesquisando else 5,
        'Companhias mercantis':11+(5 if jogador.ouro<30 else 0),
        'Exército permanente':15 if em_guerra and militares else 8,
        'Doutrina oceânica':10+3*sum(1 for u in jogador.unidades if u.dominio=='mar'),
        'Liberdade de imprensa':14 if pesquisando else 9,
        'Liberalismo econômico':13+(6 if jogador.ouro<40 else 0),
        'Sindicalismo':10+5*sum(c.felicidade<=0 for c in jogador.cidades)/max(1,nc),
        'Mobilização nacional':17 if em_guerra and militares else 9,
        'Supremacia naval':12+3*sum(1 for u in jogador.unidades if u.dominio=='mar'),
        'Estado de bem-estar':14+5*sum(c.felicidade<=0 for c in jogador.cidades)/max(1,nc),
        'Economia global':17+(6 if jogador.ouro<60 else 0),
        'Revolução digital':18 if pesquisando else 10,
        'Complexo industrial-militar':20 if em_guerra and militares else 11,
        'Defesa integrada':19 if em_guerra and militares else 10,
    }
    import strategy
    # Pequena preferência pela estratégia em curso, evitando trocas marginais.
    return {n:pontos.get(n,0)+strategy.bonus_instituicao(jogador,POLITICAS[n])+(2 if n in jogador.politicas else 0)
            for n in disponiveis(jogador,jogo)}


def escolher_ia(jogo,jogador,automatizado=False):
    import ai_quality
    if (jogador.humano and not automatizado) or jogador.tipo!='civilizacao' or not jogador.cidades or restantes(jogo,jogador):
        return False
    pontos=pontuacoes(jogo,jogador)
    if not pontos: return False
    livres=[n for n in pontos if n not in jogador.politicas]
    if not livres: return False
    ordenadas=sorted(livres,key=lambda n:(pontos[n],n),reverse=True)
    nome=ai_quality.escolher(jogo,jogador,ordenadas)
    if nome is None:return False
    if len(jogador.politicas)<vagas(jogador):
        return adotar(jogo,jogador,nome)[0]
    pior=min(jogador.politicas,key=lambda n:(pontos.get(n,0),n))
    if pontos[nome]<=pontos.get(pior,0): return False
    return adotar(jogo,jogador,nome,pior)[0]


def processar_cpu(jogo):
    for jogador in jogo.jogadores:
        escolher_ia(jogo,jogador)
