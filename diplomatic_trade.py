"""Trocas diplomáticas atômicas de ouro, tecnologia, mapas e recursos estratégicos."""
from data import TECNOLOGIAS, RECURSOS_ESTRATEGICOS, ERAS, UNIDADES
from requirements import MotorRequisitos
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


def _validar_lado(origem,destino,t,jogo=None):
    if origem.ouro<t['ouro']: return False,'Ouro insuficiente na oferta.'
    for r,q in t['recursos'].items():
        if origem.recursos_estrategicos.get(r,0)<q: return False,f'{r} insuficiente na oferta.'
    for tech in t['tecnologias']:
        if tech not in origem.tecnologias: return False,f'{origem.civilizacao} não conhece {tech}.'
        if tech in destino.tecnologias: return False,f'{destino.civilizacao} já conhece {tech}.'
        import research
        ok,motivo=research.verificar_pesquisa(destino,tech,jogo)
        if not ok: return False,f'{tech}: {motivo}'
    return True,''


def verificar(jogo,a,b,oferta_a,oferta_b):
    if not diplomacy.conhecidos(a,b): return False,'Primeiro estabeleça contato.'
    if diplomacy.em_guerra(a,b): return False,'Trocas indisponíveis durante a guerra.'
    ta,tb=normalizar(oferta_a),normalizar(oferta_b)
    if not any((ta['ouro'],ta['tecnologias'],ta['mapa'],ta['recursos'],tb['ouro'],tb['tecnologias'],tb['mapa'],tb['recursos'])):
        return False,'A proposta está vazia.'
    ok,m=_validar_lado(a,b,ta,jogo)
    if not ok:return ok,m
    ok,m=_validar_lado(b,a,tb,jogo)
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
    from events import ON_TECH_RESEARCHED
    import research
    for j,t in ((b,ta),(a,tb)):
        for tech in t['tecnologias']:
            anterior=j.era
            if j.pesquisa_atual==tech: research.selecionar(j,None,jogo)
            j.tecnologias.add(tech)
            if ERAS.index(TECNOLOGIAS[tech]['era'])>ERAS.index(j.era): j.era=TECNOLOGIAS[tech]['era']
            jogo.eventos.emitir(ON_TECH_RESEARCHED,jogo.turno,jogador_id=j.id,jogador_uid=j.uid,tecnologia=tech,era_anterior=anterior,era=j.era)
            if j.humano and anterior!=j.era and hasattr(jogo,'calendario'):
                jogo.calendario.alinhar_era(j.era)
                jogo._nova_era_pendente={'era':j.era,'tecnologia':tech}
    if ta['mapa']: b.explorado.update(mapa_a)
    if tb['mapa']: a.explorado.update(mapa_b)
    jogo.eventos.emitir('diplomatic_trade',jogo.turno,origem=a.uid,destino=b.uid,oferta_a=ta,oferta_b=tb)
    return True,'Troca concluída.'


def tecnologias_transferiveis(origem,destino,jogo=None):
    import research
    return sorted((t for t in origem.tecnologias-destino.tecnologias if t in TECNOLOGIAS and t!='Conhecimento Inicial'
                   and research.verificar_pesquisa(destino,t,jogo)[0]),
                  key=lambda t:(TECNOLOGIAS[t]['custo_ciencia'],t))


def trocar_mapas(jogo,a,b):
    if a.humor_com(b.uid)<10 or b.humor_com(a.uid)<10:return False,'Troca de mapas requer relação cordial (+10) de ambos.'
    return negociar(jogo,a,b,{'mapa':True},{'mapa':True},True)


def comprar_tecnologia(jogo,comprador,vendedor,custo=None):
    if vendedor.humor_com(comprador.uid)<0:return False,'O parceiro não aceita vender tecnologia nesta relação.'
    custo=custo_por_poder(comprador,vendedor,20) if custo is None else custo
    opcoes=tecnologias_transferiveis(vendedor,comprador,jogo)
    if not opcoes:return False,'Nenhuma tecnologia compatível disponível.'
    return negociar(jogo,comprador,vendedor,{'ouro':custo},{'tecnologias':[opcoes[0]]},True)


def comprar_recurso(jogo,comprador,vendedor,custo=None):
    if vendedor.humor_com(comprador.uid)<0:return False,'O parceiro não aceita vender recursos nesta relação.'
    custo=custo_por_poder(comprador,vendedor,10) if custo is None else custo
    opcoes=sorted(r for r,q in vendedor.recursos_estrategicos.items() if q>0 and permite_saldo(comprador,r,comprador.recursos_estrategicos.get(r,0)+1))
    if not opcoes:return False,'Nenhum recurso disponível para compra ou armazenamento.'
    return negociar(jogo,comprador,vendedor,{'ouro':custo},{'recursos':{opcoes[0]:1}},True)

INTERVALO_TROCA=5


def descricao_termos(termos):
    t=normalizar(termos)
    partes=[]
    if t['ouro']: partes.append(f"{t['ouro']} ouro")
    if t['mapa']: partes.append('mapa conhecido')
    partes.extend(t['tecnologias'])
    partes.extend(f'{q} {r}' for r,q in sorted(t['recursos'].items()))
    return ', '.join(partes) or 'nada'


def valor_para(jogo,recebedor,origem,termos):
    """Valor de uso, não preço fixo para todos os povos."""
    import research
    import strategy
    t=normalizar(termos)
    valor=t['ouro']
    for nome in t['tecnologias']:
        valor+=max(12,round(research.custo_ciencia(nome,jogo)*.55))
    if t['mapa']: valor+=min(35,len(origem.explorado-recebedor.explorado)//8)
    for r,q in t['recursos'].items():
        estoque=recebedor.recursos_estrategicos.get(r,0)
        valor+=q*(12 if estoque<=2 else 7 if estoque<=5 else 4)
    return valor


def verificar_proposta(jogo,a,b,oferta_a,oferta_b):
    ok,motivo=verificar(jogo,a,b,oferta_a,oferta_b)
    if not ok:return ok,motivo
    if min(a.humor_com(b.uid),b.humor_com(a.uid))<-10: return False,'Rivalidade impede a negociação.'
    if jogo.turno-max(a.ultimas_trocas.get(b.uid,-INTERVALO_TROCA),b.ultimas_trocas.get(a.uid,-INTERVALO_TROCA))<INTERVALO_TROCA:
        return False,'Aguarde 5 turnos entre negociações com esse povo.'
    return True,''


def avaliar_proposta(jogo,a,b,oferta_a,oferta_b):
    """O receptor decide conforme utilidade, poder relativo e confiança."""
    ok,motivo=verificar_proposta(jogo,a,b,oferta_a,oferta_b)
    if not ok:return ok,motivo
    recebido=valor_para(jogo,b,a,oferta_a)
    cedido=valor_para(jogo,a,b,oferta_b)
    minimo=custo_por_poder(a,b,cedido) if cedido else 0
    if diplomacy.aliados(a,b): minimo=round(minimo*.85)
    if recebido<minimo: return False,f'Oferta insuficiente: valor recebido {recebido}; exigência aproximada {minimo}.'
    if not recebido and not cedido: return False,'A proposta não traz valor útil.'
    return True,f'Oferta aceitável: valor {recebido}; exigência {minimo}.'


def negociar(jogo,a,b,oferta_a,oferta_b,consentimento_humano=False):
    ok,motivo=avaliar_proposta(jogo,a,b,oferta_a,oferta_b)
    if not ok:return ok,motivo
    ok,motivo=executar(jogo,a,b,oferta_a,oferta_b,consentimento_humano)
    if ok:
        a.ultimas_trocas[b.uid]=b.ultimas_trocas[a.uid]=jogo.turno
        diplomacy.alterar_humor(a,b,3); diplomacy.alterar_humor(b,a,3)
    return ok,motivo


def proposta_compra(jogo,comprador,vendedor):
    """Procura insumo escasso ou avanço científico real; conserva reserva de ouro."""
    if comprador.ouro<35 or not comprador.cidades or not vendedor.cidades:return None
    if not diplomacy.conhecidos(comprador,vendedor) or diplomacy.em_guerra(comprador,vendedor): return None
    import strategic_resources as sr
    import strategy
    opcoes=[]
    for r,q in vendedor.recursos_estrategicos.items():
        if q<3 or comprador.recursos_estrategicos.get(r,0)>=2: continue
        # Compra somente um recurso que tem aplicação militar conhecida.
        if not any(r in custos and nome in UNIDADES
                   and MotorRequisitos.verificar_item('unidade',nome,comprador,jogo,comprador.cidades[0])[0]
                   for nome,custos in sr.CUSTOS_UNIDADES.items()): continue
        t={'recursos':{r:1}}
        opcoes.append((25+8*int(bool(comprador.guerras)),t))
    if comprador.tipo==vendedor.tipo=='civilizacao':
        for n in tecnologias_transferiveis(vendedor,comprador,jogo):
            opcoes.append((18+4*strategy.afinidade(comprador,set(TECNOLOGIAS[n].get('tags',[]))),{'tecnologias':[n]}))
    for _,t in sorted(opcoes,key=lambda x:(-x[0],descricao_termos(x[1]))):
        preco=custo_por_poder(comprador,vendedor,valor_para(jogo,comprador,vendedor,t))
        if diplomacy.aliados(comprador,vendedor): preco=round(preco*.85)
        paga={'ouro':max(1,preco)}
        if comprador.ouro-paga['ouro']>=25 and avaliar_proposta(jogo,comprador,vendedor,paga,t)[0]:
            return paga,t
    return None


def processar_cpu(jogo):
    if jogo.turno%5: return
    import ai_quality
    civs=[j for j in jogo.jogadores if not j.humano and j.tipo=='civilizacao' and j.cidades]
    for a in sorted(civs,key=lambda j:j.uid):
        if not ai_quality.aproveitar(jogo,a): continue
        for b in sorted(civs,key=lambda j:(-a.humor_com(j.uid),j.uid)):
            if b is a: continue
            termos=proposta_compra(jogo,a,b)
            if termos and negociar(jogo,a,b,*termos)[0]:break
