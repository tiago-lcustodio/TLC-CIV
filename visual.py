"""Elementos visuais reutilizáveis; não modificam o estado do jogo."""
import pygame


def barra_recursos(jogo, inicio, y, largura, estoque, taxa, felicidade):
    """Prefere rótulos por extenso e recua para ícones e números em telas menores."""
    itens = [
        ('alimento','Alimento',f'{estoque["alimento"]} ({taxa["alimento"]:+d})'),
        ('producao','Produção',f'{taxa["producao"]:+d}/t'),
        ('ouro','Ouro',f'{estoque["ouro"]} ({taxa["ouro"]:+d})'),
        ('ciencia','Ciência',f'{estoque["ciencia"]} ({taxa["ciencia"]:+d})'),
        ('fe','Fé',f'{estoque["fe"]} ({taxa["fe"]:+d})'),
        ('lealdade','Lealdade',f'{estoque["lealdade"]} ({taxa["lealdade"]:+d})'),
        ('felicidade','Felicidade',f'{felicidade:.1f}'),
    ]
    if not jogo.assets.disponivel or any(jogo.assets.obter('recurso', k, 16) is None for k,_,_ in itens):
        return False
    fonte = jogo.fonte_pequena
    def montar(fonte, compacta):
        return [(k, fonte.render(v if compacta else f'{n} {v}', True, (228,235,226))) for k,n,v in itens]
    partes = montar(fonte, False)
    total = lambda ps: sum(20+s.get_width()+7 for _,s in ps)
    if total(partes) > largura:
        partes = montar(fonte, True)
    if total(partes) > largura:
        fonte = jogo.fonte_mini
        partes = montar(fonte, True)
    if largura <= 0:
        return True
    x = inicio + max(0, largura-total(partes))
    clip = jogo.tela.get_clip()
    jogo.tela.set_clip(clip.clip(pygame.Rect(inicio,y,largura,24)))
    try:
        for k,surf in partes:
            jogo.assets.desenhar(jogo.tela,'recurso',k,(x,y+2),16)
            jogo.tela.blit(surf,(x+20,y+(20-surf.get_height())//2))
            x += 20+surf.get_width()+7
    finally:
        jogo.tela.set_clip(clip)
    return True


def botao_item(jogo, rect, texto, ativo, categoria, nome):
    jogo.botao(rect,texto,ativo)
    sprite = jogo.assets.obter(categoria,nome,22,escuro=not ativo)
    if sprite is None:
        return
    if jogo.fonte_pequena.size(texto)[0] <= rect.width-62:
        jogo.tela.blit(sprite, sprite.get_rect(center=(rect.x+17,rect.centery)))
