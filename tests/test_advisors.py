from types import SimpleNamespace

import advisors


def jogador(**mudancas):
    base=dict(
        cidades=[], unidades=[], ouro=50, recursos_estrategicos={},
        pesquisa_atual=None, guerras=set(), contatos_diplomaticos=set(),
        religiao_fundada=None, fe=0, uid='humano', id=1,
    )
    base.update(mudancas)
    return SimpleNamespace(**base)


def jogo(j=None, **mudancas):
    j=j or jogador()
    base=dict(
        jogador_humano=j, jogadores=[j], configuracao={}, turno=1,
        resultado_partida=None, propostas_diplomaticas=[],
        taxas_civilizacao=lambda _j: {'ouro': 0},
    )
    base.update(mudancas)
    return SimpleNamespace(**base)


def test_inicializacao_respeita_configuracao_e_save():
    g=jogo(configuracao={'conselheiros_auto': False})
    advisors.inicializar(g)
    assert g.conselheiros_auto is False
    advisors.inicializar(g, {'conselheiros_auto': True})
    assert g.conselheiros_auto is True


def test_auditoria_compara_preferencia_dos_conselheiros(monkeypatch):
    import auditoria
    import savegame
    dados=dict(turno=1,ano=-4000,configuracao={},jogadores=[],cidades=[],unidades=[],
        acampamentos_barbaros=[],resultado_partida=None,id_counters={},rng_state=[],
        ativ_auto=True,conselheiros_auto=False,notificacoes=[],cronicas=[],
        mundo=dict(largura=1,altura=1,seed=1,tiles=[],estradas=[],variantes=[],melhorias=[],rios=[]))
    monkeypatch.setattr(savegame,'serializar_jogo',lambda _g:dados)
    estado=auditoria.estado_comparavel(object())
    assert estado['conselheiros_auto'] is False


def test_administracao_orienta_fundar_primeira_cidade(monkeypatch):
    g=jogo()
    monkeypatch.setattr(advisors.activities, 'listar', lambda _g: [])
    dica=advisors.dicas(g, 'administracao')[0]
    assert dica['prioridade']==100
    assert 'primeira cidade' in dica['texto']


def test_economia_detecta_deficit_sem_aplicar_bonus():
    j=jogador(ouro=4)
    g=jogo(j, taxas_civilizacao=lambda _j: {'ouro': -3})
    dica=advisors.dicas(g, 'economia')[0]
    assert dica['prioridade']==100
    assert '3 ouro por turno' in dica['texto']
    assert j.ouro==4


def test_militar_alerta_territorio_sem_defesa():
    cidade=SimpleNamespace(nome='Capital')
    g=jogo(jogador(cidades=[cidade]))
    dica=advisors.dicas(g, 'militar')[0]
    assert dica['prioridade']==90
    assert 'força militar' in dica['texto']


def test_resumo_automatico_mostra_apenas_dicas_importantes(monkeypatch):
    monkeypatch.setattr(advisors, 'dicas', lambda _g, area: [
        {'prioridade': 80 if area=='economia' else 40, 'texto': area}
    ])
    resumo=advisors.resumo_turno(jogo())
    assert resumo==[(80, 'economia', 'economia')]


def test_preparar_turno_respeita_desativacao(monkeypatch):
    monkeypatch.setattr(advisors, 'resumo_turno', lambda _g: [(90, 'militar', 'alerta')])
    g=jogo(); g.conselheiros_auto=False
    advisors.preparar_turno(g)
    assert g._conselho_auto_pendente is False
    g.conselheiros_auto=True
    advisors.preparar_turno(g)
    assert g._conselho_auto_pendente is True
    assert g._conselho_ultimo_turno==1


def test_conselho_lido_nao_reaparece_automaticamente(monkeypatch):
    g=jogo(); advisors.inicializar(g)
    monkeypatch.setattr(advisors,'dicas',lambda _g,area:[
        {'id':'ouro-baixo','prioridade':90 if area=='economia' else 20,'texto':'Poupe ouro.'}
    ])
    assert advisors.resumo_turno(g)==[(90,'economia','Poupe ouro.')]
    advisors.marcar_lido(g,'ouro-baixo')
    assert advisors.resumo_turno(g)==[]


def test_retratos_das_seis_areas_renderizam():
    import pytest
    pygame=pytest.importorskip('pygame')
    import advisor_art
    pygame.font.init()
    for area in advisors.AREAS:
        imagem=advisor_art.retrato(area, (120, 154))
        assert imagem.get_size()==(120, 154)
