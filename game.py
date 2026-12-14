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
from catalog import manutencao_ouro
from data import (
    CORES_JOGADOR, CIVILIZACOES, UNIDADES, CONSTRUCOES,
    RENDIMENTOS_BASE_CIDADE, REGRAS_ENTORNO_CIDADE, ICONES_RECURSOS, ICONES_TERRENO, MELHORIAS, INFRAESTRUTURA,
    TECNOLOGIAS, POLITICAS, RECURSOS_GLOBAIS, RECURSOS_LOCAIS_CIDADE,
    DENSIDADES_CIDADES_ESTADO, DENSIDADES_BARBAROS, DIFICULDADES, CIDADES_ESTADO, GUERREIROS_POR_ACAMPAMENTO,
    SAUDACOES_CIDADES_ESTADO, CORES_CIDADE_ESTADO, COR_BARBAROS, LIDERES_GENERICOS_M, LIDERES_GENERICOS_F,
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
        self.tela = tela
        self.configuracao = configuracao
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
            seed=configuracao.get('seed')
        )
        self.random = random.Random(self.mundo.seed)
        self.gerador_ids = GeradorIDs()
        self.eventos = GerenciadorEventos()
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
        self.mensagem = (
            f'Mapa seed {self.mundo.seed}: {self.mundo.rios_criados} bacia(s) e {self.mundo.afluentes_criados} afluente(s) — densidade {self.mundo.densidade_rios}. '
            f'Dica: valor = estoque; (+X/t) = ganho por turno; Produção = +X/t.'
        )
        self.notificacoes = []
        self.notificacao_atual = None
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
        self._criar_posicoes_iniciais()
        self._criar_cidades_estado_iniciais()
        self._criar_barbaros_iniciais()
        self._atualizar_layout()
        if self.jogador_humano.unidades:
            u = self.jogador_humano.unidades[0]
            self.centralizar_camera(u.x, u.y)
        self.atualizar_visibilidade_todos()
        self.verificar_primeiros_contatos()

    # ---------- jogadores / setup ----------
    def _escolher_lider_civilizacao(self, civilizacao):
        dados=CIVILIZACOES.get(civilizacao,{})
        genero=self.random.choice(['M','F'])
        nomes=dados.get('lideres_m' if genero=='M' else 'lideres_f') or (LIDERES_GENERICOS_M if genero=='M' else LIDERES_GENERICOS_F)
        return self.random.choice(nomes), genero

    def _criar_jogadores(self):
        humano = Jogador(0, 'Jogador', self.configuracao['cor_jogador'], self.configuracao['civilizacao'], True,
                         self.configuracao['dificuldade'], self.gerador_ids.novo('P'), tipo='civilizacao', lider_nome='Jogador')
        self.jogadores.append(humano)
        civs = [c for c in CIVILIZACOES if c != humano.civilizacao]
        cores = [c for c in CORES_JOGADOR if tuple(CORES_JOGADOR[c]) != tuple(humano.cor)]
        self.random.shuffle(civs); self.random.shuffle(cores)
        for i in range(self.configuracao.get('numero_cpus', 0)):
            civ=civs[i % len(civs)]
            lider,genero=self._escolher_lider_civilizacao(civ)
            cpu = Jogador(i + 1, f'CPU {i+1}', CORES_JOGADOR[cores[i % len(cores)]], civ, False,
                          self.configuracao['dificuldade'], self.gerador_ids.novo('P'), tipo='civilizacao',
                          lider_nome=lider, lider_genero=genero)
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
        alvos = [
            (self.mundo.largura // 2, self.mundo.altura // 2),
            (self.mundo.largura // 5, self.mundo.altura // 5),
            (self.mundo.largura * 4 // 5, self.mundo.altura // 5),
            (self.mundo.largura // 2, self.mundo.altura * 4 // 5),
        ]
        ocupadas = set()
        for jogador, alvo in zip(self.jogadores, alvos):
            x, y = self._posicao_passavel_proxima(*alvo, ocupadas)
            ocupadas.add((x, y))
            self._adicionar_unidade(Unidade('Colono', x, y, jogador.id, self.gerador_ids.novo('U')))

    def _novo_id_jogador_numerico(self):
        return max([j.id for j in self.jogadores], default=-1) + 1

    def _distancia_minima_entidades(self, x, y, minimo=6):
        for c in self.cidades:
            if max(abs(c.x-x),abs(c.y-y)) < minimo: return False
        for u in self.unidades:
            if not u.esta_embarcada and max(abs(u.x-x),abs(u.y-y)) < minimo: return False
        for a in self.acampamentos_barbaros:
            if max(abs(a.x-x),abs(a.y-y)) < minimo: return False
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
        max_guerreiros=int(GUERREIROS_POR_ACAMPAMENTO.get(perfil,3))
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
            candidatos=[pos]+[(pos[0]+dx,pos[1]+dy) for dx,dy in VIZINHOS_8]
            self.random.shuffle(candidatos)
            n=1 if max_guerreiros<=1 else self.random.randint(1,max_guerreiros)
            criados=0
            for x,y in candidatos:
                if criados>=n: break
                if not self.mundo.dentro(x,y) or not self.mundo.passavel(x,y) or self.unidade_em(x,y) or self.cidade_em(x,y): continue
                u=Unidade('Guerreiro',x,y,barb.id,self.gerador_ids.novo('U'))
                u.origem_acampamento_id=camp.id
                self._adicionar_unidade(u,emitir_evento=False)
                criados+=1

    def acampamento_em(self,x,y):
        return next((a for a in self.acampamentos_barbaros if a.ativo and a.x==x and a.y==y),None)

    def guerreiros_do_acampamento(self, acampamento):
        if acampamento is None:
            return []
        return [u for u in self.unidades if u.tipo=='Guerreiro' and u.dono_id==acampamento.dono_id
                and getattr(u,'origem_acampamento_id',None)==acampamento.id]

    def custo_manutencao_jogador(self, jogador):
        total=0
        for u in jogador.unidades:
            total += manutencao_ouro('unidade',u.tipo)
        for c in jogador.cidades:
            for nome in c.construcoes:
                total += manutencao_ouro('construcao',nome)
        return total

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
                if self.mundo.dentro(x, y):
                    distancia = max(abs(x-cidade.x), abs(y-cidade.y))
                    candidatos.append((distancia, x, y))
        candidatos.sort()
        return candidatos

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
        md=dados['mundo']
        self.mundo=Mundo(md['largura'],md['altura'],md['percentuais'],seed=md['seed'],densidade_rios=md.get('densidade_rios','Médio'))
        self.mundo.tiles=md['tiles']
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
                      tipo=jd.get('tipo','civilizacao'),lider_nome=jd.get('lider_nome'),lider_genero=jd.get('lider_genero'))
            self.gerador_ids.observar(j.uid)
            j.tecnologias=set(jd.get('tecnologias',['Conhecimento Inicial']))
            j.politicas=set(jd.get('politicas',[])); j.era=jd.get('era','Antiga')
            j.pesquisa_atual=jd.get('tecnologia_em_pesquisa',jd.get('pesquisa_atual')); j.progresso_pesquisa=jd.get('ciencia_investida',jd.get('progresso_pesquisa',0))
            j.ouro=jd.get('ouro',0); j.ciencia=jd.get('ciencia',0); j.fe=jd.get('fe',0)
            j.capital_id=jd.get('capital_id')
            j.explorado={self._tupla_ponto(p) for p in jd.get('explorado',[])}
            j.visivel={self._tupla_ponto(p) for p in jd.get('visivel',[])}
            j.modificadores_temporarios=list(jd.get('modificadores_temporarios',[]))
            j.contatos_diplomaticos=set(jd.get('contatos_diplomaticos',[]))
            j.humor_relacoes={str(k):int(v) for k,v in jd.get('humor_relacoes',{}).items()}
            self.jogadores.append(j)
            if j.tipo=='civilizacao' and not j.humano: self.controladores_ia[j.id]=ControladorIA(j.id)
            elif j.tipo=='barbaro': self.controladores_ia[j.id]=ControladorBarbaro(j.id); self.jogador_barbaro=j
        self.jogador_humano=next((j for j in self.jogadores if j.humano),self.jogadores[0])

        for cd in dados.get('cidades',[]):
            c=Cidade(cd['nome'],cd['x'],cd['y'],cd['dono_id'],cd.get('id'))
            c.construcoes=list(cd.get('construcoes',[])); c.producao_tipo=cd.get('producao_tipo'); c.producao_nome=cd.get('producao_nome')
            c.custo_producao_atual=cd.get('custo_producao_atual',0); c.producao_por_turno_inicio=cd.get('producao_por_turno_inicio',0)
            c.turnos_producao_total=cd.get('turnos_producao_total',0); c.turnos_producao_restantes=cd.get('turnos_producao_restantes',0)
            c.populacao=cd.get('populacao',1); c.alimento=cd.get('alimento',0); c.producao=cd.get('producao',0)
            c.lealdade=cd.get('lealdade',0); c.felicidade=cd.get('felicidade',1); c.em_revolta=cd.get('em_revolta',c.felicidade<=-5); c.capital=cd.get('capital',False)
            c.melhorias=[tuple(m) for m in cd.get('melhorias',[])]; c.raio_territorio=cd.get('raio_territorio',1)
            c.tiles_territorio={self._tupla_ponto(p) for p in cd.get('tiles_territorio',[])}
            c.limites_lealdade_atingidos=set(cd.get('limites_lealdade_atingidos',[])); c.modificadores_temporarios=list(cd.get('modificadores_temporarios',[]))
            self._adicionar_cidade(c,emitir_evento=False)

        unidades_por_id={}
        pendencias=[]
        for ud in dados.get('unidades',[]):
            u=Unidade(ud['tipo'],ud['x'],ud['y'],ud['dono_id'],ud.get('id'))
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

        for ad in dados.get('acampamentos_barbaros',[]):
            a=AcampamentoBarbaro(ad['x'],ad['y'],ad.get('dono_id',self.jogador_barbaro.id if self.jogador_barbaro else -1),ad.get('id'),
                                turno_agressividade=ad.get('turno_agressividade',DIFICULDADES.get(self.configuracao.get('dificuldade','Padrão'),{}).get('turno_agressividade_barbaros',20)),
                                max_guerreiros=ad.get('max_guerreiros',GUERREIROS_POR_ACAMPAMENTO.get(self.configuracao.get('densidade_barbaros','Médio'),3)))
            a.ativo=ad.get('ativo',True)
            if a.id: self.gerador_ids.observar(a.id)
            self.acampamentos_barbaros.append(a)

        self._sincronizar_capitais(); self.unidade_selecionada=None; self.cidade_modal=None; self.modal=None; self.menu_aberto=None
        self.notificacoes=[]; self.notificacao_atual=None; self.ajuda_contexto=None
        self.processando_turno=False; self.status_processamento_turno=''; self._gerador_processamento_turno=None; self._mensagens_processamento_turno=[]
        self.offset_x=self.offset_y=0; self._atualizar_layout()
        self.atualizar_visibilidade_todos()
        self.verificar_primeiros_contatos()
        if self.jogador_humano.unidades:
            self.centralizar_camera(self.jogador_humano.unidades[0].x,self.jogador_humano.unidades[0].y)
        elif self.jogador_humano.cidades:
            self.centralizar_camera(self.jogador_humano.cidades[0].x,self.jogador_humano.cidades[0].y)

    # ---------- layout ----------
    def _atualizar_layout(self):
        self.largura_tela, self.altura_tela = self.tela.get_size()
        self.viewport = pygame.Rect(0, TOPO_MAPA, max(100, self.largura_tela - 14), max(100, self.altura_tela - TOPO_MAPA - 14))
        self.rect_menu_jogo = pygame.Rect(10, 1, 72, 26)
        self.rect_menu_ajuda = pygame.Rect(88, 1, 72, 26)
        self.rect_novo = pygame.Rect(10, ALTURA_BARRA_MENU, 155, 30)
        self.rect_salvar = pygame.Rect(10, ALTURA_BARRA_MENU + 30, 155, 30)
        self.rect_carregar = pygame.Rect(10, ALTURA_BARRA_MENU + 60, 155, 30)
        self.rect_sair = pygame.Rect(10, ALTURA_BARRA_MENU + 90, 155, 30)
        self.rect_sobre = pygame.Rect(88, ALTURA_BARRA_MENU, 135, 30)
        y = ALTURA_BARRA_MENU + ALTURA_BARRA_STATUS + 5
        x = 8
        self.rect_proximo_turno = pygame.Rect(x, y, 112, 32); x += 118
        self.rect_status_geral = pygame.Rect(x, y, 94, 32); x += 100
        self.rect_politica = pygame.Rect(x, y, 72, 32); x += 78
        self.rect_tecnologia = pygame.Rect(x, y, 88, 32); x += 94
        self.rect_religiao = pygame.Rect(x, y, 76, 32); x += 82
        self.rect_economia = pygame.Rect(x, y, 78, 32); x += 84
        self.rect_diplomacia = pygame.Rect(x, y, 88, 32); x += 94
        self.rect_militar = pygame.Rect(x, y, 68, 32); x += 76
        self.x_acoes = x
        self.rect_fundar = pygame.Rect(x, y, 116, 32)
        self.rect_fazenda = pygame.Rect(x, y, 88, 32)
        self.rect_pasto = pygame.Rect(x + 94, y, 76, 32)
        self.rect_estrada = pygame.Rect(x + 176, y, 86, 32)
        self.limitar_camera()

    def centralizar_camera(self, x, y):
        self.offset_x = x * TAMANHO_TILE - self.viewport.width // 2
        self.offset_y = y * TAMANHO_TILE - self.viewport.height // 2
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
                if self.mundo.dentro(x, y): destino.add((x, y))

    def atualizar_visibilidade_jogador(self, jogador):
        jogador.visivel = set()
        for u in jogador.unidades:
            if not u.esta_embarcada:
                self.revelar_area(u.x, u.y, 2, jogador.visivel)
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
        self.unidade_selecionada = unidade
        if unidade:
            unidade.selecionada = True
            carga = f' | Carga {len(unidade.carga)}/{unidade.capacidade_transporte}' if unidade.capacidade_transporte else ''
            self.mensagem = f'{unidade.tipo} selecionado.{carga}'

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
        fila = list(origem); vistos = set(origem)
        while fila:
            atual = fila.pop(0)
            if atual in alvo:
                return True
            x, y = atual
            for dx, dy in VIZINHOS_8:
                prox = (x + dx, y + dy)
                if prox in vistos or not self.mundo.dentro(*prox) or not self.mundo.tem_estrada(*prox):
                    continue
                vistos.add(prox); fila.append(prox)
        return False

    # ---------- economia / modificadores ----------
    def modificadores_entorno_cidade(self, cidade):
        contagem = {}
        for x, y in self.territorio_cidade(cidade):
            t = self.mundo.terreno(x, y)
            contagem[t] = contagem.get(t, 0) + 1
        mods, nomes = [], []
        for regra in REGRAS_ENTORNO_CIDADE:
            qtd = sum(contagem.get(t, 0) for t in regra['terrenos'])
            if qtd >= regra['minimo']:
                mods.extend(regra.get('modificadores', []))
                nomes.append(regra['nome'])
        return mods, nomes

    def modificadores_cidade(self, cidade):
        jogador = self.jogador_por_id(cidade.dono_id)
        mods = list(jogador.modificadores()) if jogador else []
        for nome in cidade.construcoes:
            mods.extend(CONSTRUCOES.get(nome, {}).get('modificadores', []))
        entorno, _ = self.modificadores_entorno_cidade(cidade)
        mods.extend(entorno)
        mods.extend(cidade.modificadores_temporarios)
        return mods

    def detalhamento_rendimentos_cidade(self, cidade):
        jogador = self.jogador_por_id(cidade.dono_id)
        valores = dict(RENDIMENTOS_BASE_CIDADE)
        detalhes = []
        detalhes.append(('Base da cidade', dict(RENDIMENTOS_BASE_CIDADE)))

        # Somente o tile central é usado automaticamente. Os demais precisam de melhoria.
        central = self.mundo.rendimentos_base_tile(cidade.x, cidade.y)
        for recurso, q in central.items():
            valores[recurso] = valores.get(recurso, 0) + q
        detalhes.append((f'Tile central: {self.mundo.terreno(cidade.x, cidade.y)}', central))

        if self.mundo.tile_adjacente_rio(cidade.x, cidade.y):
            valores['alimento'] += 1
            detalhes.append(('Cidade ribeirinha', {'alimento': 1}))

        for tipo, x, y in cidade.melhorias:
            if (x, y) not in self.territorio_cidade(cidade):
                continue
            bonus, fontes = self.mundo.bonus_melhoria_tile(x, y)
            for recurso, q in bonus.items():
                valores[recurso] = valores.get(recurso, 0) + q
            variante = self.mundo.variante_em(x, y)
            rotulo = f'{tipo} ({x},{y})'
            if variante:
                ativada = tipo in variante.get('melhorias_ativadoras', [])
                rotulo += f' | {variante["nome"]}: ' + ('ATIVO' if ativada else 'não explorado')
            detalhes.append((rotulo, bonus))

        if self.cidade_conectada_capital(cidade):
            valores['ouro'] += 1
            valores['lealdade'] += 1
            detalhes.append(('Estrada até a Capital', {'ouro': 1, 'lealdade': 1}))

        mods = self.modificadores_cidade(cidade)
        finais = {
            'alimento': MotorModificadores.aplicar(valores['alimento'], 'alimento_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
            'producao': MotorModificadores.aplicar(valores['producao'], 'producao_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
            'fe': MotorModificadores.aplicar(valores['fe'], 'fe_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
            'ciencia': MotorModificadores.aplicar(valores['ciencia'], 'ciencia_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
            'ouro': MotorModificadores.aplicar(valores['ouro'], 'ouro_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
            'lealdade': valores.get('lealdade', 1),
            'felicidade': valores.get('felicidade', 0),
        }
        return finais, detalhes

    def rendimentos_cidade(self, cidade):
        return self.detalhamento_rendimentos_cidade(cidade)[0]

    def taxas_civilizacao(self, jogador):
        taxas = {k: 0 for k in ('alimento','producao','ouro','ciencia','fe','lealdade','felicidade')}
        for cidade in jogador.cidades:
            r = self.rendimentos_cidade(cidade)
            for chave in taxas:
                taxas[chave] += r.get(chave, 0)
        return taxas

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
        for tec in sorted(jogador.tecnologias):
            mods = TECNOLOGIAS.get(tec, {}).get('modificadores', [])
            if mods: linhas.append(f'Tecnologia {tec}: ' + ', '.join(self._descricao_modificador(m) for m in mods))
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
        return [j for j in self.jogadores if j.tipo in ('civilizacao','cidade_estado') and not j.humano]

    def _jogador_detectado_pelo_humano(self, outro):
        vis=self.jogador_humano.visivel
        if any((c.x,c.y) in vis for c in outro.cidades): return True
        if any((u.x,u.y) in vis for u in outro.unidades if not u.esta_embarcada): return True
        return False

    def verificar_primeiros_contatos(self):
        if not hasattr(self,'jogador_humano') or not self.jogador_humano:
            return
        for outro in self.jogadores_diplomaticos():
            if outro.uid in self.jogador_humano.contatos_diplomaticos:
                continue
            if not self._jogador_detectado_pelo_humano(outro):
                continue
            if self.jogador_humano.registrar_contato(outro.uid,0):
                outro.registrar_contato(self.jogador_humano.uid,0)
                self.eventos.emitir(ON_FIRST_CONTACT,self.turno,jogador_a=self.jogador_humano.uid,jogador_b=outro.uid)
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
            if j and j.tipo in ('civilizacao','cidade_estado'):
                saida.append(j)
        return sorted(saida,key=lambda j:(j.tipo,j.civilizacao,j.nome))

    def _impérios_adjacentes_cidade(self,cidade):
        candidatos=[]
        for outro in self.jogadores:
            if outro.id==cidade.dono_id or outro.tipo!='civilizacao': continue
            toca=False
            for x,y in cidade.tiles_territorio:
                for dx,dy in VIZINHOS_8:
                    dona=self.cidade_dona_tile(x+dx,y+dy,outro.id)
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
        antigo=self.jogador_por_id(cidade.dono_id)
        if antigo:
            self._redefinir_capital_se_preciso(antigo,cidade)
            if cidade in antigo.cidades: antigo.cidades.remove(cidade)
        cidade.dono_id=novo_jogador.id
        cidade.lealdade=0
        cidade.em_revolta=False
        if cidade not in novo_jogador.cidades: novo_jogador.cidades.append(cidade)
        if novo_jogador.capital_id is None: novo_jogador.capital_id=cidade.id
        self._sincronizar_capitais()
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
            if notificar: self.adicionar_notificacao(texto)
        elif estava and not cidade.em_revolta and notificar:
            self.adicionar_notificacao(f'{cidade.nome} saiu do estado de revolta.')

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
            if notificar: self.adicionar_notificacao(texto)
            return True
        return False

    # ---------- movimento / transporte ----------
    def pode_fundar(self):
        u = self.unidade_selecionada
        return bool(u and u.dono_id == 0 and not u.esta_embarcada and u.tipo == 'Colono' and u.movimento > 0 and self.cidade_em(u.x, u.y) is None and self.cidade_dona_tile(u.x, u.y) is None)

    def trabalhador_pode_melhorar(self):
        u = self.unidade_selecionada
        return bool(u and u.dono_id == 0 and not u.esta_embarcada and u.tipo == 'Trabalhador' and u.movimento > 0 and self.cidade_dona_tile(u.x,u.y,0) and self.mundo.passavel(u.x,u.y) and self.mundo.melhoria_em(u.x,u.y) is None)

    def trabalhador_pode_construir_estrada(self):
        u = self.unidade_selecionada
        if not (u and u.dono_id == 0 and not u.esta_embarcada and u.tipo == 'Trabalhador' and u.movimento > 0):
            return False
        if not self.mundo.passavel(u.x, u.y) or self.mundo.tem_estrada(u.x, u.y):
            return False
        dona = self.cidade_dona_tile(u.x, u.y)
        return dona is None or dona.dono_id == self.jogador_humano.id

    def ordenar_movimento_unidade(self, unidade, destino):
        if unidade.movimento <= 0 or unidade.esta_embarcada:
            unidade.cancelar_rota(); return False
        origem=(unidade.x,unidade.y)
        if destino == origem:
            rota=[]
        elif (max(abs(destino[0]-origem[0]),abs(destino[1]-origem[1])) == 1
              and self.mundo.dentro(*destino)
              and self.mundo.passavel_para(destino[0],destino[1],unidade.dominio)):
            # Movimento adjacente não precisa disparar Dijkstra pelo mapa inteiro.
            rota=[destino]
        else:
            rota = self.mundo.caminho(origem, destino, unidade.dominio)
        if not rota and destino != origem: return False
        unidade.definir_rota(rota)
        unidade.mover_ate_esgotar(lambda origem, destino: self.mundo.custo_movimento(origem, destino, unidade.dominio))
        unidade.cancelar_rota()
        return True

    def ordenar_movimento(self, destino):
        u = self.unidade_selecionada
        if not u or u.dono_id != 0: return
        if u.movimento <= 0:
            u.cancelar_rota(); self.mensagem = 'Movimento esgotado. Passe o turno antes de dar nova ordem.'; return

        terreno_destino = self.mundo.terreno(*destino)
        if u.capacidade_transporte > 0 and u.carga and self.mundo.passavel(*destino):
            self.tentar_desembarcar(u, destino)
            return

        if self.ordenar_movimento_unidade(u, destino):
            self.atualizar_visibilidade_jogador(self.jogador_humano)
            self.verificar_primeiros_contatos()
            mov = f'{u.movimento:.1f}'.rstrip('0').rstrip('.')
            self.mensagem = f'{u.tipo} moveu-se. Movimento: {mov}/{u.movimento_max}.'
        else:
            if u.tipo == 'Galé' and terreno_destino == 'Água Profunda':
                self.mensagem = 'Galé só pode navegar em Água Rasa.'
            else:
                self.mensagem = 'Destino inválido para esta unidade.'

    def mover_unidade_aleatoria(self, unidade):
        candidatos = []
        for dx, dy in VIZINHOS_8:
            nx, ny = unidade.x+dx, unidade.y+dy
            if self.mundo.dentro(nx,ny) and self.mundo.passavel_para(nx,ny,unidade.dominio): candidatos.append((nx,ny))
        if candidatos: self.ordenar_movimento_unidade(unidade, self.random.choice(candidatos))

    def _adjacentes_passaveis(self, x, y, dominio):
        return [(x+dx,y+dy) for dx,dy in VIZINHOS_8 if self.mundo.dentro(x+dx,y+dy) and self.mundo.passavel_para(x+dx,y+dy,dominio)]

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
        if (unidade.x, unidade.y) == destino and max(abs(unidade.x-transportador.x), abs(unidade.y-transportador.y)) == 1:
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
        transportador.movimento = 0
        self.selecionar_unidade(unidade)
        self.atualizar_visibilidade_jogador(self.jogador_humano)
        self.mensagem = f'{unidade.tipo} desembarcou. A embarcação encerrou o movimento do turno.'

    def mover_para_cidade_fortificar(self, cidade):
        u = self.unidade_selecionada
        if not u or u.dono_id != 0: return
        if cidade.dono_id != 0:
            self.mensagem = 'Combate/conquista ainda não implementado.'; return
        if u.dominio != 'terra':
            self.mensagem = 'Unidades navais não podem entrar em uma cidade terrestre.'; return
        if u.movimento <= 0:
            self.mensagem = 'Movimento esgotado. Passe o turno.'; return
        if self.ordenar_movimento_unidade(u,(cidade.x,cidade.y)) and (u.x,u.y)==(cidade.x,cidade.y):
            u.fortificar(); self.mensagem=f'{u.tipo} fortificado em {cidade.nome}.'
        else:
            self.mensagem='A unidade não alcançou a cidade neste turno.'
        self.atualizar_visibilidade_jogador(self.jogador_humano)
        self.verificar_primeiros_contatos()

    # ---------- cidades / produção ----------
    def fundar_cidade(self):
        if self.pode_fundar(): self.modal='nome_cidade'; self.campo_nome=''

    def confirmar_fundacao(self):
        nome=self.campo_nome.strip(); u=self.unidade_selecionada
        if not nome or not u or u.tipo!='Colono' or u.movimento<=0: return
        c=Cidade(nome,u.x,u.y,u.dono_id); self._adicionar_cidade(c); self._remover_unidade(u)
        self.modal=None; self.atualizar_visibilidade_todos(); self.verificar_primeiros_contatos(); self.mensagem=f'Cidade {nome} fundada.'

    def fundar_cidade_cpu(self,jogador,unidade):
        lista=CIVILIZACOES.get(jogador.civilizacao,{}).get('cidades',[])
        usados={c.nome for c in jogador.cidades}
        nome=next((n for n in lista if n not in usados),None) or f'{jogador.civilizacao} {len(jogador.cidades)+1}'
        self._adicionar_cidade(Cidade(nome,unidade.x,unidade.y,jogador.id,self.gerador_ids.novo('C')))
        self._remover_unidade(unidade)

    def construir_melhoria(self,tipo):
        u=self.unidade_selecionada
        if not self.trabalhador_pode_melhorar(): self.mensagem='Trabalhador sem condições para construir melhoria.'; return
        c=self.cidade_dona_tile(u.x,u.y,0)
        definicao=MELHORIAS.get(tipo,{})
        ok,motivo=MotorRequisitos.verificar(definicao,self.jogador_humano,self,c,(u.x,u.y))
        if not ok:
            self.mensagem=motivo; return
        if self.mundo.construir_melhoria(u.x,u.y,tipo):
            c.melhorias.append((tipo,u.x,u.y)); u.movimento=0
            if u.registrar_melhoria(): self._remover_unidade(u); self.mensagem=f'{tipo} construída. Trabalhador consumido após 3 obras.'
            else: self.mensagem=f'{tipo} construída. Restam {u.melhorias_restantes} obras.'

    def construir_estrada(self):
        u = self.unidade_selecionada
        if not self.trabalhador_pode_construir_estrada():
            self.mensagem = 'O Trabalhador não pode construir uma estrada neste quadrado.'
            return
        if self.mundo.construir_estrada(u.x, u.y):
            u.movimento = 0
            ponte = self.mundo.tile_adjacente_rio(u.x, u.y)
            desaparece = u.registrar_melhoria()
            complemento = ' Travessias de rio usam ponte automática.' if ponte else ''
            if desaparece:
                self._remover_unidade(u)
                self.mensagem = 'Estrada construída.' + complemento + ' O Trabalhador concluiu sua 3ª obra e foi consumido.'
            else:
                self.mensagem = f'Estrada construída.{complemento} Restam {u.melhorias_restantes} obra(s) ao Trabalhador.'

    def _tiles_adjacentes(self,c):
        return [(c.x+dx,c.y+dy) for dx,dy in VIZINHOS_8 if self.mundo.dentro(c.x+dx,c.y+dy)]

    def cidade_tem_agua_rasa_adjacente(self,c):
        return any(self.mundo.passavel_mar_raso(x,y) for x,y in self._tiles_adjacentes(c))

    # Compatibilidade com IA/código anterior.
    def cidade_tem_agua_adjacente(self,c):
        return self.cidade_tem_agua_rasa_adjacente(c)

    def _spawn(self,c,tipo):
        dom=UNIDADES[tipo]['dominio']
        for x,y in self._tiles_adjacentes(c):
            if self.unidade_em(x,y) is None and self.cidade_em(x,y) is None and self.mundo.passavel_para(x,y,dom): return x,y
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
            self.mensagem=(f'{c.nome} iniciou {nome}: {c.turnos_producao_total} turno(s) '
                           f'com {c.producao_por_turno_inicio} de Produção/turno.')
        else:
            self.mensagem=motivo

    def adicionar_notificacao(self,texto):
        self.notificacoes.append(texto)

    def _abrir_proxima_notificacao(self):
        if self.notificacoes and self.modal is None:
            self.notificacao_atual=self.notificacoes.pop(0)
            self.modal='aviso'

    def _processar_cidade_turno(self, jogador, c, notificar=False):
        """Processa uma única cidade e devolve as mensagens geradas."""
        mensagens=[]
        r=self.rendimentos_cidade(c)
        # Ouro, Ciência e Fé são globais; Felicidade e Lealdade são locais da cidade.
        jogador.adicionar_recursos_globais(ouro=r.get('ouro',0), ciencia=r.get('ciencia',0), fe=r.get('fe',0))
        locais={
            'alimento':r.get('alimento',0), 'producao':0,
            'lealdade':r.get('lealdade',0), 'felicidade':r.get('felicidade',0),
            'ouro':0, 'ciencia':0, 'fe':0,
        }
        pop_anterior=c.populacao
        felicidade_anterior=c.felicidade
        cresceu, expansoes=c.adicionar_recursos(**locais)
        if cresceu:
            mensagens.append(f'{c.nome} cresceu para {c.populacao}')
            self.eventos.emitir(ON_CITY_GROWTH,self.turno,cidade_id=c.id,populacao_anterior=pop_anterior,populacao=c.populacao)
            if c.felicidade < felicidade_anterior and notificar:
                self.adicionar_notificacao(
                    f'{c.nome} cresceu para População {c.populacao}. A pressão urbana reduziu a Felicidade local '
                    f'de {felicidade_anterior} para {c.felicidade}.'
                )
        if expansoes:
            novos=self._expandir_territorio_cidade(c)
            texto_exp=f'{c.nome} expandiu suas fronteiras para raio {c.raio_territorio} (+{novos} tiles).'
            mensagens.append(texto_exp)
            self.eventos.emitir(ON_BORDER_EXPANDED,self.turno,cidade_id=c.id,raio=c.raio_territorio,novos_tiles=novos)
            if notificar: self.adicionar_notificacao(texto_exp)

        # Revolta e secessão são avaliadas antes da produção do turno.
        secedeu=self.verificar_estabilidade_cidade(c,notificar=notificar)
        if secedeu or c.dono_id != jogador.id:
            return mensagens

        # Estado EM REVOLTA já existe, mas por enquanto não bloqueia produção/economia.
        resultado=c.avancar_producao()
        if resultado:
            categoria,nome=resultado
            if categoria=='unidade':
                spawn=self._spawn(c,nome)
                if spawn:
                    self._adicionar_unidade(Unidade(nome,*spawn,jogador.id,self.gerador_ids.novo('U')))
                    texto=f'{c.nome} concluiu a unidade {nome}.'
                else:
                    texto=f'{c.nome} concluiu {nome}, mas não há quadrado válido livre para posicioná-la.'
            else:
                self.eventos.emitir(ON_BUILDING_COMPLETED,self.turno,cidade_id=c.id,construcao=nome,dono_id=jogador.id)
                texto=f'{c.nome} concluiu a construção {nome}.'
            mensagens.append(texto)
            if notificar: self.adicionar_notificacao(texto)
        return mensagens

    def iterar_cidades_jogador(self,jogador,notificar=False):
        """Itera cidade a cidade para o Turn Manager poder devolver a UI entre elas."""
        cidades=list(jogador.cidades)
        total=len(cidades)
        for indice,c in enumerate(cidades,1):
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
        if self.processando_turno:
            return
        if self.modal is not None:
            return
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
        """Gerador do Turn Manager. Cada yield devolve a UI ao Pygame."""
        self.eventos.emitir(ON_TURN_END,self.turno,ano=self.calendario.ano)
        self.status_processamento_turno='Encerrando seu turno — cidades humanas'
        for indice,total,cidade,novas in self.iterar_cidades_jogador(self.jogador_humano,notificar=True):
            self._mensagens_processamento_turno.extend(novas)
            self.status_processamento_turno=f'Encerrando seu turno — cidade {indice}/{total}: {cidade.nome}'
            yield
        if not self.jogador_humano.cidades:
            yield

        # Snapshot mantém a mesma semântica da v0.20: jogadores criados por
        # secessão durante este fechamento só começam a agir no turno seguinte.
        outros=[j for j in list(self.jogadores) if j is not self.jogador_humano]
        civs=[j for j in outros if j.tipo=='civilizacao']
        cidades_estado=[j for j in outros if j.tipo=='cidade_estado']
        barbaros=[j for j in outros if j.tipo=='barbaro']
        grupos=[
            ('Outras civilizações',civs),
            ('Cidades-Estado',cidades_estado),
            ('Bárbaros',barbaros),
        ]

        for nome_grupo, grupo in grupos:
            if not grupo:
                continue
            for indice_jogador, outro in enumerate(grupo,1):
                rotulo=self._rotulo_jogador_processamento(outro)
                self.status_processamento_turno=(
                    f'{nome_grupo} — {rotulo} ({indice_jogador}/{len(grupo)}): preparando unidades'
                )
                unidades=list(outro.unidades)
                for indice,u in enumerate(unidades,1):
                    u.novo_turno()
                    # Renovar movimento é barato; ainda assim devolvemos a UI em
                    # lotes para jogadores com muitos exércitos.
                    if indice % 8 == 0:
                        self.status_processamento_turno=(
                            f'{nome_grupo} — {rotulo}: preparando unidades {indice}/{len(unidades)}'
                        )
                        yield
                yield

                controlador=self.controladores_ia.get(outro.id)
                if controlador:
                    iterador=getattr(controlador,'iterar_turno',None)
                    if iterador:
                        for detalhe in iterador(self,outro):
                            self.status_processamento_turno=f'{nome_grupo} — {rotulo}: {detalhe}'
                            yield
                    else:
                        self.status_processamento_turno=f'{nome_grupo} — {rotulo}: decisões da IA'
                        controlador.jogar_turno(self,outro)
                        yield

                if outro.tipo != 'barbaro':
                    for indice_c,total_c,cidade,novas in self.iterar_cidades_jogador(outro,notificar=False):
                        self._mensagens_processamento_turno.extend(novas)
                        self.status_processamento_turno=(
                            f'{nome_grupo} — {rotulo}: cidade {indice_c}/{total_c} — {cidade.nome}'
                        )
                        yield

                self.status_processamento_turno=f'{nome_grupo} — {rotulo}: atualizando visão'
                self.atualizar_visibilidade_jogador(outro)
                yield

        self.status_processamento_turno='Atualizando efeitos temporários...'
        self._avancar_efeitos_temporarios()
        yield

        self.status_processamento_turno='Avançando calendário e preparando o novo turno...'
        self.turno += 1
        self.calendario.avancar()
        unidades_humanas=list(self.jogador_humano.unidades)
        for indice,u in enumerate(unidades_humanas,1):
            u.novo_turno()
            if indice % 12 == 0:
                yield
        self.eventos.emitir(ON_TURN_START,self.turno,ano=self.calendario.ano)
        yield

        self.status_processamento_turno='Atualizando mapa e Fog of War...'
        self.atualizar_visibilidade_todos()
        yield

        self.status_processamento_turno='Verificando novos contatos diplomáticos...'
        self.verificar_primeiros_contatos()
        yield

        self.status_processamento_turno='Turno concluído.'
        yield

    def _finalizar_processamento_turno(self):
        self.processando_turno=False
        self._gerador_processamento_turno=None
        mensagens=self._mensagens_processamento_turno
        self._mensagens_processamento_turno=[]
        self.status_processamento_turno=''
        self.mensagem='; '.join(mensagens[:3]) if mensagens else f'Turno {self.turno} — {self.calendario.texto}.'
        if self.modal is None:
            self._abrir_proxima_saudacao()
        if self.modal is None:
            self._abrir_proxima_notificacao()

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
        # Quebra texto pela largura real renderizada, preservando linhas manuais.
        if texto is None:
            return ['']
        resultado=[]
        for paragrafo in str(texto).split('\n'):
            if paragrafo == '':
                resultado.append('')
                continue
            palavras=paragrafo.split(' ')
            linha=''
            for palavra in palavras:
                teste=palavra if not linha else linha+' '+palavra
                if fonte.size(teste)[0] <= largura_max:
                    linha=teste
                else:
                    if linha:
                        resultado.append(linha)
                    if fonte.size(palavra)[0] > largura_max:
                        parte=''
                        for ch in palavra:
                            t=parte+ch
                            if parte and fonte.size(t)[0] > largura_max:
                                resultado.append(parte); parte=ch
                            else:
                                parte=t
                        linha=parte
                    else:
                        linha=palavra
            if linha:
                resultado.append(linha)
        return resultado or ['']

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
        for rect,txt in ((self.rect_menu_jogo,'Jogo'),(self.rect_menu_ajuda,'Ajuda')):
            surf=self.fonte_pequena.render(txt,True,(235,235,235)); self.tela.blit(surf,surf.get_rect(center=rect.center))

        # Linha 2: status, turno/ano e recursos gerais.
        pygame.draw.rect(self.tela,(39,43,49),(0,ALTURA_BARRA_MENU,self.largura_tela,ALTURA_BARRA_STATUS))
        if self.unidade_selecionada:
            u=self.unidade_selecionada
            mov=f'{u.movimento:.1f}'.rstrip('0').rstrip('.')
            status=f'{u.marcador} {u.tipo} | Mov {mov}/{u.movimento_max}'
            if u.fortificada: status+=' | Defesa'
            if u.capacidade_transporte: status+=f' | Carga {len(u.carga)}/{u.capacidade_transporte}'
        else:
            status=f'{self.jogador_humano.civilizacao}'
        # Status/turno usam tamanho 14 e posições calculadas pela largura real,
        # evitando sobreposição quando uma unidade possui descrição maior.
        fonte_barra = self.fonte_negrito
        surf_status = fonte_barra.render(status,True,(230,230,230))
        self.tela.blit(surf_status,(10,ALTURA_BARRA_MENU+7))
        tempo=f'T{self.turno} | {self.calendario.texto}'
        surf_tempo = fonte_barra.render(tempo,True,(245,225,180))
        x_tempo=max(250, 10 + surf_status.get_width() + 28)
        self.tela.blit(surf_tempo,(x_tempo,ALTURA_BARRA_MENU+7))
        estoque=self.totais_civilizacao(self.jogador_humano)
        taxa=self.taxas_civilizacao(self.jogador_humano)
        # Regra visual: número principal = estoque; (+X) = ganho por turno. Produção é capacidade/turno.
        felicidade_media=self.felicidade_media(self.jogador_humano)
        recursos=(
            f'{ICONES_RECURSOS["alimento"]} Alimento total {estoque["alimento"]} (+{taxa["alimento"]}) | '
            f'{ICONES_RECURSOS["producao"]} Produção total +{taxa["producao"]}/t | '
            f'{ICONES_RECURSOS["ouro"]} Ouro {estoque["ouro"]} (+{taxa["ouro"]}) | '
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
        controles_ativos=not self.processando_turno
        self.botao(self.rect_proximo_turno,'Próximo Turno',controles_ativos,(57,102,69) if controles_ativos else None)
        self.botao(self.rect_status_geral,'Status Geral',controles_ativos,(61,70,82) if controles_ativos else None)
        for rect,txt in ((self.rect_politica,'Política'),(self.rect_tecnologia,'Tecnologia'),(self.rect_religiao,'Religião'),(self.rect_economia,'Economia'),(self.rect_diplomacia,'Diplomacia'),(self.rect_militar,'Militar')):
            self.botao(rect,txt,controles_ativos)
        if controles_ativos and self.pode_fundar(): self.botao(self.rect_fundar,'Fundar Cidade',True,(128,88,48))
        elif controles_ativos and self.unidade_selecionada and self.unidade_selecionada.tipo=='Trabalhador':
            ativo=self.trabalhador_pode_melhorar(); self.botao(self.rect_fazenda,'Fazenda +1',ativo); self.botao(self.rect_pasto,'Pasto +1',ativo)
            self.botao(self.rect_estrada,'Estrada',self.trabalhador_pode_construir_estrada())

        if self.menu_aberto=='Jogo' and not self.processando_turno:
            pygame.draw.rect(self.tela,(49,53,60),(10,ALTURA_BARRA_MENU,155,120)); self._item_menu(self.rect_novo,'Novo'); self._item_menu(self.rect_salvar,'Salvar'); self._item_menu(self.rect_carregar,'Carregar'); self._item_menu(self.rect_sair,'Sair')
        elif self.menu_aberto=='Ajuda':
            pygame.draw.rect(self.tela,(49,53,60),self.rect_sobre); self._item_menu(self.rect_sobre,'Sobre')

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
        for a, b in self.mundo.rios:
            tiles_adjacentes = self.mundo._tiles_ao_lado_aresta_grade(a, b)
            if tiles_adjacentes and not any(t in j.explorado for t in tiles_adjacentes):
                continue
            p1, p2 = ponto_vertice(a), ponto_vertice(b)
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
            centro = (sx + TAMANHO_TILE // 2, sy + TAMANHO_TILE // 2)
            for dx, dy in VIZINHOS_8:
                viz = (x + dx, y + dy)
                if viz not in self.mundo.estradas or not self.mundo.dentro(*viz):
                    continue
                aresta = tuple(sorted(((x, y), viz)))
                if aresta in desenhadas:
                    continue
                desenhadas.add(aresta)
                vsx, vsy = self.tile_para_tela(*viz)
                destino = (vsx + TAMANHO_TILE // 2, vsy + TAMANHO_TILE // 2)
                vis = (x, y) in j.visivel or viz in j.visivel
                cor = cor_estrada if vis else tuple(int(v * .45) for v in cor_estrada)
                pygame.draw.line(self.tela, cor, centro, destino, 3)
                # Ponte automática quando uma estrada cruza exatamente uma borda com rio.
                if self.mundo.tem_rio_entre((x, y), viz):
                    mx = (centro[0] + destino[0]) // 2
                    my = (centro[1] + destino[1]) // 2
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
            dono=self.jogador_por_id(c.dono_id)
            for tile in self.territorio_cidade(c): territorios[tile]=dono.cor
        for y in range(y0,y1):
            for x in range(x0,x1):
                sx,sy=self.tile_para_tela(x,y); r=pygame.Rect(sx,sy,TAMANHO_TILE,TAMANHO_TILE)
                if (x,y) not in j.explorado:
                    pygame.draw.rect(self.tela,(3,3,5),r); continue
                cor=CORES_TERRENO[self.mundo.terreno(x,y)]
                if (x,y) not in j.visivel: cor=tuple(max(18,int(c*.36)) for c in cor)
                pygame.draw.rect(self.tela,cor,r); pygame.draw.rect(self.tela,COR_GRADE,r,1)
                if (x,y) in territorios: pygame.draw.rect(self.tela,territorios[(x,y)],r,2)
                if (x,y) in j.visivel:
                    simbolo_terreno=ICONES_TERRENO.get(self.mundo.terreno(x,y),'')
                    if simbolo_terreno:
                        ts=self.fonte_icone.render(simbolo_terreno,True,tuple(max(25,int(v*.62)) for v in cor))
                        self.tela.blit(ts,ts.get_rect(center=(sx+TAMANHO_TILE//2,sy+TAMANHO_TILE//2)))
                    variante=self.mundo.variante_em(x,y)
                    if variante and variante.get('icone'):
                        vs=self.fonte_icone.render(variante['icone'],True,(30,30,30))
                        self.tela.blit(vs,(sx+TAMANHO_TILE-vs.get_width()-2,sy+1))
                    mel=self.mundo.melhoria_em(x,y)
                    if mel:
                        mi=MELHORIAS.get(mel,{}).get('icone','•')
                        ms=self.fonte_icone.render(mi,True,(35,25,15)); self.tela.blit(ms,(sx+2,sy+TAMANHO_TILE-ms.get_height()+2))
        self.desenhar_infraestrutura()
        self.desenhar_acampamentos_barbaros(); self.desenhar_cidades(); self.desenhar_unidades(); self.tela.set_clip(None)

    def desenhar_acampamentos_barbaros(self):
        vis=self.jogador_humano.visivel
        for a in self.acampamentos_barbaros:
            if not a.ativo or (a.x,a.y) not in vis: continue
            sx,sy=self.tile_para_tela(a.x,a.y)
            r=pygame.Rect(sx+7,sy+7,TAMANHO_TILE-14,TAMANHO_TILE-14)
            pygame.draw.rect(self.tela,COR_BARBAROS,r,border_radius=3)
            pygame.draw.rect(self.tela,(230,190,150),r,2,border_radius=3)
            t=self.fonte_mini.render('B!',True,(255,235,205))
            self.tela.blit(t,t.get_rect(center=r.center))

    def desenhar_cidades(self):
        vis=self.jogador_humano.visivel
        for c in self.cidades:
            if (c.x,c.y) not in vis: continue
            dono=self.jogador_por_id(c.dono_id); sx,sy=self.tile_para_tela(c.x,c.y)
            pygame.draw.rect(self.tela,dono.cor,(sx+5,sy+5,TAMANHO_TILE-10,TAMANHO_TILE-10),border_radius=4)
            txt=self.fonte_icone_grande.render('◈',True,(255,255,255)); self.tela.blit(txt,txt.get_rect(center=(sx+17,sy+17)))
            estado = ' [REVOLTA]' if c.em_revolta else ''
            nome=self.fonte_pequena.render(f'{c.nome} ({c.populacao}){estado}',True,(255,255,255)); fundo=pygame.Rect(sx-2,sy-18,nome.get_width()+8,18); pygame.draw.rect(self.tela,dono.cor,fundo,border_radius=3); self.tela.blit(nome,(fundo.x+4,fundo.y+1))

    def desenhar_unidades(self):
        vis=self.jogador_humano.visivel
        for u in self.unidades:
            if u.esta_embarcada or (u.x,u.y) not in vis: continue
            dono=self.jogador_por_id(u.dono_id); sx,sy=self.tile_para_tela(u.x,u.y); centro=(sx+17,sy+17)
            pygame.draw.circle(self.tela,dono.cor,centro,13); pygame.draw.circle(self.tela,(245,245,245),centro,13,2)
            if u is self.unidade_selecionada: pygame.draw.rect(self.tela,(255,235,70),(sx+1,sy+1,TAMANHO_TILE-2,TAMANHO_TILE-2),3)
            t=self.fonte_marcador_unidade.render(u.marcador,True,(255,255,255)); self.tela.blit(t,t.get_rect(center=centro))
            if u.fortificada: self.tela.blit(self.fonte_mini.render('DF',True,(255,245,160)),(sx+1,sy+1))
            if u.capacidade_transporte and u.carga:
                self.tela.blit(self.fonte_mini.render(f'+{len(u.carga)}',True,(255,245,160)),(sx+1,sy+TAMANHO_TILE-11))

    def desenhar_barras_rolagem(self):
        lw,lh=self.mundo.largura*TAMANHO_TILE,self.mundo.altura*TAMANHO_TILE
        if lw>self.viewport.width:
            trilho=pygame.Rect(0,self.altura_tela-14,self.largura_tela-14,14); pygame.draw.rect(self.tela,(45,45,45),trilho); tam=max(30,int(trilho.width*self.viewport.width/lw)); maxo=lw-self.viewport.width; x=int(self.offset_x/maxo*(trilho.width-tam)) if maxo else 0; pygame.draw.rect(self.tela,(135,135,135),(x,trilho.y+2,tam,10),border_radius=3)
        if lh>self.viewport.height:
            trilho=pygame.Rect(self.largura_tela-14,TOPO_MAPA,14,self.altura_tela-TOPO_MAPA-14); pygame.draw.rect(self.tela,(45,45,45),trilho); tam=max(30,int(trilho.height*self.viewport.height/lh)); maxo=lh-self.viewport.height; y=trilho.y+(int(self.offset_y/maxo*(trilho.height-tam)) if maxo else 0); pygame.draw.rect(self.tela,(135,135,135),(trilho.x+2,y,10,tam),border_radius=3)

    # ---------- modais ----------
    def abrir_cidade(self,cidade):
        if cidade.dono_id!=0:
            self.mensagem=f'{cidade.nome} pertence a {self.jogador_por_id(cidade.dono_id).civilizacao}. Diplomacia/conquista virá depois.'; return
        self.selecionar_unidade(None); self.cidade_modal=cidade; self.modal='cidade'; self.menu_aberto=None

    def desenhar_modal_nome(self):
        caixa=pygame.Rect(self.largura_tela//2-230,self.altura_tela//2-105,460,210); pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        self.tela.blit(self.fonte_grande.render('Fundar Cidade',True,(245,245,245)),(caixa.x+30,caixa.y+25)); self.tela.blit(self.fonte.render('Digite o nome e pressione ENTER:',True,(220,220,220)),(caixa.x+30,caixa.y+70))
        self.rect_campo_nome=pygame.Rect(caixa.x+30,caixa.y+100,caixa.width-60,38); pygame.draw.rect(self.tela,(235,235,235),self.rect_campo_nome); self.tela.blit(self.fonte.render(self.campo_nome+'|',True,(30,30,30)),(self.rect_campo_nome.x+8,self.rect_campo_nome.y+8))
        self.rect_confirmar_nome=pygame.Rect(caixa.centerx-100,caixa.bottom-50,95,32); self.rect_cancelar_nome=pygame.Rect(caixa.centerx+5,caixa.bottom-50,95,32); self.botao(self.rect_confirmar_nome,'Fundar',bool(self.campo_nome.strip()),(57,102,69)); self.botao(self.rect_cancelar_nome,'Cancelar')

    def desenhar_modal_cidade(self):
        c=self.cidade_modal
        largura=min(940,self.largura_tela-30)
        altura=min(650,self.altura_tela-30)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(48,52,59),caixa,border_radius=10)
        self.rect_fechar_cidade=pygame.Rect(caixa.right-45,caixa.y+15,30,30); self.botao(self.rect_fechar_cidade,'X')

        titulo_cidade = f'{c.nome}' + (' — Capital' if c.capital else '') + f' — {self.jogador_humano.civilizacao}'
        self.desenhar_texto_quebrado(titulo_cidade,self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+18,caixa.width-90,2,caixa.y+54)
        r, detalhes=self.detalhamento_rendimentos_cidade(c)
        limite=c.limite_proxima_populacao(); prox_leal=c.proximo_limite_lealdade()

        estado=' | EM REVOLTA' if c.em_revolta else ''
        resumo=f'População: {c.populacao} | próximo alimento: {limite} | território: raio {c.raio_territorio}{estado}'
        self.desenhar_texto_quebrado(resumo,self.fonte_pequena,(220,220,220),caixa.x+25,caixa.y+58,caixa.width-50,1,caixa.y+84)

        recursos_cidade = [
            ('alimento', c.alimento, r['alimento'], 'local'), ('producao', None, r['producao'], 'local'),
            ('ouro', self.jogador_humano.ouro, r['ouro'], 'global'), ('ciencia', self.jogador_humano.ciencia, r['ciencia'], 'global'),
            ('fe', self.jogador_humano.fe, r['fe'], 'global'), ('lealdade', c.lealdade, r['lealdade'], 'local'),
            ('felicidade', c.felicidade, r['felicidade'], 'local'),
        ]
        colw=max(175,(caixa.width-50)//4)
        for i,(chave,estoque,ganho,escopo) in enumerate(recursos_cidade):
            if chave == 'producao': txt=f'Produção local: +{ganho}/turno'
            elif escopo == 'global': txt=f'{chave.capitalize()}: +{ganho}/turno → estoque global {estoque}'
            else:
                rotulo='Felicidade local' if chave=='felicidade' else ('Lealdade local' if chave=='lealdade' else chave.capitalize())
                txt=f'{rotulo}: {estoque}'
                if ganho: txt += f' ({ganho:+d}/turno)'
                if chave=='felicidade' and c.em_revolta: txt += ' — EM REVOLTA'
            px=caixa.x+25+(i%4)*colw; py=caixa.y+88+(i//4)*24
            self.desenhar_texto_quebrado(txt,self.fonte_negrito,(225,225,225),px,py,colw-8,0,py+22)

        yinfo=caixa.y+140
        leal_txt=(f'Próxima expansão por Lealdade: {prox_leal if prox_leal is not None else "máximo provisório"} | '
                  f'Felicidade é LOCAL; População 7+ reduz 1 por novo nível; -5 = EM REVOLTA; Lealdade -5 = secessão.')
        yinfo=self.desenhar_texto_quebrado(leal_txt,self.fonte_pequena,(205,190,225),caixa.x+25,yinfo,caixa.width-50,1,caixa.y+190)
        _, efeitos = self.modificadores_entorno_cidade(c)
        entorno='Entorno: '+(', '.join(efeitos) if efeitos else 'sem bônus/multas gerais')
        yinfo=self.desenhar_texto_quebrado(entorno,self.fonte_pequena,(190,210,230),caixa.x+25,yinfo,caixa.width-50,1,caixa.y+205)
        if c.producao_nome:
            prod=(f'Produção atual: {c.producao_nome} — {c.turnos_producao_restantes}/{c.turnos_producao_total} turno(s) restantes '
                  f'| custo {c.custo_producao_atual} | taxa fixada {c.producao_por_turno_inicio}/turno')
        else: prod='Produção atual: nenhuma'
        yinfo=self.desenhar_texto_quebrado(prod,self.fonte_pequena,(220,220,220),caixa.x+25,yinfo,caixa.width-50,1,caixa.y+225)

        x=caixa.x+25; y=max(caixa.y+225,yinfo+8)
        self.tela.blit(self.fonte_negrito.render('Construir Unidades',True,(240,240,240)),(x,y)); livre=c.producao_nome is None
        self.rect_producoes={}; yy=y+28
        for nome in ['Colono','Guerreiro','Trabalhador','Galé']:
            dados=UNIDADES[nome]; ok_req,_=MotorRequisitos.verificar(dados,self.jogador_humano,self,c); ativo=livre and ok_req
            if nome=='Colono': ativo=ativo and c.populacao>=dados.get('populacao_min',0)
            turnos=max(1,math.ceil(dados['custo_producao']/max(1,r['producao'])))
            rect=pygame.Rect(x,yy,280,32); self.rect_producoes[('unidade',nome)]=rect
            self.botao(rect,f'{nome} — {turnos} turno(s)',ativo); yy+=37
        yy+=8; self.tela.blit(self.fonte_negrito.render('Construir Construções',True,(240,240,240)),(x,yy)); yy+=27
        for nome in ['Templo','Muralha']:
            dados=CONSTRUCOES[nome]; ativo=livre and nome not in c.construcoes and self.jogador_humano.possui_tecnologia(dados.get('tecnologia'))
            turnos=max(1,math.ceil(dados['custo_producao']/max(1,r['producao'])))
            rect=pygame.Rect(x,yy,280,32); self.rect_producoes[('construcao',nome)]=rect
            self.botao(rect,f'{nome} — {turnos} turno(s)',ativo); yy+=37

        dx=caixa.x+min(525,caixa.width//2+45); largura_dir=caixa.right-dx-25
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
                var=self.mundo.variante_em(tx,ty)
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
            linhas.append('Estrada: ativa — movimento terrestre custa 50% neste tile.')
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
            bonus,_=self.mundo.bonus_melhoria_tile(x,y); ativos=[f'{nomes.get(k,k)} {v:+d}' for k,v in bonus.items() if v]
            linhas.append('Bônus efetivo da melhoria: '+(', '.join(ativos) if ativos else 'nenhum'))
        else:
            dona=self.cidade_dona_tile(x,y); linhas.append(f'Território: {dona.nome if dona else "não controlado"}')
        yy=caixa.y+78
        for linha in linhas:
            novo=self.desenhar_texto_quebrado(linha,self.fonte,(225,225,225),caixa.x+28,yy,largura_texto,2,caixa.bottom-25)
            if novo==yy: break
            yy=novo

    def desenhar_modal_status_geral(self):
        j = self.jogador_humano
        largura = min(1040, self.largura_tela - 30)
        altura = min(680, self.altura_tela - 30)
        caixa = pygame.Rect((self.largura_tela-largura)//2, (self.altura_tela-altura)//2, largura, altura)
        pygame.draw.rect(self.tela, (47,51,58), caixa, border_radius=10)
        pygame.draw.rect(self.tela, j.cor, caixa, 2, border_radius=10)
        self.rect_fechar_status = pygame.Rect(caixa.right-45, caixa.y+15, 30, 30)
        self.botao(self.rect_fechar_status, 'X')
        self.tela.blit(self.fonte_grande.render('Status Geral da Civilização', True, (245,235,190)), (caixa.x+24, caixa.y+18))

        estoque = self.totais_civilizacao(j)
        taxa = self.taxas_civilizacao(j)
        capital = self.capital_jogador(j)

        margem=24; gap=22
        largura_util=caixa.width-margem*2-gap*2
        larguras=[int(largura_util*.30), int(largura_util*.33)]
        larguras.append(largura_util-sum(larguras))
        xs=[caixa.x+margem, caixa.x+margem+larguras[0]+gap, caixa.x+margem+larguras[0]+gap+larguras[1]+gap]
        topo=caixa.y+62
        limite=caixa.bottom-48

        def cabecalho(texto,x):
            self.tela.blit(self.fonte_negrito.render(texto,True,(240,240,240)),(x,topo))

        def bloco_linhas(linhas,x,y,largura_col,cor=(220,220,220),entre=2):
            for linha in linhas:
                if y >= limite: break
                if linha=='':
                    y += self.fonte_pequena.get_linesize()//2
                    continue
                novo=self.desenhar_texto_quebrado(linha,self.fonte_pequena,cor,x,y,largura_col,entre,limite)
                if novo==y: break
                y=novo+2
            return y

        # COLUNA 1 — identidade/economia
        cabecalho('Identidade e economia',xs[0])
        linhas1=[
            f'Civilização: {j.civilizacao} | ID {j.uid}', f'Era: {j.era}',
            f'Turno/Ano: {self.turno} / {self.calendario.texto}', f'Seed do mapa: {self.mundo.seed}',
            f'Cidades: {len(j.cidades)} | Capital: {capital.nome if capital else "nenhuma"}',
            f'Unidades: {len([u for u in j.unidades if not u.esta_embarcada])}', '',
            f'Alimento: {estoque["alimento"]} estoque | +{taxa["alimento"]}/turno',
            f'Produção: +{taxa["producao"]}/turno (capacidade, não estoque)',
            f'Ouro global: {estoque["ouro"]} | +{taxa["ouro"]}/turno',
            f'Ciência global: {estoque["ciencia"]} | +{taxa["ciencia"]}/turno',
            f'Fé global: {estoque["fe"]} | +{taxa["fe"]}/turno',
            f'Lealdade: {estoque["lealdade"]} total | +{taxa["lealdade"]}/turno',
            f'Felicidade média: {self.felicidade_media(j):.1f} (indicador local por cidade)',
            f'Manutenção preparada: {self.custo_manutencao_jogador(j)} Ouro/turno (valores atuais = 0)',
            f'Pesquisa atual: {j.tecnologia_em_pesquisa or "nenhuma"} | Ciência investida: {j.ciencia_investida}',
        ]
        bloco_linhas(linhas1,xs[0],topo+28,larguras[0])

        # COLUNA 2 — cidades/unidades, com wrap por largura real
        cabecalho('Cidades e unidades',xs[1])
        linhas2=[]
        if j.cidades:
            for cidade in j.cidades:
                r=self.rendimentos_cidade(cidade)
                etiqueta='Capital' if cidade.capital else ('Conectada à Capital' if self.cidade_conectada_capital(cidade) else 'Sem ligação viária')
                linhas2.append(
                    f'{cidade.nome} [{cidade.id}] | Pop {cidade.populacao} | {etiqueta} | Bacia {self.mundo.cidade_na_bacia(cidade) or "-"} | '
                    f'Alimento +{r["alimento"]}, Produção +{r["producao"]}, Ouro +{r["ouro"]}, '
                    f'Ciência +{r["ciencia"]}, Fé +{r["fe"]}, Lealdade local {cidade.lealdade} (+{r["lealdade"]}/t), '
                    f'Felicidade local {cidade.felicidade}' + (' | EM REVOLTA' if cidade.em_revolta else '')
                )
        else:
            linhas2.append('Nenhuma cidade fundada.')
        linhas2.append('')
        contagem={}
        for u in j.unidades:
            contagem[u.tipo]=contagem.get(u.tipo,0)+1
        if contagem:
            linhas2.append('Unidades: ' + ', '.join(f'{tipo}: {qtd}' for tipo,qtd in sorted(contagem.items())))
        else:
            linhas2.append('Unidades: nenhuma.')
        bloco_linhas(linhas2,xs[1],topo+28,larguras[1],(218,225,218))

        # COLUNA 3 — bônus/causas. Nada é truncado horizontalmente; cada causa quebra linha.
        cabecalho('Bônus ativos e por quê',xs[2])
        bonus=self.linhas_bonus_status(j) or ['Nenhum bônus ativo.']
        y=topo+28
        exibidos=0
        for linha in bonus:
            antes=y
            y=bloco_linhas(['• '+linha],xs[2],y,larguras[2],(215,220,205),1)
            if y==antes or y>=limite:
                break
            exibidos+=1
        if exibidos < len(bonus) and y < limite:
            bloco_linhas([f'... e mais {len(bonus)-exibidos} bônus/causas.'],xs[2],y,larguras[2],(175,185,195),1)

        rodape='Barra principal: valor = estoque; (+X) = ganho/turno; Produção = capacidade atual/turno.'
        self.desenhar_texto_quebrado(rodape,self.fonte_pequena,(190,205,220),caixa.x+24,caixa.bottom-31,caixa.width-55,1,caixa.bottom-8)

    def desenhar_modal_saudacao(self):
        largura=min(680,self.largura_tela-40); altura=min(300,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        pygame.draw.rect(self.tela,(170,145,85),caixa,2,border_radius=10)
        dados=self.saudacao_atual or {'titulo':'Primeiro contato','texto':''}
        self.desenhar_texto_quebrado(dados.get('titulo','Primeiro contato'),self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+24,caixa.width-80,2,caixa.y+72)
        self.desenhar_texto_quebrado(dados.get('texto',''),self.fonte,(225,225,225),caixa.x+25,caixa.y+86,caixa.width-50,4,caixa.bottom-70)
        self.rect_fechar_saudacao=pygame.Rect(caixa.centerx-60,caixa.bottom-50,120,32); self.botao(self.rect_fechar_saudacao,'Continuar',True,(57,102,69))

    def desenhar_modal_diplomacia(self):
        largura=min(860,self.largura_tela-40); altura=min(620,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(47,51,58),caixa,border_radius=10)
        self.rect_fechar_diplomacia=pygame.Rect(caixa.right-45,caixa.y+15,30,30); self.botao(self.rect_fechar_diplomacia,'X')
        self.tela.blit(self.fonte_grande.render('Diplomacia',True,(245,235,190)),(caixa.x+25,caixa.y+20))
        self.desenhar_texto_quebrado('Somente povos encontrados no mapa aparecem aqui. Felicidade é local às cidades; Humor é a relação diplomática do outro povo com você.',
                                    self.fonte_pequena,(190,205,220),caixa.x+25,caixa.y+58,caixa.width-60,2,caixa.y+105)
        contatos=self.contatos_diplomacia_humano(); self.rects_conversar_diplomacia={}
        y=caixa.y+112
        if not contatos:
            self.desenhar_texto_quebrado('Nenhuma outra civilização ou cidade-estado foi encontrada até agora.',self.fonte,(220,220,220),caixa.x+25,y,caixa.width-50,3,caixa.bottom-55)
        for outro in contatos:
            if y+70>caixa.bottom-55: break
            tipo='Cidade-Estado' if outro.tipo=='cidade_estado' else 'Civilização'
            lider=(f' | Líder: {outro.lider_nome}' if outro.tipo=='civilizacao' and outro.lider_nome else '')
            humor_val=outro.humor_com(self.jogador_humano.uid)
            humor=Jogador.texto_humor(humor_val)
            linha=f'{outro.nome if outro.tipo=="cidade_estado" else outro.civilizacao} — {tipo}{lider}'
            self.desenhar_texto_quebrado(linha,self.fonte_negrito,(235,235,235),caixa.x+25,y,caixa.width-250,1,y+42)
            self.tela.blit(self.fonte_pequena.render(f'Humor: {humor} ({humor_val:+d})',True,(210,215,195)),(caixa.x+25,y+30))
            rect=pygame.Rect(caixa.right-150,y+12,110,32); self.botao(rect,'Conversar')
            self.rects_conversar_diplomacia[outro.uid]=rect
            y+=66

    def desenhar_modal_generico(self,titulo,linhas):
        largura=min(600,self.largura_tela-40); altura=min(360,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(50,54,61),caixa,border_radius=10)
        self.desenhar_texto_quebrado(titulo,self.fonte_grande,(245,235,190),caixa.x+25,caixa.y+25,caixa.width-50,1,caixa.y+70)
        y=caixa.y+78
        for l in linhas:
            y=self.desenhar_texto_quebrado(l,self.fonte,(220,220,220),caixa.x+25,y,caixa.width-50,3,caixa.bottom-60)
        self.rect_fechar_generico=pygame.Rect(caixa.centerx-50,caixa.bottom-48,100,32); self.botao(self.rect_fechar_generico,'Fechar')

    def desenhar_modal_aviso(self):
        largura=min(600,self.largura_tela-40); altura=min(240,self.altura_tela-40)
        caixa=pygame.Rect((self.largura_tela-largura)//2,(self.altura_tela-altura)//2,largura,altura)
        pygame.draw.rect(self.tela,(52,57,65),caixa,border_radius=10); pygame.draw.rect(self.tela,self.jogador_humano.cor,caixa,2,border_radius=10)
        self.tela.blit(self.fonte_grande.render('Aviso da civilização',True,(245,235,190)),(caixa.x+25,caixa.y+24))
        texto=self.notificacao_atual or ''
        self.desenhar_texto_quebrado(texto,self.fonte,(230,230,230),caixa.x+25,caixa.y+75,caixa.width-50,3,caixa.bottom-60)
        self.rect_fechar_aviso=pygame.Rect(caixa.centerx-55,caixa.bottom-50,110,32); self.botao(self.rect_fechar_aviso,'Continuar',True,(57,102,69))

    def tratar_click_mapa(self, pos, botao, duplo=False):
        tile = self.tela_para_tile(pos)
        if not tile:
            return
        x, y = tile
        if (x, y) not in self.jogador_humano.visivel:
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
                else:
                    self.selecionar_unidade(None)
                    self.mensagem = f'{cidade.nome}: nenhuma unidade fortificada. Duplo clique abre a cidade.'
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
        if self.modal=='nome_cidade':
            if e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE: self.modal=None
                elif e.key in (pygame.K_RETURN,pygame.K_KP_ENTER): self.confirmar_fundacao()
                elif e.key==pygame.K_BACKSPACE: self.campo_nome=self.campo_nome[:-1]
                elif e.unicode.isprintable() and len(self.campo_nome)<24: self.campo_nome+=e.unicode
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                if self.rect_confirmar_nome.collidepoint(e.pos) and self.campo_nome.strip(): self.confirmar_fundacao()
                elif self.rect_cancelar_nome.collidepoint(e.pos): self.modal=None
            return
        if self.modal=='cidade':
            if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: self.modal=None; self.cidade_modal=None
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                if self.rect_fechar_cidade.collidepoint(e.pos): self.modal=None; self.cidade_modal=None; return
                for chave,rect in self.rect_producoes.items():
                    if rect.collidepoint(e.pos): self.iniciar_producao(*chave); return
            return
        if self.modal=='ajuda':
            fechar=(e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE) or (e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_ajuda.collidepoint(e.pos))
            if fechar:
                self.modal=None; self.ajuda_contexto=None
            return
        if self.modal=='aviso':
            fechar=(e.type==pygame.KEYDOWN and e.key in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_ESCAPE)) or (e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_aviso.collidepoint(e.pos))
            if fechar:
                self.modal=None; self.notificacao_atual=None; self._abrir_proxima_notificacao()
            return
        if self.modal=='status_geral':
            fechar=(e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE) or (e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_status.collidepoint(e.pos))
            if fechar: self.modal=None
            return
        if self.modal=='saudacao':
            fechar=(e.type==pygame.KEYDOWN and e.key in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_ESCAPE)) or (e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_saudacao.collidepoint(e.pos))
            if fechar:
                self.modal=None; self.saudacao_atual=None
                self._abrir_proxima_saudacao()
                if self.modal is None: self._abrir_proxima_notificacao()
            return
        if self.modal=='diplomacia':
            if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: self.modal=None
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                if self.rect_fechar_diplomacia.collidepoint(e.pos): self.modal=None; return
                for uid,rect in self.rects_conversar_diplomacia.items():
                    if rect.collidepoint(e.pos):
                        outro=self.jogador_por_uid(uid)
                        self.mensagem=f'Conversa com {outro.nome if outro else uid}: opções diplomáticas serão adicionadas depois.'
                        return
            return
        if self.modal in ('sobre','politica','tecnologia','religiao','economia','militar'):
            if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: self.modal=None
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.rect_fechar_generico.collidepoint(e.pos): self.modal=None

    def mover_camera_teclado(self):
        if self.modal or self.processando_turno: return
        k=pygame.key.get_pressed()
        if k[pygame.K_LEFT] or k[pygame.K_a]: self.offset_x-=self.velocidade_scroll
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
                if self.modal: self.tratar_evento_modal(e); continue
                if e.type==pygame.MOUSEWHEEL: self.offset_y-=e.y*self.velocidade_scroll; self.limitar_camera()
                elif e.type==pygame.KEYDOWN:
                    if e.key==pygame.K_ESCAPE:
                        self.menu_aberto=None; self.selecionar_unidade(None)
                    elif e.key==pygame.K_SPACE:
                        self.proximo_turno()
                    elif e.key==pygame.K_b and self.pode_fundar():
                        self.fundar_cidade()
                elif e.type==pygame.MOUSEBUTTONDOWN:
                    pos=e.pos
                    if e.button==1 and self.rect_menu_jogo.collidepoint(pos): self.menu_aberto=None if self.menu_aberto=='Jogo' else 'Jogo'; continue
                    if e.button==1 and self.rect_menu_ajuda.collidepoint(pos): self.menu_aberto=None if self.menu_aberto=='Ajuda' else 'Ajuda'; continue
                    if self.menu_aberto=='Jogo' and e.button==1:
                        if self.rect_novo.collidepoint(pos): return 'novo'
                        if self.rect_salvar.collidepoint(pos): self.salvar_partida(); self.menu_aberto=None; continue
                        if self.rect_carregar.collidepoint(pos): self.carregar_partida(); self.menu_aberto=None; continue
                        if self.rect_sair.collidepoint(pos): return 'sair'
                        self.menu_aberto=None; continue
                    if self.menu_aberto=='Ajuda' and e.button==1:
                        if self.rect_sobre.collidepoint(pos): self.modal='sobre'
                        self.menu_aberto=None; continue
                    if e.button==1 and self.rect_status_geral.collidepoint(pos):
                        self.modal='status_geral'
                        self.menu_aberto=None
                        continue
                    if e.button==1 and self.rect_proximo_turno.collidepoint(pos): self.proximo_turno(); continue
                    modal_botoes=[
                        (self.rect_politica,'politica'),(self.rect_tecnologia,'tecnologia'),(self.rect_religiao,'religiao'),
                        (self.rect_economia,'economia'),(self.rect_diplomacia,'diplomacia'),(self.rect_militar,'militar')]
                    abriu=False
                    if e.button==1:
                        for rect,nome in modal_botoes:
                            if rect.collidepoint(pos): self.modal=nome; abriu=True; break
                    if abriu: continue
                    if e.button==1 and self.pode_fundar() and self.rect_fundar.collidepoint(pos): self.fundar_cidade(); continue
                    if e.button==1 and self.unidade_selecionada and self.unidade_selecionada.tipo=='Trabalhador':
                        if self.rect_fazenda.collidepoint(pos): self.construir_melhoria('Fazenda'); continue
                        if self.rect_pasto.collidepoint(pos): self.construir_melhoria('Pasto'); continue
                        if self.rect_estrada.collidepoint(pos): self.construir_estrada(); continue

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
                    self.tratar_click_mapa(pos,e.button,duplo)

            # Executa apenas um pequeno orçamento de IA por frame e volta a
            # renderizar imediatamente.
            self.processar_turno_incremental()
            self.mover_camera_teclado(); self.tela.fill((22,24,27)); self.desenhar_mapa(); self.desenhar_barras_rolagem(); self.desenhar_interface()
            msg=self.fonte_pequena.render(self.mensagem,True,(235,235,235)); fundo=pygame.Rect(8,self.altura_tela-38,min(msg.get_width()+16,self.largura_tela-30),24); pygame.draw.rect(self.tela,(35,38,43),fundo,border_radius=4); self.tela.blit(msg,(fundo.x+8,fundo.y+4))

            if self.processando_turno:
                self.desenhar_processamento_turno()

            if self.modal=='nome_cidade': self.desenhar_modal_nome()
            elif self.modal=='cidade': self.desenhar_modal_cidade()
            elif self.modal=='aviso': self.desenhar_modal_aviso()
            elif self.modal=='ajuda': self.desenhar_modal_ajuda()
            elif self.modal=='status_geral': self.desenhar_modal_status_geral()
            elif self.modal=='saudacao': self.desenhar_modal_saudacao()
            elif self.modal=='sobre': self.desenhar_modal_generico('Sobre o TLC CIV 0.22',['Fundação de sistemas: IDs estáveis, save/load versionado, recursos globais, eventos, requisitos e modificadores com escopo.','Atributos-base de combate e consultas de bacias preparados para as próximas etapas.'])
            elif self.modal=='politica': self.desenhar_modal_generico('Política',['Estrutura reservada para políticas e modificadores.'])
            elif self.modal=='tecnologia': self.desenhar_modal_generico('Tecnologia',[f'Era atual: {self.jogador_humano.era}',f'Tecnologias: {", ".join(sorted(self.jogador_humano.tecnologias))}',f'Ciência disponível: {self.jogador_humano.ciencia}',f'Pesquisa atual: {self.jogador_humano.tecnologia_em_pesquisa or "nenhuma"}',f'Ciência investida: {self.jogador_humano.ciencia_investida}'])
            elif self.modal=='religiao': self.desenhar_modal_generico('Religião',['Menu reservado para crenças, religiões e efeitos de Fé.'])
            elif self.modal=='economia': self.desenhar_modal_generico('Economia',['Menu reservado para Ouro, comércio, manutenção e rotas comerciais.'])
            elif self.modal=='diplomacia': self.desenhar_modal_diplomacia()
            elif self.modal=='militar': self.desenhar_modal_generico('Militar',['Menu reservado para forças armadas, exércitos e informações de combate.'])
            pygame.display.flip(); relogio.tick(60)
