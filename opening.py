"""Abertura de estúdio: logotipo oficial, título e corte para o menu."""
from pathlib import Path
import pygame
import presentation
from identity import NOME

LOGO_PATH = Path(__file__).resolve().parent/'art'/'branding'/'tlc-software-logo-v2.png'
TITLE_AT = 2.65
DURATION = 4.35
SKIP_KEYS = (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


def _texto(texto, fonte, maximo, largura, cor):
    tamanho = max(15, maximo)
    while tamanho > 12:
        s = pygame.font.SysFont(fonte, tamanho, bold=True).render(texto, True, cor)
        if s.get_width() <= largura:
            return s
        tamanho = max(12, tamanho - 3)
    return pygame.font.SysFont(fonte, tamanho, bold=True).render(texto, True, cor)


class Abertura:
    def __init__(self, tamanho):
        w, h = tamanho
        self.tamanho = tamanho
        try:
            original = pygame.image.load(str(LOGO_PATH)).convert_alpha()
            escala = min(w*.88/original.get_width(), h*.32/original.get_height())
            self.logo = pygame.transform.smoothscale(original, (
                max(1, round(original.get_width()*escala)),
                max(1, round(original.get_height()*escala))))
        except (FileNotFoundError, pygame.error):
            self.logo = _texto('TLC Software', 'couriernew', round(w*.07), w*.88, presentation.MARFIM)
        self.apresenta = _texto('presents...', 'couriernew', min(round(w*.036), round(h*.06)), w*.85, (109, 224, 222))
        self.titulo = _texto(NOME, 'georgia', min(round(w*.12), round(h*.20)), w*.85, presentation.MARFIM)
        self.sombra = _texto(NOME, 'georgia', min(round(w*.12), round(h*.20)), w*.85, presentation.FUNDO)
        self.titulo_fundo = presentation.panorama(tamanho).copy()
        shade = pygame.Surface(tamanho, pygame.SRCALPHA)
        shade.fill((9, 17, 24, 120))
        self.titulo_fundo.blit(shade, (0,0))
        self.fundo = pygame.Surface(tamanho)
        self.fundo.fill((9, 15, 23))
        self.veil = pygame.Surface(tamanho)
        self.veil.fill((0, 0, 0))

    def desenhar(self, tela, elapsed, movimento_reduzido=False):
        w, h = self.tamanho
        if elapsed < TITLE_AT:
            tela.blit(self.fundo, (0,0))
            tela.blit(self.logo, self.logo.get_rect(center=(w//2, round(h*.43))))
            tela.blit(self.apresenta, self.apresenta.get_rect(center=(w//2, round(h*.64))))
            if not movimento_reduzido:
                alpha = round(255*(1-max(0, min(1, elapsed/.45))))
                if alpha:
                    self.veil.set_alpha(alpha)
                    tela.blit(self.veil, (0,0))
        else:
            tela.blit(self.titulo_fundo, (0,0))
            presentation.logo(tela, (w//2, round(h*.31)), max(10, min(w,h)//12))
            rect = self.titulo.get_rect(center=(w//2, round(h*.56)))
            tela.blit(self.sombra, rect.move(3,4))
            tela.blit(self.titulo, rect)


def reproduzir(tela, movimento_reduzido=False):
    """Uma vez por execução; aceita pular, fechar ou redimensionar a janela."""
    abertura = Abertura(tela.get_size())
    relogio = pygame.time.Clock()
    elapsed = 0.0
    while elapsed < DURATION:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if (evento.type == pygame.KEYDOWN and evento.key in SKIP_KEYS) or (
                    evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1):
                return True
            if evento.type == pygame.VIDEORESIZE:
                tela = pygame.display.set_mode(evento.size, pygame.RESIZABLE)
                abertura = Abertura(tela.get_size())
        abertura.desenhar(tela, elapsed, movimento_reduzido)
        pygame.display.flip()
        elapsed += relogio.tick(60)/1000
    return True
