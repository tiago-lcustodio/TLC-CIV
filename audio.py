"""Trilha e efeitos procedurais originais; falhas de áudio nunca bloqueiam o jogo."""
from array import array
import math
import pygame

TAXA=44100


class SistemaAudio:
    def __init__(self):
        self.ativo=True; self.volume_musica=.52; self.volume_efeitos=.55
        self._sons={}; self._trilhas={}; self._musica=None; self._canal=None; self._tema=None

    @property
    def disponivel(self):
        return pygame.mixer.get_init() is not None

    def _onda(self,duracao,notas,volume=.25,ataque=.03,soltura=.12):
        """Acordes senoidais estéreo com envelope, entregues diretamente ao mixer."""
        total=max(1,int(TAXA*duracao)); dados=array('h')
        for i in range(total):
            t=i/TAXA
            env=min(1,t/max(.001,ataque),max(0,(duracao-t)/max(.001,soltura)))
            valor=sum(math.sin(2*math.pi*f*t) for f in notas)/max(1,len(notas))
            amostra=int(32767*volume*env*valor)
            dados.extend((amostra,amostra))
        return pygame.mixer.Sound(buffer=dados.tobytes())

    def _efeito(self,nome):
        receitas={
            'clique':(.08,(620,),.18,.005,.04),'confirmar':(.18,(440,660),.22,.01,.10),
            'turno':(.34,(196,294,392),.18,.04,.20),'cidade':(.52,(262,330,523),.22,.03,.28),
            'combate':(.22,(82,123),.34,.005,.12),'vitoria':(1.05,(262,330,392,523),.25,.08,.45),
            'derrota':(1.10,(196,165,131),.23,.05,.55),'aviso':(.22,(523,784),.16,.01,.14),
        }
        return self._onda(*receitas.get(nome,receitas['clique']))

    def efeito(self,nome='clique'):
        if not self.ativo or not self.disponivel:return False
        try:
            som=self._sons.setdefault(nome,self._efeito(nome)); som.set_volume(self.volume_efeitos); som.play()
            return True
        except pygame.error:return False

    def _trilha(self,tema):
        """Temas originais: menu e uma identidade harmônica para cada era."""
        receitas={
            'menu':([(220,277,330),(196,247,294),(174,220,262),(196,247,330)],3,.28,.8,1.2),
            'era_antiga':([(147,220,294),(131,196,262),(165,220,330),(147,196,294)],4,.28,.8,1.2),
            'era_medieval':([(110,165,220),(98,147,196),(123,165,247),(110,147,220)],4,.29,.25,.9),
            'era_renascentista':([(196,247,330),(220,277,349),(174,262,330),(196,247,392)],4,.27,.45,1.0),
            'era_industrial':([(82,123,165),(92,138,185),(73,110,147),(82,123,196)],3,.30,.08,.55),
            'era_contemporanea':([(165,247,330),(147,220,294),(185,277,370),(196,294,392)],3,.27,.18,.75),
        }
        acordes,bloco,volume,ataque,soltura=receitas.get(tema,receitas['era_antiga']); dados=array('h')
        for acorde in acordes:
            som=self._onda(bloco,acorde,volume,ataque,soltura)
            dados.frombytes(som.get_raw())
        return pygame.mixer.Sound(buffer=dados.tobytes())

    def musica(self,tema):
        if not self.ativo or not self.disponivel:return False
        if tema==self._tema and self._canal and self._canal.get_busy():return True
        try:
            if self._canal:self._canal.stop()
            pygame.mixer.set_num_channels(max(16,pygame.mixer.get_num_channels()))
            pygame.mixer.set_reserved(1)
            if tema not in self._trilhas:self._trilhas[tema]=self._trilha(tema)
            self._musica=self._trilhas[tema]; self._musica.set_volume(1.0)
            self._canal=pygame.mixer.Channel(0)
            self._canal.set_volume(self.volume_musica)
            self._canal.play(self._musica,loops=-1,fade_ms=500); self._tema=tema
            return True
        except (pygame.error,AttributeError):return False

    def alternar(self):
        self.ativo=not self.ativo
        if not self.ativo and self._canal:self._canal.stop()
        elif self.ativo and self._tema:
            tema=self._tema; self._tema=None; self.musica(tema)
        return self.ativo

    def ajustar_volume(self,delta):
        self.volume_musica=max(0,min(1,self.volume_musica+delta))
        self.volume_efeitos=max(0,min(1,self.volume_efeitos+delta))
        if self._musica:self._musica.set_volume(1.0)
        if self._canal:self._canal.set_volume(self.volume_musica)


SISTEMA=SistemaAudio()

def efeito(nome='clique'):return SISTEMA.efeito(nome)
def musica(tema):return SISTEMA.musica(tema)

def tema_era(era):
    return {'Antiga':'era_antiga','Medieval':'era_medieval','Renascentista':'era_renascentista',
            'Industrial':'era_industrial','Contemporânea':'era_contemporanea'}.get(era,'era_antiga')

