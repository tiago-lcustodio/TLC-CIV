from world import VIZINHOS_8
from data import DIFICULDADES, UNIDADES, CONSTRUCOES
from requirements import MotorRequisitos


class ControladorIA:
    """IA civilizacional simples e isolada do motor.

    A partir da v0.21, o turno também pode ser consumido incrementalmente pelo
    Turn Manager. Cada ``yield`` devolve o controle ao loop do Pygame, evitando
    que dezenas de unidades/cidades sejam resolvidas dentro de um único frame.
    """
    def __init__(self, jogador_id):
        self.jogador_id = jogador_id

    def iterar_turno(self, jogo, jogador):
        unidades = list(jogador.unidades)
        total_unidades = len(unidades)
        for indice, unidade in enumerate(unidades, 1):
            if unidade.esta_embarcada:
                yield f'unidade {indice}/{total_unidades}: embarcada'
                continue
            if unidade.tipo == 'Colono' and unidade.movimento > 0 and not jogo.cidade_em(unidade.x, unidade.y):
                if len(jogador.cidades) == 0:
                    jogo.fundar_cidade_cpu(jogador, unidade)
                    yield f'unidade {indice}/{total_unidades}: fundou cidade'
                    continue
            if unidade.movimento > 0:
                jogo.mover_unidade_aleatoria(unidade)
            yield f'unidade {indice}/{total_unidades}: {unidade.tipo}'

        cidades = list(jogador.cidades)
        total_cidades = len(cidades)
        for indice, cidade in enumerate(cidades, 1):
            if cidade.producao_nome is None and not cidade.em_revolta:
                opcoes = []
                for categoria, catalogo in (('unidade', UNIDADES), ('construcao', CONSTRUCOES)):
                    for nome, dados in catalogo.items():
                        if categoria == 'construcao' and nome in cidade.construcoes:
                            continue
                        if cidade.populacao < dados.get('populacao_min', 0):
                            continue
                        if MotorRequisitos.verificar_item(categoria, nome, jogador, jogo, cidade)[0]:
                            opcoes.append((categoria, nome))
                taxa = jogo.rendimentos_cidade(cidade)['producao']
                if opcoes and taxa > 0:
                    categoria, nome = jogo.random.choice(opcoes)
                    cidade.iniciar_producao(categoria, nome, jogador, taxa, jogo)
            yield f'cidade {indice}/{total_cidades}: {cidade.nome}'

    def jogar_turno(self, jogo, jogador):
        # Compatibilidade com chamadas antigas/testes: consome o iterador inteiro.
        for _ in self.iterar_turno(jogo, jogador):
            pass


class ControladorBarbaro:
    """IA bárbara leve com fase territorial e fase agressiva.

    Até o turno de agressividade do acampamento, os Guerreiros permanecem perto
    de sua origem. Depois disso passam a se aproximar dos alvos conhecidos sem
    pathfinding global pesado.
    """
    def __init__(self, jogador_id):
        self.jogador_id = jogador_id

    def _alvos(self, jogo):
        alvos = []
        humano = jogo.jogador_humano
        alvos.extend((c.x, c.y) for c in humano.cidades)
        alvos.extend((u.x, u.y) for u in humano.unidades if not u.esta_embarcada)
        if not alvos:
            for outro in jogo.jogadores:
                if outro.tipo == 'barbaro':
                    continue
                alvos.extend((c.x, c.y) for c in outro.cidades)
                alvos.extend((u.x, u.y) for u in outro.unidades if not u.esta_embarcada)
        return alvos

    def _acampamento_origem(self, jogo, unidade):
        cid = getattr(unidade, 'origem_acampamento_id', None)
        if cid:
            return next((a for a in jogo.acampamentos_barbaros if a.id == cid and a.ativo), None)
        return None

    def _turno_agressividade_padrao(self, jogo):
        return int(DIFICULDADES.get(jogo.configuracao.get('dificuldade', 'Padrão'), {}).get('turno_agressividade_barbaros', 20))

    def _mover_perto_acampamento(self, jogo, unidade, acampamento):
        # Antes da ativação os bárbaros são territoriais: às vezes ficam parados e,
        # quando se movem, não passam de raio 2 em torno do acampamento.
        if acampamento is None or jogo.random.random() < 0.45:
            return
        candidatos=[]
        for dx,dy in VIZINHOS_8:
            p=(unidade.x+dx, unidade.y+dy)
            if not jogo.mundo.dentro(*p) or not jogo.mundo.passavel_para(*p, unidade.dominio):
                continue
            if max(abs(p[0]-acampamento.x), abs(p[1]-acampamento.y)) > 2:
                continue
            ocupante=jogo.unidade_em(*p)
            if ocupante is not None and ocupante is not unidade:
                continue
            if jogo.cidade_em(*p) is not None:
                continue
            custo=jogo.mundo.custo_movimento((unidade.x,unidade.y),p,unidade.dominio)
            candidatos.append((custo,jogo.random.random(),p))
        if candidatos:
            candidatos.sort(key=lambda item:(item[0],item[1]))
            jogo.ordenar_movimento_unidade(unidade,candidatos[0][2])

    def _mover_em_direcao(self, jogo, unidade, alvo):
        candidatos = []
        for dx, dy in VIZINHOS_8:
            p = (unidade.x + dx, unidade.y + dy)
            if not jogo.mundo.dentro(*p) or not jogo.mundo.passavel_para(*p, unidade.dominio):
                continue
            ocupante = jogo.unidade_em(*p)
            if ocupante is not None and ocupante is not unidade:
                continue
            # Não entra diretamente em cidade/unidade-alvo antes de o combate existir.
            if p == alvo:
                continue
            nova_dist = abs(alvo[0] - p[0]) + abs(alvo[1] - p[1])
            custo = jogo.mundo.custo_movimento((unidade.x, unidade.y), p, unidade.dominio)
            candidatos.append((nova_dist, custo, jogo.random.random(), p))

        if not candidatos:
            return
        candidatos.sort(key=lambda item: (item[0], item[1], item[2]))
        jogo.ordenar_movimento_unidade(unidade, candidatos[0][3])

    def iterar_turno(self, jogo, jogador):
        alvos = self._alvos(jogo)
        unidades = list(jogador.unidades)
        total = len(unidades)
        if total == 0:
            yield 'sem unidades ativas'
            return

        for indice, unidade in enumerate(unidades, 1):
            if unidade.movimento <= 0 or unidade.esta_embarcada:
                yield f'unidade {indice}/{total}: aguardando'
                continue

            camp=self._acampamento_origem(jogo,unidade)
            turno_ativacao = camp.turno_agressividade if camp else self._turno_agressividade_padrao(jogo)
            if jogo.turno < turno_ativacao:
                self._mover_perto_acampamento(jogo,unidade,camp)
                yield f'unidade {indice}/{total}: territorial até T{turno_ativacao}'
                continue

            if alvos:
                alvo=min(alvos,key=lambda p:abs(p[0]-unidade.x)+abs(p[1]-unidade.y))
                self._mover_em_direcao(jogo,unidade,alvo)
                yield f'unidade {indice}/{total}: agressiva'
            else:
                yield f'unidade {indice}/{total}: sem alvo'

    def jogar_turno(self, jogo, jogador):
        for _ in self.iterar_turno(jogo, jogador):
            pass
