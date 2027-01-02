"""Regressão da identidade de abertura e do comportamento de janela."""
import pygame
import pytest
import opening


@pytest.fixture
def tela(monkeypatch):
    monkeypatch.setenv('SDL_VIDEODRIVER', 'dummy')
    monkeypatch.setenv('SDL_AUDIODRIVER', 'dummy')
    pygame.init()
    try:
        yield pygame.display.set_mode((880, 600), pygame.RESIZABLE)
    finally:
        pygame.quit()


def test_duas_telas_de_abertura(tela):
    assert opening.LOGO_PATH.is_file()
    original = pygame.image.load(str(opening.LOGO_PATH))
    a = opening.Abertura(tela.get_size())
    assert abs(a.logo.get_width()/a.logo.get_height()-original.get_width()/original.get_height()) < .03
    a.desenhar(tela, 1.0)
    primeira = pygame.image.tobytes(tela, 'RGB')
    a.desenhar(tela, opening.TITLE_AT+.1)
    assert primeira != pygame.image.tobytes(tela, 'RGB')


def test_pular_abertura_e_fechar(tela):
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert opening.reproduzir(tela)
    assert not pygame.event.peek(pygame.KEYDOWN)
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    assert not opening.reproduzir(tela)


def test_abertura_janela_pequena(tela):
    tela = pygame.display.set_mode((320, 220), pygame.RESIZABLE)
    a = opening.Abertura(tela.get_size())
    assert a.titulo.get_width() <= tela.get_width()*.85
    a.desenhar(tela, 1.0, movimento_reduzido=True)
    a.desenhar(tela, opening.TITLE_AT+.1)
