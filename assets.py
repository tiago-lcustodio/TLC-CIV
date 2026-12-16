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

    def _procedural(self,categoria,nome,dados,dimensoes,escuro):
        chave=('procedural',categoria,nome,dimensoes,bool(escuro))
        if chave in self.cache: return self.cache[chave]
        s=pygame.Surface((32,32),pygame.SRCALPHA)
        claro=(235,218,170); metal=(137,151,160); esc=(52,58,64); ouro=(225,178,72)
        if categoria=='unidade':
            classe=dados.get('classe')
            if classe=='blindado':
                pygame.draw.rect(s,metal,(4,14,24,11)); pygame.draw.ellipse(s,esc,(3,20,26,10))
                pygame.draw.rect(s,claro,(10,9,13,8)); pygame.draw.line(s,ouro,(21,11),(31,8),4)
                for x in (8,15,22): pygame.draw.ellipse(s,claro,(x-3,23,6,6))

            elif classe=='cavalaria':
                pygame.draw.ellipse(s,claro,(3,15,24,10)); pygame.draw.circle(s,claro,(24,12),6)
                pygame.draw.line(s,esc,(8,23),(5,31),3); pygame.draw.line(s,esc,(20,23),(24,31),3)
                pygame.draw.circle(s,ouro,(13,10),5); pygame.draw.line(s,metal,(13,14),(17,23),3)
            elif classe=='cerco':
                pygame.draw.circle(s,metal,(9,25),5); pygame.draw.circle(s,metal,(24,25),5)
                pygame.draw.line(s,claro,(8,22),(25,8),5); pygame.draw.line(s,esc,(20,7),(29,16),3)
            elif classe=='naval':
                pygame.draw.polygon(s,claro,[(2,21),(29,21),(24,28),(7,28)])
                pygame.draw.line(s,metal,(15,21),(15,3),3); pygame.draw.polygon(s,ouro,[(16,5),(28,14),(16,14)])
            else:
                pygame.draw.ellipse(s,claro,(12,2,9,9)); pygame.draw.rect(s,metal,(11,11,11,16))
                pygame.draw.line(s,ouro,(22,7),(27,29),3); pygame.draw.line(s,esc,(10,27),(6,31),3)
        elif categoria=='tecnologia':
            pygame.draw.ellipse(s,claro,(4,4,24,24),3)
            pygame.draw.line(s,ouro,(16,5),(16,27),3); pygame.draw.line(s,ouro,(5,16),(27,16),3)
            pygame.draw.ellipse(s,metal,(11,11,10,10))
        else:
            if nome=='Aqueduto':
                pygame.draw.rect(s,claro,(2,8,28,7))
                for x in (3,12,21):
                    pygame.draw.rect(s,claro,(x,14,8,16)); pygame.draw.ellipse(s,esc,(x+1,18,6,10))
            elif nome=='Academia':
                pygame.draw.polygon(s,ouro,[(2,11),(16,3),(30,11)])
                for x in (6,13,20): pygame.draw.rect(s,claro,(x,11,5,17))
                pygame.draw.rect(s,metal,(3,27,26,4))
            elif nome=='Casa da Moeda':
                pygame.draw.rect(s,claro,(3,13,26,16)); pygame.draw.polygon(s,metal,[(2,13),(16,4),(30,13)])
                pygame.draw.ellipse(s,ouro,(10,15,12,12)); pygame.draw.ellipse(s,esc,(14,17,4,8),1)
            elif nome=='Arena':
                pygame.draw.ellipse(s,claro,(2,7,28,23)); pygame.draw.ellipse(s,esc,(7,11,18,13))
                for x in (5,12,19,26): pygame.draw.line(s,metal,(x,11),(x-2,26),2)
            elif nome=='Castelo':
                pygame.draw.rect(s,claro,(4,11,24,19)); pygame.draw.rect(s,metal,(2,7,8,23)); pygame.draw.rect(s,metal,(22,7,8,23))
                for x in (2,7,22,27): pygame.draw.rect(s,claro,(x,4,4,6))
                pygame.draw.rect(s,esc,(13,20,6,10))
            elif nome=='Universidade':
                pygame.draw.polygon(s,ouro,[(2,10),(16,2),(30,10)])
                for x in (5,11,17,23): pygame.draw.rect(s,claro,(x,10,4,18))
                pygame.draw.rect(s,metal,(2,27,28,4))
            elif nome=='Catedral':
                pygame.draw.rect(s,claro,(6,14,20,16)); pygame.draw.polygon(s,ouro,[(4,14),(16,3),(28,14)])
                pygame.draw.rect(s,metal,(14,7,4,23)); pygame.draw.line(s,ouro,(16,1),(16,8),2); pygame.draw.line(s,ouro,(12,4),(20,4),2)
            elif nome=='Salão das Guildas':
                pygame.draw.rect(s,claro,(3,13,26,17)); pygame.draw.polygon(s,metal,[(2,13),(9,5),(23,5),(30,13)])
                pygame.draw.ellipse(s,ouro,(11,15,10,10)); pygame.draw.line(s,esc,(16,16),(16,24),2)
            elif nome=='Porto':
                pygame.draw.polygon(s,claro,[(2,20),(30,20),(25,27),(7,27)])
                pygame.draw.line(s,metal,(15,20),(15,3),3); pygame.draw.polygon(s,ouro,[(16,5),(27,13),(16,13)])
                pygame.draw.line(s,esc,(2,29),(30,29),3)
            elif nome=='Teatro':
                pygame.draw.ellipse(s,claro,(2,7,28,23)); pygame.draw.ellipse(s,esc,(6,11,20,15))
                pygame.draw.polygon(s,ouro,[(9,25),(16,14),(23,25)])
                pygame.draw.line(s,metal,(5,27),(27,27),2)
            elif nome=='Tipografia':
                pygame.draw.rect(s,metal,(5,6,22,22)); pygame.draw.rect(s,esc,(8,10,16,10))
                pygame.draw.rect(s,claro,(9,12,14,15)); pygame.draw.line(s,ouro,(11,16),(21,16),2)
                pygame.draw.line(s,ouro,(11,21),(21,21),2)
            elif nome=='Banco':
                pygame.draw.polygon(s,ouro,[(2,11),(16,3),(30,11)])
                for x in (6,13,20): pygame.draw.rect(s,claro,(x,11,5,17))
                pygame.draw.ellipse(s,ouro,(11,16,10,10)); pygame.draw.rect(s,metal,(3,27,26,4))
            elif nome=='Observatório':
                pygame.draw.rect(s,claro,(5,18,22,12)); pygame.draw.ellipse(s,metal,(6,5,20,22))
                pygame.draw.line(s,esc,(16,7),(25,2),4); pygame.draw.line(s,ouro,(23,2),(29,8),3)
            elif nome=='Fortaleza':
                pygame.draw.rect(s,metal,(3,11,26,19))
                for x in (3,9,20,26): pygame.draw.rect(s,claro,(x,6,4,8))
                pygame.draw.rect(s,esc,(13,20,6,10)); pygame.draw.line(s,ouro,(5,17),(27,17),2)
            elif nome=='Doca':
                pygame.draw.line(s,claro,(4,8),(4,30),4); pygame.draw.line(s,claro,(27,8),(27,30),4)
                pygame.draw.line(s,metal,(3,19),(29,19),4)
                pygame.draw.polygon(s,ouro,[(7,22),(25,22),(21,28),(11,28)])
                pygame.draw.line(s,esc,(1,30),(31,30),2)
            elif nome=='Ópera':
                pygame.draw.polygon(s,ouro,[(2,12),(16,3),(30,12)])
                for x in (5,11,17,23): pygame.draw.rect(s,claro,(x,12,4,17))
                pygame.draw.ellipse(s,esc,(12,18,8,11)); pygame.draw.rect(s,metal,(2,28,28,3))
            elif nome=='Fábrica':
                pygame.draw.rect(s,metal,(3,14,27,16)); pygame.draw.polygon(s,claro,[(3,14),(10,8),(10,14),(18,8),(18,14)])
                pygame.draw.rect(s,esc,(23,3,5,18)); pygame.draw.ellipse(s,(150,150,150),(22,1,7,6))
                for x in (6,13,20): pygame.draw.rect(s,ouro,(x,20,4,5))
            elif nome=='Bolsa de Valores':
                pygame.draw.polygon(s,ouro,[(2,10),(16,2),(30,10)])
                for x in (5,11,17,23): pygame.draw.rect(s,claro,(x,10,4,18))
                pygame.draw.line(s,esc,(7,23),(13,18),2); pygame.draw.line(s,esc,(13,18),(19,21),2)
                pygame.draw.line(s,esc,(19,21),(25,14),2); pygame.draw.rect(s,metal,(2,28,28,3))
            elif nome=='Usina Elétrica':
                pygame.draw.rect(s,metal,(4,13,24,17)); pygame.draw.rect(s,esc,(22,4,5,15))
                pygame.draw.polygon(s,ouro,[(16,4),(10,17),(16,17),(13,28),(23,13),(17,13)])
            elif nome=='Hospital':
                pygame.draw.rect(s,claro,(4,8,24,22)); pygame.draw.rect(s,metal,(13,11,6,15))
                pygame.draw.rect(s,metal,(8,16,16,6)); pygame.draw.rect(s,ouro,(7,26,18,4))
            elif nome=='Estaleiro':
                pygame.draw.polygon(s,metal,[(3,23),(29,23),(25,29),(7,29)])
                pygame.draw.line(s,claro,(5,4),(5,25),4); pygame.draw.line(s,claro,(27,4),(27,25),4)
                pygame.draw.line(s,ouro,(5,7),(27,7),3); pygame.draw.line(s,ouro,(16,7),(16,20),2)
                pygame.draw.polygon(s,esc,[(10,18),(23,18),(20,23),(12,23)])
            elif nome=='Aeroporto':
                pygame.draw.line(s,metal,(3,27),(29,27),5); pygame.draw.line(s,claro,(7,22),(25,6),3)
                pygame.draw.polygon(s,ouro,[(8,17),(28,4),(23,15),(29,19),(26,22),(19,17)])
            elif nome=='Centro de Mídia':
                pygame.draw.rect(s,metal,(5,10,22,18)); pygame.draw.rect(s,esc,(8,13,16,11))
                pygame.draw.line(s,ouro,(16,10),(10,3),2); pygame.draw.line(s,ouro,(16,10),(22,3),2)
                pygame.draw.ellipse(s,claro,(12,16,8,6))
            elif nome=='Centro de Pesquisa':
                pygame.draw.rect(s,claro,(5,8,22,22)); pygame.draw.ellipse(s,metal,(9,11,14,14),2)
                pygame.draw.line(s,ouro,(16,4),(16,28),2); pygame.draw.line(s,ouro,(5,18),(27,18),2)
                pygame.draw.ellipse(s,esc,(13,15,6,6))
            elif nome=='Hospital Moderno':
                pygame.draw.rect(s,claro,(3,8,26,22)); pygame.draw.rect(s,metal,(13,11,6,15))
                pygame.draw.rect(s,metal,(8,16,16,6)); pygame.draw.ellipse(s,ouro,(22,3,8,8))
            elif nome=='Usina Nuclear':
                pygame.draw.rect(s,metal,(4,17,24,13)); pygame.draw.polygon(s,claro,[(7,17),(10,5),(15,5),(17,17)])
                pygame.draw.polygon(s,claro,[(17,17),(19,5),(24,5),(27,17)])
                pygame.draw.ellipse(s,ouro,(11,18,10,10)); pygame.draw.ellipse(s,esc,(14,21,4,4))
            elif nome=='Centro Financeiro':
                pygame.draw.rect(s,metal,(5,4,22,26)); pygame.draw.rect(s,claro,(9,8,14,22))
                for y in (10,15,20):
                    pygame.draw.line(s,ouro,(11,y),(23,y),2)
                pygame.draw.line(s,esc,(8,27),(24,11),2)
            else:
                pygame.draw.rect(s,claro,(4,13,24,16)); pygame.draw.polygon(s,ouro,[(2,13),(16,3),(30,13)])
                for x in (8,15,22): pygame.draw.rect(s,esc,(x,17,4,12))
        if escuro: s.fill((100,100,100,255),special_flags=pygame.BLEND_RGBA_MULT)
        self.cache[chave]=pygame.transform.smoothscale(s,dimensoes)
        return self.cache[chave]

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
        dados={}
        nome_original=nome
        if categoria in ('unidade','construcao','tecnologia'):
            from data import UNIDADES, CONSTRUCOES, TECNOLOGIAS
            dados={'unidade':UNIDADES,'construcao':CONSTRUCOES,'tecnologia':TECNOLOGIAS}[categoria].get(nome,{})
            nome=dados.get('sprite',nome)
        chave = f'{categoria}/{nome}'
        dimensoes = (tamanho, tamanho) if isinstance(tamanho, int) else tuple(tamanho)
        if len(dimensoes) != 2 or min(dimensoes) < 1:
            return None
        if not self.disponivel or chave not in self.items:
            if dados.get('arte_procedural'):
                return self._procedural(categoria,nome_original,dados,dimensoes,escuro)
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
