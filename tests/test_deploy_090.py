"""Regressões da apresentação, acessibilidade, ajuda e integridade do save."""
import json
import os
from pathlib import Path
from types import SimpleNamespace
import pytest
import pygame
import preferences
import handbook
import audio
import map_view
from main_menu import MenuPrincipal
from help_ui import CentralAjuda
from identity import VERSAO
from simular import configuracao
from game import Jogo
from savegame import salvar_jogo, ler_save


@pytest.fixture
def tela():
    os.environ.setdefault('SDL_VIDEODRIVER','dummy')
    os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    pygame.mixer.pre_init(44100,-16,2,512);pygame.init()
    try:yield pygame.display.set_mode((1100,720))
    finally:pygame.quit()


def test_todo_catalogo_e_busca_sem_acentos():
    assert len(handbook.buscar())==sum(map(len,handbook.TABELAS.values()))==193
    assert ('tecnologia','Metalurgia') in handbook.buscar('tecnologia','metalurgia')
    assert ('politica','Mobilização nacional') in handbook.buscar('politica','mobilizacao nacional')
    assert ('recurso','Petróleo') in handbook.buscar('recurso','petroleo')
    assert any(k=='Desbloqueia' and 'Ferro' in v for k,v in handbook.ficha('tecnologia','Metalurgia'))
    assert all(handbook.ficha(t,n) for t,n in handbook.buscar())


def test_preferencias_validam_e_persistem(tmp_path):
    p=tmp_path/'prefs.json'
    p.write_text(json.dumps({'musica':1.3,'efeitos':.25,'movimento_reduzido':True,'som':'false','invalido':1}))
    d=preferences.carregar(p)
    assert d['musica']==preferences.PADRAO['musica'] and d['efeitos']==.25 and d['movimento_reduzido']
    assert d['som'] is True and 'invalido' not in d
    assert preferences.salvar(d,p)
    assert preferences.carregar(p)==d
    p.write_text('invalid')
    assert preferences.carregar(p)==preferences.PADRAO


def test_audio_cache_mute_and_resume(tela,monkeypatch,tmp_path):
    monkeypatch.setattr(preferences,'DADOS',dict(preferences.PADRAO))
    monkeypatch.setattr(preferences,'ARQUIVO',tmp_path/'prefs.json')
    sistema=audio.SistemaAudio()
    chamado=[]
    original=sistema._efeito
    def criar(n):chamado.append(n);return original(n)
    monkeypatch.setattr(sistema,'_efeito',criar)
    assert sistema.efeito('clique') and sistema.efeito('clique')
    assert chamado==['clique']
    assert sistema.musica('menu')
    assert sistema.musica('era_antiga')
    assert sistema._tocando=='era_antiga'
    assert not sistema.alternar()
    assert not sistema.musica('era_medieval')
    assert sistema.alternar()
    assert sistema._tocando=='era_medieval' and sistema._canal.get_busy()
    assert len(sistema._trilhas)<=2
    preferences.definir('efeitos',.15);sistema.aplicar_preferencias()
    assert sistema.volume_efeitos==.15 and sistema.volume_musica==preferences.PADRAO['musica']


def test_central_renderiza_sem_botoes_fora_da_janela(tela):
    for tamanho in ((640,480),(800,600),(1100,720)):
        s=pygame.display.set_mode(tamanho)
        m=MenuPrincipal(s);m.desenhar()
        assert s.get_rect().contains(m.acoes[0][0])
        assert all(s.get_rect().contains(r) for r,a in m.acoes)
        for aba in ('Guia','Enciclopédia','Atalhos','Preferências'):
            h=CentralAjuda(aba)
            if aba=='Enciclopédia':h.foco=('tecnologia','Conhecimento Inicial')
            h.desenhar(s)
            assert all(s.get_rect().contains(r) for r,_,_ in h.acoes)
    h=CentralAjuda('Enciclopédia')
    for letra in 'ferro':h.evento(pygame.event.Event(pygame.KEYDOWN,key=ord(letra),unicode=letra))
    assert h.consulta=='ferro'
    assert ('recurso','Ferro') in handbook.buscar(None,h.consulta)
    h.evento(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,unicode=''))
    assert h.fechada


def test_tutorial_e_save_compatibilidade(tela,tmp_path):
    g=Jogo(tela,configuracao(384,100,2))
    assert not handbook.progresso(g)[0]
    from simular import piloto
    piloto(g)
    assert handbook.progresso(g)[0]
    p=tmp_path/'save.json';salvar_jogo(g,p)
    assert ler_save(p)['game_version']==VERSAO
    g2=Jogo.carregar_salvo(tela,p)
    assert g2.turno==g.turno and handbook.progresso(g2)==handbook.progresso(g)
    assert not list(tmp_path.glob('.tlc-save-*.tmp'))


def test_save_falha_protege_arquivo_anterior(tela,tmp_path,monkeypatch):
    import savegame
    g=Jogo(tela,configuracao(383,100,2));p=tmp_path/'save.json'
    salvar_jogo(g,p);antes=p.read_bytes()
    def falhar(*args,**kwargs):raise OSError('disco indisponível')
    monkeypatch.setattr(savegame.os,'replace',falhar)
    with pytest.raises(OSError):salvar_jogo(g,p)
    assert p.read_bytes()==antes
    assert not list(tmp_path.glob('.tlc-save-*.tmp'))


def test_bordas_restritas_preservam_vizinhos_externos():
    t={(1,1):0,(2,1):0,(3,1):1,(0,1):0,(4,1):0}
    esperado=[b for b in map_view.bordas_territorio(t,set(t),5) if b[0] in {(1,1),(0,1)}]
    resultado=list(map_view.bordas_territorio(t,set(t),5,[(0,1),(1,1)]))
    assert set(resultado)==set(esperado)
