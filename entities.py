import math

from data import UNIDADES, CONSTRUCOES
from requirements import MotorRequisitos
from catalog import esta_obsoleto
from economy import estimar_turnos
import urban


class Unidade:
    def __init__(self, tipo, x, y, dono_id, entidade_id=None):
        dados = UNIDADES[tipo]
        self.tipo = tipo
        self.id = entidade_id
        self.x = x
        self.y = y
        self.dono_id = dono_id
        self.movimento_max = dados['movimento']
        self.movimento = float(self.movimento_max)
        self.rota = []
        self.fortificar_ao_chegar = False
        self.aguardando = False
        self.automatizada = False
        self.selecionada = False
        self.fortificada = False
        self.melhorias_max = dados.get('melhorias_max', 0)
        self.melhorias_construidas = 0
        self.embarcada_em = None
        self.carga = []
        self.forca = dados.get('forca', 0)
        self.defesa = dados.get('defesa', 0)
        self.vida_max = dados.get('vida_max', 100)
        self.vida = self.vida_max
        self.alcance = dados.get('alcance', 1)
        self.classe = dados.get('classe', 'outro')
        self.experiencia = 0
        self.nivel = 1
        self.modificadores_temporarios = []
        # Vínculo opcional com o acampamento que originou a unidade bárbara.
        self.origem_acampamento_id = None

    @property
    def icone(self):
        return UNIDADES[self.tipo].get('icone', UNIDADES[self.tipo].get('sigla', '?'))

    @property
    def sigla(self):
        return UNIDADES[self.tipo].get('sigla', '??')

    @property
    def letra(self):
        return UNIDADES[self.tipo].get('letra', self.tipo[:1].upper())

    @property
    def marcador(self):
        return UNIDADES[self.tipo].get('marcador', self.letra)

    @property
    def dominio(self):
        return UNIDADES[self.tipo]['dominio']

    @property
    def capacidade_transporte(self):
        return UNIDADES[self.tipo].get('capacidade_transporte', 0)

    @property
    def transporta_dominios(self):
        return UNIDADES[self.tipo].get('transporta_dominios', [])

    @property
    def esta_embarcada(self):
        return self.embarcada_em is not None

    def pode_embarcar(self, unidade):
        return (
            self.capacidade_transporte > len(self.carga)
            and unidade.dominio in self.transporta_dominios
            and unidade.dono_id == self.dono_id
            and unidade is not self
            and not unidade.esta_embarcada
        )

    def embarcar(self, unidade):
        if not self.pode_embarcar(unidade):
            return False
        unidade.embarcada_em = self
        unidade.automatizada=False
        unidade.cancelar_rota()
        unidade.movimento = 0
        unidade.fortificada = False
        self.carga.append(unidade)
        return True

    def desembarcar(self, unidade, x, y):
        if unidade not in self.carga:
            return False
        self.carga.remove(unidade)
        unidade.embarcada_em = None
        unidade.x = x
        unidade.y = y
        unidade.movimento = 0
        unidade.fortificada = False
        return True

    def definir_rota(self, rota):
        self.rota = list(rota)
        self.fortificar_ao_chegar = False
        self.aguardando = False
        if self.rota:
            self.fortificada = False

    def cancelar_rota(self):
        self.rota = []
        self.fortificar_ao_chegar = False

    def _sincronizar_carga(self):
        for unidade in self.carga:
            unidade.x = self.x
            unidade.y = self.y

    def mover_um_passo(self, custo=1.0):
        custo = float(custo)
        if self.movimento + 1e-9 < custo or not self.rota or self.esta_embarcada:
            return False
        self.x, self.y = self.rota.pop(0)
        self.movimento = max(0.0, self.movimento - custo)
        self._sincronizar_carga()
        return True

    def mover_ate_esgotar(self, custo_func=None):
        passos = 0
        while self.movimento > 1e-9 and self.rota:
            destino = self.rota[0]
            custo = custo_func((self.x, self.y), destino) if custo_func else 1.0
            if self.movimento + 1e-9 < custo:
                break
            if not self.mover_um_passo(custo):
                break
            passos += 1
        return passos

    def novo_turno(self,preservar_rota=False):
        self.aguardando=False
        if not self.esta_embarcada:
            self.movimento = float(self.movimento_max)
        if not preservar_rota or self.esta_embarcada or self.fortificada:
            self.cancelar_rota()

    def aguardar(self):
        if self.esta_embarcada: return False
        self.cancelar_rota()
        self.movimento=0
        self.aguardando=True
        self.automatizada=False
        self.fortificada=False
        return True

    def fortificar(self):
        if self.esta_embarcada:
            return
        self.fortificada = True
        self.automatizada=False
        self.aguardando = False
        self.movimento = 0
        self.cancelar_rota()

    def registrar_melhoria(self):
        if self.tipo != 'Trabalhador':
            return False
        self.melhorias_construidas += 1
        return self.melhorias_construidas >= self.melhorias_max

    @property
    def melhorias_restantes(self):
        if self.tipo != 'Trabalhador':
            return None
        return max(0, self.melhorias_max - self.melhorias_construidas)

    def adicionar_modificador_temporario(self, modificador):
        self.modificadores_temporarios.append(dict(modificador))

    def avancar_modificadores_temporarios(self):
        ativos=[]
        for mod in self.modificadores_temporarios:
            duracao=mod.get('duracao')
            if duracao is None:
                ativos.append(mod); continue
            duracao=int(duracao)-1
            if duracao>0:
                novo=dict(mod); novo['duracao']=duracao; ativos.append(novo)
        self.modificadores_temporarios=ativos


class AcampamentoBarbaro:
    def __init__(self, x, y, dono_id, entidade_id=None, turno_agressividade=20, max_guerreiros=1):
        self.id = entidade_id
        self.x = x
        self.y = y
        self.dono_id = dono_id
        self.ativo = True
        self.turno_agressividade = int(turno_agressividade)
        self.max_guerreiros = int(max_guerreiros)

    def agressivo_no_turno(self, turno):
        return int(turno) >= self.turno_agressividade



class Cidade:
    LIMITES_POPULACAO = [urban.custo_crescimento(i) for i in range(1,51)]

    def __init__(self, nome, x, y, dono_id, entidade_id=None):
        self.id = entidade_id
        self.nome = nome
        self.x = x
        self.y = y
        self.dono_id = dono_id
        self.construcoes = []
        self.producao_tipo = None
        self.producao_nome = None
        self.custo_producao_atual = 0
        self.producao_por_turno_inicio = 0
        self.turnos_producao_total = 0
        self.turnos_producao_restantes = 0
        self.producao_investida = 0
        self.projetos_pausados = {}
        self.fila_producao = []
        self.fila_suspensa = False
        self.governador = False
        self.producao_populacao_paga = 0
        self.populacao = 1
        self.alimento = 0
        self.producao = 0
        self.fe = 0
        self.ciencia = 0
        self.ouro = 0
        self.lealdade = 0
        self.felicidade = 3
        self.turnos_fome = 0
        self.conter_crescimento = False
        self.festival_ate = 0
        self.festival_disponivel = 0
        self.em_revolta = False
        self.capital = False
        self.melhorias = []
        self.raio_territorio = 1
        self.tiles_territorio = set()
        self.limites_lealdade_atingidos = set()
        self.modificadores_temporarios = []
        self.dano_cerco = 0
        self.ultimo_ataque = -1
        self.ocupacao_ate = 0
        self.pressao_religiosa = {}
        self.cultura_total = 0
        self.cultura_reserva = 0
        self.pressao_cultural = {}

    @property
    def resistencia_max(self):
        return 100+20*max(0,self.populacao-1)+sum(
            CONSTRUCOES.get(n,{}).get('resistencia_bonus',0) for n in set(self.construcoes))

    @property
    def resistencia(self):
        return max(1,self.resistencia_max-self.dano_cerco)

    def ocupada(self,turno):
        return turno<self.ocupacao_ate

    def limite_proxima_populacao(self):
        i = self.populacao - 1
        return self.LIMITES_POPULACAO[i] if 0 <= i < len(self.LIMITES_POPULACAO) else None

    def proximo_limite_lealdade(self):
        # Compatibilidade com chamadas legadas: os limiares não expandem mais.
        return None

    def adicionar_recursos(self, alimento=0, producao=0, fe=0, ciencia=0, ouro=0, lealdade=0, felicidade=None, permitir_crescimento=True):
        self.producao += producao
        self.fe += fe
        self.ciencia += ciencia
        self.ouro += ouro
        self.lealdade += lealdade
        if felicidade is not None: self.felicidade=felicidade
        cresceu=urban.avancar_demografia(self,alimento,permitir_crescimento)

        # A expansão deixou de depender da Lealdade; o fechamento cultural
        # disputa tiles neutros simultaneamente entre cidades.
        return cresceu, 0

    def adicionar_modificador_temporario(self, modificador):
        self.modificadores_temporarios.append(dict(modificador))

    def avancar_modificadores_temporarios(self):
        ativos=[]
        for mod in self.modificadores_temporarios:
            duracao=mod.get('duracao')
            if duracao is None:
                ativos.append(mod); continue
            duracao=int(duracao)-1
            if duracao>0:
                novo=dict(mod); novo['duracao']=duracao; ativos.append(novo)
        self.modificadores_temporarios=ativos

    def verificar_producao(self, categoria, nome, jogador, jogo=None, permitir_unidade_ativa=False):
        if self.dono_id != jogador.id:
            return False, 'A cidade não pertence ao jogador.'
        if self.em_revolta:
            return False, 'A cidade está em revolta.'
        if jogo is not None and self.ocupada(getattr(jogo,'turno',0)):
            return False, 'Cidade sob ocupação militar.'
        if categoria not in ('unidade', 'construcao'):
            return False, 'Categoria inválida.'
        if (categoria,nome)==(self.producao_tipo,self.producao_nome) and not (permitir_unidade_ativa and categoria=='unidade'):
            return False, 'Projeto já em andamento.'
        if categoria == 'unidade':
            dados = UNIDADES.get(nome)
            if not dados:
                return False, 'Unidade inválida.'
            if esta_obsoleto('unidade', nome, jogador):
                return False, f'{nome} tornou-se obsoleta e foi substituída por uma opção mais recente.'
            ok, motivo = MotorRequisitos.verificar_item(categoria, nome, jogador, jogo=jogo, cidade=self)
            if not ok:
                return False, motivo
            if self.populacao < dados.get('populacao_min', 0):
                return False, f'População insuficiente para produzir {nome}.'
            from strategic_resources import verificar_unidade
            ok,motivo=verificar_unidade(jogador,nome)
            if not ok: return False,motivo

        else:
            dados = CONSTRUCOES.get(nome)
            if not dados:
                return False, 'Construção inválida.'
            if esta_obsoleto('construcao', nome, jogador):
                return False, f'{nome} tornou-se obsoleta e foi substituída por uma opção mais recente.'
            if nome in self.construcoes:
                return False, f'{nome} já existe na cidade.'
            ok, motivo = MotorRequisitos.verificar_item(categoria, nome, jogador, jogo=jogo, cidade=self)
            if not ok:
                return False, motivo
            custo = dados['custo_producao']

        return True, ''

    def progresso_pausado(self,categoria,nome):
        return self.projetos_pausados.get(f'{categoria}:{nome}',0)

    def _limpar_producao(self):
        self.producao_tipo=self.producao_nome=None
        self.custo_producao_atual=self.producao_por_turno_inicio=0
        self.turnos_producao_total=self.turnos_producao_restantes=self.producao_investida=0
        self.producao_populacao_paga=0

    def cancelar_producao(self,jogador):
        if self.dono_id!=jogador.id or not self.producao_nome:
            return False,'Nenhuma produção própria em andamento.'
        chave=f'{self.producao_tipo}:{self.producao_nome}'
        if self.producao_investida:
            self.projetos_pausados[chave]=self.producao_investida
        # Somente saves legados podem ter pago população antecipadamente.
        self.populacao+=self.producao_populacao_paga
        self._limpar_producao()
        return True,'Produção pausada; progresso preservado.'

    def descartar_projetos(self):
        # Troca de dono: não herda projetos dependentes de tecnologia alheia.
        self._limpar_producao()
        self.projetos_pausados.clear()
        self.fila_producao.clear()
        self.fila_suspensa=False
        self.governador=False

    def iniciar_producao(self,categoria,nome,jogador,producao_por_turno=1,jogo=None):
        ok,motivo=self.verificar_producao(categoria,nome,jogador,jogo)
        if not ok: return False,motivo
        from economy import custo_producao
        custo=custo_producao(categoria,nome,jogador)
        taxa=max(0,int(producao_por_turno))
        if self.producao_nome: self.cancelar_producao(jogador)
        self.producao_investida=min(custo,self.projetos_pausados.pop(f'{categoria}:{nome}',0))
        turnos=estimar_turnos(custo,self.producao_investida,taxa) or 0
        self.producao_tipo = categoria
        self.producao_nome = nome
        self.custo_producao_atual = custo
        self.producao_por_turno_inicio = taxa
        self.turnos_producao_total = turnos
        self.turnos_producao_restantes = turnos
        return True, ''

    def avancar_producao(self, taxa=None, pode_concluir=True, jogador=None):
        if self.producao_nome is None or self.em_revolta:
            return None
        taxa = max(0, int(self.producao_por_turno_inicio if taxa is None else taxa))
        self.producao_investida = min(self.custo_producao_atual, self.producao_investida + taxa)
        self.turnos_producao_restantes = estimar_turnos(self.custo_producao_atual, self.producao_investida, taxa) or 0
        if self.producao_investida < self.custo_producao_atual or not pode_concluir:
            return None

        if self.producao_tipo=='unidade':
            dados=UNIDADES[self.producao_nome]
            from strategic_resources import custo_unidade, consumir_unidade
            if not self.producao_populacao_paga:
                consumo=dados.get('consome_populacao',0)
                if self.populacao<max(dados.get('populacao_min',0),consumo+1):
                    return None
            if custo_unidade(self.producao_nome):
                if jogador is None or jogador.id!=self.dono_id or not consumir_unidade(jogador,self.producao_nome):
                    return None
            if not self.producao_populacao_paga:
                self.populacao-=consumo
                if consumo:
                    self.alimento=min(self.alimento,urban.limite_reserva(self))
                    self.dano_cerco=min(self.dano_cerco,self.resistencia_max-1)
        resultado = (self.producao_tipo, self.producao_nome)
        if self.producao_tipo == 'construcao' and self.producao_nome not in self.construcoes:
            self.construcoes.append(self.producao_nome)

        self._limpar_producao()
        return resultado
