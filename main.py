import pygame
from menu import MenuConfiguracao
from main_menu import MenuPrincipal
from game import Jogo
from savegame import ARQUIVO_SAVE_PADRAO
import audio
import loading_ui
import presentation
import opening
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
    if not opening.reproduzir(tela, preferences.DADOS["movimento_reduzido"]):
        audio.SISTEMA.fechar()
        pygame.quit()
        return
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
        audio.atualizar_contexto(jogo,imediato=True)
        resultado = jogo.executar()
        if resultado == 'sair':break
    audio.SISTEMA.fechar()
    pygame.quit()


def smoke_test():
    """Verifica executável distribuído sem modificar saves ou preferências do usuário."""
    import os
    import tempfile
    from pathlib import Path
    from assets import GerenciadorAssets
    from savegame import salvar_jogo
    os.environ['SDL_VIDEODRIVER']='dummy'
    os.environ['SDL_AUDIODRIVER']='dummy'
    pygame.mixer.pre_init(44100,-16,2,512)
    pygame.init()
    try:
        tela=criar_janela()
        assert opening.LOGO_PATH.is_file()
        abertura=opening.Abertura(tela.get_size())
        abertura.desenhar(tela,1.0)
        abertura.desenhar(tela,opening.TITLE_AT+.1)
        MenuPrincipal(tela).desenhar()
        assert GerenciadorAssets().disponivel
        assert pygame.mixer.get_init()
        for tema,nome in audio.TEMAS.items():
            assert (audio.PASTA_MUSICA/(nome+'.ogg')).is_file()
            assert audio.SISTEMA._trilha(tema).get_length()>35
        assert (audio.PASTA_MUSICA/'efeitos.zip').is_file()
        assert audio.SISTEMA._efeito('batalha_arco').get_length()>.3
        c=MenuConfiguracao.configuracao_rapida()
        c['numero_cpus']=1
        jogo=Jogo(tela,c)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'smoke-save.json'
            salvar_jogo(jogo,p)
            g=Jogo.carregar_salvo(tela,p)
            assert g.turno==jogo.turno and g.jogador_humano.civilizacao==jogo.jogador_humano.civilizacao
        return 0
    finally:
        audio.SISTEMA.fechar()
        pygame.quit()


if __name__ == '__main__':
    import sys
    if '--smoke-test' in sys.argv: raise SystemExit(smoke_test())
    main()
