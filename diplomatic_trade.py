"""Trocas diplomáticas atômicas de ouro, tecnologia, mapas e recursos estratégicos."""
from data import TECNOLOGIAS, RECURSOS_ESTRATEGICOS, ERAS
import diplomacy
from strategic_resources import permite_saldo

def custo_por_poder(comprador,vendedor,base):
    """Uma parte mais forte exige mais; uma parte mais fraca concede desconto."""
    poder_c=max(1,len(comprador.cidades)*12+sum(getattr(u,'forca',0) for u in comprador.unidades))
    poder_v=max(1,len(vendedor.cidades)*12+sum(getattr(u,'forca',0) for u in vendedor.unidades))
    relacao=vendedor.humor_com(comprador.uid)
    fator=max(.65,min(1.65,poder_v/poder_c)) * max(.8,min(1.25,1-relacao/250))
    return max(1,round(base*fator))


def normalizar(termos):
    termos=termos if isinstance(termos,dict) else {}
    return {'ouro':max(0,int(termos.get('ouro',0) or 0)),
            'tecnologias':sorted(set(t for t in termos.get('tecnologias',[]) if t in TECNOLOGIAS and t!='Conhecimento Inicial')),
            'mapa':bool(termos.get('mapa',False)),
            'recursos':{r:int(q) for r,q in termos.get('recursos',{}).items()
                        if r in RECURSOS_ESTRATEGICOS and type(q) is int and q>0}}


def _validar_lado(origem,destino,t):
    if origem.ouro<t['ouro']: return False,'Ouro insuficiente na oferta.'
    for r,q in t['recursos'].items():
        if origem.recursos_estrategicos.get(r,0)<q: return False,f'{r} insuficiente na oferta.'
    for tech in t['tecnologias']:
        if tech not in origem.tecnologias: return False,f'{origem.civilizacao} não conhece {tech}.'
        if tech in destino.tecnologias: return False,f'{destino.civilizacao} já conhece {tech}.'
        faltam=[p for p in TECNOLOGIAS[tech].get('pre_requisitos',[]) if p not in destino.tecnologias]
        if faltam: return False,f'{tech} requer antes: {", ".join(faltam)}.'
    return True,''


def verificar(jogo,a,b,oferta_a,oferta_b):
    if not diplomacy.conhecidos(a,b): return False,'Primeiro estabeleça contato.'
    if diplomacy.em_guerra(a,b): return False,'Trocas indisponíveis durante a guerra.'
    ta,tb=normalizar(oferta_a),normalizar(oferta_b)
    if not any((ta['ouro'],ta['tecnologias'],ta['mapa'],ta['recursos'],tb['ouro'],tb['tecnologias'],tb['mapa'],tb['recursos'])):
        return False,'A proposta está vazia.'
    ok,m=_validar_lado(a,b,ta)
    if not ok:return ok,m
    ok,m=_validar_lado(b,a,tb)
    if not ok:return ok,m
    for jogador,saida,entrada in ((a,ta,tb),(b,tb,ta)):
        for r in set(saida['recursos'])|set(entrada['recursos']):
            saldo=jogador.recursos_estrategicos.get(r,0)-saida['recursos'].get(r,0)+entrada['recursos'].get(r,0)
            if not permite_saldo(jogador,r,saldo): return False,f'{jogador.civilizacao}: sem capacidade para armazenar {r}.'
    return True,''


def executar(jogo,a,b,oferta_a,oferta_b,consentimento_humano=False):
    if (b.humano or a.humano) and not consentimento_humano:
        return False,'O jogador humano precisa consentir.'
    ta,tb=normalizar(oferta_a),normalizar(oferta_b)
    ok,motivo=verificar(jogo,a,b,ta,tb)
    if not ok:return False,motivo
    mapa_a=set(a.explorado); mapa_b=set(b.explorado)
    a.ouro-=ta['ouro']; b.ouro+=ta['ouro']; b.ouro-=tb['ouro']; a.ouro+=tb['ouro']
    for r,q in ta['recursos'].items(): a.recursos_estrategicos[r]-=q; b.recursos_estrategicos[r]=b.recursos_estrategicos.get(r,0)+q
    for r,q in tb['recursos'].items(): b.recursos_estrategicos[r]-=q; a.recursos_estrategicos[r]=a.recursos_estrategicos.get(r,0)+q
    b.tecnologias.update(ta['tecnologias']); a.tecnologias.update(tb['tecnologias'])
    for j in (a,b):
        eras=[TECNOLOGIAS[t]['era'] for t in j.tecnologias if t in TECNOLOGIAS]
        if eras: j.era=max(eras,key=ERAS.index)
    if ta['mapa']: b.explorado.update(mapa_a)
    if tb['mapa']: a.explorado.update(mapa_b)
    jogo.eventos.emitir('diplomatic_trade',jogo.turno,origem=a.uid,destino=b.uid,oferta_a=ta,oferta_b=tb)
    return True,'Troca concluída.'


def tecnologias_transferiveis(origem,destino):
    return sorted((t for t in origem.tecnologias-destino.tecnologias if t in TECNOLOGIAS and t!='Conhecimento Inicial'
                   and all(p in destino.tecnologias for p in TECNOLOGIAS[t].get('pre_requisitos',[]))),
                  key=lambda t:(TECNOLOGIAS[t]['custo_ciencia'],t))


def trocar_mapas(jogo,a,b):
    if a.humor_com(b.uid)<10 or b.humor_com(a.uid)<10:return False,'Troca de mapas requer relação cordial (+10) de ambos.'
    return executar(jogo,a,b,{'mapa':True},{'mapa':True},True)


def comprar_tecnologia(jogo,comprador,vendedor,custo=None):
    if vendedor.humor_com(comprador.uid)<0:return False,'O parceiro não aceita vender tecnologia nesta relação.'
    custo=custo_por_poder(comprador,vendedor,20) if custo is None else custo
    opcoes=tecnologias_transferiveis(vendedor,comprador)
    if not opcoes:return False,'Nenhuma tecnologia compatível disponível.'
    return executar(jogo,comprador,vendedor,{'ouro':custo},{'tecnologias':[opcoes[0]]},True)


def comprar_recurso(jogo,comprador,vendedor,custo=None):
    if vendedor.humor_com(comprador.uid)<0:return False,'O parceiro não aceita vender recursos nesta relação.'
    custo=custo_por_poder(comprador,vendedor,10) if custo is None else custo
    opcoes=sorted(r for r,q in vendedor.recursos_estrategicos.items() if q>0 and permite_saldo(comprador,r,comprador.recursos_estrategicos.get(r,0)+1))
    if not opcoes:return False,'Nenhum recurso disponível para compra ou armazenamento.'
    return executar(jogo,comprador,vendedor,{'ouro':custo},{'recursos':{opcoes[0]:1}},True)
