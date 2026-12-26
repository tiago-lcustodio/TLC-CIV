"""Pendências derivadas do estado; não executa ações nem altera a partida."""
import research
import combat
from data import TECNOLOGIAS, CRENCAS
import policy
import government
import religion
import modernization
import diplomatic_offers as ofertas


def listar(jogo):
    j=jogo.jogador_humano
    if getattr(jogo,'resultado_partida',None) is not None: return []
    itens=[]
    def add(tipo,titulo,detalhe,alvo=None,contexto=None):
        itens.append(dict(tipo=tipo,titulo=titulo,detalhe=detalhe,alvo=alvo,contexto=contexto))
    for r in ofertas.pendentes(jogo):
        a=ofertas.obter(jogo,r['origem'])
        if a: add('diplomacia',f'{ofertas.nome(a)}: {ofertas.TIPOS[r["tipo"]][0]}',f'Responda até T{r["expira"]-1}. Nenhuma obrigação automática.',r['id'])
    if not j.cidades:
        colonos=[u for u in j.unidades if u.tipo=='Colono' and not u.esta_embarcada]
        if colonos: add('unidade','Fundar primeira cidade','Desbloqueia pesquisa, política, religião e economia.',colonos[0].id)
    else:
        opcoes=research.disponiveis(j,jogo)
        if not j.pesquisa_atual and opcoes:
            sugestao=min(opcoes,key=lambda n:(TECNOLOGIAS[n]['custo_ciencia'],n))
            add('tecnologia','Escolher pesquisa',f'Sugestão: {sugestao}. Escolha livre.',sugestao)
        if len(j.politicas)<policy.vagas(j) and any(policy.verificar(jogo,j,n)[0] for n in policy.disponiveis(j,jogo)):
            add('politica','Adotar política','Há uma vaga disponível e políticas desbloqueadas.')
        if j.governo==government.INICIAL and any(government.verificar(jogo,j,n)[0] for n in government.disponiveis(j,jogo)):
            add('governo','Escolher governo','Há um governo avançado disponível.')
        if not j.religiao_fundada and any(religion.verificar_fundacao(jogo,j,c,next(iter(CRENCAS)))[0] for c in j.cidades):
            add('religiao','Fundar religião','Templo e Fé suficientes; escolha uma crença.')
    for c in j.cidades:
        if c.em_revolta: add('cidade',f'{c.nome}: revolta','Abra Administração: festival, felicidade e crescimento.',c.id)
        elif c.ocupada(jogo.turno): add('cidade',f'{c.nome}: ocupação',f'Termina no turno {c.ocupacao_ate}.',c.id)
        elif c.felicidade<0 or c.lealdade<0: add('cidade',f'{c.nome}: instabilidade','Verifique felicidade e lealdade.',c.id)
        if c.turnos_fome:
            add('cidade',f'{c.nome}: escassez alimentar','Reservas esgotadas; priorize fazendas, celeiro e Agrarismo.',c.id)
        elif hasattr(jogo,'rendimentos_cidade') and jogo.rendimentos_cidade(c).get('alimento',0)<0:
            add('cidade',f'{c.nome}: déficit alimentar','O consumo excede a produção; consulte Administração.',c.id)
        if c.resistencia<c.resistencia_max:
            add('cidade',f'{c.nome}: danos urbanos',f'Resistência {c.resistencia}/{c.resistencia_max}.',c.id)
        if not c.em_revolta and not c.ocupada(jogo.turno):
            if not c.producao_nome:
                if c.fila_suspensa:
                    add('cidade',f'{c.nome}: produção suspensa','Retome manualmente ou reative a fila/governador.',c.id)
                elif c.fila_producao:
                    cat,nome=c.fila_producao[0]
                    ok,motivo=c.verificar_producao(cat,nome,j,jogo)
                    if not ok: add('cidade',f'{c.nome}: fila bloqueada',f'{nome}: {motivo}',c.id)
                elif not c.governador:
                    add('cidade',f'{c.nome}: escolher produção','Retome um projeto ou escolha unidade/edifício.',c.id)
            elif c.producao_investida>=c.custo_producao_atual:
                add('cidade',f'{c.nome}: produção aguardando','Verifique espaço livre, população ou recursos estratégicos.',c.id)
    if j.cidades and j.ouro<0: add('economia','Tesouro deficitário',f'Saldo: {j.ouro} ouro.')
    hostis=[v for v in jogo.unidades if v.dono_id!=j.id and (v.x,v.y) in j.visivel and not v.esta_embarcada and combat.hostis(jogo,j.id,v.dono_id)]
    avisados=getattr(jogo,'atividades_contextos_lidos',set())
    contextos_ativos=set()
    for u in j.unidades:
        if u.esta_embarcada: continue
        if modernization.regra(u) and modernization.verificar(jogo,j,u)[0]:
            r=modernization.regra(u)
            add('unidade',f'{u.tipo}: modernização disponível',f'{r["destino"]} por {r["custo_ouro"]} ouro; selecione Modernizar.',u.id)
        if u.vida<u.vida_max:
            add('unidade',f'{u.tipo}: ferido',f'{u.vida}/{u.vida_max} PV. Fortificar permite recuperar vida.',u.id)
        proximos=sorted(v.id for v in hostis if combat.distancia(u,v,getattr(jogo,'mundo',None))<=2)
        if proximos:
            contexto=f'inimigo-proximo:{u.id}:'+','.join(proximos); contextos_ativos.add(contexto)
            if contexto not in avisados:
                add('unidade',f'{u.tipo}: inimigo próximo','Unidade hostil visível a até dois tiles.',u.id,contexto)
    avisados.intersection_update(contextos_ativos)
    return itens


def marcar_contextos_lidos(jogo,itens):
    if not hasattr(jogo,'atividades_contextos_lidos'): jogo.atividades_contextos_lidos=set()
    jogo.atividades_contextos_lidos.update(i['contexto'] for i in itens if i.get('contexto'))
