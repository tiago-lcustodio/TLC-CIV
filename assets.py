"""Carregamento centralizado e cache dos sprites; nenhuma regra de jogo aqui."""
import json
from pathlib import Path
import pygame

PASTA_ARTE = Path(__file__).resolve().parent / 'art'


class GerenciadorAssets:
    def __init__(self, pasta=None):
        self.pasta = Path(pasta) if pasta is not None else PASTA_ARTE
        self.atlas = None
        self.items = {}
        self.cache = {}
        self.erro = None
        try:
            manifesto = json.loads((self.pasta / 'atlas.json').read_text(encoding='utf-8'))
            atlas = pygame.image.load(str(self.pasta / 'atlas.png'))
            if pygame.display.get_surface() is not None:
                atlas = atlas.convert_alpha()
            items = {}
            for chave, coordenadas in manifesto['items'].items():
                rect = pygame.Rect(coordenadas)
                if rect.width <= 0 or rect.height <= 0 or not atlas.get_rect().contains(rect):
                    raise ValueError(f'Região inválida no atlas: {chave}')
                items[chave] = rect
            self.atlas, self.items = atlas, items
        except (OSError, ValueError, TypeError, KeyError, pygame.error) as exc:
            self.erro = str(exc)

    @property
    def disponivel(self):
        return self.atlas is not None

    def obter(self, categoria, nome, tamanho=24, escuro=False):
        if categoria=='construcao' and nome=='Monumento':
            dim=(tamanho,tamanho) if isinstance(tamanho,int) else tuple(tamanho)
            chave=('procedural/Monumento',dim,bool(escuro))
            if min(dim)<1: return None
            if chave not in self.cache:
                surf=pygame.Surface((32,32),pygame.SRCALPHA)
                pygame.draw.ellipse(surf,(64,54,46),(2,25,28,6))
                pygame.draw.rect(surf,(177,161,123),(3,23,26,5))
                pygame.draw.rect(surf,(222,204,153),(7,19,18,5))
                pygame.draw.polygon(surf,(236,191,102),[(11,19),(12,7),(16,2),(20,7),(21,19)])
                pygame.draw.line(surf,(132,98,61),(16,4),(16,19),2)
                if escuro: surf.fill((100,100,100,255),special_flags=pygame.BLEND_RGBA_MULT)
                self.cache[chave]=pygame.transform.smoothscale(surf,dim)
            return self.cache[chave]
        if categoria in ('unidade','construcao'):
            from data import UNIDADES, CONSTRUCOES
            nome=(UNIDADES if categoria=='unidade' else CONSTRUCOES).get(nome,{}).get('sprite',nome)
        chave = f'{categoria}/{nome}'
        if not self.disponivel or chave not in self.items:
            return None
        dimensoes = (tamanho, tamanho) if isinstance(tamanho, int) else tuple(tamanho)
        if len(dimensoes) != 2 or min(dimensoes) < 1:
            return None
        cache_key = (chave, dimensoes, bool(escuro))
        if cache_key not in self.cache:
            fonte = self.atlas.subsurface(self.items[chave])
            sprite = pygame.Surface(fonte.get_size(), pygame.SRCALPHA, 32)
            sprite.blit(fonte, (0, 0))
            if sprite.get_size() != dimensoes:
                sprite = pygame.transform.smoothscale(sprite, dimensoes)
            if escuro:
                sprite.fill((100,100,100,255), special_flags=pygame.BLEND_RGBA_MULT)
            self.cache[cache_key] = sprite
        return self.cache[cache_key]

    def desenhar(self, tela, categoria, nome, pos, tamanho=24, escuro=False, centralizado=False):
        sprite = self.obter(categoria, nome, tamanho, escuro)
        if sprite is None:
            return False
        destino = sprite.get_rect(center=pos) if centralizado else pos
        tela.blit(sprite, destino)
        return True
