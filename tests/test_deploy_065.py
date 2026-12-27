"""Regression coverage for the strategic deploy."""
from types import SimpleNamespace
from itertools import combinations
import pytest
import diplomacy as dip
import diplomatic_trade as dt
import victory
import victory_paths as vp
import strategic_resources as sr
import culture
from data import TECNOLOGIAS
from players import Jogador
from entities import Cidade
from events import GerenciadorEventos
from timeline import CalendarioJogo


@pytest.fixture
def mundo():
    ps=[Jogador(i, f'P{i}',(i+1,i+1,i+1),civ,humano=(i==0))
        for i,civ in enumerate(('Romanos','Gregos','Fenícios','Egípcios'))]
    for p in ps:
        p.cidades=[Cidade(p.nome,3*p.id,3,p.id,'C'+str(p.id))]
        p.ouro=500
    g=SimpleNamespace(turno=20,jogadores=ps,jogador_humano=ps[0],
        cidades=[c for p in ps for c in p.cidades],eventos=GerenciadorEventos(),
        configuracao={'limite_turnos':200,'modo_vitoria':'Todas'},calendario=CalendarioJogo(),
        resultado_partida=None,adicionar_notificacao=lambda *a:None,
        territorio_cidade=lambda c:c.tiles_territorio,
        jogador_por_id=lambda i:next((p for p in ps if p.id==i),None),
        cidade_por_id=lambda i:next((c for p in ps for c in p.cidades if c.id==i),None))
    for a,b in combinations(ps,2):
        dip.registrar(g,a,b)
        dip.alterar_humor(a,b,40);dip.alterar_humor(b,a,40)
        dip.propor_fronteiras(g,a,b)
    return g,ps


def test_alliance_consent_defense_without_cascade(mundo):
    g,(a,b,c,d)=mundo
    assert not dip.firmar_alianca(g,b,a)[0]
    assert dip.firmar_alianca(g,b,a,True)[0]
    assert dip.firmar_alianca(g,c,d)[0]
    assert dip.declarar_guerra(g,c,b)[0]
    assert dip.em_guerra(a,c) and dip.em_guerra(b,c)
    assert not dip.em_guerra(a,d) and not dip.em_guerra(b,d)
    assert dip.aliados(a,b)
    assert dip.aliados(c,d)


def test_alliance_conflict_preserves_truce(mundo):
    g,(a,b,c,d)=mundo
    assert dip.firmar_alianca(g,a,b)[0]
    a.treguas[c.uid]=c.treguas[a.uid]=g.turno+10
    assert dip.declarar_guerra(g,c,b)[0]
    assert not dip.em_guerra(a,c)
    assert not dip.aliados(a,b)


def test_bilateral_negotiation_capacity_cooldown_and_conservation(mundo):
    g,(a,b,*_)=mundo
    b.recursos_estrategicos={'Ferro':8}
    assert not dt.negociar(g,a,b,{'ouro':1},{'recursos':{'Ferro':2}},True)[0]
    assert (a.ouro,b.ouro,b.recursos_estrategicos['Ferro'])==(500,500,8)
    assert not dt.negociar(g,a,b,{'ouro':60},{'recursos':{'Ferro':2}})[0]
    assert dt.negociar(g,a,b,{'ouro':60},{'recursos':{'Ferro':2}},True)[0]
    assert a.ouro+b.ouro==1000
    assert a.recursos_estrategicos['Ferro']+b.recursos_estrategicos['Ferro']==8
    assert not dt.negociar(g,a,b,{'ouro':60},{'recursos':{'Ferro':2}},True)[0]
    g.turno+=5
    a.recursos_estrategicos['Ferro']=sr.capacidade(a)
    assert not dt.verificar(g,a,b,{'ouro':60},{'recursos':{'Ferro':2}})[0]


def test_tech_trade_respects_prerequisites_and_emits_event(mundo):
    g,(a,b,*_)=mundo
    b.tecnologias.update(TECNOLOGIAS)
    assert not dt.verificar(g,a,b,{}, {'tecnologias':['Computação']})[0]
    assert dt.negociar(g,a,b,{'ouro':100},{'tecnologias':['Agricultura']},True)[0]
    assert 'Agricultura' in a.tecnologias
    assert any(e.tipo=='tech_researched' and e.dados['tecnologia']=='Agricultura' for e in g.eventos.historico)


def test_science_victory_consecutive_once_per_turn(mundo):
    g,(a,b,*_)=mundo
    g.configuracao['modo_vitoria']='Científica'
    b.era='Contemporânea';b.tecnologias=set(TECNOLOGIAS)
    b.cidades[0].construcoes=['Centro de Pesquisa']
    for _ in range(3):
        vp.atualizar(g);vp.atualizar(g)
        g.turno+=1
    assert b.vitoria_sequencias['cientifica']==3
    b.cidades[0].construcoes=[]
    vp.atualizar(g)
    assert b.vitoria_sequencias['cientifica']==0
    b.cidades[0].construcoes=['Centro de Pesquisa']
    for _ in range(4):
        g.turno+=1
        assert not victory.encerrar_se_necessario(g)
    g.turno+=1
    assert victory.encerrar_se_necessario(g)
    assert g.resultado_partida['motivo']=='cientifica'
    assert not g.resultado_partida['vitoria']
    assert g.resultado_partida['vencedores']==[b.uid]


def test_classic_excludes_strategic_victories(mundo):
    g,(a,*_)=mundo
    g.configuracao['modo_vitoria']='Clássica'
    a.vitoria_sequencias={'cientifica':5}
    assert vp.conquistas(g)=={}
    assert victory.avaliar(g) is None


def test_hidden_resources_no_yield_or_name(mundo):
    _,(a,*_)=mundo
    variant={'nome':'Ferro','recurso_estrategico':'Ferro','melhorias_ativadoras':['Mina'],'modificadores':{'producao':2}}
    w=SimpleNamespace(variante_em=lambda x,y:variant)
    raw=({'producao':3},['Mina','Ferro'])
    assert sr.variante_conhecida(w,a,1,1) is None
    assert sr.filtrar_bonus(w,a,1,1,'Mina',raw)==({'producao':1},['Mina'])
    a.tecnologias.add('Metalurgia')
    assert sr.variante_conhecida(w,a,1,1)==variant
    assert sr.filtrar_bonus(w,a,1,1,'Mina',raw)==raw


def test_load_victory_streak_validation():
    assert vp.carregar({'cientifica':9,'religiosa':-1,'economica':True,'diplomatica':2,'x':1})=={'cientifica':5,'diplomatica':2}


def test_relational_victories_require_real_world_conditions(mundo,monkeypatch):
    import trade
    g,(a,b,c,d)=mundo
    a.era='Industrial'
    a.religiao_fundada={'nome':'Fé A','crenca':'Hospitalidade','cidade_sagrada':a.cidades[0].id}
    a.cidades[0].construcoes=['Ópera','Monumento']
    for p in (a,b,c,d):
        p.cidades[0].pressao_religiosa={a.uid:20}
        if p is not a: p.cidades[0].pressao_cultural={a.uid:18,p.uid:20}
    assert vp.objetivos(g,a)['cultural']['ok']
    assert vp.objetivos(g,a)['religiosa']['ok']
    c.cidades[0].pressao_religiosa={b.uid:40}
    d.cidades[0].pressao_religiosa={b.uid:40}
    assert not vp.objetivos(g,a)['religiosa']['ok']
    c.cidades[0].pressao_cultural={c.uid:40}
    d.cidades[0].pressao_cultural={d.uid:40}
    assert not vp.objetivos(g,a)['cultural']['ok']
    assert dip.firmar_alianca(g,a,b)[0] and dip.firmar_alianca(g,a,c)[0]
    assert not vp.objetivos(g,a)['diplomatica']['ok']
    # Four independent active foreign trade routes; all value comes from trade.
    rotas=[(a,{'tipo':'caravana','parceiro':b.uid}),(a,{'tipo':'caravana','parceiro':c.uid}),
           (a,{'tipo':'caravana','parceiro':b.uid}),(a,{'tipo':'caravana','parceiro':c.uid})]
    monkeypatch.setattr(trade,'relacionadas',lambda *args:rotas)
    monkeypatch.setattr(trade,'estado',lambda *args:('ativa','',''))
    monkeypatch.setattr(trade,'ganho',lambda *args:4)
    g.taxas_civilizacao=lambda j:{'ouro':1}
    assert vp.objetivos(g,a)['economica']['ok']
    assert vp.objetivos(g,a)['diplomatica']['ok']
    g.taxas_civilizacao=lambda j:{'ouro':-2}
    assert not vp.objetivos(g,a)['economica']['ok']
    assert dip.declarar_guerra(g,a,d)[0]
    assert not vp.objetivos(g,a)['diplomatica']['ok']


def test_negotiation_and_ranking_render(monkeypatch):
    import pygame
    import diplomacy_ui
    import negotiation_ui
    import victory_ui
    from simular import configuracao
    from game import Jogo
    pygame.init()
    try:
        tela=pygame.display.set_mode((1100,720))
        g=Jogo(tela,configuracao(541,100,2))
        h=g.jogador_humano
        b=next(j for j in g.jogadores if j.tipo=='civilizacao' and not j.humano)
        dip.registrar(g,h,b)
        diplomacy_ui.abrir(g)
        g.dip_foco=b.uid
        negotiation_ui.abrir(g,b)
        diplomacy_ui.desenhar(g)
        assert any(acao=='termo' for _,acao,_ in g.dip_acoes)
        g.dip_negociar=False; g.dip_pactos=True
        diplomacy_ui.desenhar(g)
        victory_ui.abrir(g)
        g.ranking_caminhos=True
        for i in range(len(vp.ROTULOS)):
            g.ranking_caminho_pagina=i
            victory_ui.desenhar(g)
    finally:
        pygame.quit()
