"""Diagnósticos somente de leitura: integridade e métricas por turno."""
from collections import Counter
import government
import policy
import religion
import culture
import diplomatic_offers as ofertas
import trade
import victory
import city_states
from diplomacy import fronteiras_abertas as diplomacy_fronteiras


def verificar(jogo):
    erros=[]
    def exigir(condicao,mensagem):
        if not condicao: erros.append(mensagem)
    jogadores={j.id:j for j in jogo.jogadores}
    uids={j.uid:j for j in jogo.jogadores}
    exigir(len(jogadores)==len(jogo.jogadores),'IDs de jogador duplicados')
    exigir(len(uids)==len(jogo.jogadores),'UIDs de jogador duplicados')
    exigir(type(getattr(jogo,'ativ_auto',True)) is bool,'Autoabertura de atividades inválida')
    exigir(isinstance(getattr(jogo,'atividades_contextos_lidos',set()),set),'Contextos de atividades inválidos')
    exigir(type(getattr(jogo,'conselheiros_auto',True)) is bool,'Preferência dos conselheiros inválida')
    exigir(isinstance(getattr(jogo,'conselhos_lidos',set()),set),'Histórico de conselhos inválido')
    for nome,lista in [('cidade',jogo.cidades),('unidade',jogo.unidades)]:
        ids=[e.id for e in lista]
        exigir(all(ids) and len(ids)==len(set(ids)),f'ID ausente ou duplicado: {nome}')
        for e in lista:
            dono=jogadores.get(e.dono_id)
            exigir(dono is not None,f'{nome} {e.id}: dono inexistente')
            if dono:
                colecao=dono.cidades if nome=='cidade' else dono.unidades
                exigir(colecao.count(e)==1,f'{nome} {e.id}: registro inconsistente no dono')
            exigir(jogo.mundo.dentro(e.x,e.y),f'{nome} {e.id}: fora do mapa')
    tiles={}
    religioes=religion.religioes(jogo)
    for c in jogo.cidades:
        exigir(c.populacao>=1,f'{c.id}: população inválida')
        exigir(c.alimento>=0 and c.turnos_fome>=0,f'{c.id}: reservas ou fome inválidas')
        exigir(c.festival_ate<=c.festival_disponivel,f'{c.id}: festival com prazo inválido')
        exigir(1<=c.resistencia<=c.resistencia_max,f'{c.id}: resistência inválida')
        exigir((c.x,c.y) in c.tiles_territorio,f'{c.id}: centro fora do território')
        for p in c.tiles_territorio:
            exigir(jogo.mundo.dentro(*p),f'{c.id}: território fora do mapa {p}')
            exigir(p not in tiles,f'{c.id}: território sobreposto {p} com {tiles.get(p)}')
            tiles[p]=c.id
        for tipo,x,y in c.melhorias:
            exigir((x,y) in c.tiles_territorio and jogo.mundo.melhoria_em(x,y)==tipo,
                   f'{c.id}: melhoria inconsistente {tipo} ({x},{y})')
        exigir(type(c.cultura_total) is int and type(c.cultura_reserva) is int and 0<=c.cultura_reserva<=min(c.cultura_total,culture.RESERVA_MAX),f'{c.id}: reserva cultural inválida')
        for uid,p in c.pressao_cultural.items():
            exigir(any(j.uid==uid and j.tipo!='barbaro' for j in jogo.jogadores) and type(p) is int and 0<p<=60,f'{c.id}: pressão cultural inválida {uid}')
        for uid,p in c.pressao_religiosa.items():
            exigir(uid in religioes and type(p) is int and 0<p<=religion.MAX_PRESSAO,
                   f'{c.id}: pressão religiosa inválida {uid}')
    for u in jogo.unidades:
        exigir(0<u.vida<=u.vida_max,f'{u.id}: vida inválida')
        exigir(-1e-8<=u.movimento<=u.movimento_max+1e-8,f'{u.id}: movimento inválido')
        if u.esta_embarcada:
            t=u.embarcada_em
            exigir(t in jogo.unidades and u in t.carga and t.dono_id==u.dono_id,
                   f'{u.id}: vínculo de transporte inconsistente')
        for carga in u.carga:
            exigir(carga in jogo.unidades and carga.embarcada_em is u,
                   f'{u.id}: passageiro sem vínculo recíproco')
        exigir(len(u.carga)<=u.capacidade_transporte,f'{u.id}: capacidade de transporte excedida')
    for j in jogo.jogadores:
        for e in j.cidades:
            exigir(e in jogo.cidades and e.dono_id==j.id,f'{j.uid}: cidade órfã {e.id}')
        for e in j.unidades:
            exigir(e in jogo.unidades and e.dono_id==j.id,f'{j.uid}: unidade órfã {e.id}')
        capitais=[c.id for c in j.cidades if c.capital]
        exigir((capitais==[j.capital_id] and j.capital_id in {c.id for c in j.cidades})
               if j.cidades else (not capitais and j.capital_id is None),
               f'{j.uid}: capital inconsistente')
        exigir(len(j.politicas)<=government.vagas(j),f'{j.uid}: excesso de políticas')
        exigir(j.politicas.issubset(set(policy.disponiveis(j,jogo))),f'{j.uid}: política indisponível')
        for campo in ('contatos_diplomaticos','fronteiras_abertas','aliancas','guerras','treguas'):
            colecao=getattr(j,campo)
            for uid in colecao:
                outro=uids.get(uid)
                exigir(outro is not None and outro is not j and j.uid in getattr(outro,campo),
                       f'{j.uid}: {campo} não recíproco com {uid}')
                if outro and campo in ('guerras','treguas') and j.uid in getattr(outro,campo):
                    exigir(colecao[uid]==getattr(outro,campo)[j.uid],f'{j.uid}: prazo divergente {campo} {uid}')
        exigir(j.aliancas.issubset(j.fronteiras_abertas),f'{j.uid}: aliança sem fronteiras abertas')
        exigir(not(set(j.guerras)&j.aliancas),f'{j.uid}: guerra contra aliado')
        exigir(all(type(v) is int and 0<=v<=5 for v in j.vitoria_sequencias.values()),f'{j.uid}: sequência de vitória inválida')
        exigir(not(set(j.guerras)&j.fronteiras_abertas),f'{j.uid}: guerra e fronteira aberta simultâneas')
        if j.tipo=='cidade_estado':
            exigir(all(uid in uids and uids[uid].tipo=='civilizacao' and type(v) is int and 0<=v<=100 for uid,v in j.influencia.items()),f'{j.uid}: influência inválida')
            if j.pacto_estado:
                a=city_states.patrono(jogo,j)
                exigir(bool(a and a.tipo=='civilizacao' and a.cidades and j.cidades and not j.integrada_a and diplomacy_fronteiras(a,j)),f'{j.uid}: vínculo inválido')
            if j.integrada_a: exigir(not j.cidades and not j.unidades and not j.pacto_estado,f'{j.uid}: integração incompleta')
        origens=[r['origem'] for r in j.rotas_comerciais if trade.estado(jogo,j,r)[0]!='encerrada']
        exigir(len(origens)==len(set(origens)),f'{j.uid}: rotas duplicadas na origem')
    propostas=ofertas.registros(jogo)
    exigir(len(propostas)<=ofertas.MAX_PENDENTES,'limite de propostas diplomáticas excedido')
    exigir(len({r['origem'] for r in propostas})==len(propostas),'propostas duplicadas por origem')
    for r in propostas:
        a=uids.get(r['origem']); b=uids.get(r['destino'])
        exigir(bool(a and b and not a.humano and b.humano and r['tipo'] in ofertas.TIPOS
                    and r['turno']<=jogo.turno<r['expira'] and r['expira']==r['turno']+ofertas.VALIDADE),f"proposta diplomática inválida {r['id']}")
    return sorted(set(erros))


def medir(jogo,turno_concluido,segundos=0.0):
    """Uma linha por civilização; inclui eliminadas para séries comparáveis."""
    ranking={l['uid']:l for l in victory.classificacao(jogo)}
    receitas=trade.rendimentos(jogo)
    linhas=[]
    for j in victory.concorrentes(jogo):
        l=ranking[j.uid]
        rotas=trade.contagens(jogo,j)
        linhas.append(dict(turno_concluido=turno_concluido,turno_estado=jogo.turno,
            uid=j.uid,civilizacao=j.civilizacao,lider=j.lider_nome,lider_id=j.lider_id,humano=j.humano,viavel=l['ativa'],
            pontos=l['pontos'],posicao=l['posicao'],cidades=len(j.cidades),
            populacao=sum(c.populacao for c in j.cidades),unidades=len(j.unidades),
            colonos=sum(u.tipo=='Colono' for u in j.unidades),ouro=j.ouro,ciencia=j.ciencia,
            fe=j.fe,tecnologias=len(j.tecnologias),edificios=sum(len(c.construcoes) for c in j.cidades),
            melhorias=sum(len(c.melhorias) for c in j.cidades),guerras=len(j.guerras),
            rotas_ativas=rotas['total'],
            rotas_locais=rotas['locais'],
            caravanas_internas=rotas['internas'],
            rotas_enviadas=rotas['enviadas'],
            rotas_recebidas=rotas['recebidas'],
            caravanas_em_viagem=rotas['em_viagem'],
            receita_comercial=receitas.get(j.id,0),governo=j.governo,
            politicas='; '.join(sorted(j.politicas)),religiao=(j.religiao_fundada or {}).get('nome',''),
            propostas_diplomaticas_pendentes=sum(r['origem']==j.uid or r['destino']==j.uid for r in ofertas.pendentes(jogo)),
            cultura_total=sum(c.cultura_total for c in j.cidades),
            cultura_por_turno=sum(culture.taxa(jogo,c) for c in j.cidades),
            cidades_pressao_cultural=sum(culture.pressao(jogo,c)[0]>0 for c in j.cidades),
            cidades_seguidoras=sum(religion.predominante(c)==j.uid for c in jogo.cidades),
            protegidas=sum(b.pacto_estado is not None and b.pacto_estado['patrono']==j.uid and b.pacto_estado['tipo']=='protecao' for b in jogo.jogadores),
            vassalas=sum(b.pacto_estado is not None and b.pacto_estado['patrono']==j.uid and b.pacto_estado['tipo']=='vassalagem' for b in jogo.jogadores),
            integradas=sum(b.integrada_a==j.uid for b in jogo.jogadores),
            revoltas=sum(c.em_revolta for c in j.cidades),
            reservas_alimento=sum(c.alimento for c in j.cidades),
            cidades_com_fome=sum(c.turnos_fome>0 for c in j.cidades),
            felicidade_media=round(sum(c.felicidade for c in j.cidades)/max(1,len(j.cidades)),3),
            festivais_ativos=sum(jogo.turno<c.festival_ate for c in j.cidades),
            ocupadas=sum(c.ocupada(jogo.turno) for c in j.cidades),segundos_turno=round(segundos,6)))
    return linhas


def resumo_eventos(eventos):
    return dict(sorted(Counter(e['tipo'] for e in eventos).items()))


def estado_comparavel(jogo):
    """Snapshot serializável de campos essenciais para comparar save/load."""
    from savegame import serializar_jogo
    d=serializar_jogo(jogo)
    # Visibilidade é recalculada durante o load; ordem de conjuntos e mapas
    # derivados de rios não indica diferença semântica.
    for j in d['jogadores']:
        j.pop('visivel',None)
        j.pop('explorado',None)
    import json
    # Compara também o mapa persistente e o gerador aleatório. Normaliza
    # listas/tuplas e a ordem das coleções de coordenadas.
    mundo=d['mundo']
    mapa={k:mundo[k] for k in ('largura','altura','seed','tiles','estradas')}
    mapa['florestas']=mundo.get('florestas',[])
    for k in ('variantes','melhorias'):
        mapa[k]=sorted(mundo[k],key=lambda v:(v['x'],v['y']))
    mapa['rios']=sorted(sorted(e) for e in mundo['rios'])
    estado={k:d[k] for k in ('turno','ano','configuracao','jogadores','cidades','unidades',
                            'acampamentos_barbaros','resultado_partida','id_counters','rng_state',
                            'ativ_auto','conselheiros_auto','notificacoes','cronicas')}
    estado['vitoria_ultimo_turno']=d.get('vitoria_ultimo_turno')
    estado['conselhos_lidos']=d.get('conselhos_lidos',[])
    estado['atividades_contextos_lidos']=d.get('atividades_contextos_lidos',[])
    estado['mapa']=mapa
    return json.loads(json.dumps(estado,ensure_ascii=False))
