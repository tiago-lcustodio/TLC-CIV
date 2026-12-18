"""Entrada visual da Alpha: jogo rápido, personalizado ou continuação."""
import pygame
import audio
import leader_art
from savegame import existe_save


class MenuPrincipal:
    def __init__(self,tela):
        self.tela=tela
        self.titulo=pygame.font.SysFont('georgia',48,bold=True)
        self.subtitulo=pygame.font.SysFont('arial',18)
        self.fonte=pygame.font.SysFont('arial',21,bold=True)
        self.pequena=pygame.font.SysFont('arial',15)

    def _fundo(self,w,h):
        self.tela.fill((18,27,38))
        # Horizonte vetorial: montanhas, rio e cidade em silhueta.
        pygame.draw.circle(self.tela,(205,151,72),(w-120,105),55)
        pygame.draw.polygon(self.tela,(37,55,66),[(0,h*.56),(w*.2,h*.25),(w*.38,h*.56)])
        pygame.draw.polygon(self.tela,(45,67,75),[(w*.2,h*.58),(w*.48,h*.30),(w*.72,h*.58)])
        pygame.draw.polygon(self.tela,(28,43,53),[(w*.55,h*.60),(w*.78,h*.33),(w,h*.57),(w,h),(0,h)])
        pygame.draw.polygon(self.tela,(42,91,119),[(0,h*.77),(w*.28,h*.67),(w*.62,h*.79),(w,h*.69),(w,h),(0,h)])
        base=int(h*.64)
        for x,alt in ((40,55),(80,90),(126,65),(174,110),(224,72)):
            pygame.draw.rect(self.tela,(19,28,34),(x,base-alt,34,alt))
            pygame.draw.polygon(self.tela,(19,28,34),[(x-5,base-alt),(x+17,base-alt-18),(x+39,base-alt)])

    def _cartao(self,r,titulo,descricao,ativo=True,destaque=False):
        cor=(56,104,91) if destaque else (45,55,68) if ativo else (38,42,49)
        pygame.draw.rect(self.tela,(10,15,20),r.move(4,5),border_radius=10)
        pygame.draw.rect(self.tela,cor,r,border_radius=10)
        pygame.draw.rect(self.tela,(211,174,91) if destaque else (101,119,135),r,2,border_radius=10)
        c=(245,240,219) if ativo else (125,130,135)
        self.tela.blit(self.fonte.render(titulo,True,c),(r.x+18,r.y+15))
        self.tela.blit(self.pequena.render(descricao,True,(205,215,218) if ativo else (110,115,120)),(r.x+18,r.y+48))

    def executar(self):
        audio.musica('menu'); relogio=pygame.time.Clock()
        while True:
            w,h=self.tela.get_size(); self._fundo(w,h)
            if w<620 or h<480:
                s=self.pequena.render('Amplie a janela para abrir o TLC CIV.',True,(235,235,235)); self.tela.blit(s,s.get_rect(center=(w//2,h//2)))
                pygame.display.flip()
                eventos=pygame.event.get()
                for e in eventos:
                    if e.type==pygame.QUIT:return None
                    if e.type==pygame.VIDEORESIZE:self.tela=pygame.display.set_mode(e.size,pygame.RESIZABLE)
                relogio.tick(30); continue
            nome=self.titulo.render('TLC CIV',True,(244,226,173)); self.tela.blit(nome,(max(35,w//2-330),46))
            self.tela.blit(self.subtitulo.render('ALPHA 0.50.3  •  Construa uma civilização através de cinco eras',True,(211,222,224)),(max(37,w//2-328),104))
            retrato=leader_art.retrato('Romanos','Augusto','M',(150,190)); self.tela.blit(retrato,(w-205,35))
            largura=min(660,w-70); x=(w-largura)//2; y=max(155,h//2-100); gap=12; ch=82
            rapido=pygame.Rect(x,y,largura,ch); personalizado=pygame.Rect(x,y+ch+gap,largura,ch); carregar=pygame.Rect(x,y+2*(ch+gap),largura,ch)
            self._cartao(rapido,'JOGO SIMPLES','Configuração equilibrada e mundo pequeno — comece imediatamente.',True,True)
            self._cartao(personalizado,'JOGO PERSONALIZADO','Escolha povo, líder, mapa, dificuldade e regras da campanha.')
            self._cartao(carregar,'CARREGAR PARTIDA','Continue o último save disponível.',existe_save())
            audio_r=pygame.Rect(w-170,h-42,135,28); pygame.draw.rect(self.tela,(33,42,51),audio_r,border_radius=5)
            rotulo=('Som ligado' if audio.SISTEMA.ativo else 'Som desligado')+f'  {round(audio.SISTEMA.volume_musica*100)}%'
            self.tela.blit(self.pequena.render(rotulo,True,(220,225,225)),(audio_r.x+9,audio_r.y+6))
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type==pygame.QUIT:return None
                if e.type==pygame.VIDEORESIZE:self.tela=pygame.display.set_mode(e.size,pygame.RESIZABLE)
                if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:return None
                if e.type==pygame.MOUSEWHEEL:
                    audio.SISTEMA.ajustar_volume(e.y*.05); audio.efeito('clique')
                if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                    if rapido.collidepoint(e.pos):audio.efeito('confirmar'); return 'rapido'
                    if personalizado.collidepoint(e.pos):audio.efeito('confirmar'); return 'personalizado'
                    if carregar.collidepoint(e.pos) and existe_save():audio.efeito('confirmar'); return 'carregar'
                    if audio_r.collidepoint(e.pos):audio.SISTEMA.alternar()
            relogio.tick(60)

