import importlib.util
import os

import pytest

from menu import MenuConfiguracao, limite_oponentes_mapa


def test_jogo_rapido_gera_configuracao_completa():
    c=MenuConfiguracao.configuracao_rapida()
    assert c['largura_mapa']==c['altura_mapa']==36
    assert c['numero_cpus']==3
    assert c['dificuldade']=='Padrão'
    assert c['limite_turnos']==100
    assert c['ritmo_partida']=='Padrão'
    assert sum(c['percentuais'].values())==100
    assert c['conselheiros_auto'] is True


def test_limite_de_oponentes_cresce_com_o_mapa():
    assert [limite_oponentes_mapa(t) for t in (36,72,144,288)]==[3,5,7,9]


@pytest.mark.skipif(not importlib.util.find_spec('pygame'),reason='Pygame necessário')
def test_audio_procedural_e_figuras_finais_renderizam():
    os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    os.environ.setdefault('SDL_VIDEODRIVER','dummy')
    import pygame
    import audio
    import loading_ui
    import victory_ui
    pygame.mixer.pre_init(44100,-16,2,512); pygame.init()
    try:
        assert audio.SISTEMA._efeito('cidade').get_length()>.4
        assert audio.SISTEMA._trilha('menu').get_length()>11
        temas=[audio.SISTEMA._trilha(audio.tema_era(era)).get_raw()
               for era in ('Antiga','Medieval','Renascentista','Industrial','Contemporânea')]
        assert len(set(temas))==5
        assert all((audio.PASTA_MUSICA/nome).is_file() for nome in
                   ('menu.ogg','antiga.ogg','medieval.ogg','renascimento.ogg','industrial.ogg','contemporanea.ogg'))
        sistema=audio.SistemaAudio()
        assert sistema.musica('menu')
        assert sistema._canal.get_busy() and sistema._canal.get_sound() is sistema._musica
        assert pygame.mixer.get_num_channels()>=16
        loading_ui.mostrar(pygame.display.set_mode((640,480)))
        assert pygame.display.get_surface().get_at((320,240))[:3]!=(0,0,0)
        tela=pygame.Surface((200,200))
        jogo=type('J',(),{'tela':tela})()
        victory_ui._emblema(jogo,(60,60),True)
        victory_ui._emblema(jogo,(140,60),False)
        assert any(tela.get_at((x,y))[:3]!=(0,0,0) for x in range(200) for y in range(120))
    finally:
        pygame.quit()
