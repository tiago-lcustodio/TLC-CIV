import pygame
from menu import MenuConfiguracao
from main_menu import MenuPrincipal
from game import Jogo
from savegame import ARQUIVO_SAVE_PADRAO
import audio
import loading_ui
import presentation
import help_ui
import preferences
from identity import NOME, VERSAO

LARGURA_INICIAL = 1100
ALTURA_INICIAL = 720


def criar_janela():
    return pygame.display.set_mode((LARGURA_INICIAL, ALTURA_INICIAL), pygame.RESIZABLE)


def main():
    pygame.mixer.pre_init(44100,-16,2,512)
    pygame.init()
    pygame.display.set_caption(f'{NOME} — {VERSAO}')
    tela = criar_janela()
    icone=pygame.Surface((96,96),pygame.SRCALPHA);presentation.logo(icone,(48,48),39);pygame.display.set_icon(icone)
    while True:
        menu=MenuPrincipal(pygame.display.get_surface() or tela)
        escolha=menu.executar();tela=menu.tela
        if escolha is None:break
        if escolha=='rapido':configuracao=MenuConfiguracao.configuracao_rapida()
        elif escolha=='carregar':configuracao={'carregar_save':ARQUIVO_SAVE_PADRAO}
        else:configuracao=MenuConfiguracao(tela).executar()
        tela=pygame.display.get_surface() or tela
        if configuracao is None:continue
        if configuracao.get('carregar_save'):
            loading_ui.mostrar(tela,'CARREGANDO SUA CIVILIZAÇÃO')
            try:
                jogo = Jogo.carregar_salvo(tela, configuracao['carregar_save'])
            except Exception as exc:
                if not loading_ui.erro(tela,f'Não foi possível carregar: {exc}'):break
                continue
        else:
            loading_ui.mostrar(tela)
            jogo = Jogo(tela, configuracao)
            if preferences.DADOS['tutorial_inicial']:help_ui.abrir(jogo,'Guia')
        audio.musica(audio.tema_era(jogo.jogador_humano.era))
        resultado = jogo.executar()
        if resultado == 'sair':break
    pygame.quit()


if __name__ == '__main__':
    main()
