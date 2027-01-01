"""Trilha e efeitos procedurais originais; falhas de áudio nunca bloqueiam o jogo."""
from array import array
import math
import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pygame
import preferences

TAXA=44100
PASTA_MUSICA=Path(__file__).resolve().parent/'music'
TEMAS={'menu':'menu','era_antiga':'antiga','era_medieval':'medieval',
       'era_renascentista':'renascimento','era_industrial':'industrial',
       'era_contemporanea':'contemporanea','diplomacia':'diplomacia',
       'cidade':'cidade','guerra':'guerra','vitoria':'vitoria','derrota':'derrota'}
CONTEXTOS_CIDADE={'cidade','gestao_cidade','vista_cidade','administracao','economia'}
CONTEXTOS_DIPLOMACIA={'diplomacia','saudacao'}
DEBOUNCE_CONTEXTOS=4500
TEMPO_GUERRA=45000


class SistemaAudio:
    def __init__(self):
        self.ativo=preferences.DADOS["som"]; self.volume_musica=preferences.DADOS["musica"]; self.volume_efeitos=preferences.DADOS["efeitos"]
        self._sons={}; self._trilhas={}; self._musica=None; self._canal=None; self._tema=None; self._indice=0; self._tocando=None; self._canais=[]; self._contexto_pendente=None; self._contexto_desde=0; self._era_atual=None; self._executor=None; self._futuro=None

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
        try:
            with zipfile.ZipFile(PASTA_MUSICA/'efeitos.zip') as banco:
                return pygame.mixer.Sound(file=io.BytesIO(banco.read(nome+'.ogg')))
        except (OSError,KeyError,ValueError,zipfile.BadZipFile,pygame.error):
            pass
        receitas={
            'pesquisa':(.68,(392,494,587,784),.22,.025,.32),'acordo':(.5,(294,370,440),.20,.035,.26),'era':(1.25,(196,247,330,392,523),.25,.07,.60),
            'clique':(.08,(620,),.18,.005,.04),'confirmar':(.18,(440,660),.22,.01,.10),
            'turno':(.34,(196,294,392),.18,.04,.20),'cidade':(.52,(262,330,523),.22,.03,.28),
            'combate':(.22,(82,123),.34,.005,.12),'inicio_combate':(.30,(98,147,196),.30,.005,.16),
            'vitoria_combate':(.62,(262,330,392,523),.25,.03,.30),'derrota_combate':(.68,(196,165,131,98),.25,.02,.36),
            'cidade_ganha':(.92,(196,262,330,523),.25,.04,.42),'cidade_perdida':(.95,(196,147,110),.25,.04,.48),
            'upgrade':(.52,(330,440,554),.22,.02,.26),'producao':(.42,(294,392,494),.19,.02,.23),
            'vitoria':(1.05,(262,330,392,523),.25,.08,.45),
            'derrota':(1.10,(196,165,131),.23,.05,.55),'aviso':(.22,(523,784),.16,.01,.14),
        }
        return self._onda(*receitas.get(nome,receitas['clique']))

    def efeito(self,nome='clique'):
        if not self.ativo or not self.disponivel:return False
        try:
            if nome not in self._sons: self._sons[nome]=self._efeito(nome)
            som=self._sons[nome]; som.set_volume(self.volume_efeitos); som.play()
            return True
        except pygame.error:return False

    def _trilha_procedural(self,tema):
        """Pequenas peças originais: melodia modal, baixo e pulso próprios por era."""
        receitas={
            # bpm, melodia (MIDI), baixo, caráter rítmico
            'menu':(72,(57,None,64,None,60,None,67,None,65,None,60,None,64,None,57,None),
                    (45,45,41,41,43,43,40,40),'solene'),
            'era_antiga':(96,(62,65,67,69,67,65,62,None,62,65,69,67,65,62,60,None),
                          (38,38,36,36,41,41,38,38),'tribal'),
            'era_medieval':(106,(62,64,65,67,69,67,65,64,62,65,67,71,69,67,64,None),
                            (38,38,43,43,36,36,38,38),'medieval'),
            'era_renascentista':(126,(67,71,74,71,69,72,76,72,67,69,71,74,72,71,69,None),
                                 (43,43,45,45,40,40,43,43),'danca'),
            'era_industrial':(116,(52,None,52,55,52,None,58,55,52,None,59,58,55,52,50,None),
                              (28,28,31,31,27,27,28,28),'maquina'),
            'era_contemporanea':(128,(69,72,76,74,72,76,79,None,69,72,76,81,79,76,74,None),
                                 (33,33,36,36,29,29,31,31),'pulso'),
        }
        bpm,melodia,baixos,estilo=receitas.get(tema,receitas['era_antiga'])
        passo=30/bpm; passos=32; total=int(TAXA*passo*passos); dados=array('h')
        batida=60/bpm

        def hz(midi):return 440*2**((midi-69)/12)
        for i in range(total):
            t=i/TAXA; indice=min(passos-1,int(t/passo)); local=t-indice*passo
            nota=melodia[indice%len(melodia)]; baixo=baixos[(indice//4)%len(baixos)]
            # Timbres macios e deliberadamente simples: sopro nas eras antigas,
            # corda dedilhada no medievo/Renascimento e pulso nas eras modernas.
            if nota is None:voz=0
            else:
                freq=hz(nota); fase=2*math.pi*freq*local
                queda=math.exp(-local/(passo*(2.8 if estilo in ('tribal','solene') else .85)))
                voz=(math.sin(fase)+.18*math.sin(2*fase))*queda
            grave=.48*math.sin(2*math.pi*hz(baixo)*t)
            pulso=t%batida; ruido=math.sin((i*12.9898)%6.28318)
            perc=0
            if estilo=='tribal':
                perc=.75*math.sin(2*math.pi*(78-25*pulso)*pulso)*math.exp(-12*pulso)
                if indice%2:perc+=.07*ruido*math.exp(-22*(local%passo))
            elif estilo=='medieval':
                perc=.26*math.sin(2*math.pi*92*pulso)*math.exp(-16*pulso)
            elif estilo=='danca':
                perc=.32*math.sin(2*math.pi*105*pulso)*math.exp(-18*pulso)
                if indice%2:perc+=.08*math.sin(2*math.pi*1250*local)*math.exp(-25*local)
            elif estilo=='maquina':
                perc=.42*math.sin(2*math.pi*72*pulso)*math.exp(-20*pulso)
                if indice%2:perc+=.12*math.sin(2*math.pi*980*local)*math.exp(-30*local)
            elif estilo=='pulso':
                perc=.35*math.sin(2*math.pi*84*pulso)*math.exp(-20*pulso)
                if indice%2:perc+=.06*ruido*math.exp(-35*local)
            amostra=max(-1,min(1,.27*voz+.20*grave+.22*perc))
            # Uma abertura estéreo discreta dá espaço à melodia sem atrapalhar a UI.
            dados.extend((int(32767*amostra*.96),int(32767*amostra)))
        return pygame.mixer.Sound(buffer=dados.tobytes())

    def _trilha(self,tema):
        """Carrega a composição renderizada; mantém a síntese como fallback seguro."""
        arquivo=PASTA_MUSICA/f"{TEMAS.get(tema,'antiga')}.ogg"
        try:
            if arquivo.is_file():return pygame.mixer.Sound(str(arquivo))
        except pygame.error:
            pass
        return self._trilha_procedural(tema)

    def musica(self,tema):
        # Lembra a era mesmo com áudio silenciado; retomada usa o tema atual.
        self._tema=tema
        if tema=='menu': self._contexto_pendente=None; self._era_atual=None
        if not self.ativo or not self.disponivel:return False
        try:
            if tema==self._tocando and self._canal and self._canal.get_busy():return True
            pygame.mixer.set_num_channels(max(16,pygame.mixer.get_num_channels()))
            pygame.mixer.set_reserved(2)
            anterior=self._canal
            indice=1-self._indice if anterior and anterior.get_busy() else self._indice
            if tema not in self._trilhas:self._trilhas[tema]=self._trilha(tema)
            self._musica=self._trilhas[tema];self._musica.set_volume(1.0)
            self._canal=pygame.mixer.Channel(indice);self._canal.stop()
            self._canal.set_volume(self.volume_musica)
            self._canal.play(self._musica,loops=-1,fade_ms=1600)
            if anterior and indice!=self._indice:anterior.fadeout(1600)
            self._indice=indice; self._tocando=tema
            self._canais=[pygame.mixer.Channel(0),pygame.mixer.Channel(1)]
            # Limita memória, sem invalidar sons ainda retidos pelos canais SDL.
            while len(self._trilhas)>2:
                chave=next(k for k in self._trilhas if k!=tema)
                self._trilhas.pop(chave)
            return True
        except (pygame.error,AttributeError):return False

    def _concluir_carregamento(self):
        if self._futuro is None:return
        tema,futuro=self._futuro
        if not futuro.done():return
        self._futuro=None
        try:som=futuro.result()
        except (pygame.error, OSError, ValueError):return
        # Descarta resultado de um contexto que já ficou para trás.
        if tema==self._tema and self.ativo and self.disponivel and tema!=self._tocando:
            self._trilhas[tema]=som
            self.musica(tema)

    def _pedir_musica(self,tema,assincrono):
        if not assincrono or not self.ativo or not self.disponivel or tema in self._trilhas:
            return self.musica(tema)
        self._tema=tema
        if self._executor is None:
            self._executor=ThreadPoolExecutor(max_workers=1,thread_name_prefix='tlc-audio')
        if self._futuro is None:
            self._futuro=(tema,self._executor.submit(self._trilha,tema))

    def fechar(self):
        """Aguarda a única decodificação antes de desligar o SDL_mixer."""
        if self._executor is not None:
            self._executor.shutdown(wait=True,cancel_futures=True)
            self._executor=None
        self._futuro=None

    def atualizar_contexto(self,jogo,agora=None,imediato=False,assincrono=False):
        """Contextos breves não reiniciam a faixa; mudança de era e fim são prioritários."""
        self._concluir_carregamento()
        agora=pygame.time.get_ticks() if agora is None else agora
        era=tema_era(jogo.jogador_humano.era)
        resultado=getattr(jogo,'resultado_partida',None)
        modal=getattr(jogo,'modal',None)
        if resultado is not None:
            desejado='vitoria' if resultado.get('vitoria') else 'derrota'
            imediato=True
        elif era!=self._era_atual:
            desejado=era
            jogo._audio_guerra_ate=0
            imediato=True
        elif getattr(jogo,'_audio_guerra_ate',0)>agora:
            desejado='guerra'
            imediato=True
        elif modal in CONTEXTOS_DIPLOMACIA:
            desejado='diplomacia'
        elif modal in CONTEXTOS_CIDADE:
            desejado='cidade'
        else:
            desejado=era
        self._era_atual=era
        if desejado==self._tema:
            self._contexto_pendente=None
            if self.ativo and self.disponivel and self._tocando!=desejado and self._futuro is None:
                self._pedir_musica(desejado,assincrono)
            return
        if desejado!=self._contexto_pendente:
            self._contexto_pendente=desejado
            self._contexto_desde=agora
        if imediato or agora-self._contexto_desde>=DEBOUNCE_CONTEXTOS:
            self._contexto_pendente=None
            self._pedir_musica(desejado,assincrono)

    def aplicar_preferencias(self):
        self.ativo=preferences.DADOS['som']
        self.volume_musica=preferences.DADOS['musica']
        self.volume_efeitos=preferences.DADOS['efeitos']
        if not self.disponivel:return
        if not self.ativo:
            pygame.mixer.stop()
            self._tocando=None
        else:
            for canal in self._canais:canal.set_volume(self.volume_musica)
            if self._tema and not self._tocando:self.musica(self._tema)
        for som in self._sons.values():som.set_volume(self.volume_efeitos)

    def alternar(self):
        preferences.definir('som',not self.ativo)
        self.aplicar_preferencias()
        return self.ativo

    def ajustar_volume(self,delta):
        preferences.definir('musica',max(0,min(1,self.volume_musica+delta)),False)
        preferences.definir('efeitos',max(0,min(1,self.volume_efeitos+delta)))
        self.aplicar_preferencias()


SISTEMA=SistemaAudio()

def efeito(nome='clique'):return SISTEMA.efeito(nome)
def musica(tema):return SISTEMA.musica(tema)
def atualizar_contexto(jogo,imediato=False):return SISTEMA.atualizar_contexto(jogo,imediato=imediato,assincrono=not imediato)

def combate(jogo,unidade):
    """Som de arma e tema bélico apenas quando o humano participa da batalha."""
    from data import UNIDADES
    dados=UNIDADES.get(unidade.tipo,{})
    classe=dados.get('classe')
    era=dados.get('era')
    if classe=='naval':nome='batalha_naval'
    elif classe=='cerco':nome='batalha_cerco'
    elif era in ('Renascentista','Industrial','Contemporânea'):nome='batalha_fogo'
    elif classe=='distancia':nome='batalha_arco'
    else:nome='batalha_corpo'
    jogo._audio_guerra_ate=pygame.time.get_ticks()+TEMPO_GUERRA
    efeito(nome)


def tema_era(era):
    return {'Antiga':'era_antiga','Medieval':'era_medieval','Renascentista':'era_renascentista',
            'Industrial':'era_industrial','Contemporânea':'era_contemporanea'}.get(era,'era_antiga')



def registrar_eventos(jogo):
    """Sinaliza somente eventos audíveis relevantes ao jogador humano."""
    def ouvir(e):
        j=getattr(jogo,'jogador_humano',None)
        if j is None:return
        d=e.dados
        if e.tipo=='tech_researched' and d.get('jogador_id')==j.id:
            efeito('era' if d.get('era_anterior')!=d.get('era') else 'pesquisa')
        elif e.tipo in ('diplomacy','diplomatic_trade') and j.uid in (d.get('origem'),d.get('destino')):
            if d.get('acao') in ('paz','alianca') or e.tipo=='diplomatic_trade':efeito('acordo')
    jogo.eventos.registrar('*',ouvir)
