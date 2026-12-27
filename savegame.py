import json
import os
import tempfile
import sys
from identity import VERSAO

SAVE_VERSION = 4
def caminho_padrao():
    if getattr(sys,'frozen',False):
        from preferences import PASTA
        return str(PASTA/'tlc_civ_save.json')
    return os.path.join(os.path.dirname(__file__),'tlc_civ_save.json')

ARQUIVO_SAVE_PADRAO=caminho_padrao()


def _pt(p):
    return [int(p[0]), int(p[1])]


def _edge(e):
    return [_pt(e[0]), _pt(e[1])]


def _set_points(valores):
    return [_pt(v) for v in sorted(valores)]


def serializar_jogo(jogo):
    mundo = jogo.mundo
    jogadores = []
    for j in jogo.jogadores:
        jogadores.append({
            'id': j.id,
            'uid': j.uid,
            'nome': j.nome,
            'cor': list(j.cor),
            'civilizacao': j.civilizacao,
            'humano': j.humano,
            'dificuldade': j.dificuldade,
            'tipo': j.tipo, 'lider_nome': j.lider_nome, 'lider_genero': j.lider_genero,
            'lider_id': j.lider_id,
            'influencia_estado': dict(j.influencia), 'pacto_estado': j.pacto_estado, 'integrada_a': j.integrada_a,
            'contatos_diplomaticos': sorted(j.contatos_diplomaticos),
            'humor_relacoes': dict(j.humor_relacoes),
            'fronteiras_abertas': sorted(j.fronteiras_abertas),
            'aliancas': sorted(j.aliancas),
            'ultimas_trocas': dict(j.ultimas_trocas),
            'ultimos_presentes': dict(j.ultimos_presentes),
            'guerras': dict(j.guerras),
            'treguas': dict(j.treguas),
            'rotas_comerciais': [dict(r) for r in j.rotas_comerciais],
            'rotas_locais': [dict(r) for r in j.rotas_locais],
            'tecnologias': sorted(j.tecnologias),
            'politicas': sorted(j.politicas),
            'politica_ultima_troca': j.politica_ultima_troca,
            'governo': j.governo,
            'governo_ultima_troca': j.governo_ultima_troca,
            'religiao_fundada': j.religiao_fundada,
            'religiao_ultima_difusao': j.religiao_ultima_difusao,
            'era': j.era,
            'pesquisa_atual': j.pesquisa_atual,
            'progresso_pesquisa': j.progresso_pesquisa,
            'tecnologia_em_pesquisa': j.tecnologia_em_pesquisa,
            'ciencia_investida': j.ciencia_investida,
            'ouro': j.ouro,
            'ciencia': j.ciencia,
            'fe': j.fe,
            'recursos_estrategicos': dict(j.recursos_estrategicos),
            'capital_id': j.capital_id,
            'vitoria_sequencias':dict(j.vitoria_sequencias),
            'explorado': _set_points(j.explorado),
            'visivel': _set_points(j.visivel),
            'modificadores_temporarios': j.modificadores_temporarios,
        })

    cidades = []
    for c in jogo.cidades:
        cidades.append({
            'id': c.id, 'nome': c.nome, 'x': c.x, 'y': c.y, 'dono_id': c.dono_id,
            'construcoes': list(c.construcoes),
            'producao_tipo': c.producao_tipo, 'producao_nome': c.producao_nome,
            'custo_producao_atual': c.custo_producao_atual,
            'producao_por_turno_inicio': c.producao_por_turno_inicio,
            'producao_investida': c.producao_investida,
            'projetos_pausados': dict(c.projetos_pausados),
            'fila_producao': [list(p) for p in c.fila_producao],
            'fila_suspensa': c.fila_suspensa, 'governador': c.governador,
            'producao_populacao_paga': c.producao_populacao_paga,
            'turnos_producao_total': c.turnos_producao_total,
            'turnos_producao_restantes': c.turnos_producao_restantes,
            'populacao': c.populacao, 'alimento': c.alimento, 'producao': c.producao,
            'turnos_fome': c.turnos_fome, 'conter_crescimento': c.conter_crescimento,
            'festival_ate': c.festival_ate, 'festival_disponivel': c.festival_disponivel,
            'lealdade': c.lealdade, 'felicidade': c.felicidade, 'em_revolta': c.em_revolta,
            'capital': c.capital,
            'dano_cerco': c.dano_cerco, 'ultimo_ataque': c.ultimo_ataque, 'ocupacao_ate': c.ocupacao_ate,
            'pressao_religiosa': dict(c.pressao_religiosa),
            'cultura_total':c.cultura_total,'cultura_reserva':c.cultura_reserva,'pressao_cultural':dict(c.pressao_cultural),
            'melhorias': [list(m) for m in c.melhorias],
            'raio_territorio': c.raio_territorio,
            'tiles_territorio': _set_points(c.tiles_territorio),
            'limites_lealdade_atingidos': sorted(c.limites_lealdade_atingidos),
            'modificadores_temporarios': c.modificadores_temporarios,
        })

    unidades = []
    for u in jogo.unidades:
        unidades.append({
            'id': u.id, 'tipo': u.tipo, 'x': u.x, 'y': u.y, 'dono_id': u.dono_id,
            'movimento': u.movimento, 'fortificada': u.fortificada,
            'rota': [list(p) for p in u.rota] if u.dono_id==jogo.jogador_humano.id else [],
            'fortificar_ao_chegar': bool(u.fortificar_ao_chegar and u.rota and u.dono_id==jogo.jogador_humano.id),
            'aguardando': u.aguardando,
            'automatizada': bool(u.automatizada and u.dono_id==jogo.jogador_humano.id),
            'melhorias_construidas': u.melhorias_construidas,
            'embarcada_em_id': u.embarcada_em.id if u.embarcada_em else None,
            'carga_ids': [x.id for x in u.carga],
            'vida': u.vida, 'experiencia': u.experiencia, 'nivel': u.nivel,
            'modificadores_temporarios': u.modificadores_temporarios,
            'origem_acampamento_id': getattr(u, 'origem_acampamento_id', None),
        })

    acampamentos = [
        {'id': a.id, 'x': a.x, 'y': a.y, 'dono_id': a.dono_id, 'ativo': a.ativo,
         'turno_agressividade': a.turno_agressividade, 'max_guerreiros': a.max_guerreiros}
        for a in jogo.acampamentos_barbaros
    ]

    variantes = []
    for (x, y), valor in mundo.variantes.items():
        variantes.append({'x': x, 'y': y, 'valor': valor})

    sistemas = []
    for s in mundo.sistemas_rios:
        sistemas.append({
            'id': s['id'],
            'principal': [_pt(v) for v in s['principal']],
            'afluentes': [[_pt(v) for v in af] for af in s['afluentes']],
            'nascente': _pt(s['nascente']) if s.get('nascente') else None,
            'desague': s.get('desague'),
            'arestas': [_edge(e) for e in s.get('arestas', [])],
            'vertices': [_pt(v) for v in s.get('vertices', [])],
        })

    return {
        'save_version': SAVE_VERSION,
        'game_version': VERSAO,
        'propostas_diplomaticas':[dict(r) for r in getattr(jogo,'propostas_diplomaticas',[])],
        'ultimas_propostas':dict(getattr(jogo,'ultimas_propostas',{})),
        'ativ_auto': getattr(jogo,'ativ_auto',False),
        'atividades_contextos_lidos': sorted(getattr(jogo,'atividades_contextos_lidos',set())),
        'conselheiros_auto': getattr(jogo,'conselheiros_auto',True),
        'conselhos_lidos': sorted(getattr(jogo,'conselhos_lidos',set())),
        'conselhos_ultimo': dict(getattr(jogo,'conselhos_ultimo',{})),
        'notificacoes': getattr(jogo,'notificacoes',[]),
        'cronicas': getattr(jogo,'cronicas',[]),
        'configuracao': jogo.configuracao,
        'resultado_partida': getattr(jogo,'resultado_partida',None),
        'vitoria_ultimo_turno':getattr(jogo,'vitoria_ultimo_turno',None),
        'turno': jogo.turno,
        'rng_state': jogo.random.getstate(),
        'ano': jogo.calendario.ano,
        'id_counters': jogo.gerador_ids.exportar(),
        'jogadores': jogadores,
        'cidades': cidades,
        'unidades': unidades,
        'acampamentos_barbaros': acampamentos,
        'mundo': {
            'largura': mundo.largura, 'altura': mundo.altura,
            'percentuais': mundo.percentuais, 'seed': mundo.seed,
            'densidade_rios': mundo.densidade_rios,
            'densidade_florestas': getattr(mundo,'densidade_florestas','Média'),
            'tiles': mundo.tiles,
            'florestas': _set_points(getattr(mundo,'florestas',set())),
            'variantes': variantes,
            'melhorias': [{'x': x, 'y': y, 'tipo': tipo} for (x, y), tipo in mundo.melhorias.items()],
            'estradas': _set_points(mundo.estradas),
            'rios': [_edge(e) for e in mundo.rios],
            'sistemas_rios': sistemas,
            'rios_criados': mundo.rios_criados,
            'afluentes_criados': mundo.afluentes_criados,
        },
    }


def salvar_jogo(jogo, caminho=ARQUIVO_SAVE_PADRAO):
    dados = serializar_jogo(jogo)
    os.makedirs(os.path.dirname(caminho) or '.', exist_ok=True)
    # Escreve no mesmo diretório e troca atomicamente após fechar.
    fd,tmp=tempfile.mkstemp(prefix='.tlc-save-',suffix='.tmp',dir=os.path.dirname(caminho) or '.')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as arq:
            json.dump(dados,arq,ensure_ascii=False,indent=2);arq.flush();os.fsync(arq.fileno())
        os.replace(tmp,caminho)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return caminho


def ler_save(caminho=ARQUIVO_SAVE_PADRAO):
    with open(caminho, 'r', encoding='utf-8') as arq:
        dados = json.load(arq)
    versao = int(dados.get('save_version', 0))
    if versao not in (1, 2, 3, SAVE_VERSION):
        raise ValueError(f'Save incompatível: versão {versao}; esperado 1, 2, 3 ou {SAVE_VERSION}.')
    return dados


def existe_save(caminho=ARQUIVO_SAVE_PADRAO):
    return os.path.isfile(caminho)
