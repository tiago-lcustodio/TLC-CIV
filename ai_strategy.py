"""Decisões civilizacionais v0.29. Busca limitada, sem dependência de Pygame."""
import heapq
from collections import Counter
from data import UNIDADES, CONSTRUCOES, MELHORIAS
from requirements import MotorRequisitos
from world import VIZINHOS_8
import territory
import diplomacy
import combat
import leaders
import siege
import ai_quality
import agendas
import economy
import strategic_resources
import strategy

RAIO_BUSCA=8
DISTANCIA_CIDADES=4
META_CIDADES=6


def distancia(a,b,mundo=None):
    return mundo.distancia(a,b) if mundo else max(abs(a[0]-b[0]),abs(a[1]-b[1]))


def mapa_local(jogo,jogador,u,permitidos=None,extras=()):
    """A IA só planeja sobre terreno explorado; ocupação é uma restrição física."""
    origem=(u.x,u.y)
    conhecidos=set(jogador.explorado)
    conhecidos.add(origem)
    ocupados={(o.x,o.y) for o in jogo.unidades if o is not u and not o.esta_embarcada}
    cidades_inimigas={(c.x,c.y) for c in jogo.cidades if c.dono_id!=jogador.id}
    estrangeiro=diplomacy.bloqueios_fronteira(jogo,jogador,origem)
    campos={(a.x,a.y) for a in jogo.acampamentos_barbaros if a.ativo}
    bloqueados=ocupados|cidades_inimigas|estrangeiro|campos|set(extras)
    bloqueados.discard(origem)
    custos={origem:0.0}
    pais={origem:None}
    fila=[(0.0,origem)]
    while fila:
        custo,p=heapq.heappop(fila)
        if custo>custos[p]+1e-9: continue
        for q in jogo.mundo.vizinhos(*p):
            if q not in conhecidos or q in bloqueados or (permitidos is not None and q not in permitidos) or distancia(origem,q,jogo.mundo)>RAIO_BUSCA:
                continue
            if not jogo.mundo.passavel_para(*q,u.dominio): continue
            novo=custo+jogo.mundo.custo_movimento(p,q,u.dominio)
            if novo>RAIO_BUSCA or novo>=custos.get(q,float('inf'))-1e-9: continue
            custos[q]=novo
            pais[q]=p
            heapq.heappush(fila,(novo,q))
    return custos,pais


def deslocar(jogo,jogador,u,alvo,pais):
    if alvo not in pais: return False
    rota=[]
    p=alvo
    while pais[p] is not None:
        rota.append(p)
        p=pais[p]
    rota.reverse()
    rota=diplomacy.limitar_rota(jogo,jogador,(u.x,u.y),rota)
    if not rota: return False
    u.definir_rota(rota)
    passos=u.mover_ate_esgotar(lambda a,b:jogo.mundo.custo_movimento(a,b,u.dominio))
    u.cancelar_rota()
    if passos:
        jogo.atualizar_visibilidade_jogador(jogador)
    return bool(passos)


def fronteira(jogo,jogador,custos):
    def novidade(p):
        return sum((q:=jogo.mundo.normalizar(p[0]+dx,p[1]+dy)) is not None and q not in jogador.explorado
                   for dx in range(-2,3) for dy in range(-2,3))
    candidatos=[(novidade(p)/(1+c*0.2),-c,p) for p,c in custos.items() if c>0 and novidade(p)>0]
    return max(candidatos)[-1] if candidatos else None


def local_fundacao(jogo,jogador,p):
    if p not in jogador.explorado or not jogo.mundo.passavel(*p):
        return False
    if jogo.cidade_dona_tile(*p) is not None or jogo.cidade_em(*p) is not None:
        return False
    if jogo.acampamento_em(*p): return False
    return all(distancia(p,(c.x,c.y),jogo.mundo)>=DISTANCIA_CIDADES
               for c in jogo.cidades if c.dono_id==jogador.id or (c.x,c.y) in jogador.visivel)


def valor_local(jogo,jogador,p):
    base=jogo.mundo.rendimentos_base_tile(*p)
    valor=3*base.get('alimento',0)+3*base.get('producao',0)+base.get('ouro',0)
    if jogo.mundo.tile_adjacente_rio(*p): valor+=3
    for q in jogo.mundo.vizinhos(*p):
        if q not in jogador.explorado or jogo.cidade_dona_tile(*q) is not None: continue
        variante=jogo.mundo.variante_em(*q) or {}
        if variante:
            from data import RECURSOS_ESTRATEGICOS
            recurso=RECURSOS_ESTRATEGICOS.get(variante.get('recurso_estrategico'),{})
            if not recurso or recurso.get('tecnologia') in jogador.tecnologias: valor+=2
        if jogo.mundo.terreno(*q)=='Água Rasa': valor+=1
    return valor


def alvo_colono(jogo,jogador,custos):
    candidatos=[(valor_local(jogo,jogador,p)-0.7*c,-c,p)
                for p,c in custos.items() if local_fundacao(jogo,jogador,p)]
    return max(candidatos)[-1] if candidatos else None


def agir_colono(jogo,jogador,u,custos,pais):
    if not jogador.cidades and jogo.pode_fundar_unidade(jogador,u):
        return 'fundou capital' if jogo.fundar_cidade_cpu(jogador,u) else 'fundação bloqueada'
    alvo=alvo_colono(jogo,jogador,custos)
    if alvo is None:
        alvo=fronteira(jogo,jogador,custos)
        if alvo is not None: deslocar(jogo,jogador,u,alvo,pais)
        return 'buscando região para fundar'
    deslocar(jogo,jogador,u,alvo,pais)
    if (u.x,u.y)==alvo and jogo.pode_fundar_unidade(jogador,u):
        if jogo.fundar_cidade_cpu(jogador,u): return 'fundou cidade'
    return 'colono a caminho'


def valor_obra(jogo,tipo,tile):
    if tipo=='Estrada': return 0
    c=jogo.cidade_dona_tile(*tile)
    localizar=getattr(jogo,"jogador_por_id",None)
    j=localizar(c.dono_id) if c and localizar else None
    bonus,_=strategic_resources.filtrar_bonus(jogo.mundo,j,*tile,tipo,jogo.mundo.prever_bonus_melhoria(*tile,tipo))
    pesos={'producao':4,'alimento':3,'ouro':2,'ciencia':3,'fe':1}
    if c and bonus.get('alimento',0)>0 and jogo.rendimentos_cidade(c).get('alimento',1)<=0:
        pesos['alimento']=12
    return sum(pesos.get(k,1)*v for k,v in bonus.items())


def obra_justificada(jogo,jogador,nome,p,cidade=None):
    cidade=cidade or jogo.cidade_dona_tile(*p)
    if not cidade or cidade.dono_id!=jogador.id: return False
    territorio=jogo.territorio_cidade(cidade)
    existentes={ (x,y) for tipo,x,y in cidade.melhorias
                 if (x,y) in territorio and jogo.mundo.melhoria_em(x,y)==tipo }
    limite=cidade.populacao+1
    if len(existentes)<limite: return True
    # Uma oportunidade estratégica recém-revelada pode justificar uma reserva extra.
    variante=jogo.mundo.variante_em(*p) or {}
    recurso=variante.get('recurso_estrategico')
    from data import RECURSOS_ESTRATEGICOS
    definicao=RECURSOS_ESTRATEGICOS.get(recurso,{})
    return (len(existentes)==limite and definicao.get('melhoria')==nome
            and definicao.get('tecnologia') in jogador.tecnologias
            and jogador.recursos_estrategicos.get(recurso,0)<strategic_resources.capacidade(jogador)
            and not any((jogo.mundo.variante_em(*q) or {}).get('recurso_estrategico')==recurso
                        for q in existentes))


def executar_obra_local(jogo,jogador,u):
    opcoes=[(valor_obra(jogo,n,p),n,p) for n,p,ok,_ in territory.opcoes(jogo,jogador,u)
            if ok and n!='Estrada' and obra_justificada(jogo,jogador,n,p)]
    if not opcoes: return False
    _,nome,p=max(opcoes)
    return territory.executar(jogo,jogador,u,nome,p)[0]


def alvos_obras(jogo,jogador,naval=False):
    """Candidatos econômicos em território próprio, sem alterar estado."""
    nomes=['Barco de Pesca'] if naval else ['Fazenda','Pasto','Mina']
    for cidade in jogador.cidades:
        for p in sorted(jogo.territorio_cidade(cidade)):
            if p not in jogador.explorado: continue
            if jogo.mundo.melhoria_em(*p) or jogo.acampamento_em(*p): continue
            for nome in nomes:
                if not jogo.mundo.pode_construir_melhoria(*p,nome): continue
                if not obra_justificada(jogo,jogador,nome,p,cidade): continue
                if not MotorRequisitos.verificar_item('melhoria',nome,jogador,jogo,cidade,p)[0]: continue
                if jogador.ouro<MELHORIAS[nome].get('custo_ouro',0) and MELHORIAS[nome].get('custo_ouro',0): continue
                yield nome,p


def agir_trabalhador(jogo,jogador,u,custos,pais):
    if executar_obra_local(jogo,jogador,u): return 'obra concluída'
    candidatos=[]
    for nome,p in alvos_obras(jogo,jogador,'trabalho_naval' in UNIDADES.get(u.tipo,{}).get('tags',[])):
        posicoes=[p]
        if nome=='Mina' and jogo.mundo.terreno(*p)=='Montanha':
            posicoes=jogo.mundo.vizinhos(*p)
        for q in posicoes:
            if q in custos and custos[q]>0:
                candidatos.append((valor_obra(jogo,nome,p)/(1+0.4*custos[q]),-custos[q],q))
    if candidatos:
        deslocar(jogo,jogador,u,max(candidatos)[-1],pais)
        if u.movimento>0 and executar_obra_local(jogo,jogador,u): return 'obra concluída'
        return 'a caminho de melhoria'
    # Não bloqueia o único espaço de saída da cidade quando o trabalho acabou.
    origem=(u.x,u.y)
    centros={(c.x,c.y) for c in jogador.cidades}
    if centros and min(distancia(origem,p,jogo.mundo) for p in centros)<=1:
        livres=[(c,p) for p,c in custos.items() if c>0 and min(distancia(p,q,jogo.mundo) for q in centros)>=2]
        if livres: deslocar(jogo,jogador,u,min(livres)[-1],pais)
    return 'sem obra disponível'


def agir_explorador(jogo,jogador,u,custos,pais):
    alvo=fronteira(jogo,jogador,custos)
    if alvo is not None:
        deslocar(jogo,jogador,u,alvo,pais)
        return 'explorando'
    return 'aguardando'


def agir_militar(jogo,jogador,u,custos,pais):
    origem=(u.x,u.y)
    centros={(c.x,c.y) for c in jogador.cidades}
    hostis=strategy.ameacas(jogo,jogador)
    compat=[b for b in hostis if combat.a_distancia(u) or u.dominio==b.dominio]
    # Retirada de feridos para área própria e longe do alcance rival.
    if u.vida<40 and combat.pode_atacar(u):
        def risco(p):
            return sum(max(0,b.alcance+2-distancia(p,(b.x,b.y),jogo.mundo)) for b in compat)
        seguros=[(risco(p),min((distancia(p,c,jogo.mundo) for c in centros),default=0),custo,p)
                 for p,custo in custos.items()]
        if seguros:
            alvo=min(seguros)[-1]
            if alvo!=origem: deslocar(jogo,jogador,u,alvo,pais)
        u.fortificar()
        return 'recuando e recuperando vida'
    # Ameaças contra centros próprios têm prioridade, inclusive bárbaros.
    ameaças=[b for b in compat if any(distancia((b.x,b.y),c,jogo.mundo)<=3 for c in centros)]
    alvo=None
    if ameaças:
        alvo=min(ameaças,key=lambda b:(min(distancia((b.x,b.y),c,jogo.mundo) for c in centros),b.vida,str(b.id)))
    elif jogador.guerras and combat.pode_atacar(u):
        cidades=[c for c in jogo.cidades if c.dono_id!=jogador.id and (c.x,c.y) in jogador.visivel
                 and combat.hostis(jogo,u.dono_id,c.dono_id) and u.dominio=='terra']
        if cidades:
            # Todas as tropas selecionam um alvo de campanha comum (fraqueza + proximidade do império).
            alvo=min(cidades,key=lambda c:(c.resistencia+5*min((distancia((c.x,c.y),p,jogo.mundo) for p in centros),default=0),str(c.id)))
        elif compat:
            alvo=min(compat,key=lambda b:(distancia(origem,(b.x,b.y),jogo.mundo),b.vida,str(b.id)))
    if alvo is not None and combat.pode_atacar(u):
        destino=(alvo.x,alvo.y)
        def posicao(p,custo):
            d=distancia(p,destino,jogo.mundo)
            # Unidades à distância procuram seu alcance máximo, evitando retaliação.
            exposicao=sum(max(0,b.alcance+1-distancia(p,(b.x,b.y),jogo.mundo)) for b in compat)
            return (max(0,d-u.alcance),exposicao if combat.a_distancia(u) else 0,
                    abs(d-u.alcance),custo,p)
        candidatos=[posicao(p,c) for p,c in custos.items() if p not in centros and p!=destino]
        if candidatos:
            melhor=min(candidatos)
            if melhor<posicao(origem,0):
                deslocar(jogo,jogador,u,melhor[-1],pais)
                if u.movimento>0 and (combat.atacar_alvo_ia(jogo,jogador,u) or siege.atacar_cidade_ia(jogo,jogador,u)):
                    return 'ataque coordenado'
                return 'defendendo cidade' if ameaças else 'avançando para objetivo de campanha'
    # Em paz, distribui guarnições por cidade em vez de concentrar tudo na capital.
    if centros and min(distancia(origem,p,jogo.mundo) for p in centros)<=1:
        livres=[(c,p) for p,c in custos.items() if c>0 and min(distancia(p,q,jogo.mundo) for q in centros)>=2]
        if livres and origem in centros:
            deslocar(jogo,jogador,u,min(livres)[-1],pais)
            return 'liberando espaço de produção'
    if jogador.cidades:
        exercito=strategy.militares(jogador)
        cidade=min(jogador.cidades,key=lambda c:(sum(distancia((v.x,v.y),(c.x,c.y),jogo.mundo)<=2 for v in exercito if v is not u),
                                                distancia(origem,(c.x,c.y),jogo.mundo),str(c.id)))
        centro=(cidade.x,cidade.y)
        if distancia(origem,centro,jogo.mundo)>2:
            candidatos=[(distancia(p,centro,jogo.mundo),c,p) for p,c in custos.items() if p not in centros]
            if candidatos: deslocar(jogo,jogador,u,min(candidatos)[-1],pais)
            return 'redistribuindo guarnições'
    if not u.fortificada: u.fortificar()
    return 'reserva militar'

def contagem_unidades(jogador):
    cont=Counter(u.tipo for u in jogador.unidades)
    cont.update(c.producao_nome for c in jogador.cidades if c.producao_tipo=='unidade' and c.producao_nome)
    return cont


def ha_expansao(jogo,jogador,cidade):
    centro=(cidade.x,cidade.y)
    # Verificação barata; a rota real é calculada pelo colono.
    return any((p:=jogo.mundo.normalizar(x,y)) is not None and local_fundacao(jogo,jogador,p)
               for x in range(centro[0]-RAIO_BUSCA,centro[0]+RAIO_BUSCA+1)
               for y in range(centro[1]-RAIO_BUSCA,centro[1]+RAIO_BUSCA+1))


def escolher_producao(jogo,jogador,cidade):
    if cidade.producao_nome or cidade.em_revolta or cidade.ocupada(getattr(jogo,'turno',0)): return None
    rend=jogo.rendimentos_cidade(cidade)
    taxa=rend['producao']
    if taxa<=0: return None
    cont=contagem_unidades(jogador)
    nc=len(jogador.cidades)
    militares=sum(cont[n] for n,d in UNIDADES.items()
                  if 'militar' in d.get('tags',[]) and 'reconhecimento' not in d.get('tags',[])
                  and 'naval' not in d.get('tags',[]))
    terrestres=sum(1 for _ in alvos_obras(jogo,jogador))
    pesca=any(alvos_obras(jogo,jogador,True))
    opcoes=[]
    def oferecer(cat,nome,score):
        if score<=0: return
        dados=(UNIDADES if cat=='unidade' else CONSTRUCOES).get(nome)
        if dados is None or (cat=='construcao' and nome in cidade.construcoes): return
        if cidade.populacao<dados.get('populacao_min',0): return
        if cat=='unidade':
            # Considera os demais projetos já iniciados pela IA/governador.
            if any(strategic_resources.saldo_livre_planejamento(jogador,r)<q
                   for r,q in strategic_resources.custo_unidade(nome).items()): return
        # Se o tesouro está em déficit, prioriza receita em vez de novas despesas.
        if jogador.ouro<0 and dados.get('manutencao_ouro',0)>0 and score<100:
            score-=30
        if cat=='construcao' and 'ouro' in dados.get('tags',[]) and jogador.ouro<0:
            score+=35
        if MotorRequisitos.verificar_item(cat,nome,jogador,jogo,cidade)[0]:
            # Necessidades concretas (trabalhador, defesa, fome) continuam acima
            # da personalidade; a agenda desempata o planejamento normal.
            agenda=strategy.bonus_producao(jogador,dados) if score<95 else 0
            # A especialização mantém peso, mas não supera fome ou defesa urgente.
            preferencia=min(32,leaders.bonus_prioridade(jogador,nome)+agenda) if score<95 else 0
            custo=economy.custo_producao(cat,nome,jogador)
            if cat=='construcao' and score<95:
                score-=min(15,max(0,custo/taxa-6))
            opcoes.append((score+preferencia,-custo,cat,nome))
    def unidades_com(*tags):
        return [n for n,d in UNIDADES.items() if not d.get('somente_barbaros')
                and all(t in d.get('tags',[]) for t in tags)]
    def oferecer_grupo(nomes,base,poder=False):
        for nome in nomes:
            d=UNIDADES[nome]
            valor=(d.get('forca',0)+d.get('defesa',0)+2*d.get('alcance',0)+d.get('movimento',0)) if poder else 0
            oferecer('unidade',nome,base+valor)

    # Necessidades urgentes vêm antes das preferências gerais do catálogo.
    for nome,d in CONSTRUCOES.items():
        tags=set(d.get('tags',[]))
        if 'felicidade' in tags: oferecer('construcao',nome,135 if cidade.felicidade<=0 else 55)
    if rend.get('alimento',1)<=0:
        for nome,d in CONSTRUCOES.items():
            if 'alimento' in d.get('tags',[]): oferecer('construcao',nome,140)
    colonos=unidades_com('expansao')
    if not jogador.guerras and nc+sum(cont[n] for n in colonos)<strategy.interesse_expansao(jogador) and not any(cont[n] for n in colonos) and cidade.populacao>=2 and ha_expansao(jogo,jogador,cidade):
        oferecer_grupo(colonos,max(0,135-12*max(0,nc-2)-(45 if jogador.ouro<0 else 0)))
    trabalhadores=unidades_com('trabalho')
    if terrestres and sum(cont[n] for n in trabalhadores)<max(1,min(nc,(terrestres+2)//3)):
        oferecer_grupo(trabalhadores,120)
    terrestres_militares=[n for n in unidades_com('militar','terrestre')
                          if 'reconhecimento' not in UNIDADES[n].get('tags',[])]
    risco=strategy.defensor_necessario(jogo,jogador,cidade)
    meta=strategy.meta_exercito(jogador,risco)
    if (jogador.guerras or risco) and militares<meta:
        oferecer_grupo(terrestres_militares,100 if risco else 88,True)
    if militares<min(meta,nc):
        oferecer_grupo(terrestres_militares,62,True)
    elif militares<meta and strategy.objetivo(jogador)=='militar':
        oferecer_grupo(terrestres_militares,82,True)
    exploradores=unidades_com('reconhecimento')
    if sum(cont[n] for n in exploradores)<1 and nc>0:
        oferecer_grupo(exploradores,65)
    barcos=[n for n in unidades_com('trabalho_naval')]
    if pesca and sum(cont[n] for n in barcos)<max(1,min(nc,2)):
        oferecer_grupo(barcos,60,True)
    if not jogador.religiao_fundada and not any('Templo' in c.construcoes or c.producao_nome=='Templo' for c in jogador.cidades):
        oferecer('construcao','Templo',79)
    prioridade_tags={'producao':85,'ciencia':80,'alimento':73,'ouro':62,'cultura':58,
                     'religiao':40,'defesa':30,'felicidade':55}
    for nome,d in CONSTRUCOES.items():
        oferecer('construcao',nome,max((prioridade_tags.get(t,35) for t in d.get('tags',[])),default=35))
    if militares<2*nc:
        oferecer_grupo(terrestres_militares,15,True)
    if not opcoes: return None
    ordenadas=sorted(opcoes,reverse=True)
    escolha=ai_quality.escolher(jogo,jogador,ordenadas,
        critica=cidade.felicidade<=0 or rend.get('alimento',1)<=0 or not cidade.construcoes)
    if escolha is None:return None
    _,_,cat,nome=escolha
    return cat,nome
