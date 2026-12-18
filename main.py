import pygame
from menu import MenuConfiguracao
from main_menu import MenuPrincipal
from game import Jogo
from savegame import ARQUIVO_SAVE_PADRAO
import audio
import loading_ui

LARGURA_INICIAL = 1100
ALTURA_INICIAL = 720


def criar_janela():
    return pygame.display.set_mode((LARGURA_INICIAL, ALTURA_INICIAL), pygame.RESIZABLE)


def main():
    pygame.mixer.pre_init(44100,-16,2,512)
    pygame.init()
    pygame.display.set_caption('TLC CIV')
    tela = criar_janela()
    while True:
        escolha=MenuPrincipal(tela).executar()
        if escolha is None:break
        if escolha=='rapido':configuracao=MenuConfiguracao.configuracao_rapida()
        elif escolha=='carregar':configuracao={'carregar_save':ARQUIVO_SAVE_PADRAO}
        else:configuracao=MenuConfiguracao(tela).executar()
        if configuracao is None:continue
        if configuracao.get('carregar_save'):
            loading_ui.mostrar(tela,'CARREGANDO SUA CIVILIZAÇÃO')
            try:
                jogo = Jogo.carregar_salvo(tela, configuracao['carregar_save'])
            except Exception as exc:
                print(f'Falha ao carregar save: {exc}')
                continue
        else:
            loading_ui.mostrar(tela)
            jogo = Jogo(tela, configuracao)
        audio.musica(audio.tema_era(jogo.jogador_humano.era))
        resultado = jogo.executar()
        if resultado == 'sair':break
    pygame.quit()


if __name__ == '__main__':
    main()
