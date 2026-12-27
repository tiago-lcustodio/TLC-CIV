import random
import pygame
from identity import NOME, VERSAO
import victory_paths
import leaders
import leader_art
import agendas
import audio
from savegame import ARQUIVO_SAVE_PADRAO, existe_save
from victory import LIMITE_PADRAO
from data import (CORES_JOGADOR, CIVILIZACOES, DIFICULDADES, DENSIDADES_CIDADES_ESTADO,
                  DENSIDADES_BARBAROS, DENSIDADES_FLORESTAS, limite_oponentes_mapa)


class MenuConfiguracao:
    @staticmethod
    def configuracao_rapida():
        cor=next(iter(CORES_JOGADOR)); civ=next(iter(CIVILIZACOES)); tam=36
        return {'percentuais':{'Grama':40,'Água':30,'Montanha':10,'Deserto':10,'Neve':10},
                'largura_mapa':tam,'altura_mapa':tam,'civilizacao':civ,'nome_cor_jogador':cor,
                'lider_id':leaders.opcoes(civ)[0]['id'],'cor_jogador':CORES_JOGADOR[cor],
                'numero_cpus':3,'dificuldade':'Padrão','limite_turnos':LIMITE_PADRAO,
                'ritmo_partida':'Padrão','modo_vitoria':'Todas',
                'conselheiros_auto':True,'densidade_rios':'Médio','densidade_florestas':'Média','densidade_cidades_estado':'Média',
                'densidade_barbaros':'Médio','seed':random.SystemRandom().randrange(1,2_147_483_647)}

    def __init__(self, tela):
        self.tela = tela
        self.fonte_titulo = pygame.font.SysFont('arial', 38, bold=True)
        self.fonte = pygame.font.SysFont('arial', 20)
        self.fonte_pequena = pygame.font.SysFont('arial', 16)
        self.percentuais = {'Grama': 40, 'Água': 30, 'Montanha': 10, 'Deserto': 10, 'Neve': 10}
        self.ordem_terrenos = list(self.percentuais)
        self.tamanhos = [36, 72, 144, 288]
        self.indice_tamanho = 0
        self.cores = list(CORES_JOGADOR); self.indice_cor = 0
        self.civilizacoes = list(CIVILIZACOES); self.indice_civ = 0
        self.indice_lider=0
        self.aba='civ'
        self.dificuldades = list(DIFICULDADES); self.indice_dif = self.dificuldades.index('Padrão') if 'Padrão' in self.dificuldades else 0
        self.numero_cpus = 3
        self.indice_vitoria=0
        self.ritmos=['Rápido','Padrão','Épico']; self.indice_ritmo=1
        self.conselheiros_auto = True
        self.limites_turnos=[50,LIMITE_PADRAO,150,200,0]
        self.indice_limite=1
        self.densidades_rios = ['Poucos', 'Médio', 'Alto']
        self.indice_rios = 1
        self.densidades_florestas = list(DENSIDADES_FLORESTAS)
        self.indice_florestas = 1
        self.densidades_cidades_estado = list(DENSIDADES_CIDADES_ESTADO)
        self.indice_cidades_estado = 1
        self.densidades_barbaros = list(DENSIDADES_BARBAROS)
        self.indice_barbaros = 1
        self.seed = random.SystemRandom().randrange(1, 2_147_483_647)

    def ajustar_percentual(self, terreno, delta):
        atual = self.percentuais[terreno]
        novo = max(0, min(100, atual + delta))
        dif = novo - atual
        if dif == 0: return
        outros = [t for t in self.ordem_terrenos if t != terreno]
        if dif > 0:
            restante = dif
            while restante > 0:
                alterou = False
                for outro in outros:
                    if restante <= 0: break
                    if self.percentuais[outro] > 0:
                        self.percentuais[outro] -= 1; restante -= 1; alterou = True
                if not alterou: return
            self.percentuais[terreno] = novo
        else:
            qtd = -dif; self.percentuais[terreno] = novo; i = 0
            while qtd > 0:
                outro = outros[i % len(outros)]
                if self.percentuais[outro] < 100:
                    self.percentuais[outro] += 1; qtd -= 1
                i += 1

    def botao(self, rect, texto, ativo=True, cor=None):
        cor = cor or ((72,77,86) if ativo else (55,58,63))
        pygame.draw.rect(self.tela, cor, rect, border_radius=5)
        pygame.draw.rect(self.tela, (25,25,25), rect, 1, border_radius=5)
        surf = self.fonte_pequena.render(texto, True, (245,245,245) if ativo else (135,135,135))
        self.tela.blit(surf, surf.get_rect(center=rect.center))

    def executar(self):
        relogio = pygame.time.Clock()
        while True:
            largura, altura = self.tela.get_size()
            self.tela.fill((34,38,45))
            if largura<480 or altura<430:
                s=self.fonte_pequena.render('Amplie a janela para configurar a partida.',True,(230,230,230))
                self.tela.blit(s,s.get_rect(center=(largura//2,altura//2)))
                pygame.display.flip()
                for e in pygame.event.get():
                    if e.type==pygame.QUIT: return None
                    if e.type==pygame.VIDEORESIZE: self.tela=pygame.display.set_mode(e.size,pygame.RESIZABLE)
                relogio.tick(30)
                continue
            titulo = self.fonte_titulo.render(f'{NOME} {VERSAO}', True, (240,240,240))
            self.tela.blit(titulo, titulo.get_rect(center=(largura//2,42)))
            painel = pygame.Rect(max(12,largura//2-370),68,min(740,largura-24),max(250,altura-88))
            pygame.draw.rect(self.tela,(46,51,59),painel,border_radius=10)
            pygame.draw.rect(self.tela,(82,87,96),painel,1,border_radius=10)
            x=painel.x+18; y=painel.y+12; botoes={}
            abas={}
            for i,(chave,rotulo) in enumerate([('civ','Civilização'),('partida','Partida'),('mapa','Mapa'),('terrenos','Terrenos')]):
                aw=(painel.width-36)//4
                rect=pygame.Rect(x+i*aw,y,aw-4,30)
                self.botao(rect,rotulo,True,(82,105,125) if self.aba==chave else None)
                abas[chave]=rect
            y+=40
            civ=self.civilizacoes[self.indice_civ]
            lider=leaders.opcoes(civ)[self.indice_lider]
            linhas=[
                ('Civilização',civ,'civ'),
                ('Líder',lider['nome'],'lider'),
                ('Cor do jogador',self.cores[self.indice_cor],'cor'),
                ('Adversários CPU',f'{self.numero_cpus} (máx. {limite_oponentes_mapa(self.tamanhos[self.indice_tamanho])})','cpu'),
                ('Dificuldade',self.dificuldades[self.indice_dif],'dif'),
                ('Ritmo da partida',self.ritmos[self.indice_ritmo],'ritmo'),
                ('Tamanho do mapa',f'{self.tamanhos[self.indice_tamanho]} x {self.tamanhos[self.indice_tamanho]}','tam'),
                ('Densidade de rios',self.densidades_rios[self.indice_rios],'rios'),
                ('Quantidade de florestas',self.densidades_florestas[self.indice_florestas],'florestas'),
                ('Cidades-estado',self.densidades_cidades_estado[self.indice_cidades_estado],'cidades_estado'),
                ('Acampamentos bárbaros',self.densidades_barbaros[self.indice_barbaros],'barbaros'),
                ('Seed do mapa',str(self.seed),'seed'),
                ('Limite de turnos',str(self.limites_turnos[self.indice_limite]) if self.limites_turnos[self.indice_limite] else 'Sem limite','limite'),
                ('Vitórias',victory_paths.MODOS[self.indice_vitoria],'vitoria'),
                ('Dicas dos conselheiros','Sim' if self.conselheiros_auto else 'Não','conselheiros'),
            ]
            grupos={'civ':{'civ','lider','cor'},'partida':{'cpu','dif','ritmo','seed','limite','conselheiros','vitoria'},'mapa':{'tam','rios','florestas','cidades_estado','barbaros'},'terrenos':set()}
            for rotulo,valor,chave in linhas:
                if chave not in grupos[self.aba]: continue
                self.tela.blit(self.fonte_pequena.render(f'{rotulo}: {valor}',True,(230,230,230)),(x,y+8))
                menos=pygame.Rect(painel.right-135,y,42,25); mais=pygame.Rect(painel.right-82,y,42,25)
                self.botao(menos,'<'); self.botao(mais,'>'); botoes[chave]=(menos,mais)
                if chave=='cor' and painel.width>=450: pygame.draw.rect(self.tela,CORES_JOGADOR[valor],(x+245,y+8,32,16),border_radius=3)
                y+=27
            ter_botoes={}
            if self.aba=='civ':
                p=leaders.PERFIS[lider['perfil']]
                h=max(40,min(150,painel.bottom-70-y-8)); w=int(h*0.8)
                self.tela.blit(leader_art.retrato(civ,lider['nome'],lider['genero'],(w,h)),(x,y+5))
                tx=x+w+15
                falso=type('AgendaPreview',(),{'civilizacao':civ,'tipo':'civilizacao','lider_id':lider['id']})()
                ac=agendas.civilizacao(falso); al=agendas.lider(falso)
                info=[(lider['nome'],self.fonte,(245,235,195)),(lider['perfil'],self.fonte_pequena,(187,210,224)),
                      (p['efeito'],self.fonte_pequena,(180,225,190)),
                      (f"Povo: {ac['nome']}",self.fonte_pequena,(220,198,150)),
                      (f"Líder: {al['nome']}",self.fonte_pequena,(220,198,150))]
                for i,(linha,fonte,cor) in enumerate(info):
                    if y+8+i*25+20<painel.bottom-65:
                        antigo=self.tela.get_clip(); self.tela.set_clip(antigo.clip(pygame.Rect(tx,y+5,max(0,painel.right-tx-18),h)))
                        self.tela.blit(fonte.render(linha,True,cor),(tx,y+8+i*25)); self.tela.set_clip(antigo)
            if self.aba=='partida' and y+35<painel.bottom-55:
                desc=DIFICULDADES[self.dificuldades[self.indice_dif]]['descricao_ia']
                self.tela.blit(self.fonte_pequena.render(desc,True,(187,210,224)),(x,y+8))
            if self.aba=='terrenos':
                y+=4; self.tela.blit(self.fonte_pequena.render('Distribuição do mundo',True,(245,235,195)),(x,y)); y+=20
            for terreno in self.ordem_terrenos if self.aba=='terrenos' else []:
                self.tela.blit(self.fonte_pequena.render(f'{terreno}: {self.percentuais[terreno]}%',True,(230,230,230)),(x,y+7))
                menos=pygame.Rect(painel.right-135,y,42,27); mais=pygame.Rect(painel.right-82,y,42,27)
                self.botao(menos,'-'); self.botao(mais,'+'); ter_botoes[terreno]=(menos,mais); y+=27
            bw=(painel.width-48)//2
            iniciar=pygame.Rect(x,painel.bottom-46,bw,34); self.botao(iniciar,'INICIAR JOGO',True,(49,112,68))
            carregar=pygame.Rect(painel.right-18-bw,painel.bottom-46,bw,34); self.botao(carregar,'CARREGAR JOGO',existe_save(),(58,82,112) if existe_save() else None)
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type==pygame.QUIT: return None
                if e.type==pygame.VIDEORESIZE: self.tela=pygame.display.set_mode(e.size,pygame.RESIZABLE)
                if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                    audio.efeito('clique')
                    pos=e.pos
                    aba=next((k for k,r in abas.items() if r.collidepoint(pos)),None)
                    if aba: self.aba=aba; continue
                    for terreno,(menos,mais) in ter_botoes.items():
                        if menos.collidepoint(pos): self.ajustar_percentual(terreno,-1)
                        elif mais.collidepoint(pos): self.ajustar_percentual(terreno,1)
                    for chave,(menos,mais) in botoes.items():
                        d=-1 if menos.collidepoint(pos) else (1 if mais.collidepoint(pos) else 0)
                        if not d: continue
                        if chave=='civ':
                            self.indice_civ=(self.indice_civ+d)%len(self.civilizacoes); self.indice_lider=0
                        elif chave=='lider': self.indice_lider=(self.indice_lider+d)%len(leaders.opcoes(self.civilizacoes[self.indice_civ]))
                        elif chave=='cor': self.indice_cor=(self.indice_cor+d)%len(self.cores)
                        elif chave=='cpu': self.numero_cpus=max(0,min(limite_oponentes_mapa(self.tamanhos[self.indice_tamanho]),self.numero_cpus+d))
                        elif chave=='dif': self.indice_dif=(self.indice_dif+d)%len(self.dificuldades)
                        elif chave=='ritmo': self.indice_ritmo=(self.indice_ritmo+d)%len(self.ritmos)
                        elif chave=='tam':
                            self.indice_tamanho=(self.indice_tamanho+d)%len(self.tamanhos)
                            self.numero_cpus=min(self.numero_cpus,limite_oponentes_mapa(self.tamanhos[self.indice_tamanho]))
                        elif chave=='rios': self.indice_rios=(self.indice_rios+d)%len(self.densidades_rios)
                        elif chave=='florestas': self.indice_florestas=(self.indice_florestas+d)%len(self.densidades_florestas)
                        elif chave=='cidades_estado': self.indice_cidades_estado=(self.indice_cidades_estado+d)%len(self.densidades_cidades_estado)
                        elif chave=='barbaros': self.indice_barbaros=(self.indice_barbaros+d)%len(self.densidades_barbaros)
                        elif chave=='seed': self.seed=max(1,min(2_147_483_646,self.seed+d))
                        elif chave=='limite': self.indice_limite=(self.indice_limite+d)%len(self.limites_turnos)
                        elif chave=='vitoria': self.indice_vitoria=(self.indice_vitoria+d)%len(victory_paths.MODOS)
                        elif chave=='conselheiros': self.conselheiros_auto=not self.conselheiros_auto
                    if iniciar.collidepoint(pos):
                        tam=self.tamanhos[self.indice_tamanho]; nome_cor=self.cores[self.indice_cor]
                        return {'percentuais':self.percentuais.copy(),'largura_mapa':tam,'altura_mapa':tam,
                                'civilizacao':self.civilizacoes[self.indice_civ],'nome_cor_jogador':nome_cor,
                                'lider_id':leaders.opcoes(self.civilizacoes[self.indice_civ])[self.indice_lider]['id'],
                                'cor_jogador':CORES_JOGADOR[nome_cor],'numero_cpus':self.numero_cpus,
                                'dificuldade':self.dificuldades[self.indice_dif],
                                'ritmo_partida':self.ritmos[self.indice_ritmo],
                                'limite_turnos':self.limites_turnos[self.indice_limite],
                                'modo_vitoria':victory_paths.MODOS[self.indice_vitoria],
                                'conselheiros_auto':self.conselheiros_auto,
                                'densidade_rios':self.densidades_rios[self.indice_rios],
                                'densidade_florestas':self.densidades_florestas[self.indice_florestas],
                                'densidade_cidades_estado':self.densidades_cidades_estado[self.indice_cidades_estado],
                                'densidade_barbaros':self.densidades_barbaros[self.indice_barbaros], 'seed':self.seed}
                    if carregar.collidepoint(pos) and existe_save():
                        return {'carregar_save': ARQUIVO_SAVE_PADRAO}
            relogio.tick(60)
