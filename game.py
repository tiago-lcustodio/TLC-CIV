import math
import random
import time
import pygame

from world import Mundo, VIZINHOS_8
from entities import Unidade, Cidade, AcampamentoBarbaro
from players import Jogador
from modifiers import MotorModificadores
from ai import ControladorIA, ControladorBarbaro
from timeline import CalendarioJogo
from ids import GeradorIDs
from events import (GerenciadorEventos, ON_TURN_START, ON_TURN_END, ON_CITY_FOUNDED, ON_CITY_GROWTH,
                    ON_BORDER_EXPANDED, ON_UNIT_CREATED, ON_BUILDING_COMPLETED, ON_CITY_REVOLT, ON_CITY_SECESSION, ON_FIRST_CONTACT)
from requirements import MotorRequisitos
from savegame import salvar_jogo, ler_save, ARQUIVO_SAVE_PADRAO
from catalog import manutencao_ouro, nomes_cidade
from ui_text import quebrar_texto
import economy
import strategic_resources
import urban
import urban_ui
import turn_manager
import research
import tech_ui
from assets import GerenciadorAssets
import visual
import city_production_ui
import city_management
import city_management_ui
import city_view
import city_art
import city_view_ui
import territory
import territory_ui
import combat
import diplomacy
import diplomacy_ui
import diplomatic_offers
import siege
import trade
import trade_ui
import trade_map_ui
import policy
import policy_ui
import government
import religion
import religion_ui
import religion_map_ui
import culture
import culture_ui
import victory
import victory_paths
import victory_ui
import barbaros
import activities
import activities_ui
import diario
import movement
import worker_automation
import modernization_ui
import unit_view
import unit_ui
import dashboard_ui
import panel_ui
import map_ui
import advisors
import advisors_ui
import audio
import help_ui
import preferences
from identity import NOME, VERSAO, CANAL
import era_ui
import leaders
import agendas
import leader_art
import city_states
from data import (
    CORES_JOGADOR, CIVILIZACOES, UNIDADES, CONSTRUCOES,
    RENDIMENTOS_BASE_CIDADE, REGRAS_ENTORNO_CIDADE, ICONES_RECURSOS, ICONES_TERRENO, MELHORIAS, INFRAESTRUTURA,
    TECNOLOGIAS, POLITICAS, RECURSOS_GLOBAIS, RECURSOS_LOCAIS_CIDADE, RECURSOS_ESTRATEGICOS,
    DENSIDADES_CIDADES_ESTADO, DENSIDADES_BARBAROS, DIFICULDADES, CIDADES_ESTADO, GUERREIROS_POR_ACAMPAMENTO,
    SAUDACOES_CIDADES_ESTADO, CORES_CIDADE_ESTADO, COR_BARBAROS, LIDERES_GENERICOS_M, LIDERES_GENERICOS_F,
    normalizar_era, limite_oponentes_mapa,
)

TAMANHO_TILE = 34
ALTURA_BARRA_MENU = 28
ALTURA_BARRA_STATUS = 30
ALTURA_BARRA_FERRAMENTAS = 44
TOPO_MAPA = ALTURA_BARRA_MENU + ALTURA_BARRA_STATUS + ALTURA_BARRA_FERRAMENTAS

CORES_TERRENO = {
    'Grama': (74, 154, 75),
    'Água Rasa': (69, 143, 205),
    'Água Profunda': (35, 77, 145),
    'Montanha': (128, 94, 70),
    'Deserto': (222, 196, 91),
    'Neve': (238, 241, 244),
}
COR_GRADE = (50, 55, 55)


class Jogo:
    def __init__(self, tela, configuracao):
        research.validar_catalogo()
        policy.validar_catalogo()
        government.validar_catalogo()
        religion.validar_catalogo()
        leaders.validar_catalogo()
        self.tela = tela
        self.assets = GerenciadorAssets()
        self.configuracao = dict(configuracao)
        tamanho=int(self.configuracao.get('largura_mapa',36))
        self.configuracao['numero_cpus']=max(0,min(int(self.configuracao.get('numero_cpus',0)),
                                                   limite_oponentes_mapa(tamanho),len(CIVILIZACOES)-1))
        self.configuracao.setdefault('limite_turnos',victory.LIMITE_PADRAO)
        self.configuracao.setdefault('modo_vitoria','Todas')
        self.vitoria_ultimo_turno=None
        self.configuracao.setdefault('ritmo_partida','Padrão')
        self.resultado_partida=None
        self.fonte = pygame.font.SysFont('arial', 16)
        self.fonte_pequena = pygame.font.SysFont('arial', 13)
        self.fonte_mini = pygame.font.SysFont('arial', 10, bold=True)
        self.fonte_negrito = pygame.font.SysFont('arial', 14, bold=True)
        self.fonte_grande = pygame.font.SysFont('arial', 25, bold=True)
        self.fonte_icone = pygame.font.SysFont('dejavusans', 20)
        self.fonte_icone_grande = pygame.font.SysFont('dejavusans', 23, bold=True)
        self.fonte_indicador = pygame.font.SysFont('dejavusans', 14, bold=True)
        # Fonte dedicada a símbolos; DejaVu Sans costuma cobrir os caracteres usados pelo jogo.
        caminho_simbolos = pygame.font.match_font('dejavusans') or pygame.font.match_font('arial')
        self.fonte_simbolos = pygame.font.Font(caminho_simbolos, 13) if caminho_simbolos else self.fonte_pequena
        # Indicadores gerais: tentamos usar 13 px e reduzimos só se a janela
        # não tiver largura suficiente. Isso mantém a barra legível sem sobreposição.
        if caminho_simbolos:
            self.fontes_status_recursos = [pygame.font.Font(caminho_simbolos, tam) for tam in (14, 13, 12, 11, 10, 9)]
        else:
            self.fontes_status_recursos = [pygame.font.SysFont('arial', tam) for tam in (14, 13, 12, 11, 10, 9)]
        self.fonte_status_recursos = self.fontes_status_recursos[0]
        self.fonte_marcador_unidade = pygame.font.SysFont('arial', 16, bold=True)

        self.mundo = Mundo(
            configuracao['largura_mapa'], configuracao['altura_mapa'], configuracao['percentuais'],
            densidade_rios=configuracao.get('densidade_rios', 'Médio'),
            densidade_florestas=configuracao.get('densidade_florestas','Média'),
            seed=configuracao.get('seed')
        )
        self.random = random.Random(self.mundo.seed)
        self.gerador_ids = GeradorIDs()
        self.eventos = GerenciadorEventos()
        diplomatic_offers.inicializar(self)
        self.turno = 1
        self.calendario = CalendarioJogo()
        self.offset_x = self.offset_y = 0
        self.velocidade_scroll = 42

        self.jogadores = []
        self.controladores_ia = {}
        self.unidades = []
        self.cidades = []
        self.acampamentos_barbaros = []
        self.jogador_barbaro = None
        self.saudacoes_pendentes = []
        self.saudacao_atual = None
        self.rects_conversar_diplomacia = {}
        self.unidade_selecionada = None
        self.cidade_modal = None
        self.modal = None
        self.menu_aberto = None
        self.campo_nome = ''
        self.mapa_religiao = False
        self.mapa_cultura = False
        self.rect_minimapa = None
        self.mensagem = (
            f'Mapa seed {self.mundo.seed}: {self.mundo.rios_criados} bacia(s), {self.mundo.afluentes_criados} afluente(s) e {len(self.mundo.florestas)} tile(s) florestal(is). '
            f'Dica: valor = estoque; (+X/t) = ganho por turno; Produção = +X/t.'
        )
        self.ajuda_contexto = None
        self.ultimo_clique_esquerdo_ms = -1000
        self.ultimo_clique_esquerdo_tile = None
        self.limite_duplo_clique_ms = 350

        # Turn Manager incremental (v0.21). O processamento do fim de turno é
        # repartido em pequenos lotes para que o loop do Pygame continue vivo.
        self.processando_turno = False
        self.status_processamento_turno = ''
        self._gerador_processamento_turno = None
        self._mensagens_processamento_turno = []
        self.orcamento_processamento_ms = 7.0
        self.max_etapas_processamento_por_frame = 4

        self._criar_jogadores()
        self.jogador_humano = self.jogadores[0]
        diario.inicializar(self); audio.registrar_eventos(self)
        advisors.inicializar(self)
        self._criar_posicoes_iniciais()
        self._criar_cidades_estado_iniciais()
        self._criar_barbaros_iniciais()
        self._atualizar_layout()
        if self.jogador_humano.unidades:
            u = self.jogador_humano.unidades[0]
            self.centralizar_camera(u.x, u.y)
        self.atualizar_visibilidade_todos()
        self.verificar_primeiros_contatos()
        self.selecionar_proxima_unidade(preservar_mensagem=True)

    # ---------- jogadores / setup ----------
    def _escolher_lider_civilizacao(self, civilizacao):
        dados=CIVILIZACOES.get(civilizacao,{})
        genero=self.random.choice(['M','F'])
        nomes=dados.get('lideres_m' if genero=='M' else 'lideres_f') or (LIDERES_GENERICOS_M if genero=='M' else LIDERES_GENERICOS_F)
        return self.random.choice(nomes), genero

    def _criar_jogadores(self):
        civ_h=self.configuracao['civilizacao']
        lider_h=leaders.obter(civ_h,self.configuracao.get('lider_id')) or leaders.opcoes(civ_h)[0]
        self.configuracao['lider_id']=lider_h['id']
        humano = Jogador(0, 'Jogador', self.configuracao['cor_jogador'], civ_h, True,
                         self.configuracao['dificuldade'], self.gerador_ids.novo('P'), tipo='civilizacao', lider_id=lider_h['id'])
        self.jogadores.append(humano)
        civs = [c for c in CIVILIZACOES if c != humano.civilizacao]
        cores = [c for c in CORES_JOGADOR if tuple(CORES_JOGADOR[c]) != tuple(humano.cor)]
        self.random.shuffle(civs); self.random.shuffle(cores)
        for i in range(self.configuracao.get('numero_cpus', 0)):
            civ=civs[i % len(civs)]
            lider,genero=self._escolher_lider_civilizacao(civ)
            cpu = Jogador(i + 1, f'CPU {i+1}', CORES_JOGADOR[cores[i % len(cores)]], civ, False,
                          self.configuracao['dificuldade'], self.gerador_ids.novo('P'), tipo='civilizacao',
                          lider_nome=lider, lider_genero=genero, lider_id=f'{civ}:{lider}')
            self.jogadores.append(cpu)
            self.controladores_ia[cpu.id] = ControladorIA(cpu.id)

    def _posicao_passavel_proxima(self, alvo_x, alvo_y, ocupadas):
        max_r = max(self.mundo.largura, self.mundo.altura)
        for r in range(max_r):
            for y in range(max(0, alvo_y-r), min(self.mundo.altura, alvo_y+r+1)):
                for x in range(max(0, alvo_x-r), min(self.mundo.largura, alvo_x+r+1)):
                    if (x, y) not in ocupadas and self.mundo.passavel(x, y):
                        return x, y
        return self.mundo.encontrar_posicao_inicial()

    def _criar_posicoes_iniciais(self):
        import math
        n=len(self.jogadores)
        centro=(self.mundo.largura//2,self.mundo.altura//2)
        raio=min(min(self.mundo.largura,self.mundo.altura)//3,max(10,3*n))
        alvos=[centro]+[(round(centro[0]+raio*math.cos(2*math.pi*i/max(1,n-1)))%self.mundo.largura,
                         max(0,min(self.mundo.altura-1,round(centro[1]+raio*math.sin(2*math.pi*i/max(1,n-1))))))
                        for i in range(max(0,n-1))]
        ocupadas = set()
        for jogador, alvo in zip(self.jogadores, alvos):
            x, y = self._posicao_passavel_proxima(*alvo, ocupadas)
            ocupadas.add((x, y))
            self._adicionar_unidade(Unidade('Colono', x, y, jogador.id, self.gerador_ids.novo('U')))

    def _novo_id_jogador_numerico(self):
        return max([j.id for j in self.jogadores], default=-1) + 1

    def _distancia_minima_entidades(self, x, y, minimo=6):
        for c in self.cidades:
            if self.mundo.distancia(c,(x,y)) < minimo: return False
        for u in self.unidades:
            if not u.esta_embarcada and self.mundo.distancia(u,(x,y)) < minimo: return False
        for a in self.acampamentos_barbaros:
            if self.mundo.distancia(a,(x,y)) < minimo: return False
        return True

    def _tile_aleatorio_livre(self, minimo=6, tentativas=500):
        for _ in range(tentativas):
            x=self.random.randrange(self.mundo.largura); y=self.random.randrange(self.mundo.altura)
            if not self.mundo.passavel(x,y): continue
            if self.cidade_em(x,y) or self.unidade_em(x,y): continue
            if not self._distancia_minima_entidades(x,y,minimo): continue
            return x,y
        return None

    def _criar_cidades_estado_iniciais(self):
        perfil=self.configuracao.get('densidade_cidades_estado','Média')
        base=DENSIDADES_CIDADES_ESTADO.get(perfil,3.0)
        escala=((self.mundo.largura*self.mundo.altura)**0.5)/36.0
        qtd=max(0,int(round(base*escala)))
        nomes=list(CIDADES_ESTADO); self.random.shuffle(nomes)
        for i in range(min(qtd,len(nomes))):
            pos=self._tile_aleatorio_livre(minimo=6)
            if not pos: break
            nome=nomes[i]
            jid=self._novo_id_jogador_numerico()
            jogador=Jogador(jid,nome,CORES_CIDADE_ESTADO[i%len(CORES_CIDADE_ESTADO)],nome,False,
                            self.configuracao['dificuldade'],self.gerador_ids.novo('P'),tipo='cidade_estado',lider_nome=nome)
            self.jogadores.append(jogador)
            c=Cidade(nome,pos[0],pos[1],jid,self.gerador_ids.novo('C'))
            self._adicionar_cidade(c,emitir_evento=False)
            jogador.capital_id=c.id; self._sincronizar_capitais()

    def _criar_barbaros_iniciais(self):
        perfil=self.configuracao.get('densidade_barbaros','Médio')
        dificuldade=self.configuracao.get('dificuldade','Padrão')
        base=DENSIDADES_BARBAROS.get(perfil,1.5)
        cfg_dif=DIFICULDADES.get(dificuldade,{})
        mult=cfg_dif.get('multiplicador_barbaros',1.0)
        turno_agressividade=int(cfg_dif.get('turno_agressividade_barbaros',20))
        max_guerreiros=barbaros.limite_acampamento(perfil,dificuldade)
        escala=((self.mundo.largura*self.mundo.altura)**0.5)/36.0
        qtd=max(0,int(math.ceil(base*mult*escala)))
        if qtd<=0: return
        jid=self._novo_id_jogador_numerico()
        barb=Jogador(jid,'Bárbaros',COR_BARBAROS,'Bárbaros',False,dificuldade,
                     self.gerador_ids.novo('P'),tipo='barbaro',lider_nome='Clãs bárbaros')
        self.jogadores.append(barb); self.jogador_barbaro=barb
        self.controladores_ia[barb.id]=ControladorBarbaro(barb.id)
        for _ in range(qtd):
            pos=self._tile_aleatorio_livre(minimo=5)
            if not pos: break
            camp=AcampamentoBarbaro(pos[0],pos[1],barb.id,self.gerador_ids.novo('B'),
                                    turno_agressividade=turno_agressividade,max_guerreiros=max_guerreiros)
            self.acampamentos_barbaros.append(camp)
            candidatos=[pos]+self.mundo.vizinhos(*pos)
            self.random.shuffle(candidatos)
            n=1 if max_guerreiros<=1 else self.random.randint(1,max_guerreiros)
            criados=0
            for x,y in candidatos:
                if criados>=n: break
                if not self.mundo.dentro(x,y) or not self.mundo.passavel(x,y) or self.unidade_em(x,y) or self.cidade_em(x,y): continue
                u=barbaros.configurar_unidade(Unidade('Guerreiro Bárbaro',x,y,barb.id,self.gerador_ids.novo('U')),barb)
                u.origem_acampamento_id=camp.id
                self._adicionar_unidade(u,emitir_evento=False)
                criados+=1

    def acampamento_em(self,x,y):
        return next((a for a in self.acampamentos_barbaros if a.ativo and a.x==x and a.y==y),None)

    def guerreiros_do_acampamento(self, acampamento):
        if acampamento is None:
            return []
        return [u for u in self.unidades if u.tipo in ('Guerreiro','Guerreiro Bárbaro') and u.dono_id==acampamento.dono_id
                and getattr(u,'origem_acampamento_id',None)==acampamento.id]

    def custo_manutencao_jogador(self, jogador):
        return economy.custo_manutencao(jogador)

    def jogador_por_id(self, jogador_id):
        return next((j for j in self.jogadores if j.id == jogador_id), None)

    def cidade_por_id(self, cidade_id):
        return next((c for c in self.cidades if c.id == cidade_id), None)

    def unidade_por_id(self, unidade_id):
        return next((u for u in self.unidades if u.id == unidade_id), None)

    def _sincronizar_capitais(self):
        for c in self.cidades:
            jogador=self.jogador_por_id(c.dono_id)
            c.capital=bool(jogador and jogador.capital_id == c.id)


    def _adicionar_unidade(self, unidade, emitir_evento=True):
        if not unidade.id:
            unidade.id = self.gerador_ids.novo('U')
        else:
            self.gerador_ids.observar(unidade.id)
        if unidade not in self.unidades:
            self.unidades.append(unidade)
        jogador = self.jogador_por_id(unidade.dono_id)
        if jogador and unidade not in jogador.unidades:
            jogador.unidades.append(unidade)
        if emitir_evento:
            self.eventos.emitir(ON_UNIT_CREATED, self.turno, unidade_id=unidade.id, unidade_tipo=unidade.tipo, dono_id=unidade.dono_id)

    def _remover_unidade(self, unidade):
        # Se for transporte, desembarca/desvincula carga antes de remover.
        for carga in list(unidade.carga):
            carga.embarcada_em = None
            unidade.carga.remove(carga)
        if unidade.esta_embarcada and unidade.embarcada_em:
            transportador = unidade.embarcada_em
            if unidade in transportador.carga:
                transportador.carga.remove(unidade)
            unidade.embarcada_em = None
        if unidade in self.unidades:
            self.unidades.remove(unidade)
        jogador = self.jogador_por_id(unidade.dono_id)
        if jogador and unidade in jogador.unidades:
            jogador.unidades.remove(unidade)
        if self.unidade_selecionada is unidade:
            self.selecionar_unidade(None)

    def _adicionar_cidade(self, cidade, emitir_evento=True):
        if not cidade.id:
            cidade.id = self.gerador_ids.novo('C')
        else:
            self.gerador_ids.observar(cidade.id)
        self.cidades.append(cidade)
        jogador = self.jogador_por_id(cidade.dono_id)
        if jogador and cidade not in jogador.cidades:
            jogador.cidades.append(cidade)
            if jogador.capital_id is None:
                jogador.capital_id = cidade.id
        self._sincronizar_capitais()
        if not cidade.tiles_territorio:
            self._inicializar_territorio_cidade(cidade)
        if emitir_evento:
            self.eventos.emitir(ON_CITY_FOUNDED, self.turno, cidade_id=cidade.id, nome=cidade.nome, dono_id=cidade.dono_id)

    def _tile_controlado_por_outra_cidade(self, x, y, cidade_atual=None):
        for outra in self.cidades:
            if outra is cidade_atual:
                continue
            if (x, y) in outra.tiles_territorio:
                return outra
        return None

    def _candidatos_territorio(self, cidade):
        r = cidade.raio_territorio
        candidatos = []
        for y in range(cidade.y-r, cidade.y+r+1):
            for x in range(cidade.x-r, cidade.x+r+1):
                p=self.mundo.normalizar(x,y)
                if p is not None:
                    distancia=self.mundo.distancia(cidade,p)
                    candidatos.append((distancia,*p))
        return sorted(set(candidatos))

    def _inicializar_territorio_cidade(self, cidade):
        for _, x, y in self._candidatos_territorio(cidade):
            if self._tile_controlado_por_outra_cidade(x, y, cidade) is None:
                cidade.tiles_territorio.add((x, y))

    def _expandir_territorio_cidade(self, cidade):
        antes = len(cidade.tiles_territorio)
        for _, x, y in self._candidatos_territorio(cidade):
            if (x, y) in cidade.tiles_territorio:
                continue
            if self._tile_controlado_por_outra_cidade(x, y, cidade) is None:
                cidade.tiles_territorio.add((x, y))
        return len(cidade.tiles_territorio) - antes

    # ---------- save / load ----------
    def salvar_partida(self, caminho=ARQUIVO_SAVE_PADRAO):
        try:
            salvar_jogo(self, caminho)
            self.mensagem=f'Partida salva em {caminho}.'
            return True
        except Exception as exc:
            self.mensagem=f'Falha ao salvar: {exc}'
            return False

    @classmethod
    def carregar_salvo(cls, tela, caminho=ARQUIVO_SAVE_PADRAO):
        dados=ler_save(caminho)
        jogo=cls(tela, dados['configuracao'])
        jogo._aplicar_save(dados)
        jogo.mensagem=f'Partida carregada. Seed {jogo.mundo.seed} | Turno {jogo.turno}.'
        return jogo

    def carregar_partida(self, caminho=ARQUIVO_SAVE_PADRAO):
        try:
            dados=ler_save(caminho)
            self._aplicar_save(dados)
            self.mensagem=f'Partida carregada. Seed {self.mundo.seed} | Turno {self.turno}.'
            return True
        except Exception as exc:
            self.mensagem=f'Falha ao carregar: {exc}'
            return False

    @staticmethod
    def _tupla_ponto(p):
        return (int(p[0]), int(p[1]))

    def _aplicar_save(self, dados):
        self.configuracao=dict(dados['configuracao'])
        self.configuracao.setdefault('modo_vitoria','Clássica')
        self.vitoria_ultimo_turno=dados.get('vitoria_ultimo_turno')
        self.configuracao.setdefault('ritmo_partida','Padrão')
        md=dados['mundo']
        self.mundo=Mundo(md['largura'],md['altura'],md['percentuais'],seed=md['seed'],densidade_rios=md.get('densidade_rios','Médio'),densidade_florestas=md.get('densidade_florestas','Média'))
        self.mundo.tiles=md['tiles']
        self.mundo.florestas={self._tupla_ponto(p) for p in md.get('florestas',[])}
        self.mundo.variantes={(v['x'],v['y']):v['valor'] for v in md.get('variantes',[])}
        self.mundo.melhorias={(m['x'],m['y']):m['tipo'] for m in md.get('melhorias',[])}
        self.mundo.estradas={self._tupla_ponto(p) for p in md.get('estradas',[])}
        self.mundo.rios={self.mundo._aresta_rio(self._tupla_ponto(e[0]),self._tupla_ponto(e[1])) for e in md.get('rios',[])}
        self.mundo.sistemas_rios=[]
        self.mundo.rio_bacia_por_aresta={}
        self.mundo.desagues=[]; self.mundo.rios_principais=[]; self.mundo.afluentes=[]
        for raw in md.get('sistemas_rios',[]):
            principal=[self._tupla_ponto(v) for v in raw.get('principal',[])]
            afluentes=[[self._tupla_ponto(v) for v in af] for af in raw.get('afluentes',[])]
            desague=raw.get('desague')
            if desague:
                desague=dict(desague)
                if desague.get('aresta'):
                    desague['aresta']=self.mundo._aresta_rio(self._tupla_ponto(desague['aresta'][0]),self._tupla_ponto(desague['aresta'][1]))
                if desague.get('terra'): desague['terra']=self._tupla_ponto(desague['terra'])
                if desague.get('mar'): desague['mar']=self._tupla_ponto(desague['mar'])
            sistema={'id':raw['id'],'principal':principal,'afluentes':afluentes,
                     'nascente':self._tupla_ponto(raw['nascente']) if raw.get('nascente') else None,
                     'desague':desague,'arestas':set(),'vertices':set()}
            self.mundo._registrar_sistema(sistema)
            self.mundo.sistemas_rios.append(sistema)
            self.mundo.rios_principais.append(principal); self.mundo.afluentes.extend(afluentes)
            if desague: self.mundo.desagues.append(desague)
        self.mundo.rios_criados=int(md.get('rios_criados',len(self.mundo.sistemas_rios)))
        self.mundo.afluentes_criados=int(md.get('afluentes_criados',len(self.mundo.afluentes)))

        self.turno=int(dados.get('turno',1)); self.calendario.ano=int(dados.get('ano',-4000))
        self.configuracao.setdefault('limite_turnos',max(victory.LIMITE_PADRAO,self.turno))
        self.resultado_partida=victory.carregar_resultado(dados.get('resultado_partida'))
        self.random=random.Random(self.mundo.seed)
        if dados.get('rng_state') is not None:
            def _tuple_rec(v): return tuple(_tuple_rec(x) for x in v) if isinstance(v,list) else v
            try: self.random.setstate(_tuple_rec(dados['rng_state']))
            except Exception: pass
        self.gerador_ids=GeradorIDs(); self.gerador_ids.importar(dados.get('id_counters',{}))
        self.eventos=GerenciadorEventos()
        self.jogadores=[]; self.controladores_ia={}; self.unidades=[]; self.cidades=[]; self.acampamentos_barbaros=[]; self.jogador_barbaro=None
        self.saudacoes_pendentes=[]; self.saudacao_atual=None; self.rects_conversar_diplomacia={}

        for jd in dados.get('jogadores',[]):
            j=Jogador(jd['id'],jd['nome'],jd['cor'],jd['civilizacao'],jd.get('humano',False),jd.get('dificuldade','Padrão'),jd.get('uid'),
                      tipo=jd.get('tipo','civilizacao'),lider_nome=jd.get('lider_nome'),lider_genero=jd.get('lider_genero'),lider_id=jd.get('lider_id'))
            city_states.carregar(j,jd)
            self.gerador_ids.observar(j.uid)
            j.tecnologias=set(jd.get('tecnologias',['Conhecimento Inicial']))
            j.politicas=set(jd.get('politicas',[])); j.era=normalizar_era(jd.get('era','Antiga'))
            j.politica_ultima_troca=jd.get('politica_ultima_troca')
            if j.politica_ultima_troca is not None: j.politica_ultima_troca=int(j.politica_ultima_troca)
            j.governo=jd.get('governo',government.INICIAL)
            j.governo_ultima_troca=jd.get('governo_ultima_troca')
            if j.governo_ultima_troca is not None: j.governo_ultima_troca=int(j.governo_ultima_troca)
            j.religiao_fundada=religion.carregar_fundacao(jd.get('religiao_fundada'))
            j.religiao_ultima_difusao=jd.get('religiao_ultima_difusao')
            if j.religiao_ultima_difusao is not None: j.religiao_ultima_difusao=int(j.religiao_ultima_difusao)
            government.normalizar(j)
            policy.normalizar(j)
            j.pesquisa_atual=jd.get('tecnologia_em_pesquisa',jd.get('pesquisa_atual')); j.progresso_pesquisa=jd.get('ciencia_investida',jd.get('progresso_pesquisa',0))
            j.ouro=jd.get('ouro',0); j.ciencia=jd.get('ciencia',0); j.fe=jd.get('fe',0)
            j.recursos_estrategicos={str(k):max(0,int(v)) for k,v in jd.get('recursos_estrategicos',{}).items()}
            j.capital_id=jd.get('capital_id')
            j.vitoria_sequencias=victory_paths.carregar(jd.get('vitoria_sequencias',{}))
            j.explorado={self._tupla_ponto(p) for p in jd.get('explorado',[])}
            j.visivel={self._tupla_ponto(p) for p in jd.get('visivel',[])}
            j.modificadores_temporarios=list(jd.get('modificadores_temporarios',[]))
            j.contatos_diplomaticos=set(jd.get('contatos_diplomaticos',[]))
            j.humor_relacoes={str(k):int(v) for k,v in jd.get('humor_relacoes',{}).items()}
            j.fronteiras_abertas=set(jd.get('fronteiras_abertas',[]))
            j.aliancas={u for u in jd.get('aliancas',[]) if isinstance(u,str)}
            j.ultimas_trocas={u:t for u,t in jd.get('ultimas_trocas',{}).items() if isinstance(u,str) and type(t) is int and 0<=t<=self.turno}
            j.ultimos_presentes={str(k):int(v) for k,v in jd.get('ultimos_presentes',{}).items()}
            j.guerras={str(k):int(v) for k,v in jd.get('guerras',{}).items()}
            j.treguas={str(k):int(v) for k,v in jd.get('treguas',{}).items()}
            j.rotas_comerciais=trade.carregar_rotas(jd.get('rotas_comerciais',[]),mundo=self.mundo)
            j.rotas_locais=trade.carregar_rotas(jd.get('rotas_locais',[]),local=True,mundo=self.mundo)
            self.jogadores.append(j)
            if j.tipo=='civilizacao' and not j.humano: self.controladores_ia[j.id]=ControladorIA(j.id)
            elif j.tipo=='barbaro': self.controladores_ia[j.id]=ControladorBarbaro(j.id); self.jogador_barbaro=j
        self.jogador_humano=next((j for j in self.jogadores if j.humano),self.jogadores[0])

        for cd in dados.get('cidades',[]):
            c=Cidade(cd['nome'],cd['x'],cd['y'],cd['dono_id'],cd.get('id'))
            c.construcoes=list(cd.get('construcoes',[])); c.producao_tipo=cd.get('producao_tipo'); c.producao_nome=cd.get('producao_nome')
            c.custo_producao_atual=cd.get('custo_producao_atual',0); c.producao_por_turno_inicio=cd.get('producao_por_turno_inicio',0)
            c.turnos_producao_total=cd.get('turnos_producao_total',0); c.turnos_producao_restantes=cd.get('turnos_producao_restantes',0)
            c.producao_investida=cd.get('producao_investida', economy.progresso_legado(c.custo_producao_atual,c.turnos_producao_total,c.turnos_producao_restantes,c.producao_por_turno_inicio)) if c.producao_nome else 0
            c.projetos_pausados={k:v for k,v in cd.get('projetos_pausados',{}).items() if isinstance(k,str) and type(v) is int and v>0}
            city_management.carregar(c,cd)
            legado=UNIDADES.get(c.producao_nome,{}).get('consome_populacao',0) if c.producao_tipo=='unidade' else 0
            c.producao_populacao_paga=int(cd.get('producao_populacao_paga',legado))
            c.populacao=cd.get('populacao',1); c.alimento=cd.get('alimento',0); c.producao=cd.get('producao',0)
            c.lealdade=cd.get('lealdade',0); c.felicidade=cd.get('felicidade',3); c.em_revolta=cd.get('em_revolta',c.felicidade<=-5); c.capital=cd.get('capital',False)
            urban.carregar(c,cd,legado='turnos_fome' not in cd and not self.resultado_partida)
            c.melhorias=[tuple(m) for m in cd.get('melhorias',[])]; c.raio_territorio=cd.get('raio_territorio',1)
            c.tiles_territorio={self._tupla_ponto(p) for p in cd.get('tiles_territorio',[])}
            c.limites_lealdade_atingidos=set(cd.get('limites_lealdade_atingidos',[])); c.modificadores_temporarios=list(cd.get('modificadores_temporarios',[]))
            c.dano_cerco=max(0,min(c.resistencia_max-1,int(cd.get('dano_cerco',0))))
            c.ultimo_ataque=int(cd.get('ultimo_ataque',-1)); c.ocupacao_ate=int(cd.get('ocupacao_ate',0))
            c.pressao_religiosa=religion.carregar_pressao(self,cd.get('pressao_religiosa',{}))
            culture.carregar(self,c,cd)
            self._adicionar_cidade(c,emitir_evento=False)

        unidades_por_id={}
        pendencias=[]
        for ud in dados.get('unidades',[]):
            dono=self.jogador_por_id(ud['dono_id'])
            tipo='Guerreiro Bárbaro' if dono.tipo=='barbaro' and ud['tipo']=='Guerreiro' else ud['tipo']
            u=barbaros.configurar_unidade(Unidade(tipo,ud['x'],ud['y'],ud['dono_id'],ud.get('id')),dono)
            u.movimento=float(ud.get('movimento',u.movimento_max)); u.fortificada=ud.get('fortificada',False)
            u.melhorias_construidas=ud.get('melhorias_construidas',0)
            u.vida=ud.get('vida',u.vida_max); u.experiencia=ud.get('experiencia',0); u.nivel=ud.get('nivel',1)
            u.modificadores_temporarios=list(ud.get('modificadores_temporarios',[]))
            u.origem_acampamento_id=ud.get('origem_acampamento_id')
            self._adicionar_unidade(u,emitir_evento=False); unidades_por_id[u.id]=u
            pendencias.append((u,ud))
        for u,ud in pendencias:
            tid=ud.get('embarcada_em_id')
            u.embarcada_em=unidades_por_id.get(tid) if tid else None
            u.carga=[unidades_por_id[x] for x in ud.get('carga_ids',[]) if x in unidades_por_id]
            if u.dono_id==self.jogador_humano.id:
                movement.carregar_rota(self.mundo,u,ud.get('rota',[]),ud.get('fortificar_ao_chegar',False))
                u.aguardando=bool(ud.get('aguardando',False)) and not u.rota and u.movimento<=0 and not u.esta_embarcada
                worker_automation.carregar(self.jogador_humano,u,ud.get('automatizada',False))

        for ad in dados.get('acampamentos_barbaros',[]):
            a=AcampamentoBarbaro(ad['x'],ad['y'],ad.get('dono_id',self.jogador_barbaro.id if self.jogador_barbaro else -1),ad.get('id'),
                                turno_agressividade=ad.get('turno_agressividade',DIFICULDADES.get(self.configuracao.get('dificuldade','Padrão'),{}).get('turno_agressividade_barbaros',20)),
                                max_guerreiros=ad.get('max_guerreiros',GUERREIROS_POR_ACAMPAMENTO.get(self.configuracao.get('densidade_barbaros','Médio'),3)))
            a.ativo=ad.get('ativo',True)
            if a.id: self.gerador_ids.observar(a.id)
            self.acampamentos_barbaros.append(a)

        city_states.normalizar(self)
        diplomacy.normalizar_aliancas(self)
        diplomatic_offers.carregar(self,dados)
        if self.resultado_partida is None:
            legadas={cd.get('id') for cd in dados.get('cidades',[]) if 'turnos_fome' not in cd}
            for c in self.cidades:
                if c.id in legadas:
                    c.felicidade=urban.felicidade(c,self.modificadores_cidade(c),self.turno)
                    c.em_revolta=c.felicidade<=-5
        self._sincronizar_capitais(); self.unidade_selecionada=None; self.cidade_modal=None; self.modal=None; self.menu_aberto=None
        diario.inicializar(self,dados); audio.registrar_eventos(self)
        advisors.inicializar(self,dados)
        self.ajuda_contexto=None
        self.processando_turno=False; self.status_processamento_turno=''; self._gerador_processamento_turno=None; self._mensagens_processamento_turno=[]
        self.offset_x=self.offset_y=0; self._atualizar_layout()
        self.atualizar_visibilidade_todos()
        self.verificar_primeiros_contatos()
        if self.resultado_partida is None and any('rotas_locais' not in jd for jd in dados.get('jogadores',[])):
            trade.sincronizar_locais(self)
        if self.jogador_humano.unidades:
            self.centralizar_camera(self.jogador_humano.unidades[0].x,self.jogador_humano.unidades[0].y)
        elif self.jogador_humano.cidades:
            self.centralizar_camera(self.jogador_humano.cidades[0].x,self.jogador_humano.cidades[0].y)
        if self.resultado_partida:
            self.modal='resultado'; victory_ui.abrir(self); audio.efeito('vitoria' if self.resultado_partida.get('vitoria') else 'derrota')
        else: self.selecionar_proxima_unidade(preservar_mensagem=True)
        self._ativ_cache_ate=0

    # ---------- layout ----------
    def _atualizar_layout(self):
        self.largura_tela, self.altura_tela = self.tela.get_size()
        self._ajustar_viewport_unidade()
        self.rect_menu_jogo = pygame.Rect(10, 1, 72, 26)
        self.rect_menu_ajuda = pygame.Rect(88, 1, 72, 26)
        self.rect_classificacao = pygame.Rect(166, 1, 124, 26)
        self.rect_atividades = pygame.Rect(296, 1, 164, 26)
        self.rect_proxima_unidade = pygame.Rect(466, 1, 158, 26)
        self.rect_novo = pygame.Rect(10, ALTURA_BARRA_MENU, 155, 30)
        self.rect_salvar = pygame.Rect(10, ALTURA_BARRA_MENU + 30, 155, 30)
        self.rect_carregar = pygame.Rect(10, ALTURA_BARRA_MENU + 60, 155, 30)
        self.rect_som = pygame.Rect(10, ALTURA_BARRA_MENU + 90, 155, 30)
        self.rect_sair = pygame.Rect(10, ALTURA_BARRA_MENU + 120, 155, 30)
        self.rect_guia = pygame.Rect(88, ALTURA_BARRA_MENU, 194, 30)
        self.rect_enciclopedia = self.rect_guia.move(0,30)
        self.rect_preferencias = self.rect_guia.move(0,60)
        self.rect_sobre = self.rect_guia.move(0,90)
        y = ALTURA_BARRA_MENU + ALTURA_BARRA_STATUS + 5
        botoes=(('proximo_turno',112),('status_geral',94),('politica',72),('tecnologia',88),
                ('religiao',76),('cultura',72),('economia',78),('diplomacia',88),('conselho',76),('militar',68))
        fator=min(1,max(0.35,(self.largura_tela-16-(len(botoes)-1)*6)/sum(w for _,w in botoes)))
        x=8
        for nome,w in botoes:
            largura=int(w*fator)
            setattr(self,'rect_'+nome,pygame.Rect(x,y,largura,32))
            x+=largura+6
        self.limitar_camera()

    def _ajustar_viewport_unidade(self):
        self.unit_geometria=unit_view.geometria(self.largura_tela,self.altura_tela,TOPO_MAPA,
                                               self.unidade_selecionada is not None)
        self.viewport=pygame.Rect(self.unit_geometria['mapa'])
        self.limitar_camera()

    def centralizar_camera(self, x, y):
        self.offset_x = x * TAMANHO_TILE + TAMANHO_TILE//2 - self.viewport.width // 2
        self.offset_y = y * TAMANHO_TILE + TAMANHO_TILE//2 - self.viewport.height // 2
        self.limitar_camera()

    def limitar_camera(self):
        if not hasattr(self, 'viewport'): return
        lw, lh = self.mundo.largura*TAMANHO_TILE, self.mundo.altura*TAMANHO_TILE
        self.offset_x = max(0, min(self.offset_x, max(0, lw-self.viewport.width)))
        self.offset_y = max(0, min(self.offset_y, max(0, lh-self.viewport.height)))

    def tile_para_tela(self, x, y):
        return x*TAMANHO_TILE-self.offset_x, TOPO_MAPA+y*TAMANHO_TILE-self.offset_y

    def tela_para_tile(self, pos):
        if not self.viewport.collidepoint(pos): return None
        x = int((pos[0]+self.offset_x)//TAMANHO_TILE)
        y = int((pos[1]-TOPO_MAPA+self.offset_y)//TAMANHO_TILE)
        return (x, y) if self.mundo.dentro(x, y) else None

    # ---------- visão / território ----------
    def revelar_area(self, cx, cy, raio, destino):
        for y in range(cy-raio, cy+raio+1):
            for x in range(cx-raio, cx+raio+1):
                p=self.mundo.normalizar(x,y)
                if p is not None:destino.add(p)

    def atualizar_visibilidade_jogador(self, jogador):
        jogador.visivel = set()
        for u in jogador.unidades:
            if not u.esta_embarcada:
                self.revelar_area(u.x, u.y,3 if u.tipo=='Batedor' else 2,jogador.visivel)
        for c in jogador.cidades:
            self.revelar_area(c.x, c.y, 3, jogador.visivel)
            jogador.visivel.update(self.territorio_cidade(c))
        jogador.explorado.update(jogador.visivel)

    def atualizar_visibilidade_todos(self):
        for j in self.jogadores:
            self.atualizar_visibilidade_jogador(j)

    def territorio_cidade(self, cidade):
        if not cidade.tiles_territorio:
            self._inicializar_territorio_cidade(cidade)
        return set(cidade.tiles_territorio)

    def cidade_dona_tile(self, x, y, dono_id=None):
        for c in self.cidades:
            if dono_id is not None and c.dono_id != dono_id: continue
            if (x, y) in self.territorio_cidade(c): return c
        return None

    # ---------- busca ----------
    def unidade_em(self, x, y, dono_id=None, incluir_embarcadas=False):
        for u in reversed(self.unidades):
            if u.esta_embarcada and not incluir_embarcadas:
                continue
            if u.x == x and u.y == y and (dono_id is None or u.dono_id == dono_id):
                return u
        return None

    def unidades_em(self, x, y, dono_id=None):
        return [u for u in self.unidades if not u.esta_embarcada and u.x == x and u.y == y and (dono_id is None or u.dono_id == dono_id)]

    def cidade_em(self, x, y):
        return next((c for c in self.cidades if c.x == x and c.y == y), None)

    def selecionar_unidade(self, unidade):
        for u in self.unidades: u.selecionada = False
        mudou_area=(self.unidade_selecionada is None) != (unidade is None)
        self.unidade_selecionada = unidade
        if mudou_area and hasattr(self,'unit_geometria'):
            self._ajustar_viewport_unidade()
            if unidade and unidade.y*TAMANHO_TILE-self.offset_y+TAMANHO_TILE>self.viewport.height:
                self.offset_y=unidade.y*TAMANHO_TILE+TAMANHO_TILE-self.viewport.height
                self.limitar_camera()
        if unidade:
            self.unidade_flash_ate=pygame.time.get_ticks()+320
            unidade.selecionada = True
            carga = f' | Carga {len(unidade.carga)}/{unidade.capacidade_transporte}' if unidade.capacidade_transporte else ''
            self.mensagem = f'{unidade.tipo} selecionado.{carga}'

    def selecionar_proxima_unidade(self,atual=None,preservar_mensagem=False,manual=False):
        mensagem=self.mensagem
        u=(movement.proxima_manual if manual else movement.proxima)(self.jogador_humano,atual)
        if manual and u is None:
            if not preservar_mensagem: self.mensagem='Nenhuma outra unidade aguardando ordens neste turno.'
            return None
        self.selecionar_unidade(u)
        if u: self.centralizar_camera(u.x,u.y)
        else: self.mensagem='Nenhuma unidade aguardando ordens neste turno.'
        if preservar_mensagem: self.mensagem=mensagem
        return u

    def apos_acao_unidade(self,anterior):
        if anterior is None or anterior.dono_id!=self.jogador_humano.id or self.modal: return
        if getattr(self,'_ativ_unidade_retorno',None)==anterior.id:
            self._ativ_unidade_retorno=None
            self._solicitar_atividades_auto()
            if self.modal: return
        atual=self.unidade_selecionada
        if atual is not None and atual is not anterior and movement.disponivel(atual): return
        if anterior not in self.jogador_humano.unidades or not movement.disponivel(anterior):
            self.selecionar_proxima_unidade(anterior,preservar_mensagem=True)

    def aguardar_unidade(self):
        u=self.unidade_selecionada
        if u and u.dono_id==self.jogador_humano.id and u.movimento>0 and u.aguardar():
            self.mensagem=f'{u.tipo}: aguardando até o próximo turno.'
            self.apos_acao_unidade(u)

    def fortificar_unidade_selecionada(self):
        u=self.unidade_selecionada
        if u and u.dono_id==self.jogador_humano.id and not u.esta_embarcada and u.movimento>0:
            u.fortificar()
            self.mensagem=f'{u.tipo} fortificado. Repouso completo recupera PV.'
            self.apos_acao_unidade(u)

    def alternar_trabalhador_automatico(self):
        u=self.unidade_selecionada
        ok,self.mensagem=worker_automation.alternar(self,self.jogador_humano,u)
        if ok:
            self.atualizar_visibilidade_jogador(self.jogador_humano)
            self.verificar_primeiros_contatos()
            if u not in self.jogador_humano.unidades or u.automatizada:
                self.apos_acao_unidade(u)

    def cancelar_rota_selecionada(self):
        u=self.unidade_selecionada
        if u and u.dono_id==self.jogador_humano.id and (u.rota or u.automatizada):
            u.automatizada=False
            u.cancelar_rota(); self.mensagem=f'{u.tipo}: ordens automáticas canceladas.'

    # ---------- capital / estradas ----------
    def definir_capital(self, jogador, cidade):
        if cidade is None or cidade.dono_id != jogador.id:
            return False
        jogador.capital_id=cidade.id
        self._sincronizar_capitais()
        return True

    def capital_jogador(self, jogador):
        if jogador.capital_id:
            cidade=self.cidade_por_id(jogador.capital_id)
            if cidade and cidade.dono_id == jogador.id:
                return cidade
        if jogador.cidades:
            jogador.capital_id=jogador.cidades[0].id
            self._sincronizar_capitais()
            return jogador.cidades[0]
        return None

    def _tiles_estrada_que_tocam_cidade(self, cidade):
        return {tile for tile in self.territorio_cidade(cidade) if self.mundo.tem_estrada(*tile)}

    def cidade_conectada_capital(self, cidade):
        jogador = self.jogador_por_id(cidade.dono_id)
        if not jogador:
            return False
        capital = self.capital_jogador(jogador)
        if not capital or cidade is capital:
            return False
        origem = self._tiles_estrada_que_tocam_cidade(cidade)
        alvo = self._tiles_estrada_que_tocam_cidade(capital)
        if not origem or not alvo:
            return False
        proibidos=trade.bloqueios(self,jogador)
        origem-=proibidos; alvo-=proibidos
        fila = list(origem); vistos = set(origem)
        while fila:
            atual = fila.pop(0)
            if atual in alvo:
                return True
            x, y = atual
            for prox in self.mundo.vizinhos(x,y):
                if prox in vistos or prox in proibidos or not self.mundo.tem_estrada(*prox):
                    continue
                vistos.add(prox); fila.append(prox)
        return False

    # ---------- economia / modificadores ----------
    def modificadores_entorno_cidade(self, cidade):
        return economy.modificadores_entorno_cidade(self, cidade)

    def modificadores_cidade(self, cidade):
        return economy.modificadores_cidade(self, cidade)

    def detalhamento_rendimentos_cidade(self, cidade):
        return economy.detalhamento_rendimentos_cidade(self, cidade)

    def rendimentos_cidade(self, cidade):
        return economy.rendimentos_cidade(self, cidade)

    def taxas_civilizacao(self, jogador):
        return economy.taxas_civilizacao(self, jogador)

    def totais_civilizacao(self, jogador):
        # Estoques acumulados. Produção não é tratada como estoque útil para a fila:
        # sua capacidade corrente é mostrada separadamente por taxas_civilizacao().
        return {
            'alimento': sum(c.alimento for c in jogador.cidades),
            'producao': sum(c.producao for c in jogador.cidades),
            'ouro': jogador.ouro,
            'ciencia': jogador.ciencia,
            'fe': jogador.fe,
            'lealdade': sum(c.lealdade for c in jogador.cidades),
            'felicidade': sum(c.felicidade for c in jogador.cidades),
        }

    def felicidade_media(self, jogador):
        if not jogador.cidades:
            return 0.0
        return sum(c.felicidade for c in jogador.cidades) / len(jogador.cidades)

    def _texto_valores_bonus(self, valores):
        nomes = {'alimento':'Alimento','producao':'Produção','ouro':'Ouro','ciencia':'Ciência','fe':'Fé','lealdade':'Lealdade','felicidade':'Felicidade'}
        partes = []
        for chave in ('alimento','producao','ouro','ciencia','fe','lealdade','felicidade'):
            v = valores.get(chave, 0)
            if v:
                partes.append(f'{nomes[chave]} {v:+g}/t')
        return ', '.join(partes) if partes else 'sem alteração numérica direta'

    def _descricao_modificador(self, mod):
        mapa = {
            'alimento_por_turno':'Alimento', 'producao_por_turno':'Produção',
            'ouro_por_turno':'Ouro', 'ciencia_por_turno':'Ciência',
            'fe_por_turno':'Fé', 'lealdade_por_turno':'Lealdade',
            'felicidade_por_turno':'Felicidade'
        }
        nome = mapa.get(mod.get('atributo'), mod.get('atributo','Bônus'))
        op = mod.get('operacao','somar'); valor = mod.get('valor',0)
        if op == 'percentual': return f'{nome} {valor:+g}%'
        if op == 'multiplicar': return f'{nome} ×{valor:g}'
        if op == 'subtrair': valor = -abs(valor)
        return f'{nome} {valor:+g}/t'

    def linhas_bonus_status(self, jogador):
        linhas = []
        civ = CIVILIZACOES.get(jogador.civilizacao, {})
        mods_civ = civ.get('modificadores', [])
        if mods_civ:
            linhas.append(f'Civilização {jogador.civilizacao}: ' + ', '.join(self._descricao_modificador(m) for m in mods_civ))
        else:
            linhas.append(f'Civilização {jogador.civilizacao}: sem bônus exclusivo cadastrado ainda.')
        if leaders.do_jogador(jogador):
            linhas.append(f'Líder {jogador.lider_nome}: {leaders.descricao(jogador)}.')
            linhas.extend(agendas.detalhes(jogador))
        for tec in sorted(jogador.tecnologias):
            mods = TECNOLOGIAS.get(tec, {}).get('modificadores', [])
            if mods: linhas.append(f'Tecnologia {tec}: ' + ', '.join(self._descricao_modificador(m) for m in mods))
        if jogador.tipo=='civilizacao':
            from data import GOVERNOS
            dados_governo=GOVERNOS.get(jogador.governo,{})
            linhas.append(f'Governo {jogador.governo}: {dados_governo.get("efeito", "—")}; {government.vagas(jogador)} vaga(s).')
        for pol in sorted(jogador.politicas):
            mods = POLITICAS.get(pol, {}).get('modificadores', [])
            if mods: linhas.append(f'Política {pol}: ' + ', '.join(self._descricao_modificador(m) for m in mods))
        for cidade in jogador.cidades:
            for construcao in cidade.construcoes:
                mods = CONSTRUCOES.get(construcao, {}).get('modificadores', [])
                if mods: linhas.append(f'{cidade.nome} — {construcao}: ' + ', '.join(self._descricao_modificador(m) for m in mods))
            _, efeitos = self.modificadores_entorno_cidade(cidade)
            for efeito in efeitos:
                linhas.append(f'{cidade.nome} — entorno: {efeito}.')
            _, detalhes = self.detalhamento_rendimentos_cidade(cidade)
            for rotulo, valores in detalhes:
                if rotulo.startswith('Base da cidade') or rotulo.startswith('Tile central'):
                    continue
                if any(valores.get(k,0) for k in valores):
                    linhas.append(f'{cidade.nome} — {rotulo}: {self._texto_valores_bonus(valores)}')
        return linhas

    # ---------- diplomacia / estabilidade urbana ----------
    def jogadores_diplomaticos(self):
        return [j for j in self.jogadores if j.tipo in ('civilizacao','cidade_estado') and not j.humano and not j.integrada_a]

    def _jogador_detectado_pelo_humano(self, outro):
        vis=self.jogador_humano.visivel
        if any((c.x,c.y) in vis for c in outro.cidades): return True
        if any((u.x,u.y) in vis for u in outro.unidades if not u.esta_embarcada): return True
        return False

    def verificar_primeiros_contatos(self):
        if not hasattr(self,'jogador_humano') or not self.jogador_humano:
            return
        for outro in self.jogadores_diplomaticos():
            if diplomacy.conhecidos(self.jogador_humano,outro):
                continue
            if not (self._jogador_detectado_pelo_humano(outro) or diplomacy.detectar(outro,self.jogador_humano)):
                continue
            if diplomacy.registrar(self,self.jogador_humano,outro):
                if outro.tipo=='cidade_estado':
                    texto=self.random.choice(SAUDACOES_CIDADES_ESTADO).format(nome=outro.nome)
                    titulo=f'Primeiro contato — Cidade-Estado de {outro.nome}'
                else:
                    dados=CIVILIZACOES.get(outro.civilizacao,{})
                    fala=dados.get('saudacao','Saudações. Nosso povo reconhece sua civilização.')
                    lider=outro.lider_nome or 'Líder desconhecido'
                    texto=f'{lider}, líder dos {outro.civilizacao}: “{fala}”'
                    titulo=f'Primeiro contato — {outro.civilizacao}'
                self.saudacoes_pendentes.append({'titulo':titulo,'texto':texto,'jogador_uid':outro.uid})
        self._abrir_proxima_saudacao()

    def _abrir_proxima_saudacao(self):
        if self.modal is None and self.saudacoes_pendentes:
            self.saudacao_atual=self.saudacoes_pendentes.pop(0)
            self.modal='saudacao'

    def jogador_por_uid(self,uid):
        return next((j for j in self.jogadores if j.uid==uid),None)

    def contatos_diplomacia_humano(self):
        saida=[]
        for uid in self.jogador_humano.contatos_diplomaticos:
            j=self.jogador_por_uid(uid)
            if j and j.tipo in ('civilizacao','cidade_estado') and not j.integrada_a:
                saida.append(j)
        return sorted(saida,key=lambda j:(j.tipo,j.civilizacao,j.nome))

    def _impérios_adjacentes_cidade(self,cidade):
        candidatos=[]
        for outro in self.jogadores:
            if outro.id==cidade.dono_id or outro.tipo!='civilizacao': continue
            toca=False
            for x,y in cidade.tiles_territorio:
                for nx,ny in self.mundo.vizinhos(x,y):
                    dona=self.cidade_dona_tile(nx,ny,outro.id)
                    if dona is not None:
                        toca=True; break
                if toca: break
            if toca: candidatos.append(outro)
        return candidatos

    def _redefinir_capital_se_preciso(self,jogador,cidade_removida):
        if jogador.capital_id != cidade_removida.id:
            return
        restantes=[c for c in jogador.cidades if c is not cidade_removida]
        jogador.capital_id=restantes[0].id if restantes else None

    def _transferir_cidade(self,cidade,novo_jogador,motivo='transferência'):
        antigo=siege.transferir_propriedade(self,cidade,novo_jogador)
        self.eventos.emitir(ON_CITY_SECESSION,self.turno,cidade_id=cidade.id,
                            antigo_dono=antigo.uid if antigo else None,novo_dono=novo_jogador.uid,motivo=motivo)

    def _criar_cidade_estado_da_cidade(self,cidade):
        jid=self._novo_id_jogador_numerico()
        cor=CORES_CIDADE_ESTADO[jid % len(CORES_CIDADE_ESTADO)]
        novo=Jogador(jid,cidade.nome,cor,cidade.nome,False,self.configuracao.get('dificuldade','Padrão'),
                     self.gerador_ids.novo('P'),tipo='cidade_estado',lider_nome=cidade.nome)
        self.jogadores.append(novo)
        self._transferir_cidade(cidade,novo,'independência por baixa Lealdade')
        novo.capital_id=cidade.id; self._sincronizar_capitais()
        return novo

    def verificar_estabilidade_cidade(self,cidade,notificar=False):
        # Felicidade é local. A cidade entra/sai de revolta conforme o valor corrente.
        estava=getattr(cidade,'em_revolta',False)
        cidade.em_revolta=cidade.felicidade<=-5
        if cidade.em_revolta and not estava:
            texto=f'{cidade.nome} entrou EM REVOLTA: Felicidade {cidade.felicidade}.'
            self.eventos.emitir(ON_CITY_REVOLT,self.turno,cidade_id=cidade.id,felicidade=cidade.felicidade)
            if notificar: self.adicionar_notificacao(texto,"cidade")
        elif estava and not cidade.em_revolta and notificar:
            self.adicionar_notificacao(f'{cidade.nome} saiu do estado de revolta.','cidade')

        dono=self.jogador_por_id(cidade.dono_id)
        if cidade.lealdade<=-5 and dono and dono.tipo=='civilizacao':
            vizinhos=self._impérios_adjacentes_cidade(cidade)
            if vizinhos and self.random.random()<0.5:
                destino=self.random.choice(vizinhos)
                antigo_nome=dono.civilizacao
                self._transferir_cidade(cidade,destino,'adesão por baixa Lealdade')
                texto=f'{cidade.nome} abandonou {antigo_nome} e aderiu aos {destino.civilizacao}.'
                self.verificar_primeiros_contatos()
            else:
                antigo_nome=dono.civilizacao
                estado=self._criar_cidade_estado_da_cidade(cidade)
                texto=f'{cidade.nome} abandonou {antigo_nome} e tornou-se uma Cidade-Estado independente.'
                # Se a cidade estiver visível, ela pode ser encontrada diplomaticamente imediatamente.
                self.verificar_primeiros_contatos()
            if notificar: self.adicionar_notificacao(texto,"cidade")
            return True
        return False

    # ---------- movimento / transporte ----------
    def pode_fundar_unidade(self,jogador,u):
        return bool(u and u in jogador.unidades and u.dono_id==jogador.id
                    and not u.esta_embarcada and u.tipo=='Colono' and u.movimento>0
                    and self.mundo.passavel(u.x,u.y)
                    and self.cidade_em(u.x,u.y) is None
                    and self.cidade_dona_tile(u.x,u.y) is None
                    and self.acampamento_em(u.x,u.y) is None
                    and all(o.dono_id==jogador.id for o in self.unidades_em(u.x,u.y)))

    def pode_fundar(self):
        return self.pode_fundar_unidade(self.jogador_humano,self.unidade_selecionada)

    def trabalhador_pode_melhorar(self):
        u=self.unidade_selecionada
        return bool(u and any(ok for tipo,tile,ok,_ in territory.opcoes(self,self.jogador_humano,u)
                              if tipo!='Estrada'))

    def trabalhador_pode_construir_estrada(self):
        u=self.unidade_selecionada
        return bool(u and territory.verificar(self,self.jogador_humano,u,'Estrada',(u.x,u.y))[0])

    def ordenar_movimento_unidade(self, unidade, destino):
        if unidade.movimento <= 0 or unidade.esta_embarcada:
            unidade.cancelar_rota(); return False
        origem=(unidade.x,unidade.y)
        bloqueados={(u.x,u.y) for u in self.unidades if u.dono_id!=unidade.dono_id and not u.esta_embarcada}
        bloqueados.update((c.x,c.y) for c in self.cidades if c.dono_id!=unidade.dono_id)
        bloqueados.update((a.x,a.y) for a in self.acampamentos_barbaros if a.ativo and a.dono_id!=unidade.dono_id)
        bloqueados.update(diplomacy.bloqueios_fronteira(self,self.jogador_por_id(unidade.dono_id),origem))
        bloqueados.discard(origem)
        if destino in bloqueados: return False
        if destino == origem:
            rota=[]
        elif (self.mundo.adjacentes(origem,destino)
              and self.mundo.dentro(*destino)
              and self.mundo.passavel_para(destino[0],destino[1],unidade.dominio)):
            # Movimento adjacente não precisa disparar Dijkstra pelo mapa inteiro.
            rota=[destino]
        else:
            rota = self.mundo.caminho(origem, destino, unidade.dominio, bloqueados=bloqueados)
        rota=diplomacy.limitar_rota(self,self.jogador_por_id(unidade.dono_id),origem,rota)
        if not rota and destino != origem: return False
        unidade.definir_rota(rota)
        unidade.mover_ate_esgotar(lambda origem, destino: self.mundo.custo_movimento(origem, destino, unidade.dominio))
        unidade.cancelar_rota()
        return True

    def ordenar_movimento(self, destino):
        u = self.unidade_selecionada
        if not u or u.dono_id != 0: return
        terreno_destino = self.mundo.terreno(*destino)
        if u.capacidade_transporte > 0 and u.carga and self.mundo.passavel(*destino):
            self.tentar_desembarcar(u, destino)
            return

        ok,self.mensagem=movement.ordenar(self,u,destino)
        if ok:
            self.atualizar_visibilidade_jogador(self.jogador_humano)
            self.verificar_primeiros_contatos()
        elif u.tipo=='Galé' and terreno_destino=='Água Profunda':
            self.mensagem='Galé só pode navegar em Água Rasa.'

    def mover_unidade_aleatoria(self, unidade):
        candidatos = []
        for nx,ny in self.mundo.vizinhos(unidade.x,unidade.y):
            if self.mundo.passavel_para(nx,ny,unidade.dominio): candidatos.append((nx,ny))
        if candidatos: self.ordenar_movimento_unidade(unidade, self.random.choice(candidatos))

    def _adjacentes_passaveis(self, x, y, dominio):
        return [p for p in self.mundo.vizinhos(x,y) if self.mundo.passavel_para(*p,dominio)]

    def tentar_embarcar(self, unidade, transportador):
        if unidade.movimento <= 0:
            self.mensagem = 'Movimento esgotado. Passe o turno antes de embarcar.'; return
        if not transportador.pode_embarcar(unidade):
            self.mensagem = 'Essa unidade naval não pode embarcar esta unidade ou está sem espaço.'; return

        candidatos = self._adjacentes_passaveis(transportador.x, transportador.y, unidade.dominio)
        melhores = []
        for destino in candidatos:
            rota = self.mundo.caminho((unidade.x, unidade.y), destino, unidade.dominio)
            if destino == (unidade.x, unidade.y): rota = []
            if rota or destino == (unidade.x, unidade.y):
                melhores.append((len(rota), destino))
        if not melhores:
            self.mensagem = 'Não há acesso terrestre ao ponto de embarque.'; return
        _, destino = min(melhores, key=lambda item: item[0])
        if destino != (unidade.x, unidade.y):
            self.ordenar_movimento_unidade(unidade, destino)
        if (unidade.x, unidade.y) == destino and self.mundo.adjacentes(unidade,transportador):
            if transportador.embarcar(unidade):
                self.selecionar_unidade(transportador)
                self.atualizar_visibilidade_jogador(self.jogador_humano)
                self.mensagem = f'{unidade.tipo} embarcou em {transportador.tipo}.'
                return
        self.mensagem = 'A unidade não conseguiu alcançar o ponto de embarque neste turno.'

    def tentar_desembarcar(self, transportador, destino_terra):
        if not transportador.carga:
            self.mensagem = 'O transporte não possui unidade embarcada.'; return
        if transportador.movimento <= 0:
            self.mensagem = 'Movimento esgotado. Passe o turno antes de desembarcar.'; return
        if not self.mundo.passavel(*destino_terra):
            self.mensagem = 'O desembarque exige um quadrado terrestre passável.'; return
        if self.unidade_em(*destino_terra) is not None:
            self.mensagem = 'O quadrado de desembarque está ocupado.'; return

        if destino_terra in diplomacy.bloqueios_fronteira(self,self.jogador_por_id(transportador.dono_id)):
            self.mensagem='Fronteiras fechadas: desembarque não autorizado.'; return
        cidade_destino=self.cidade_em(*destino_terra)
        if self.acampamento_em(*destino_terra) or (cidade_destino and cidade_destino.dono_id!=transportador.dono_id):
            self.mensagem='Desembarque bloqueado por cidade ou acampamento.'; return
        candidatos = self._adjacentes_passaveis(destino_terra[0], destino_terra[1], transportador.dominio)
        rotas = []
        for agua in candidatos:
            rota = self.mundo.caminho((transportador.x, transportador.y), agua, transportador.dominio)
            if agua == (transportador.x, transportador.y): rota = []
            if rota or agua == (transportador.x, transportador.y):
                rotas.append((len(rota), agua))
        if not rotas:
            self.mensagem = 'Não há Água Rasa acessível junto ao ponto de desembarque.'; return
        _, agua_alvo = min(rotas, key=lambda item:item[0])
        if agua_alvo != (transportador.x, transportador.y):
            self.ordenar_movimento_unidade(transportador, agua_alvo)
        if (transportador.x, transportador.y) != agua_alvo:
            self.mensagem = 'A embarcação não alcançou a costa neste turno.'; return

        unidade = transportador.carga[0]
        transportador.desembarcar(unidade, *destino_terra)
        transportador.cancelar_rota()
        transportador.movimento = 0
        self.selecionar_unidade(unidade)
        self.atualizar_visibilidade_jogador(self.jogador_humano)
        self.mensagem = f'{unidade.tipo} desembarcou. A embarcação encerrou o movimento do turno.'

    def mover_para_cidade_fortificar(self, cidade):
        u = self.unidade_selecionada
        if not u or u.dono_id != 0: return
        if cidade.dono_id != 0:
            _,self.mensagem=siege.executar(self,u,cidade); return
        if u.dominio != 'terra':
            self.mensagem = 'Unidades navais não podem entrar em uma cidade terrestre.'; return
        _,self.mensagem=movement.ordenar(self,u,(cidade.x,cidade.y),fortificar=True)
        self.atualizar_visibilidade_jogador(self.jogador_humano)
        self.verificar_primeiros_contatos()

    # ---------- cidades / produção ----------
    def fundar_cidade(self):
        if self.pode_fundar():
            self.modal='nome_cidade'; self.campo_nome=nomes_cidade(self.jogador_humano.civilizacao,self.cidades)[0]

    def confirmar_fundacao(self):
        nome=self.campo_nome.strip(); u=self.unidade_selecionada
        if not nome or not self.pode_fundar_unidade(self.jogador_humano,u): return
        c=Cidade(nome,u.x,u.y,u.dono_id); self._adicionar_cidade(c); self._remover_unidade(u)
        self.modal=None; self.atualizar_visibilidade_todos(); self.verificar_primeiros_contatos(); self.mensagem=f'Cidade {nome} fundada.'; audio.efeito('cidade')
        trade.sincronizar_locais(self,[self.jogador_humano])
        if len(self.jogador_humano.cidades)==1:
            self.mensagem+=' Escolha uma pesquisa e uma produção no painel Atividades.'
            self._solicitar_atividades_auto()

    def fundar_cidade_cpu(self,jogador,unidade):
        if not self.pode_fundar_unidade(jogador,unidade): return False
        nome=nomes_cidade(jogador.civilizacao,self.cidades,1)[0]
        self._adicionar_cidade(Cidade(nome,unidade.x,unidade.y,jogador.id,self.gerador_ids.novo('C')))
        self._remover_unidade(unidade)
        self.atualizar_visibilidade_jogador(jogador)
        trade.sincronizar_locais(self,[jogador])
        return True

    def construir_melhoria(self,tipo):
        u=self.unidade_selecionada
        if u is None: return
        ok,self.mensagem=territory.executar(self,self.jogador_humano,u,tipo,(u.x,u.y))
        if ok: u.automatizada=False

    def construir_estrada(self):
        self.construir_melhoria('Estrada')

    def _tiles_adjacentes(self,c):
        return self.mundo.vizinhos(c.x,c.y)

    def cidade_tem_agua_rasa_adjacente(self,c):
        return any(self.mundo.passavel_mar_raso(x,y) for x,y in self._tiles_adjacentes(c))

    # Compatibilidade com IA/código anterior.
    def cidade_tem_agua_adjacente(self,c):
        return self.cidade_tem_agua_rasa_adjacente(c)

    def _spawn(self,c,tipo):
        dom=UNIDADES[tipo]['dominio']
        bloqueios=diplomacy.bloqueios_fronteira(self,self.jogador_por_id(c.dono_id))
        for x,y in self._tiles_adjacentes(c):
            if (x,y) in bloqueios: continue
            if self.unidade_em(x,y) is None and self.cidade_em(x,y) is None and self.acampamento_em(x,y) is None and self.mundo.passavel_para(x,y,dom): return x,y
        if dom=='terra' and self.unidade_em(c.x,c.y) is None: return c.x,c.y
        return None

    def iniciar_producao(self,categoria,nome):
        c=self.cidade_modal
        if not c or c.dono_id!=0: return
        if nome=='Galé' and not self.cidade_tem_agua_rasa_adjacente(c):
            self.mensagem='Galé exige Água Rasa adjacente à cidade.'; return
        taxa=self.rendimentos_cidade(c)['producao']
        ok,motivo=c.iniciar_producao(categoria,nome,self.jogador_humano,taxa,self)
        if ok:
            c.fila_suspensa=False
            if categoria=='construcao' and (categoria,nome) in c.fila_producao:
                c.fila_producao.remove((categoria,nome))
            self.mensagem=f'{c.nome} iniciou {nome}. Custo: {c.custo_producao_atual}; produção atual: {taxa}/turno.'
        else:
            self.mensagem=motivo

    def adicionar_notificacao(self,texto,tipo='geral'):
        return diario.avisar(self,texto,tipo)

    def adicionar_notificacao_combate(self,texto,atacante,defensor):
        diario.avisar(self,texto,'combate',atacante=atacante,defensor=defensor)

    def _solicitar_atividades_auto(self):
        self._ativ_auto_pendente=self.ativ_auto and bool(activities.listar(self))
        self._abrir_atividades_auto()

    def _abrir_atividades_auto(self):
        if self.modal is not None or self.processando_turno or self.resultado_partida: return
        if getattr(self,'_ativ_auto_suspenso_turno',None)==self.turno:
            self._ativ_auto_pendente=False
            return
        aviso=getattr(self,'_aviso_pesquisa',None)
        if aviso:
            self._aviso_pesquisa=None
            activities_ui.abrir(self,'avisos')
            self.ativ_detalhe=aviso
            aviso['lido']=True
            return
        if getattr(self,'_conselho_auto_pendente',False):
            self._conselho_auto_pendente=False
            resumo=advisors.resumo_turno(self)
            if resumo:
                advisors_ui.abrir(self,resumo[0][1],automatico=True)
                return
        if self._ativ_auto_pendente:
            self._ativ_auto_pendente=False
            if self.ativ_auto and activities.listar(self): activities_ui.abrir(self)

    def _processar_cidade_turno(self, jogador, c, notificar=False):
        """Processa uma única cidade e devolve as mensagens geradas."""
        mensagens=[]
        r=self.rendimentos_cidade(c)
        # Ouro, Ciência e Fé são globais; Felicidade e Lealdade são locais da cidade.
        jogador.adicionar_recursos_globais(ouro=r.get('ouro',0), ciencia=r.get('ciencia',0), fe=r.get('fe',0))
        locais={
            'alimento':r.get('alimento',0), 'producao':0,
            'lealdade':r.get('lealdade',0),
            'ouro':0, 'ciencia':0, 'fe':0,
        }
        pop_anterior=c.populacao
        c.felicidade=r['felicidade']
        cresceu, _=c.adicionar_recursos(**locais,permitir_crescimento=not c.ocupada(self.turno) and c.felicidade>=0)
        c.felicidade=urban.felicidade(c,self.modificadores_cidade(c),self.turno)
        if c.populacao<pop_anterior:
            texto=f'{c.nome} perdeu população por escassez de alimentos.'
            mensagens.append(texto)
            if notificar: self.adicionar_notificacao(texto,"cidade")
        elif c.turnos_fome==1 and notificar:
            self.adicionar_notificacao(f'{c.nome}: reservas esgotadas. Déficit alimentar pode reduzir a população.','cidade')
        if cresceu:
            mensagens.append(f'{c.nome} cresceu para {c.populacao}')
            self.eventos.emitir(ON_CITY_GROWTH,self.turno,cidade_id=c.id,populacao_anterior=pop_anterior,populacao=c.populacao)
            if notificar: self.adicionar_notificacao(f'{c.nome} cresceu para População {c.populacao}.','cidade')
        # Revolta e secessão são avaliadas antes da produção do turno.
        secedeu=self.verificar_estabilidade_cidade(c,notificar=notificar)
        if secedeu or c.dono_id != jogador.id:
            return mensagens

        if c.em_revolta or c.ocupada(self.turno):
            return mensagens
        taxa_producao=self.rendimentos_cidade(c)['producao']
        escolha=city_management.proximo(self,jogador,c,taxa_producao)
        if escolha and notificar:
            self.adicionar_notificacao(f'{c.nome}: {escolha[0]} iniciou {escolha[1]}.','cidade')
        spawn = self._spawn(c,c.producao_nome) if c.producao_tipo=='unidade' else None
        antes = c.producao_investida
        resultado=c.avancar_producao(taxa_producao, pode_concluir=c.producao_tipo!='unidade' or spawn is not None, jogador=jogador)
        if resultado:
            categoria,nome=resultado
            if categoria=='unidade':
                self._adicionar_unidade(Unidade(nome,*spawn,jogador.id,self.gerador_ids.novo('U')))
                importancia=UNIDADES.get(nome,{}).get('descricao') or 'Está pronta para receber ordens e ampliar suas opções no mapa.'
                texto=f'PRODUÇÃO PRONTA — {c.nome} concluiu {nome}. {importancia}'
            else:
                self.eventos.emitir(ON_BUILDING_COMPLETED,self.turno,cidade_id=c.id,construcao=nome,dono_id=jogador.id)
                importancia=CONSTRUCOES.get(nome,{}).get('descricao') or 'A nova estrutura passa a contribuir para o desenvolvimento da cidade.'
                texto=f'PRODUÇÃO PRONTA — {c.nome} concluiu {nome}. {importancia}'
            c.felicidade=urban.felicidade(c,self.modificadores_cidade(c),self.turno)
            self.verificar_estabilidade_cidade(c,notificar=notificar)
            mensagens.append(texto)
            if notificar:
                audio.efeito('producao')
                sufixo='' if not c.fila_suspensa and (c.fila_producao or c.governador) else ' Escolha a próxima produção em Atividades.'
                self.adicionar_notificacao(texto+sufixo,'cidade')
        elif c.producao_nome and antes < c.custo_producao_atual <= c.producao_investida and c.producao_tipo=='unidade':
            texto=f'{c.nome}: {c.producao_nome} pronta, aguardando espaço, população ou recursos estratégicos suficientes.'
            mensagens.append(texto)
            if notificar: self.adicionar_notificacao(texto,"cidade")
        return mensagens

    def iterar_cidades_jogador(self,jogador,notificar=False,processadas=None):
        """Itera cidade a cidade para o Turn Manager poder devolver a UI entre elas."""
        cidades=list(jogador.cidades)
        total=len(cidades)
        for indice,c in enumerate(cidades,1):
            if c.dono_id != jogador.id or (processadas is not None and c.id in processadas):
                continue
            if processadas is not None:
                processadas.add(c.id)
            mensagens=self._processar_cidade_turno(jogador,c,notificar=notificar)
            yield indice,total,c,mensagens

    def processar_cidades_jogador(self,jogador,notificar=False):
        # API síncrona mantida para testes/código auxiliar.
        mensagens=[]
        for _,_,_,novas in self.iterar_cidades_jogador(jogador,notificar=notificar):
            mensagens.extend(novas)
        return mensagens

    def _avancar_efeitos_temporarios(self):
        for jogador in self.jogadores:
            jogador.avancar_modificadores_temporarios()
        for cidade in self.cidades:
            cidade.avancar_modificadores_temporarios()
        for unidade in self.unidades:
            unidade.avancar_modificadores_temporarios()

    def proximo_turno(self):
        """Inicia o processamento incremental do próximo turno.

        A função retorna imediatamente. O trabalho real é consumido por
        ``processar_turno_incremental`` dentro do loop principal do Pygame.
        """
        if self.processando_turno or self.resultado_partida is not None:
            return
        if self.modal is not None:
            return
        audio.efeito('turno')
        self.processando_turno=True
        self.menu_aberto=None
        self.status_processamento_turno='Encerrando seu turno...'
        self._mensagens_processamento_turno=[]
        self._gerador_processamento_turno=self._sequencia_proximo_turno()
        self.mensagem='Outras civilizações estão jogando agora... Aguarde.'

    def _rotulo_jogador_processamento(self, jogador):
        if jogador.tipo == 'barbaro':
            return 'Bárbaros'
        if jogador.tipo == 'cidade_estado':
            if jogador.cidades:
                return 'Cidade-Estado ' + jogador.cidades[0].nome
            return jogador.nome
        return jogador.civilizacao

    def _sequencia_proximo_turno(self):
        return turn_manager.sequencia_proximo_turno(self)

    def _finalizar_processamento_turno(self):
        self.processando_turno=False
        self._gerador_processamento_turno=None
        mensagens=self._mensagens_processamento_turno
        self._mensagens_processamento_turno=[]
        self.status_processamento_turno=''
        self.mensagem='; '.join(mensagens[:3]) if mensagens else f'Turno {self.turno} — {self.calendario.texto}.'
        if self.resultado_partida:
            self.modal='resultado'; victory_ui.abrir(self)
            self.mensagem='Partida encerrada.'
            audio.efeito('vitoria' if self.resultado_partida.get('vitoria') else 'derrota')
            return
        self.selecionar_proxima_unidade(preservar_mensagem=True)
        advisors.preparar_turno(self)
        audio.musica(audio.tema_era(self.jogador_humano.era))
        nova=getattr(self,'_nova_era_pendente',None)
        if nova:
            self._nova_era_pendente=None; era_ui.abrir(self,nova['era'],nova.get('tecnologia'))
        elif self.modal is None:
            self._abrir_proxima_saudacao()
        self._solicitar_atividades_auto()
        qtd=len(activities.listar(self))
        if qtd: self.mensagem+=f' | Atividades: {qtd} pendência(s).'
        self._ativ_cache_ate=0

    def processar_turno_incremental(self):
        """Consome uma pequena quantidade de trabalho por frame.

        O orçamento é deliberadamente curto. Não há ``sleep``: se o trabalho é
        simples, várias etapas cabem no mesmo frame; se uma etapa fica cara, o
        controle volta à renderização logo depois dela.
        """
        if not self.processando_turno or self._gerador_processamento_turno is None:
            return
        inicio=time.perf_counter()
        etapas=0
        limite_segundos=max(0.001,float(self.orcamento_processamento_ms)/1000.0)
        while self.processando_turno and etapas < self.max_etapas_processamento_por_frame:
            if etapas > 0 and time.perf_counter()-inicio >= limite_segundos:
                break
            try:
                next(self._gerador_processamento_turno)
                etapas += 1
            except StopIteration:
                self._finalizar_processamento_turno()
                break
            except Exception as exc:
                self.processando_turno=False
                self._gerador_processamento_turno=None
                self.status_processamento_turno=''
                self.mensagem=f'Erro durante processamento do turno: {exc}'
                raise

    # ---------- interface ----------
    def botao(self,rect,texto,ativo=True,cor=None):
        cor=cor or ((77,83,92) if ativo else (58,61,66))
        pygame.draw.rect(self.tela,cor,rect,border_radius=4); pygame.draw.rect(self.tela,(28,30,33),rect,1,border_radius=4)
        surf=self.fonte_pequena.render(texto,True,(245,245,245) if ativo else (135,135,135)); self.tela.blit(surf,surf.get_rect(center=rect.center))

    def quebrar_texto(self, texto, fonte, largura_max):
        return quebrar_texto(texto, fonte, largura_max)

    def desenhar_texto_quebrado(self, texto, fonte, cor, x, y, largura_max, entrelinha=3, limite_y=None):
        # Desenha texto com wrap e devolve a próxima coordenada Y.
        altura=fonte.get_linesize()
        for linha in self.quebrar_texto(texto, fonte, largura_max):
            if limite_y is not None and y + altura > limite_y:
                return y
            self.tela.blit(fonte.render(linha, True, cor), (x, y))
            y += altura + entrelinha
        return y

    def desenhar_interface(self):
        # Linha 1: menu.
        pygame.draw.rect(self.tela,(30,33,38),(0,0,self.largura_tela,ALTURA_BARRA_MENU))
        for rect,txt in ((self.rect_menu_jogo,'Jogo'),(self.rect_menu_ajuda,'Ajuda'),(self.rect_classificacao,'Classificação')):
            surf=self.fonte_pequena.render(txt,True,(235,235,235)); self.tela.blit(surf,surf.get_rect(center=rect.center))

        if not self.processando_turno and self.resultado_partida is None:
            agora=pygame.time.get_ticks()
            if agora>=getattr(self,'_ativ_cache_ate',0):
                self._ativ_cache_qtd=len(activities.listar(self))
                self._ativ_cache_ate=agora+350
            qtd=self._ativ_cache_qtd
            avisos=diario.nao_lidos(self)
            rotulo=f'Ativ. {qtd} | Avisos {avisos}'
            self.botao(self.rect_atividades,rotulo,True,(94,77,48) if qtd or avisos else None)
        else: self.botao(self.rect_atividades,'Atividades',False)
        livre=not self.processando_turno and self.resultado_partida is None
        livres=sum(movement.disponivel(u) and u is not self.unidade_selecionada for u in self.jogador_humano.unidades)
        outra=movement.proxima_manual(self.jogador_humano,self.unidade_selecionada)
        self.botao(self.rect_proxima_unidade,f'Próxima (Tab) · {livres}',livre and outra is not None)
        legenda='! Ordens   > Rota   F Defesa   Z Espera   - Sem mov.'
        if self.largura_tela >= 1000:
            surf=self.fonte_pequena.render(legenda,True,(195,205,215))
            if 635+surf.get_width()<self.largura_tela:
                self.tela.blit(surf,(635,7))

        # Linha 2: apenas informações gerais; atributos da unidade na ficha inferior.
        pygame.draw.rect(self.tela,(39,43,49),(0,ALTURA_BARRA_MENU,self.largura_tela,ALTURA_BARRA_STATUS))
        status=self.jogador_humano.civilizacao
        # Civilização e calendário usam a largura real do texto.
        fonte_barra = self.fonte_negrito
        surf_status = fonte_barra.render(status,True,(230,230,230))
        self.tela.blit(surf_status,(10,ALTURA_BARRA_MENU+7))
        tempo=f'T{self.turno} | {self.calendario.texto}'
        surf_tempo = fonte_barra.render(tempo,True,(245,225,180))
        x_tempo=10 + surf_status.get_width() + 20
        self.tela.blit(surf_tempo,(x_tempo,ALTURA_BARRA_MENU+7))
        estoque=self.totais_civilizacao(self.jogador_humano)
        taxa=self.taxas_civilizacao(self.jogador_humano)
        # Regra visual: número principal = estoque; (+X) = ganho por turno. Produção é capacidade/turno.
        felicidade_media=self.felicidade_media(self.jogador_humano)
        inicio_minimo_recursos = x_tempo + surf_tempo.get_width() + 16
        largura_disponivel = self.largura_tela - inicio_minimo_recursos - 10
        if not visual.barra_recursos(self,inicio_minimo_recursos,ALTURA_BARRA_MENU+5,
                                     largura_disponivel,estoque,taxa,felicidade_media):
            recursos=(
                f'{ICONES_RECURSOS["alimento"]} Alimento total {estoque["alimento"]} ({taxa["alimento"]:+d}) | '
                f'{ICONES_RECURSOS["producao"]} Produção total +{taxa["producao"]}/t | '
                f'{ICONES_RECURSOS["ouro"]} Ouro {estoque["ouro"]} ({taxa["ouro"]:+d}) | '
                f'{ICONES_RECURSOS["ciencia"]} Ciência {estoque["ciencia"]} (+{taxa["ciencia"]}) | '
                f'{ICONES_RECURSOS["fe"]} Fé {estoque["fe"]} (+{taxa["fe"]}) | '
                f'{ICONES_RECURSOS["lealdade"]} Lealdade total {estoque["lealdade"]} (+{taxa["lealdade"]}) | '
                f'{ICONES_RECURSOS["felicidade"]} Felicidade média {felicidade_media:.1f}'
            )
            # Recursos tentam 15 px e diminuem apenas até 11 px. A posição inicial
            # considera o fim real do bloco Turno/Ano, portanto os blocos nunca se sobrepõem.
            inicio_minimo_recursos = x_tempo + surf_tempo.get_width() + 24
            largura_disponivel = max(80, self.largura_tela - inicio_minimo_recursos - 10)
            fonte_recursos = self.fontes_status_recursos[-1]
            for candidata in self.fontes_status_recursos:
                if candidata.size(recursos)[0] <= largura_disponivel:
                    fonte_recursos = candidata
                    break
            self.fonte_status_recursos = fonte_recursos
            surf=fonte_recursos.render(recursos,True,(220,235,220))
            # Se nem 11 px couber, encosta à direita sem invadir turno/ano; a parte
            # excedente fica recortada apenas em janelas excepcionalmente estreitas.
            x_recursos=max(inicio_minimo_recursos,self.largura_tela-surf.get_width()-10)
            self.tela.blit(surf,(x_recursos,ALTURA_BARRA_MENU+6))

        # Linha 3: ferramentas. Durante o processamento incremental do turno,
        # os controles permanecem visíveis, mas ficam desabilitados.
        pygame.draw.rect(self.tela,(48,53,60),(0,ALTURA_BARRA_MENU+ALTURA_BARRA_STATUS,self.largura_tela,ALTURA_BARRA_FERRAMENTAS))
        controles_ativos=not self.processando_turno and self.resultado_partida is None
        self.botao(self.rect_proximo_turno,'Próximo Turno' if self.rect_proximo_turno.width>=94 else 'Turno',controles_ativos,(57,102,69) if controles_ativos else None)
        panel_ui.botao(self,self.rect_status_geral,'Status Geral' if self.rect_status_geral.width>=84 else 'Status',controles_ativos,True,'status')
        temas={'Política':'politica','Tecnologia':'status','Religião':'religiao','Cultura':'cultura',
               'Economia':'economia','Diplomacia':'diplomacia','Conselho':'status','Militar':'militar'}
        for rect,txt in ((self.rect_politica,'Política'),(self.rect_tecnologia,'Tecnologia'),(self.rect_religiao,'Religião'),(self.rect_cultura,'Cultura'),(self.rect_economia,'Economia'),(self.rect_diplomacia,'Diplomacia'),(self.rect_conselho,'Conselho'),(self.rect_militar,'Militar')):
            rotulo=txt if self.fonte_pequena.size(txt)[0]<=rect.width-4 else {'Tecnologia':'Tecnol.','Diplomacia':'Diplom.','Religião':'Relig.','Economia':'Econ.'}.get(txt,txt)
            if txt=='Diplomacia' and diplomatic_offers.pendentes(self):
                n=len(diplomatic_offers.pendentes(self))
                rotulo=f'Diplom. ({n})' if self.fonte_pequena.size(f'Diplom. ({n})')[0]<=rect.width-4 else 'Diplom.*'
            panel_ui.botao(self,rect,rotulo,controles_ativos and (txt in ('Diplomacia','Conselho','Militar') or bool(self.jogador_humano.cidades)),False,temas[txt])
        unit_ui.desenhar(self)

        if self.menu_aberto=='Jogo' and not self.processando_turno:
            pygame.draw.rect(self.tela,(49,53,60),(10,ALTURA_BARRA_MENU,155,150)); self._item_menu(self.rect_novo,'Novo'); self._item_menu(self.rect_salvar,'Salvar'); self._item_menu(self.rect_carregar,'Carregar'); self._item_menu(self.rect_som,'Preferências (F3)'); self._item_menu(self.rect_sair,'Sair')
        elif self.menu_aberto=='Ajuda':
            pygame.draw.rect(self.tela,(49,53,60),(self.rect_guia.x,self.rect_guia.y,self.rect_guia.width,120))
            for r,rotulo in ((self.rect_guia,'Guia de jogo (F1)'),(self.rect_enciclopedia,'Enciclopédia (F2)'),(self.rect_preferencias,'Preferências (F3)'),(self.rect_sobre,'Sobre')):self._item_menu(r,rotulo)

    def _item_menu(self,r,t):
        self.tela.blit(self.fonte_pequena.render(t,True,(235,235,235)),(r.x+10,r.y+7))

    # ---------- desenho do mapa ----------
    # ---------- desenho de rios / estradas ----------
    def desenhar_infraestrutura(self):
        j = self.jogador_humano
        cor_rio = (66, 205, 255)
        cor_rio_borda = (18, 70, 125)
        cor_estrada = (145, 112, 72)
        cor_ponte = (70, 55, 40)

        def ponto_vertice(v):
            # Vértices da grade ficam exatamente nos cantos/bordas dos tiles.
            return (
                int(v[0] * TAMANHO_TILE - self.offset_x),
                int(TOPO_MAPA + v[1] * TAMANHO_TILE - self.offset_y),
            )

        def linha_rio(p1, p2, visivel, largura_borda=7, largura_nucleo=4):
            if visivel:
                borda, nucleo = cor_rio_borda, cor_rio
            else:
                borda = tuple(max(8, int(v*.40)) for v in cor_rio_borda)
                nucleo = tuple(max(12, int(v*.42)) for v in cor_rio)
            # Borda estreita + núcleo claro: suficientemente visível sem parecer um canal enorme.
            pygame.draw.line(self.tela, borda, p1, p2, largura_borda)
            pygame.draw.line(self.tela, nucleo, p1, p2, largura_nucleo)
            pygame.draw.circle(self.tela, nucleo, (int(p1[0]), int(p1[1])), max(2, largura_nucleo//2))
            pygame.draw.circle(self.tela, nucleo, (int(p2[0]), int(p2[1])), max(2, largura_nucleo//2))

        # Agora self.mundo.rios contém ARESTAS DA GRADE, e não ligações centro-centro.
        # Isso coloca o curso exatamente ENTRE os tiles e garante continuidade em curvas.
        limite=self.viewport.inflate(12,12)
        for a, b in self.mundo.rios:
            p1,p2=ponto_vertice(a),ponto_vertice(b)
            if not limite.clipline(p1,p2):continue
            tiles_adjacentes = self.mundo._tiles_ao_lado_aresta_grade(a, b)
            if tiles_adjacentes and not any(t in j.explorado for t in tiles_adjacentes):
                continue
            vis = any(t in j.visivel for t in tiles_adjacentes) if tiles_adjacentes else True
            linha_rio(p1, p2, vis)

        # O deságue não recebe um traço extra sobre a costa. O último segmento
        # terrestre termina no vértice litorâneo, deixando o encontro com o mar limpo.

        # Estradas continuam dentro dos tiles e ligam centros de tiles adjacentes.
        desenhadas = set()
        for x, y in self.mundo.estradas:
            if (x, y) not in j.explorado:
                continue
            sx, sy = self.tile_para_tela(x, y)
            # A margem preserva segmentos que começam no tile vizinho.
            if not self.viewport.inflate(TAMANHO_TILE*3,TAMANHO_TILE*3).colliderect((sx,sy,TAMANHO_TILE,TAMANHO_TILE)):continue
            centro = (sx + TAMANHO_TILE // 2, sy + TAMANHO_TILE // 2)
            for viz in self.mundo.vizinhos(x,y):
                if viz not in j.explorado or viz not in self.mundo.estradas:
                    continue
                aresta = tuple(sorted(((x, y), viz)))
                if aresta in desenhadas:
                    continue
                desenhadas.add(aresta)
                vis = (x, y) in j.visivel or viz in j.visivel
                cor = cor_estrada if vis else tuple(int(v * .45) for v in cor_estrada)
                if abs(viz[0]-x)>1:
                    borda=0 if x==0 else self.mundo.largura*TAMANHO_TILE
                    destino=(borda-self.offset_x,centro[1])
                    outro_x=0 if viz[0]==0 else self.mundo.largura*TAMANHO_TILE
                    outro=(outro_x-self.offset_x,centro[1])
                    pygame.draw.line(self.tela,cor,centro,destino,3)
                    pygame.draw.line(self.tela,cor,outro,(outro[0]+(TAMANHO_TILE//2 if viz[0]==0 else -TAMANHO_TILE//2),outro[1]),3)
                    continue
                vsx, vsy = self.tile_para_tela(*viz); destino=(vsx+TAMANHO_TILE//2,vsy+TAMANHO_TILE//2)
                pygame.draw.line(self.tela, cor, centro, destino, 3)
                # Ponte automática quando uma estrada cruza exatamente uma borda com rio.
                if self.mundo.tem_rio_entre((x, y), viz):
                    mx = (centro[0] + destino[0]) // 2
                    my = (centro[1] + destino[1]) // 2
                    dx = viz[0] - x
                    dy = viz[1] - y
                    if dx != 0 and dy == 0:
                        pygame.draw.line(self.tela, cor_ponte, (mx-3, my-5), (mx-3, my+5), 2)
                        pygame.draw.line(self.tela, cor_ponte, (mx+3, my-5), (mx+3, my+5), 2)
                    elif dy != 0 and dx == 0:
                        pygame.draw.line(self.tela, cor_ponte, (mx-5, my-3), (mx+5, my-3), 2)
                        pygame.draw.line(self.tela, cor_ponte, (mx-5, my+3), (mx+5, my+3), 2)

    def desenhar_mapa(self):
        j=self.jogador_humano
        self.tela.set_clip(self.viewport); pygame.draw.rect(self.tela,(4,4,6),self.viewport)
        x0=max(0,self.offset_x//TAMANHO_TILE); y0=max(0,self.offset_y//TAMANHO_TILE)
        x1=min(self.mundo.largura,(self.offset_x+self.viewport.width)//TAMANHO_TILE+2)
        y1=min(self.mundo.altura,(self.offset_y+self.viewport.height)//TAMANHO_TILE+2)
        territorios={}
        for c in self.cidades:
            for tile in self.territorio_cidade(c): territorios[tile]=c.dono_id
        for y in range(y0,y1):
            for x in range(x0,x1):
                sx,sy=self.tile_para_tela(x,y); r=pygame.Rect(sx,sy,TAMANHO_TILE,TAMANHO_TILE)
                if (x,y) not in j.explorado:
                    pygame.draw.rect(self.tela,(3,3,5),r); continue
                terreno=self.mundo.terreno(x,y)
                visivel=(x,y) in j.visivel
                cor=CORES_TERRENO[terreno]
                if not visivel: cor=tuple(max(18,int(c*.36)) for c in cor)
                tem_arte=self.assets.desenhar(self.tela,'terreno',terreno,(sx,sy),TAMANHO_TILE,escuro=not visivel)
                if not tem_arte:
                    pygame.draw.rect(self.tela,cor,r)
                pygame.draw.rect(self.tela,COR_GRADE,r,1)
                map_ui.detalhe_terreno(self,terreno,r,visivel)
                if self.mundo.floresta_em(x,y): map_ui.floresta(self,r,visivel)
                if visivel:
                    if not tem_arte:
                        simbolo_terreno=ICONES_TERRENO.get(terreno,'')
                        if simbolo_terreno:
                            ts=self.fonte_icone.render(simbolo_terreno,True,tuple(max(25,int(v*.62)) for v in cor))
                            self.tela.blit(ts,ts.get_rect(center=r.center))
                    variante=self.mundo.variante_em(x,y)
                    if variante and variante.get('recurso_estrategico'):
                        req=RECURSOS_ESTRATEGICOS[variante['recurso_estrategico']]['tecnologia']
                        if req not in j.tecnologias: variante=None
                    if variante and variante.get('icone'):
                        especial=bool(variante.get('recurso_estrategico'))
                        if especial:
                            pygame.draw.circle(self.tela,(248,218,112),(sx+TAMANHO_TILE-10,sy+10),10)
                            pygame.draw.circle(self.tela,(64,48,26),(sx+TAMANHO_TILE-10,sy+10),10,2)
                        if not self.assets.desenhar(self.tela,'variante',variante.get('nome'),(sx+TAMANHO_TILE-17,sy+1),16):
                            vs=self.fonte_icone.render(variante['icone'],True,(45,31,18) if especial else (30,30,30))
                            self.tela.blit(vs,(sx+TAMANHO_TILE-vs.get_width()-2,sy+1))
                    mel=self.mundo.melhoria_em(x,y)
                    if mel:
                        if not self.assets.desenhar(self.tela,'melhoria',mel,(sx+1,sy+TAMANHO_TILE-19),18):
                            mi=MELHORIAS.get(mel,{}).get('icone','•')
                            ms=self.fonte_icone.render(mi,True,(35,25,15)); self.tela.blit(ms,(sx+2,sy+TAMANHO_TILE-ms.get_height()+2))
        map_ui.fronteiras(self,territorios)
        self.desenhar_infraestrutura()
        trade_map_ui.desenhar(self,TAMANHO_TILE)
        religion_map_ui.desenhar_fluxos(self,TAMANHO_TILE)
        efeito=getattr(self,'efeito_batalha',None)
        if efeito:
            restante=efeito['ate']-pygame.time.get_ticks()
            if restante<=0:self.efeito_batalha=None
            else:
                sx,sy=self.tile_para_tela(efeito['x'],efeito['y']); centro=(sx+TAMANHO_TILE//2,sy+TAMANHO_TILE//2)
                map_ui.impacto(self,centro,restante,efeito.get('distancia',False))
        unit_ui.desenhar_trajetorias(self,TAMANHO_TILE)
        self.desenhar_acampamentos_barbaros(); self.desenhar_cidades(); self.desenhar_unidades()
        culture_ui.desenhar_mapa(self,TAMANHO_TILE)
        if getattr(self,'mapa_religiao',False):
            legenda=self.fonte_pequena.render('Religião · setas: pressão passiva | aro dourado: cidade sagrada | R: ocultar',True,(245,233,219))
            pos=(self.viewport.x+8,self.viewport.y+8)
            pygame.draw.rect(self.tela,(35,30,43),(*pos,legenda.get_width()+12,legenda.get_height()+8),border_radius=4)
            self.tela.blit(legenda,(pos[0]+6,pos[1]+4))
        self.tela.set_clip(None)
        map_ui.desenhar_minimapa(self)
        map_ui.tooltip(self)

    def desenhar_acampamentos_barbaros(self):
        vis=self.jogador_humano.visivel
        for a in self.acampamentos_barbaros:
            if not a.ativo or (a.x,a.y) not in vis: continue
            sx,sy=self.tile_para_tela(a.x,a.y)
            r=pygame.Rect(sx+7,sy+7,TAMANHO_TILE-14,TAMANHO_TILE-14)
            pygame.draw.rect(self.tela,COR_BARBAROS,r,border_radius=3)
            pygame.draw.rect(self.tela,(230,190,150),r,2,border_radius=3)
            if not self.assets.desenhar(self.tela,'cidade','Acampamento',r.center,25,centralizado=True):
                t=self.fonte_mini.render('B!',True,(255,235,205))
                self.tela.blit(t,t.get_rect(center=r.center))

    def desenhar_cidades(self):
        vis=self.jogador_humano.visivel
        for c in self.cidades:
            if (c.x,c.y) not in vis: continue
            dono=self.jogador_por_id(c.dono_id); sx,sy=self.tile_para_tela(c.x,c.y)
            pygame.draw.rect(self.tela,dono.cor,(sx+5,sy+5,TAMANHO_TILE-10,TAMANHO_TILE-10),border_radius=4)
            centro=(sx+TAMANHO_TILE//2,sy+TAMANHO_TILE//2)
            pygame.draw.rect(self.tela,(225,219,192),(sx+5,sy+5,TAMANHO_TILE-10,TAMANHO_TILE-10),1,border_radius=4)
            sprite=city_art.sprite(city_view.miniatura(c,dono),32)
            self.tela.blit(sprite,sprite.get_rect(center=centro))
            estado = ' [REVOLTA]' if c.em_revolta else ''
            if c.ocupada(self.turno): estado+=' [OCUPADA]'
            if c.resistencia<c.resistencia_max:
                estado+=f' {c.resistencia}/{c.resistencia_max}'
                pygame.draw.rect(self.tela,(48,28,25),(sx+3,sy+1,TAMANHO_TILE-6,4))
                pygame.draw.rect(self.tela,(225,174,80),(sx+3,sy+1,max(1,int((TAMANHO_TILE-6)*c.resistencia/c.resistencia_max)),4))
            nome=self.fonte_pequena.render(f'{c.nome} ({c.populacao}){estado}',True,(255,255,255))
            fundo=pygame.Rect(sx-2,sy-18,nome.get_width()+12,18)
            pygame.draw.rect(self.tela,(36,40,46),fundo,border_radius=3)
            pygame.draw.rect(self.tela,dono.cor,fundo,2,border_radius=3)
            self.tela.blit(nome,(fundo.x+6,fundo.y+1))
            religion_map_ui.desenhar_cidade(self,c,sx,sy)

    def desenhar_unidades(self):
        vis=self.jogador_humano.visivel
        cidades_visiveis={(c.x,c.y) for c in self.cidades if (c.x,c.y) in vis}
        for u in unit_view.sprites_visiveis(self.unidades,vis,self.unidade_selecionada):
            dono=self.jogador_por_id(u.dono_id); sx,sy=self.tile_para_tela(u.x,u.y)
            sobre_cidade=(u.x,u.y) in cidades_visiveis
            centro=(sx+25,sy+9) if sobre_cidade else (sx+17,sy+17)
            raio=9 if sobre_cidade else 13
            pygame.draw.circle(self.tela,dono.cor,centro,raio)
            pygame.draw.circle(self.tela,(245,245,245),centro,raio,2)
            if u is self.unidade_selecionada: pygame.draw.rect(self.tela,(255,235,70),(sx+1,sy+1,TAMANHO_TILE-2,TAMANHO_TILE-2),3)
            if not self.assets.desenhar(self.tela,'unidade',u.tipo,centro,17 if sobre_cidade else 25,centralizado=True):
                fonte=self.fonte_mini if sobre_cidade else self.fonte_marcador_unidade
                t=fonte.render(u.marcador,True,(255,255,255)); self.tela.blit(t,t.get_rect(center=centro))
            if u.vida < u.vida_max:
                barra=pygame.Rect(sx+3,sy+TAMANHO_TILE-5,TAMANHO_TILE-6,4)
                pygame.draw.rect(self.tela,(45,25,25),barra)
                fracao=max(0,min(1,u.vida/max(1,u.vida_max)))
                cor=(82,205,105) if fracao>0.5 else (236,180,65) if fracao>0.25 else (230,75,65)
                pygame.draw.rect(self.tela,cor,(barra.x,barra.y,int(barra.width*fracao),barra.height))
            if u.dono_id==self.jogador_humano.id:
                unit_ui.desenhar_indicador(self,u,sx,sy)
            elif u.fortificada: self.tela.blit(self.fonte_mini.render('DF',True,(255,245,160)),(sx+1,sy+1))
            if u.capacidade_transporte and u.carga:
                self.tela.blit(self.fonte_mini.render(f'+{len(u.carga)}',True,(255,245,160)),(sx+1,sy+TAMANHO_TILE-11))

    def desenhar_barras_rolagem(self):
        lw,lh=self.mundo.largura*TAMANHO_TILE,self.mundo.altura*TAMANHO_TILE
        if lw>self.viewport.width:
            trilho=pygame.Rect(self.unit_geometria['horizontal']); pygame.draw.rect(self.tela,(45,45,45),trilho); tam=min(trilho.width,max(30,int(trilho.width*self.viewport.width/lw))); maxo=lw-self.viewport.width; x=int(self.offset_x/maxo*(trilho.width-tam)) if maxo else 0; pygame.draw.rect(self.tela,(135,135,135),(x,trilho.y+2,tam,10),border_radius=3)
        if lh>self.viewport.height:
            trilho=pygame.Rect(self.unit_geometria['vertical']); pygame.draw.rect(self.tela,(45,45,45),trilho); tam=min(trilho.height,max(30,int(trilho.height*self.viewport.height/lh))); maxo=lh-self.viewport.height; y=trilho.y+(int(self.offset_y/maxo*(trilho.height-tam)) if maxo else 0); pygame.draw.rect(self.tela,(135,135,135),(trilho.x+2,y,10,tam),border_radius=3)

    # ---------- modais ----------
    def abrir_cidade(self,cidade):
        if cidade.dono_id!=0:
            self.mensagem=f'{cidade.nome} | Resistência {cidade.resistencia}/{cidade.resistencia_max} | {self.jogador_por_id(cidade.dono_id).civilizacao}'; return
        self.selecionar_unidade(None); self.cidade_modal=cidade; self.modal='cidade'; self.menu_aberto=None
        city_production_ui.abrir(self)

    def desenhar_modal_nome(self):
        w=min(510,self.largura_tela-30); h=min(360,self.altura_tela-30)
        caixa=pygame.Rect((self.largura_tela-w)//2,(self.altura_tela-h)//2,w,h)
        pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        self.tela.blit(self.fonte_grande.render('Fundar Cidade',True,(245,245,245)),(caixa.x+20,caixa.y+12))
        self.tela.blit(self.fonte_pequena.render('Escolha uma sugestão ou digite seu próprio nome.',True,(220,220,220)),(caixa.x+20,caixa.y+48))
        self.rect_campo_nome=pygame.Rect(caixa.x+20,caixa.y+70,w-125,36)
        pygame.draw.rect(self.tela,(235,235,235),self.rect_campo_nome)
        self.tela.blit(self.fonte.render(self.campo_nome+'|',True,(30,30,30)),(self.rect_campo_nome.x+8,self.rect_campo_nome.y+8))
        self.rect_limpar_nome=pygame.Rect(caixa.right-98,caixa.y+70,78,36); self.botao(self.rect_limpar_nome,'Limpar')
        self.rect_sugestoes_nome=[]
        for i,nome in enumerate(nomes_cidade(self.jogador_humano.civilizacao,self.cidades)):
            bw=(w-48)//2; yy=caixa.y+120+(i//2)*36
            if yy+30>caixa.bottom-55: break
            rect=pygame.Rect(caixa.x+20+(i%2)*(bw+8),yy,bw,30)
            self.botao(rect,nome,True,(57,102,69) if nome==self.campo_nome else None)
            self.rect_sugestoes_nome.append((rect,nome))
        self.rect_confirmar_nome=pygame.Rect(caixa.centerx-100,caixa.bottom-45,95,32)
        self.rect_cancelar_nome=pygame.Rect(caixa.centerx+5,caixa.bottom-45,95,32)
        self.botao(self.rect_confirmar_nome,'Fundar',bool(self.campo_nome.strip()),(57,102,69)); self.botao(self.rect_cancelar_nome,'Cancelar')

    def desenhar_modal_cidade(self):
        c=self.cidade_modal
        largura=min(940,self.largura_tela-30)
        altura=min(650,self.altura_tela-30)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(48,52,59),caixa,border_radius=10)
        self.rect_fechar_cidade=pygame.Rect(caixa.right-45,caixa.y+15,30,30); self.botao(self.rect_fechar_cidade,'X')

        self.rect_administracao_cidade=pygame.Rect(caixa.right-210,caixa.y+15,155,30)
        self.botao(self.rect_administracao_cidade,'Administração')
        self.rect_fila_cidade=pygame.Rect(caixa.right-365,caixa.y+15,145,30)
        self.botao(self.rect_fila_cidade,f'Fila ({len(c.fila_producao)}) / Gov.')
        titulo_cidade = f'{c.nome}' + (' — Capital' if c.capital else '') + f' — {self.jogador_humano.civilizacao}'
        self.desenhar_texto_quebrado(titulo_cidade,self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+18,caixa.width-395,2,caixa.y+54)
        r, detalhes=self.detalhamento_rendimentos_cidade(c)
        limite=c.limite_proxima_populacao(); alvo_cultura=culture.proximo(self,c)

        estado=' | EM REVOLTA' if c.em_revolta else ''
        if c.ocupada(self.turno): estado+=f' | Ocupação: {c.ocupacao_ate-self.turno}t'
        estado+=f' | Resistência {c.resistencia}/{c.resistencia_max}'
        resumo=f'População: {c.populacao} | próximo alimento: {limite} | território: raio {c.raio_territorio}{estado}'
        self.desenhar_texto_quebrado(resumo,self.fonte_pequena,(220,220,220),caixa.x+25,caixa.y+58,caixa.width-50,1,caixa.y+84)

        recursos_cidade = [
            ('alimento', c.alimento, r['alimento'], 'local'), ('producao', None, r['producao'], 'local'),
            ('ouro', self.jogador_humano.ouro, r['ouro'], 'global'), ('ciencia', self.jogador_humano.ciencia, r['ciencia'], 'global'),
            ('fe', self.jogador_humano.fe, r['fe'], 'global'), ('lealdade', c.lealdade, r['lealdade'], 'local'),
            ('felicidade', c.felicidade, r['felicidade'], 'local'), ('cultura',c.cultura_reserva,culture.taxa(self,c),'local'),
        ]
        colw=max(1,(caixa.width-50)//4)
        nomes_recursos={'alimento':'Alimento','producao':'Produção','ouro':'Ouro',
                        'ciencia':'Ciência','fe':'Fé','lealdade':'Lealdade','felicidade':'Felicidade','cultura':'Cultura'}
        for i,(chave,estoque,ganho,escopo) in enumerate(recursos_cidade):
            rotulo=nomes_recursos[chave]
            if chave=='producao':
                txt=f'{rotulo}: {ganho:+d}/t'
            elif chave=='felicidade': txt=f'{rotulo}: {estoque} (prev. {ganho})'
            else:
                txt=f'{rotulo}: {estoque}' + (f' ({ganho:+d}/t)' if ganho or escopo=='global' else '')
            px=caixa.x+25+(i%4)*colw; py=caixa.y+88+(i//4)*24
            desloc=19 if colw>=60 and self.assets.desenhar(self.tela,'recurso',chave,(px,py),16) else 0
            self.desenhar_texto_quebrado(txt,self.fonte_pequena,(225,225,225),px+desloc,py,max(1,colw-8-desloc),0,py+22)

        yinfo=caixa.y+140
        leal_txt=(f'Expansão cultural: {str(c.cultura_reserva)+"/"+str(culture.custo(c,alvo_cultura)) if alvo_cultura else "sem tiles disponíveis"} | '
                  f'Alimento: {r["alimento_bruto"]} bruto − {r["consumo_alimento"]} consumo | Melhorias ativas: {r["melhorias_ativas"]} | Administração: felicidade e crescimento.')
        yinfo=self.desenhar_texto_quebrado(leal_txt,self.fonte_pequena,(205,190,225),caixa.x+25,yinfo,caixa.width-50,1,caixa.y+190)
        _, efeitos = self.modificadores_entorno_cidade(c)
        entorno='Entorno: '+(', '.join(efeitos) if efeitos else 'sem bônus/multas gerais')
        if religion.predominante(c):
            uid=religion.predominante(c)
            entorno+=f' | {religion.nome_religiao(self,uid)} ({c.pressao_religiosa[uid]}/100)'
        yinfo=self.desenhar_texto_quebrado(entorno,self.fonte_pequena,(190,210,230),caixa.x+25,yinfo,caixa.width-50,1,caixa.y+205)
        if c.producao_nome:
            eta=economy.estimar_turnos(c.custo_producao_atual,c.producao_investida,r['producao'])
            estado_prod='em revolta' if c.em_revolta else ('aguardando espaço/população/insumos' if eta==0 else ('paralisada' if eta is None else f'~{eta} turno(s)'))
            prod=f'Produção: {c.producao_nome} | {c.producao_investida}/{c.custo_producao_atual} | {estado_prod}'
        else: prod='Produção atual: nenhuma'
        yinfo=self.desenhar_texto_quebrado(prod,self.fonte_pequena,(220,220,220),caixa.x+25,yinfo,caixa.width-50,1,caixa.y+225)

        x=caixa.x+25; y=max(caixa.y+225,yinfo+8)
        city_production_ui.desenhar(self,c,caixa,x,y,r['producao'])

        dx=caixa.x+min(525,caixa.width//2+45); largura_dir=caixa.right-dx-25
        self.rect_vista_cidade=pygame.Rect(dx,y,max(1,min(190,largura_dir)),28)
        self.botao(self.rect_vista_cidade,'Visão urbana')
        y+=34
        self.tela.blit(self.fonte_negrito.render('Construções existentes',True,(240,240,240)),(dx,y)); yy2=y+28
        for nome in c.construcoes or ['Nenhuma']:
            yy2=self.desenhar_texto_quebrado(f'• {nome}',self.fonte,(220,220,220),dx,yy2,largura_dir,1,caixa.bottom-35)
        yy2+=6
        if yy2 < caixa.bottom-70:
            self.tela.blit(self.fonte_negrito.render('O que gera bônus nesta cidade',True,(240,240,240)),(dx,yy2)); yy2+=25
        for rotulo, valores in detalhes:
            if yy2 > caixa.bottom-105: break
            partes=[]; nomes_rec={'alimento':'Alimento','producao':'Produção','ouro':'Ouro','ciencia':'Ciência','fe':'Fé','lealdade':'Lealdade'}
            for rec in ('alimento','producao','ouro','ciencia','fe','lealdade'):
                v=valores.get(rec,0)
                if v: partes.append(f'{nomes_rec[rec]} {v:+d}')
            linha=f'• {rotulo}' + (f'  [{"  ".join(partes)}]' if partes else '')
            cor=(215,225,210) if 'ATIVO' in rotulo or 'Base' in rotulo or 'central' in rotulo else (180,180,180)
            yy2=self.desenhar_texto_quebrado(linha,self.fonte_pequena,cor,dx,yy2,largura_dir,1,caixa.bottom-95)
        yy2+=4
        if yy2 < caixa.bottom-60:
            self.tela.blit(self.fonte_negrito.render('Recursos ainda não explorados',True,(240,240,240)),(dx,yy2)); yy2+=23
            pendentes=0
            for tx,ty in sorted(self.territorio_cidade(c)):
                var=strategic_resources.variante_conhecida(self.mundo,self.jogador_humano,tx,ty)
                if not var: continue
                mel=self.mundo.melhoria_em(tx,ty); ativo=mel in var.get('melhorias_ativadoras',[])
                if ativo: continue
                necessaria=', '.join(var.get('melhorias_ativadoras',[])) or 'tecnologia futura'
                linha=f'• {var["nome"]} ({tx},{ty}) — requer {necessaria}'
                novo_y=self.desenhar_texto_quebrado(linha,self.fonte_pequena,(180,180,180),dx,yy2,largura_dir,1,caixa.bottom-25)
                if novo_y==yy2: break
                yy2=novo_y; pendentes+=1
            if not pendentes and yy2 < caixa.bottom-25:
                self.tela.blit(self.fonte_pequena.render('• Nenhum.',True,(170,170,170)),(dx,yy2))

    def cidade_da_melhoria(self, x, y):
        for cidade in self.cidades:
            for _, mx, my in cidade.melhorias:
                if (mx, my) == (x, y):
                    return cidade
        return None

    def abrir_ajuda_unidade(self, unidade):
        self.ajuda_contexto = {'tipo': 'unidade', 'unidade': unidade}
        self.modal = 'ajuda'
        self.menu_aberto = None

    def abrir_ajuda_tile(self, x, y):
        self.ajuda_contexto = {'tipo': 'tile', 'x': x, 'y': y}
        self.modal = 'ajuda'
        self.menu_aberto = None

    def desenhar_modal_ajuda(self):
        ctx = self.ajuda_contexto or {}
        largura=min(700,self.largura_tela-40); altura=min(500,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        pygame.draw.rect(self.tela,self.jogador_humano.cor,caixa,2,border_radius=10)
        self.rect_fechar_ajuda=pygame.Rect(caixa.right-45,caixa.y+15,30,30); self.botao(self.rect_fechar_ajuda,'X')
        largura_texto=caixa.width-56

        if ctx.get('tipo') == 'unidade':
            u=ctx.get('unidade')
            if u not in self.unidades:
                self.modal=None; return
            dono=self.jogador_por_id(u.dono_id)
            titulo=f'{u.tipo}'
            self.desenhar_texto_quebrado(titulo,self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+22,caixa.width-85,1,caixa.y+65)
            linhas=[
                f'Civilização: {dono.civilizacao if dono else "Desconhecida"}',
                f'Jogador: {dono.nome if dono else u.dono_id}',
                f'Domínio: {u.dominio}', f'Movimento: {u.movimento}/{u.movimento_max}',
                f'ID: {u.id}', f'Estado: {"Fortificada / defesa" if u.fortificada else "Ativa"}', f'Posição: ({u.x}, {u.y})',
                f'Combate-base: Força {u.forca} | Defesa {u.defesa} | Vida {u.vida}/{u.vida_max} | Alcance {u.alcance}',
                f'Classe: {u.classe} | Nível {u.nivel} | Experiência {u.experiencia}',
            ]
            if u.tipo=='Trabalhador': linhas.append(f'Obras restantes: {u.melhorias_restantes}')
            if u.capacidade_transporte:
                linhas.append(f'Capacidade de transporte: {len(u.carga)}/{u.capacidade_transporte}')
                if u.carga: linhas.append('Carga: '+', '.join(c.tipo for c in u.carga))
            yy=caixa.y+78
            for linha in linhas:
                yy=self.desenhar_texto_quebrado(linha,self.fonte,(225,225,225),caixa.x+28,yy,largura_texto,2,caixa.bottom-70)
            dados=UNIDADES.get(u.tipo,{})
            tags=', '.join(dados.get('tags',[])) or 'nenhuma'
            rodape=(f'Custo-base: {dados.get("custo_producao",0)} de Produção | Era: {dados.get("era","-")} | '
                    f'Manutenção: {dados.get("manutencao_ouro",0)} Ouro/t | Tags: {tags}')
            self.desenhar_texto_quebrado(rodape,self.fonte_pequena,(190,205,220),caixa.x+28,caixa.bottom-62,largura_texto,1,caixa.bottom-15)
            return

        x,y=ctx.get('x'),ctx.get('y'); terreno=self.mundo.terreno(x,y)
        variante=self.mundo.variante_em(x,y); melhoria=self.mundo.melhoria_em(x,y)
        if variante and variante.get('recurso_estrategico'):
            req=RECURSOS_ESTRATEGICOS[variante['recurso_estrategico']]['tecnologia']
            if req not in self.jogador_humano.tecnologias: variante=None
        camp=self.acampamento_em(x,y)
        titulo=(f'Acampamento Bárbaro — ({x}, {y})' if camp else f'{terreno} — ({x}, {y})')
        self.desenhar_texto_quebrado(titulo,self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+22,caixa.width-85,1,caixa.y+65)
        base=self.mundo.rendimentos_base_tile(x,y)
        nomes={'alimento':'Alimento','producao':'Produção','ouro':'Ouro','ciencia':'Ciência','fe':'Fé'}
        partes=[f'{nomes.get(k,k)} {v:+d}' for k,v in base.items() if v]
        linhas=[f'Rendimento natural do tile: {" | ".join(partes) if partes else "nenhum"}']
        if camp:
            guerreiros=self.guerreiros_do_acampamento(camp)
            estado='AGRESSIVO' if camp.agressivo_no_turno(self.turno) else 'territorial / dormente'
            linhas.insert(0,f'Acampamento Bárbaro ativo. ID: {camp.id}.')
            linhas.insert(1,f'Guerreiros vinculados: {len(guerreiros)} / limite inicial {camp.max_guerreiros}.')
            linhas.insert(2,f'Estado atual: {estado}. Agressividade externa a partir do turno {camp.turno_agressividade}.')
            linhas.insert(3,'Antes da ativação, os Guerreiros permanecem próximos ao acampamento; depois passam a procurar civilizações.')
        if self.mundo.tile_adjacente_rio(x,y):
            bacia=self.mundo.bacia_do_tile(x,y)
            linhas.append(f'Rio: este tile é adjacente a um rio da Bacia {bacia if bacia is not None else "não identificada"} e pode receber efeitos ribeirinhos.')
        if self.mundo.tem_estrada(x,y):
            linhas.append('Estrada: infraestrutura comercial — movimento terrestre custa 50% neste tile.')
            linhas.append('Estradas contínuas até a Capital dão +1 Ouro e +1 Lealdade por turno à cidade conectada.')
        if variante:
            ativadores=', '.join(variante.get('melhorias_ativadoras',[])) or 'nenhuma melhoria'; ativo=melhoria in variante.get('melhorias_ativadoras',[])
            linhas.append(f'Recurso: {variante["nome"]}')
            linhas.append(f'Ativação: requer {ativadores} — {"ATIVO" if ativo else "INATIVO"}')
            mods=variante.get('modificadores',{})
            if mods: linhas.append('Bônus potencial: '+', '.join(f'{nomes.get(k,k)} {v:+d}' for k,v in mods.items()))
        else: linhas.append('Recurso especial: nenhum')
        if melhoria:
            cidade=self.cidade_da_melhoria(x,y); dono=self.jogador_por_id(cidade.dono_id) if cidade else None
            linhas.append(f'Melhoria: {melhoria}')
            linhas.append(f'Pertence à cidade: {cidade.nome if cidade else "não identificada"}')
            if dono: linhas.append(f'Civilização proprietária: {dono.civilizacao}')
            bonus,_=strategic_resources.filtrar_bonus(self.mundo,self.jogador_humano,x,y,melhoria,self.mundo.bonus_melhoria_tile(x,y)); ativos=[f'{nomes.get(k,k)} {v:+d}' for k,v in bonus.items() if v]
            linhas.append('Bônus efetivo da melhoria: '+(', '.join(ativos) if ativos else 'nenhum'))
        else:
            dona=self.cidade_dona_tile(x,y); linhas.append(f'Território: {dona.nome if dona else "não controlado"}')
        yy=caixa.y+78
        for linha in linhas:
            novo=self.desenhar_texto_quebrado(linha,self.fonte,(225,225,225),caixa.x+28,yy,largura_texto,2,caixa.bottom-25)
            if novo==yy: break
            yy=novo

    def desenhar_modal_status_geral(self):
        dashboard_ui.desenhar(self,'status')

    def desenhar_modal_saudacao(self):
        largura=min(680,self.largura_tela-40); altura=min(300,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        pygame.draw.rect(self.tela,(170,145,85),caixa,2,border_radius=10)
        dados=self.saudacao_atual or {'titulo':'Primeiro contato','texto':''}
        self.desenhar_texto_quebrado(dados.get('titulo','Primeiro contato'),self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+24,caixa.width-80,2,caixa.y+72)
        outro=self.jogador_por_uid(dados.get('jogador_uid'))
        x=caixa.x+25
        if outro and caixa.width>=460 and caixa.height>=270:
            img=leader_art.retrato(outro.civilizacao,outro.lider_nome or outro.nome,outro.lider_genero,(100,125))
            self.tela.blit(img,(x,caixa.y+78)); x+=115
        self.desenhar_texto_quebrado(dados.get('texto',''),self.fonte,(225,225,225),x,caixa.y+86,caixa.right-x-25,4,caixa.bottom-70)
        self.rect_fechar_saudacao=pygame.Rect(caixa.centerx-60,caixa.bottom-50,120,32); self.botao(self.rect_fechar_saudacao,'Continuar',True,(57,102,69))

    def desenhar_modal_diplomacia(self):
        diplomacy_ui.desenhar(self)

    def desenhar_modal_generico(self,titulo,linhas):
        largura=min(600,self.largura_tela-40); altura=min(360,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        self.desenhar_texto_quebrado(titulo,self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+25,caixa.width-50,1,caixa.y+70)
        y=caixa.y+78
        for l in linhas:
            y=self.desenhar_texto_quebrado(l,self.fonte,(220,220,220),caixa.x+25,y,caixa.width-50,3,caixa.bottom-60)
        self.rect_fechar_generico=pygame.Rect(caixa.centerx-50,caixa.bottom-48,100,32); self.botao(self.rect_fechar_generico,'Fechar')

    def tratar_click_mapa(self, pos, botao, duplo=False):
        tile = self.tela_para_tile(pos)
        if not tile:
            return
        x, y = tile
        if (x, y) not in self.jogador_humano.visivel:
            # Destinos explorados são permitidos, sem atacar entidades fora da visão.
            if botao==3 and (x,y) in self.jogador_humano.explorado:
                u=self.unidade_selecionada
                if u and u.dono_id==self.jogador_humano.id:
                    if u.capacidade_transporte and u.carga and self.mundo.passavel(x,y):
                        self.mensagem='Desembarque exige destino visível.'; return
                    _,self.mensagem=movement.ordenar(self,u,(x,y))
                    self.atualizar_visibilidade_jogador(self.jogador_humano)
                    self.verificar_primeiros_contatos()
                    return
            self.mensagem = 'Esse quadrado não está visível.'
            return

        cidade = self.cidade_em(x, y)
        unidades_todas = self.unidades_em(x, y)
        unidades_humanas = [u for u in unidades_todas if u.dono_id == self.jogador_humano.id]
        unidade = unidades_todas[-1] if unidades_todas else None

        if botao == 1 and duplo:
            if cidade is not None:
                self.abrir_cidade(cidade)
                return
            if self.acampamento_em(x,y) is not None:
                self.abrir_ajuda_tile(x,y)
                return
            if unidade is not None:
                self.abrir_ajuda_unidade(unidade)
                return
            self.abrir_ajuda_tile(x, y)
            return

        if botao == 1:
            # Clique esquerdo apenas seleciona. Em cidade, prioriza guarnição fortificada.
            if cidade is not None:
                # Procura diretamente na lista do jogador para garantir que a guarnição
                # seja encontrada mesmo quando houver outras entidades no mesmo tile.
                fortificadas = [
                    u for u in self.jogador_humano.unidades
                    if not u.esta_embarcada and u.x==x and u.y==y and u.fortificada
                ]
                if fortificadas:
                    self.selecionar_unidade(fortificadas[-1])
                    self.mensagem = f'{fortificadas[-1].tipo} selecionado — fortificando {cidade.nome}.'
                elif unidades_humanas:
                    self.selecionar_unidade(unidades_humanas[-1])
                else:
                    self.selecionar_unidade(None)
                    self.mensagem = f'{cidade.nome}: nenhuma unidade própria. Duplo clique abre a cidade.'
                return
            if unidade is not None:
                self.selecionar_unidade(unidade)
                return
            return

        if botao != 3:
            return

        # Botão direito executa a ação da unidade previamente selecionada.
        sel = self.unidade_selecionada
        if sel is None:
            self.mensagem = 'Selecione uma unidade com o botão esquerdo antes de dar uma ordem.'
            return
        if sel.dono_id != self.jogador_humano.id:
            self.mensagem = 'Você não pode dar ordens a uma unidade de outra civilização.'
            return

        # Alvos hostis têm precedência sobre movimento, cidade e embarque.
        estrangeiras=[u for u in unidades_todas if u.dono_id!=sel.dono_id]
        if estrangeiras:
            hostis=[u for u in estrangeiras if combat.hostis(self,sel.dono_id,u.dono_id)]
            alvo=min(hostis,key=lambda u:(u.vida,str(u.id))) if hostis else estrangeiras[-1]
            ok,self.mensagem=combat.executar(self,sel,alvo)
            if ok:audio.efeito('combate')
            return
        camp=self.acampamento_em(x,y)
        if camp is not None:
            ok,self.mensagem=combat.limpar_acampamento(self,sel,camp)
            if ok:audio.efeito('combate')
            return

        # Embarque: unidade terrestre selecionada + botão direito sobre transporte amigo.
        transportes = [u for u in unidades_humanas if u.capacidade_transporte > 0 and u is not sel]
        for transporte in reversed(transportes):
            if transporte.pode_embarcar(sel):
                self.tentar_embarcar(sel, transporte)
                return

        # Cidade amiga: ordem de movimento/fortificação.
        if cidade is not None:
            self.mover_para_cidade_fortificar(cidade)
            return

        # Movimento comum; para transportes com carga, terra é interpretada como desembarque.
        if (x,y) in diplomacy.bloqueios_fronteira(self,self.jogador_humano,(sel.x,sel.y)):
            self.mensagem='Fronteiras fechadas. Negocie acesso pelo menu Diplomacia.'; return
        self.ordenar_movimento((x, y))

    def desenhar_processamento_turno(self):
        if not self.processando_turno:
            return
        # Painel compacto e translúcido: informa atividade sem esconder o mapa.
        largura=min(620,max(360,self.largura_tela-80))
        altura=112
        x=(self.largura_tela-largura)//2
        y=max(TOPO_MAPA+24,self.altura_tela//2-altura//2)
        camada=pygame.Surface((largura,altura),pygame.SRCALPHA)
        camada.fill((20,24,30,225))
        self.tela.blit(camada,(x,y))
        pygame.draw.rect(self.tela,(105,120,140),(x,y,largura,altura),1,border_radius=9)
        titulo=self.fonte_negrito.render('Outras civilizações estão jogando agora... aguarde',True,(245,238,205))
        self.tela.blit(titulo,titulo.get_rect(center=(x+largura//2,y+27)))
        detalhe=self.status_processamento_turno or 'Processando turno...'
        linhas=self.quebrar_texto(detalhe,self.fonte_pequena,largura-48)
        yy=y+50
        for linha in linhas[:2]:
            surf=self.fonte_pequena.render(linha,True,(220,225,232))
            self.tela.blit(surf,surf.get_rect(center=(x+largura//2,yy)))
            yy+=18
        # Indicador animado apenas visual; não cria atraso artificial.
        fase=(pygame.time.get_ticks()//220)%4
        pontos='.'*(fase+1)
        anim=self.fonte_pequena.render('Processando'+pontos,True,(170,195,220))
        self.tela.blit(anim,anim.get_rect(center=(x+largura//2,y+altura-18)))

    def tratar_evento_modal(self,e):
        if self.modal=='central_ajuda':
            help_ui.tratar(self,e);return
        if self.modal=='nome_cidade':
            if e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE: self.modal=None
                elif e.key in (pygame.K_RETURN,pygame.K_KP_ENTER): self.confirmar_fundacao()
                elif e.key==pygame.K_a and e.mod&pygame.KMOD_CTRL: self.campo_nome=''
                elif e.key==pygame.K_BACKSPACE: self.campo_nome=self.campo_nome[:-1]
                elif e.unicode.isprintable() and len(self.campo_nome)<24: self.campo_nome+=e.unicode
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                if self.rect_confirmar_nome.collidepoint(e.pos) and self.campo_nome.strip(): self.confirmar_fundacao()
                elif self.rect_cancelar_nome.collidepoint(e.pos): self.modal=None
                elif self.rect_limpar_nome.collidepoint(e.pos): self.campo_nome=''
                else:
                    for rect,nome in self.rect_sugestoes_nome:
                        if rect.collidepoint(e.pos): self.campo_nome=nome; break
            return
        if self.modal=='modernizar':
            modernization_ui.tratar_evento(self,e)
            return
        if self.modal=='obras':
            territory_ui.tratar_evento(self,e)
            return
        if self.modal=='administracao':
            urban_ui.tratar_evento(self,e)
            return
        if self.modal=='vista_cidade':
            city_view_ui.tratar_evento(self,e)
            return
        if self.modal=='gestao_cidade':
            city_management_ui.tratar_evento(self,e)
            return
        if self.modal=='cidade':
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and getattr(self,'rect_vista_cidade',pygame.Rect(0,0,0,0)).collidepoint(e.pos):
                city_view_ui.abrir(self)
                return
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and getattr(self,'rect_fila_cidade',pygame.Rect(0,0,0,0)).collidepoint(e.pos):
                city_management_ui.abrir(self)
                return
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and getattr(self,'rect_administracao_cidade',pygame.Rect(0,0,0,0)).collidepoint(e.pos):
                urban_ui.abrir(self)
                return
            city_production_ui.tratar_evento(self,e)
            return
        if self.modal=='ajuda':
            fechar=(e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE) or (e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_ajuda.collidepoint(e.pos))
            if fechar:
                self.modal=None; self.ajuda_contexto=None
            return
        if self.modal=='atividades':
            activities_ui.tratar_evento(self,e)
            return
        if self.modal=='nova_era':
            era_ui.tratar_evento(self,e)
            return
        if self.modal=='conselheiros':
            advisors_ui.tratar_evento(self,e)
            return
        if self.modal in ('status_geral','militar'):
            dashboard_ui.tratar_evento(self,e)
            return
        if self.modal=='saudacao':
            fechar=(e.type==pygame.KEYDOWN and e.key in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_ESCAPE)) or (e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_saudacao.collidepoint(e.pos))
            if fechar:
                self.modal=None; self.saudacao_atual=None
                self._abrir_proxima_saudacao()
                self._abrir_atividades_auto()
            return
        if self.modal=='cultura':
            culture_ui.tratar_evento(self,e)
            return
        if self.modal=='religiao':
            religion_ui.tratar_evento(self,e)
            return
        if self.modal=='politica':
            policy_ui.tratar_evento(self,e)
            return
        if self.modal=='economia':
            trade_ui.tratar_evento(self,e)
            return
        if self.modal=='diplomacia':
            diplomacy_ui.tratar_evento(self,e)
            return
        if self.modal=='tecnologia':
            tech_ui.tratar_evento(self,e)
            return
        if self.modal in ('sobre','politica','religiao','economia','militar'):
            if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: self.modal=None
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_generico.collidepoint(e.pos): self.modal=None

    def mover_camera_teclado(self):
        if self.modal or self.processando_turno: return
        k=pygame.key.get_pressed()
        if k[pygame.K_LEFT]: self.offset_x-=self.velocidade_scroll
        if k[pygame.K_RIGHT] or k[pygame.K_d]: self.offset_x+=self.velocidade_scroll
        if k[pygame.K_UP] or k[pygame.K_w]: self.offset_y-=self.velocidade_scroll
        if k[pygame.K_DOWN] or k[pygame.K_s]: self.offset_y+=self.velocidade_scroll
        self.limitar_camera()

    def executar(self):
        relogio=pygame.time.Clock()
        while True:
            for e in pygame.event.get():
                if e.type==pygame.QUIT: return 'sair'
                if e.type==pygame.VIDEORESIZE: self.tela=pygame.display.set_mode(e.size,pygame.RESIZABLE); self._atualizar_layout(); continue
                # Enquanto o Turn Manager trabalha, mantemos a janela responsiva
                # (QUIT/RESIZE continuam funcionando), mas não aceitamos ordens.
                if self.processando_turno:
                    continue
                if self.resultado_partida is not None:
                    if self.modal=='atividades':
                        activities_ui.tratar_evento(self,e)
                        if self.modal is None: self.modal='resultado'
                        continue
                    self.modal='resultado'
                    acao=victory_ui.tratar_evento(self,e)
                    if acao in ('novo','sair'): return acao
                    continue
                if self.modal=='classificacao': victory_ui.tratar_evento(self,e); continue
                if self.modal:
                    anterior=self.unidade_selecionada
                    estado=(anterior.movimento,anterior.fortificada,tuple(anterior.rota)) if anterior else None
                    self.tratar_evento_modal(e)
                    self._abrir_atividades_auto()
                    if anterior and (anterior not in self.jogador_humano.unidades or estado!=(anterior.movimento,anterior.fortificada,tuple(anterior.rota))):
                        self.apos_acao_unidade(anterior)
                    continue
                if e.type==pygame.MOUSEWHEEL: self.offset_y-=e.y*self.velocidade_scroll; self.limitar_camera()
                elif e.type==pygame.KEYDOWN:
                    if e.key==pygame.K_ESCAPE:
                        self.menu_aberto=None; self.selecionar_unidade(None)
                    elif e.key in (pygame.K_F1,pygame.K_F2,pygame.K_F3):
                        help_ui.abrir(self,{pygame.K_F1:'Guia',pygame.K_F2:'Enciclopédia',pygame.K_F3:'Preferências'}[e.key])
                    elif e.key==pygame.K_SPACE:
                        self.proximo_turno()
                    elif e.key==pygame.K_c:
                        self.mapa_cultura=not getattr(self,'mapa_cultura',False)
                        if self.mapa_cultura: self.mapa_religiao=False
                        self.mensagem='Camada cultural: '+('visível' if self.mapa_cultura else 'oculta')
                    elif e.key==pygame.K_r:
                        self.mapa_religiao=not getattr(self,'mapa_religiao',False)
                        if self.mapa_religiao: self.mapa_cultura=False
                        self.mensagem='Fluxos religiosos: '+('visíveis' if self.mapa_religiao else 'ocultos')
                    elif e.key==pygame.K_n:
                        activities_ui.abrir(self,'avisos')
                    elif e.key==pygame.K_TAB:
                        self.selecionar_proxima_unidade(self.unidade_selecionada,manual=True)
                    elif e.key==pygame.K_a:
                        self.alternar_trabalhador_automatico()
                    elif e.key==pygame.K_g:
                        self.aguardar_unidade()
                    elif e.key==pygame.K_x:
                        self.cancelar_rota_selecionada()
                    elif e.key==pygame.K_b:
                        u=self.unidade_selecionada
                        if self.pode_fundar(): self.fundar_cidade()
                        elif u and u.dono_id==self.jogador_humano.id and (u.tipo=='Trabalhador' or 'trabalho_naval' in UNIDADES.get(u.tipo,{}).get('tags',[])) and not u.esta_embarcada:
                            territory_ui.abrir(self)
                    elif e.key==pygame.K_f:
                        self.fortificar_unidade_selecionada()
                elif e.type==pygame.MOUSEBUTTONDOWN:
                    pos=e.pos
                    if e.button==1 and map_ui.clicar_minimapa(self,pos): continue
                    if e.button==1 and self.rect_menu_jogo.collidepoint(pos): self.menu_aberto=None if self.menu_aberto=='Jogo' else 'Jogo'; continue
                    if e.button==1 and self.rect_menu_ajuda.collidepoint(pos): self.menu_aberto=None if self.menu_aberto=='Ajuda' else 'Ajuda'; continue
                    if e.button==1 and self.rect_proxima_unidade.collidepoint(pos):
                        self.selecionar_proxima_unidade(self.unidade_selecionada,manual=True); continue
                    if e.button==1 and self.rect_atividades.collidepoint(pos):
                        activities_ui.abrir(self); continue
                    if e.button==1 and self.rect_classificacao.collidepoint(pos):
                        self.modal='classificacao'; self.menu_aberto=None; victory_ui.abrir(self); continue
                    if self.menu_aberto=='Jogo' and e.button==1:
                        if self.rect_novo.collidepoint(pos): return 'novo'
                        if self.rect_salvar.collidepoint(pos): self.salvar_partida(); self.menu_aberto=None; continue
                        if self.rect_carregar.collidepoint(pos): self.carregar_partida(); self.menu_aberto=None; continue
                        if self.rect_som.collidepoint(pos): help_ui.abrir(self,'Preferências'); continue
                        if self.rect_sair.collidepoint(pos): return 'sair'
                        self.menu_aberto=None; continue
                    if self.menu_aberto=='Ajuda' and e.button==1:
                        if self.rect_guia.collidepoint(pos):help_ui.abrir(self,'Guia')
                        elif self.rect_enciclopedia.collidepoint(pos):help_ui.abrir(self,'Enciclopédia')
                        elif self.rect_preferencias.collidepoint(pos):help_ui.abrir(self,'Preferências')
                        elif self.rect_sobre.collidepoint(pos): self.modal='sobre'
                        self.menu_aberto=None; continue
                    if e.button==1 and self.rect_status_geral.collidepoint(pos):
                        dashboard_ui.abrir(self,'status')
                        continue
                    if e.button==1 and self.rect_proximo_turno.collidepoint(pos): self.proximo_turno(); continue
                    modal_botoes=[
                        (self.rect_politica,'politica'),(self.rect_tecnologia,'tecnologia'),(self.rect_religiao,'religiao'),(self.rect_cultura,'cultura'),
                        (self.rect_economia,'economia'),(self.rect_diplomacia,'diplomacia'),(self.rect_conselho,'conselheiros'),(self.rect_militar,'militar')]
                    abriu=False
                    if e.button==1:
                        for rect,nome in modal_botoes:
                            if rect.collidepoint(pos):
                                abriu=True
                                if nome in ('tecnologia','politica','religiao','cultura','economia') and not self.jogador_humano.cidades:
                                    self.mensagem='Funde uma cidade para desbloquear esta função.'; break
                                self.modal=nome
                                if nome=='tecnologia': tech_ui.abrir(self)
                                if nome=='diplomacia': diplomacy_ui.abrir(self)
                                if nome=='economia': trade_ui.abrir(self)
                                if nome=='politica': policy_ui.abrir(self)
                                if nome=='religiao': religion_ui.abrir(self)
                                if nome=='cultura': culture_ui.abrir(self)
                                if nome=='militar': dashboard_ui.abrir(self,'militar')
                                if nome=='conselheiros': advisors_ui.abrir(self)
                                break
                    if abriu: continue
                    if e.button==1 and unit_ui.tratar_clique(self,pos): continue

                    duplo=False
                    if e.button==1 and self.viewport.collidepoint(pos):
                        tile_clique=self.tela_para_tile(pos)
                        agora=pygame.time.get_ticks()
                        if (tile_clique is not None and tile_clique==self.ultimo_clique_esquerdo_tile
                                and agora-self.ultimo_clique_esquerdo_ms<=self.limite_duplo_clique_ms):
                            duplo=True
                            self.ultimo_clique_esquerdo_ms=-1000
                            self.ultimo_clique_esquerdo_tile=None
                        else:
                            self.ultimo_clique_esquerdo_ms=agora
                            self.ultimo_clique_esquerdo_tile=tile_clique
                    anterior=self.unidade_selecionada
                    estado=(anterior.movimento,anterior.fortificada,tuple(anterior.rota)) if anterior else None
                    self.tratar_click_mapa(pos,e.button,duplo)
                    if e.button==3 and anterior and (anterior not in self.jogador_humano.unidades or estado!=(anterior.movimento,anterior.fortificada,tuple(anterior.rota)) or anterior is not self.unidade_selecionada):
                        self.apos_acao_unidade(anterior)

            # Executa apenas um pequeno orçamento de IA por frame e volta a
            # renderizar imediatamente.
            self.processar_turno_incremental()
            self.mover_camera_teclado(); self.tela.fill((22,24,27)); self.desenhar_mapa(); self.desenhar_barras_rolagem(); self.desenhar_interface()
            fundo=pygame.Rect(self.unit_geometria['mensagem'])
            pygame.draw.rect(self.tela,(35,38,43),fundo)
            self.desenhar_texto_quebrado(self.mensagem,self.fonte_pequena,(235,235,235),
                                        fundo.x+8,fundo.y+2,max(1,fundo.width-16),0,fundo.bottom)

            if self.processando_turno:
                self.desenhar_processamento_turno()

            if self.modal=='nome_cidade': self.desenhar_modal_nome()
            elif self.modal=='administracao': urban_ui.desenhar(self)
            elif self.modal=='cidade': self.desenhar_modal_cidade()
            elif self.modal=='gestao_cidade': city_management_ui.desenhar(self)
            elif self.modal=='vista_cidade': city_view_ui.desenhar(self)
            elif self.modal=='ajuda': self.desenhar_modal_ajuda()
            elif self.modal=='central_ajuda': self.central_ajuda.desenhar(self.tela,self)
            elif self.modal=='atividades': activities_ui.desenhar(self)
            elif self.modal=='nova_era': era_ui.desenhar(self)
            elif self.modal=='conselheiros': advisors_ui.desenhar(self)
            elif self.modal=='status_geral': self.desenhar_modal_status_geral()
            elif self.modal in ('classificacao','resultado'): victory_ui.desenhar(self)
            elif self.modal=='saudacao': self.desenhar_modal_saudacao()
            elif self.modal=='sobre': self.desenhar_modal_generico(f'{NOME} {VERSAO} — {CANAL}',['Cinco eras, dez civilizações e sete caminhos de vitória.','Guia, enciclopédia e preferências disponíveis no menu Ajuda.'])
            elif self.modal=='politica': policy_ui.desenhar(self)
            elif self.modal=='obras': territory_ui.desenhar(self)
            elif self.modal=='modernizar': modernization_ui.desenhar(self)
            elif self.modal=='tecnologia': tech_ui.desenhar(self)
            elif self.modal=='religiao': religion_ui.desenhar(self)
            elif self.modal=='cultura': culture_ui.desenhar(self)
            elif self.modal=='economia': trade_ui.desenhar(self)
            elif self.modal=='diplomacia': self.desenhar_modal_diplomacia()
            elif self.modal=='militar': dashboard_ui.desenhar(self,'militar')
            pygame.display.flip(); relogio.tick(60)
