"""Doutrinas estratégicas: pesos de decisão, nunca bônus exclusivos da CPU."""
from data import ERAS, TECNOLOGIAS, UNIDADES, GOVERNOS, POLITICAS
import agendas
import leaders

OBJETIVOS={'militar':'Conquista e segurança','ciencia':'Ciência e inovação',
           'ouro':'Prosperidade comercial','religiao':'Influência espiritual',
           'cultura':'Prestígio cultural','expansao':'Expansão e desenvolvimento'}
POVOS={'Romanos':'militar','Egípcios':'cultura','Gregos':'ciencia','Persas':'expansao',
       'Fenícios':'ouro','Celtas':'religiao','Chineses':'ciencia','Indianos':'religiao',
       'Japoneses':'militar','Astecas':'expansao'}
LIDERES={'Militarista':'militar','Construtor':'cultura','Expansionista':'expansao',
         'Comerciante':'ouro','Erudito':'ciencia','Espiritual':'religiao'}
AFINIDADES={'militar':{'militar','defesa','cerco'},'ciencia':{'ciencia','pesquisa'},
            'ouro':{'ouro','economia','naval'},'religiao':{'religiao','fe'},
            'cultura':{'cultura','felicidade'},'expansao':{'expansao','alimento','agricultura','cidade','construcao','producao'}}


def perfil(j):
    return agendas.lider(j).get('perfil','')


def pesos(j):
    """O povo e o líder têm influência independente; não depende de dificuldade."""
    p={k:0 for k in OBJETIVOS}
    if j.tipo!='civilizacao': return p
    p[POVOS.get(j.civilizacao,'expansao')]+=2
    p[LIDERES.get(perfil(j),'expansao')]+=3
    return p


def objetivo(j):
    p=pesos(j)
    return max(p,key=lambda k:(p[k],k)) if any(p.values()) else None


def descricao(j):
    return OBJETIVOS.get(objetivo(j),'Autonomia local')


def afinidade(j,tags):
    return max((v for k,v in pesos(j).items() if AFINIDADES[k].intersection(tags)),default=0)


def bonus_producao(j,dados):
    return 4*afinidade(j,set(dados.get('tags',[])))


def prioridade_pesquisa(j,nome,jogo):
    # Benefício por desbloqueios relevantes e pelo custo, sem acelerar ciência.
    from research import custo_ciencia
    d=TECNOLOGIAS[nome]
    tags=set(d.get('tags',[]))
    valor=afinidade(j,tags)
    for unidade in d.get('desbloqueia_unidades',[]):
        valor=max(valor,afinidade(j,set(UNIDADES.get(unidade,{}).get('tags',[]))))
    if j.guerras and {'militar','cerco','defesa'} & tags: valor+=3
    if j.ouro<15 and 'economia' in tags: valor+=2
    return custo_ciencia(nome,jogo)/(1+.095*valor)


def bonus_instituicao(j,dados):
    tags={dados.get('icone','')}
    for m in dados.get('modificadores',[]):
        atributo=m.get('atributo','').split('_por_turno')[0]
        tags.add({'forca':'militar','defesa':'militar','manutencao_militar':'militar'}.get(atributo,atributo))
    return 2*afinidade(j,tags)


def militares(j):
    return [u for u in j.unidades if u.forca>0 and u.alcance>0 and not u.esta_embarcada and u.vida>0]


def ameacas(jogo,j):
    import combat
    return [u for u in getattr(jogo,'unidades',[]) if u.vida>0 and u.forca>0
            and not u.esta_embarcada and (u.x,u.y) in j.visivel
            and combat.hostis(jogo,j.id,u.dono_id)]


def defensor_necessario(jogo,j,c,hostis=None):
    hostis=ameacas(jogo,j) if hostis is None else hostis
    return any(jogo.mundo.distancia(c,u)<=3 for u in hostis)


def interesse_expansao(j):
    return 6 if objetivo(j)=='expansao' else 4 if objetivo(j) in ('ciencia','religiao','cultura') else 5


def meta_exercito(j,ameaçado=False):
    n=max(1,len(j.cidades))
    base=n+int(objetivo(j)=='militar')*n
    return max(base,n*2+int(bool(j.guerras))*n) if ameaçado or j.guerras else base
