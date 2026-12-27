"""Tela principal ilustrada, com navegação de teclado e central de ajuda."""
import pygame
import audio
import presentation
import help_ui
from identity import NOME,VERSAO,CANAL,SUBTITULO
from savegame import existe_save
from ui_text import quebrar_texto


class MenuPrincipal:
    def __init__(self,tela):
        self.tela=tela
        self.titulo=pygame.font.SysFont('georgia',49,bold=True)
        self.subtitulo=pygame.font.SysFont('arial',17)
        self.fonte=pygame.font.SysFont('arial',20,bold=True)
        self.pequena=pygame.font.SysFont('arial',15)
        self.foco=0;self.central=None;self.acoes=[]

    def _fundo(self,w,h):
        self.tela.blit(presentation.panorama((w,h)),(0,0))

    def _cartao(self,r,titulo,descricao,acao,ativo=True,destaque=False):
        foco=destaque or r.collidepoint(pygame.mouse.get_pos())
        cor=(48,83,85) if foco and ativo else (28,43,54) if ativo else (34,40,45)
        pygame.draw.rect(self.tela,(10,15,20),r.move(3,4),border_radius=9)
        pygame.draw.rect(self.tela,cor,r,border_radius=9)
        pygame.draw.rect(self.tela,presentation.OURO if foco and ativo else (91,115,129),r,2 if foco and ativo else 1,border_radius=9)
        presentation.simbolo(self.tela,(r.x+35,r.centery),acao,presentation.OURO if ativo else (104,111,117))
        c=(248,239,216) if ativo else (142,147,150)
        self.tela.blit(self.fonte.render(titulo,True,c),(r.x+70,r.y+7))
        for i,l in enumerate(quebrar_texto(descricao,self.pequena,r.width-80)[:2]):
            self.tela.blit(self.pequena.render(l,True,(211,222,223) if ativo else (142,147,150)),(r.x+70,r.y+31+i*17))
        if ativo:self.acoes.append((r,acao))

    def desenhar(self):
        w,h=self.tela.get_size();self._fundo(w,h);self.acoes=[]
        if w<520 or h<460:
            s=self.pequena.render('Amplie a janela para jogar.',True,presentation.MARFIM);self.tela.blit(s,s.get_rect(center=(w//2,h//2)))
            return
        rad=36 if h>=560 else 25
        presentation.logo(self.tela,(w//2,rad+15),rad)
        nome=self.titulo.render(NOME,True,presentation.MARFIM);y=2*rad+23
        self.tela.blit(nome,nome.get_rect(midtop=(w//2,y)))
        sub=self.subtitulo.render(SUBTITULO,True,(226,231,225))
        self.tela.blit(sub,sub.get_rect(midtop=(w//2,y+54)))
        ver=self.pequena.render(f'{CANAL}  •  {VERSAO}',True,presentation.OURO)
        self.tela.blit(ver,ver.get_rect(midtop=(w//2,y+79)))
        largura=min(570,w-46);x=(w-largura)//2;top=y+108
        ch=max(57,min(70,(h-top-62-20)//3));gap=8
        itens=[('Jogo simples','Comece imediatamente com um mundo equilibrado.','rapido',True),
               ('Jogo personalizado','Escolha povo, líder, mapa, dificuldade e objetivos.','personalizado',True),
               ('Carregar partida','Continue sua campanha salva.' if existe_save() else 'Nenhuma partida salva.','carregar',existe_save())]
        for i,(tit,desc,acao,ok) in enumerate(itens):
            self._cartao(pygame.Rect(x,top+i*(ch+gap),largura,ch),tit,desc,acao,ok,self.foco==i)
        by=min(h-44,top+3*(ch+gap)+3);bw=(largura-10)//2
        for i,(tit,acao) in enumerate((('Guia e enciclopédia','ajuda'),('Preferências','config'))):
            r=pygame.Rect(x+i*(bw+10),by,bw,32);foco=self.foco==i+3 or r.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(self.tela,(54,81,89) if foco else (27,41,51),r,border_radius=6)
            pygame.draw.rect(self.tela,presentation.OURO if foco else (98,122,132),r,1,border_radius=6)
            s=self.pequena.render(tit,True,presentation.MARFIM);self.tela.blit(s,s.get_rect(center=r.center))
            self.acoes.append((r,acao))
        if self.central:self.central.desenhar(self.tela)

    def executar(self):
        audio.musica('menu'); relogio=pygame.time.Clock()
        ordem=('rapido','personalizado','carregar','ajuda','config')
        while True:
            self.desenhar();pygame.display.flip()
            for e in pygame.event.get():
                if e.type==pygame.QUIT:return None
                if e.type==pygame.VIDEORESIZE:self.tela=pygame.display.set_mode(e.size,pygame.RESIZABLE);continue
                if self.central:
                    self.central.evento(e)
                    if self.central.fechada:self.central=None
                    continue
                escolha=None
                if e.type==pygame.KEYDOWN:
                    if e.key==pygame.K_ESCAPE:return None
                    if e.key in (pygame.K_UP,pygame.K_DOWN,pygame.K_TAB):
                        self.foco=(self.foco+(-1 if e.key==pygame.K_UP else 1))%len(ordem)
                        if self.foco==2 and not existe_save():self.foco=(self.foco+(-1 if e.key==pygame.K_UP else 1))%len(ordem)
                    elif e.key in (pygame.K_RETURN,pygame.K_KP_ENTER):escolha=ordem[self.foco]
                    elif e.key in (pygame.K_F1,pygame.K_F2,pygame.K_F3):
                        self.central=help_ui.CentralAjuda({pygame.K_F1:'Guia',pygame.K_F2:'Enciclopédia',pygame.K_F3:'Preferências'}[e.key])
                elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                    escolha=next((a for r,a in self.acoes if r.collidepoint(e.pos)),None)
                if escolha=='ajuda':self.central=help_ui.CentralAjuda('Guia')
                elif escolha=='config':self.central=help_ui.CentralAjuda('Preferências')
                elif escolha in ('rapido','personalizado') or escolha=='carregar' and existe_save():
                    audio.efeito('confirmar');return escolha
            relogio.tick(60)
