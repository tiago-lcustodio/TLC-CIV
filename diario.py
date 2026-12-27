"""Diário da partida: avisos pessoais e crônicas de acontecimentos conhecidos.

Os textos são materializados no momento do evento, para sobreviver a mudanças
de dono/nome e ao descarte do histórico técnico do barramento.
"""
from events import (ON_TECH_RESEARCHED, ON_CITY_FOUNDED, ON_CITY_REVOLT, ON_CITY_CAPTURED,
                    ON_CITY_SECESSION, ON_FIRST_CONTACT, ON_DIPLOMACY, ON_GOVERNMENT_CHANGED,
                    ON_POLICY_CHANGED, ON_RELIGION_FOUNDED, ON_RELIGION_CHANGED, ON_RELIGION_SPREAD, ON_COMBAT_END, ON_CITY_GROWTH,
                    ON_BUILDING_COMPLETED, ON_UNIT_CREATED, ON_TRADE, ON_GAME_END, ON_BORDER_EXPANDED, ON_CULTURE_PRESSURE, ON_DIPLOMATIC_OFFER)
from data import TECNOLOGIAS, UNIDADES, CONSTRUCOES, MELHORIAS, POLITICAS, GOVERNOS, ERAS
from requirements import MotorRequisitos

# Limites independentes do histórico técnico de eventos.
LIMITE_AVISOS = 1000
LIMITE_CRONICAS = 3000


def inicializar(jogo, dados=None):
    dados = dados or {}
    jogo.ativ_auto = dados.get('ativ_auto', True) is True
    jogo._ativ_auto_pendente = False
    jogo._aviso_pesquisa = None
    jogo._ativ_unidade_retorno = None
    jogo.atividades_contextos_lidos=set(dados.get('atividades_contextos_lidos',[]))
    jogo.notificacoes = _carregar(dados.get('notificacoes'), LIMITE_AVISOS, True)
    jogo.cronicas = _carregar(dados.get('cronicas'), LIMITE_CRONICAS, False)
    jogo.eventos.registrar('*', lambda evento: registrar_evento(jogo, evento))


def _carregar(raw, limite, avisos):
    if not isinstance(raw, list):
        return []
    resultado = []
    for item in raw[-limite:]:
        if not isinstance(item, dict) or not isinstance(item.get('texto'), str):
            continue
        if type(item.get('turno')) is not int or type(item.get('ano')) is not int:
            continue
        registro = {k: item[k] for k in ('texto', 'turno', 'ano')}
        registro['tipo'] = item.get('tipo') if isinstance(item.get('tipo'), str) else 'geral'
        if avisos:
            registro['lido'] = item.get('lido') is True
            if isinstance(item.get('grupo'),str) and isinstance(item.get('itens'),list):
                registro['grupo']=item['grupo']
                registro['itens']=[x for x in item['itens'] if isinstance(x,str)]
            for k in ('atacante', 'defensor'):
                if isinstance(item.get(k), str):
                    registro[k] = item[k]
        resultado.append(registro)
    return resultado


def _registro(jogo, tipo, texto, turno=None):
    return dict(tipo=tipo, texto=texto, turno=jogo.turno if turno is None else turno,
                ano=jogo.calendario.ano)


def avisar(jogo, texto, tipo='geral', **extras):
    registro = _registro(jogo, tipo, texto)
    registro.update(extras, lido=False)
    jogo.notificacoes.append(registro)
    # Preserva avisos não lidos preferencialmente.
    if len(jogo.notificacoes) > LIMITE_AVISOS:
        indice = next((i for i, a in enumerate(jogo.notificacoes) if a['lido']), 0)
        jogo.notificacoes.pop(indice)
    return registro


ROTULOS_ROTINA={'obras':'Obras automatizadas','fronteiras':'Expansões de fronteira','rotas':'Deslocamentos concluídos'}


def avisar_rotina(jogo,grupo,texto,tipo='geral'):
    """Agrupa somente eventos rotineiros não lidos do mesmo turno."""
    for aviso in reversed(jogo.notificacoes):
        if aviso['turno']!=jogo.turno: continue
        if aviso.get('grupo')==grupo and not aviso['lido']:
            aviso['itens'].append(texto)
            aviso['texto']=f"{ROTULOS_ROTINA[grupo]} ({len(aviso['itens'])})\n"+'\n'.join(aviso['itens'])
            return aviso
    return avisar(jogo,texto,tipo,grupo=grupo,itens=[texto])


def nao_lidos(jogo):
    return sum(not a['lido'] for a in jogo.notificacoes)


def marcar_todos(jogo):
    for a in jogo.notificacoes:
        a['lido'] = True


def data_texto(registro):
    ano = registro['ano']
    return f"T{registro['turno']} · {abs(ano)} {'a.C.' if ano < 0 else 'd.C.'}"


def desbloqueios(jogador, jogo=None):
    """Capacidades habilitadas pela tecnologia, não disponibilidade local.

    População, costa, cooldown, recursos, vagas e terrenos continuam sujeitos
    aos motores próprios. A diferença antes/depois evita anunciar duplicatas.
    """
    resultado = set()
    for tipo, catalogo in (('unidade', UNIDADES), ('construção', CONSTRUCOES),
                           ('melhoria', MELHORIAS), ('política', POLITICAS),
                           ('governo', GOVERNOS), ('pesquisa', TECNOLOGIAS)):
        for nome, item in catalogo.items():
            if item.get('somente_barbaros') or (tipo == 'pesquisa' and nome in jogador.tecnologias):
                continue
            requisitos = MotorRequisitos._requisitos_definicao(item)
            if tipo == 'pesquisa':
                requisitos += [{'tipo': 'tecnologia', 'id': n} for n in item.get('pre_requisitos', [])]
                if ERAS.index(item['era']) > ERAS.index(jogador.era) + 1:
                    continue
            requisitos = [r for r in requisitos if r.get('tipo') in ('tecnologia', 'era', 'civilizacao')]
            if not MotorRequisitos.verificar({'requisitos': requisitos}, jogador, jogo)[0]:
                continue
            categoria = {'construção': 'construcao', 'política': 'politica', 'pesquisa': 'tecnologia'}.get(tipo, tipo)
            fontes = [n for n, tec in TECNOLOGIAS.items()
                      if (categoria, nome) in MotorRequisitos.desbloqueios_da_fonte(tec)]
            if fontes and not any(n in jogador.tecnologias for n in fontes):
                continue
            resultado.add((tipo, nome))
    if 'Comércio' in jogador.tecnologias: resultado.add(('comércio','Caravanas'))
    return resultado


def texto_desbloqueios(novos):
    return '; '.join(f'{tipo}: {nome}' for tipo, nome in sorted(novos))


def texto_desbloqueios_detalhado(novos):
    from catalog import descrever
    return '\n'.join(f'{tipo}: {nome} — {descrever(tipo,nome)}' for tipo,nome in sorted(novos))

def registrar_evento(jogo, evento):
    """Somente fatos sobre o humano ou povos já contatados; cidade estrangeira
    só pelo nome se estiver visível. Sem listar posições ou unidades inimigas."""
    h = jogo.jogador_humano
    d, t = evento.dados, evento.tipo

    def povo(ref):
        return next((j for j in jogo.jogadores if j.id == ref or j.uid == ref), None)
    def conhecido(j):
        return j is not None and (j is h or j.uid in h.contatos_diplomaticos)
    def nome(j):
        return j.civilizacao if conhecido(j) else 'povo desconhecido'
    def cidade():
        return jogo.cidade_por_id(d.get('cidade_id'))
    def cidade_nome(c):
        return c.nome if c.dono_id == h.id or (c.x, c.y) in h.visivel else 'uma cidade'
    def salvar(tipo, texto):
        jogo.cronicas.append(_registro(jogo, tipo, texto, evento.turno))
        if len(jogo.cronicas) > LIMITE_CRONICAS:
            del jogo.cronicas[:-LIMITE_CRONICAS]

    if t == ON_TECH_RESEARCHED:
        j = povo(d.get('jogador_id'))
        if conhecido(j):
            salvar('tecnologia', f"{nome(j)} pesquisou {d['tecnologia']}.")
            if d.get('era') != d.get('era_anterior'):
                salvar('tecnologia', f"{nome(j)} entrou na Era {d['era']}.")
    elif t in (ON_CITY_FOUNDED, ON_CITY_REVOLT, ON_CITY_CAPTURED, ON_CITY_SECESSION):
        c = cidade()
        if c is None:
            return
        atual = povo(c.dono_id)
        anterior = povo(d.get('antigo_dono'))
        if not (conhecido(atual) or conhecido(anterior)):
            return
        cn = c.nome if anterior is h else cidade_nome(c)
        if t == ON_CITY_FOUNDED:
            salvar('cidade', f'{nome(atual)} fundou {cn}.')
        elif t == ON_CITY_REVOLT:
            salvar('cidade', f'{cn} ({nome(atual)}) entrou em revolta.')
        else:
            verbo = 'conquistou' if t == ON_CITY_CAPTURED else 'recebeu'
            salvar('cidade', f'{nome(atual)} {verbo} {cn}, antes de {nome(anterior)}.')
    elif t == ON_FIRST_CONTACT:
        a, b = povo(d.get('jogador_a')), povo(d.get('jogador_b'))
        if conhecido(a) and conhecido(b):
            salvar('diplomacia', f'{nome(a)} e {nome(b)} estabeleceram contato.')
    elif t == ON_DIPLOMATIC_OFFER:
        import diplomatic_offers
        a=povo(d.get('origem'))
        tipo=diplomatic_offers.TIPOS.get(d.get('tipo_proposta'),('Proposta',''))[0]
        situacao=d.get('situacao')
        if d.get('destino')==h.uid and a:
            salvar('diplomacia',f'{nome(a)}: {tipo} — {situacao}.')
    elif t == ON_DIPLOMACY:
        a, b = povo(d.get('origem')), povo(d.get('destino'))
        acao = {
            'guerra': 'declarou guerra a', 'paz': 'firmou paz com',
            'alianca':'firmou aliança defensiva com','fim_alianca':'encerrou aliança com',
            'fronteiras_abertas': 'abriu fronteiras com', 'fronteiras_fechadas': 'fechou fronteiras com',
            'protecao': 'estabeleceu proteção sobre', 'vassalagem': 'estabeleceu vassalagem com',
            'rompimento_estado': 'rompeu vínculo com', 'defesa_estado': 'entrou na defesa de',
            'integracao_estado': 'integrou pacificamente',
        }.get(d.get('acao'))
        if acao and (a is h or b is h or (conhecido(a) and conhecido(b))):
            salvar('diplomacia', f'{nome(a)} {acao} {nome(b)}.')
    elif t in (ON_GOVERNMENT_CHANGED, ON_POLICY_CHANGED, ON_RELIGION_FOUNDED):
        j = povo(d.get('jogador'))
        if conhecido(j):
            if t == ON_GOVERNMENT_CHANGED:
                salvar('governo', f"{nome(j)} adotou {d['governo']}.")
            elif t == ON_POLICY_CHANGED and d.get('politica'):
                salvar('politica', f"{nome(j)} adotou a política {d['politica']}.")
            elif t == ON_RELIGION_FOUNDED:
                salvar('religiao', f"{nome(j)} fundou a religião {d['nome']}.")
    elif t in (ON_BORDER_EXPANDED, ON_CULTURE_PRESSURE):
        c=cidade()
        if c and (c.dono_id==h.id or (c.x,c.y) in h.visivel):
            if t==ON_BORDER_EXPANDED:
                salvar('cultura',f'{c.nome} expandiu sua fronteira pela cultura.')
            else:
                salvar('cultura',f"{c.nome}: pressão cultural rival, −{d['penalidade']} Lealdade/turno.")
    elif t == ON_RELIGION_CHANGED:
        c=cidade()
        if c and (c.dono_id==h.id or (c.x,c.y) in h.visivel):
            j=povo(d.get('atual'))
            r=getattr(j,'religiao_fundada',None)
            salvar('religiao',f"{c.nome}: agora predomina {r['nome']}." if r else f'{c.nome}: sem religião predominante.')
    elif t == ON_RELIGION_SPREAD and d.get('jogador')==h.uid:
        destino=jogo.cidade_por_id(d.get('destino'))
        if destino: salvar('religiao',f'Difusão ativa em {cidade_nome(destino)}.')
    elif t == ON_COMBAT_END and h.id in (d.get('atacante_dono'), d.get('defensor_dono')):
        a, b = povo(d.get('atacante_dono')), povo(d.get('defensor_dono'))
        salvar('combate', f"Combate: {nome(a)} × {nome(b)}; {d.get('dano', 0)} PV de dano ao defensor.")
    elif t in (ON_CITY_GROWTH, ON_BUILDING_COMPLETED):
        c = cidade()
        if c is not None and c.dono_id == h.id:
            texto = (f"{c.nome} cresceu para população {d['populacao']}." if t == ON_CITY_GROWTH
                     else f"{c.nome} concluiu {d['construcao']}.")
            salvar('cidade', texto)
    elif t == ON_UNIT_CREATED and d.get('dono_id') == h.id:
        salvar('unidade', f"Unidade formada: {d['unidade_tipo']}.")
    elif t == ON_TRADE and d.get('jogador') == h.uid:
        origem, destino = jogo.cidade_por_id(d.get('origem')), jogo.cidade_por_id(d.get('destino'))
        a = cidade_nome(origem) if origem else 'uma cidade'
        b = cidade_nome(destino) if destino else 'outra cidade'
        salvar('economia', f"Rota comercial {d['acao']}: {a} — {b}.")
    elif t == ON_GAME_END:
        salvar('geral', 'Partida encerrada: ' + ('vitória.' if d.get('vitoria') else 'derrota.'))
