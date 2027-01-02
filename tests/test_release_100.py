"""Regressões do áudio final e seleção de trilhas por contexto."""
from pathlib import Path
from types import SimpleNamespace
import os
import time
import zipfile
import pygame
import pytest
import audio
from identity import VERSAO


@pytest.fixture
def mixer():
    os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    os.environ.setdefault('SDL_VIDEODRIVER','dummy')
    pygame.mixer.pre_init(44100,-16,2,512)
    pygame.init()
    s=audio.SistemaAudio();s.ativo=True
    try:yield s
    finally:
        s.fechar();pygame.quit()


def test_trilhas_e_efeitos_completos(mixer):
    assert VERSAO.startswith('1.0.')
    assert len(audio.TEMAS)==11
    for tema,nome in audio.TEMAS.items():
        assert (audio.PASTA_MUSICA/(nome+'.ogg')).is_file()
        assert mixer._trilha(tema).get_length()>55
    with zipfile.ZipFile(audio.PASTA_MUSICA/'efeitos.zip') as z:
        assert len(z.namelist())==23
        assert z.testzip() is None
        for nome in z.namelist():
            assert mixer._efeito(Path(nome).stem).get_length()>.06
    golpes=[mixer._efeito('batalha_'+k).get_raw() for k in ('arco','fogo','cerco','naval','corpo')]
    assert len(set(golpes))==5


def test_contextos_sem_reiniciar_em_paineis_breves(mixer):
    g=SimpleNamespace(jogador_humano=SimpleNamespace(era='Antiga'),modal=None,resultado_partida=None)
    mixer.atualizar_contexto(g,0)
    assert mixer._tocando=='era_antiga'
    g.modal='cidade';mixer.atualizar_contexto(g,100)
    g.modal=None;mixer.atualizar_contexto(g,1000)
    assert mixer._tocando=='era_antiga'
    g.modal='diplomacia';mixer.atualizar_contexto(g,2000)
    mixer.atualizar_contexto(g,6500)
    assert mixer._tocando=='diplomacia'
    g._audio_guerra_ate=52000
    mixer.atualizar_contexto(g,7000)
    assert mixer._tocando=='guerra'
    g.jogador_humano.era='Medieval'
    mixer.atualizar_contexto(g,8000)
    assert mixer._tocando=='era_medieval' and g._audio_guerra_ate==0
    g.resultado_partida={'vitoria':False}
    mixer.atualizar_contexto(g,9000)
    assert mixer._tocando=='derrota'
    assert len(mixer._trilhas)<=2


def test_preparacao_assincrona_usa_apenas_ultimo_contexto(mixer):
    g=SimpleNamespace(jogador_humano=SimpleNamespace(era='Antiga'),modal=None,resultado_partida=None)
    mixer.atualizar_contexto(g,0)
    g.jogador_humano.era='Medieval'
    mixer.atualizar_contexto(g,1,assincrono=True)
    assert mixer._futuro is not None and mixer._tema=='era_medieval'
    g.resultado_partida={'vitoria':True}
    mixer.atualizar_contexto(g,2,assincrono=True)
    limite=time.monotonic()+8
    while mixer._tocando!='vitoria' and time.monotonic()<limite:
        time.sleep(.025)
        mixer.atualizar_contexto(g,100,assincrono=True)
    assert mixer._tocando=='vitoria'
    assert len(mixer._trilhas)<=2
