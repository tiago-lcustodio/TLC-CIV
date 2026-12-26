from world import VIZINHOS_8
from data import DIFICULDADES, UNIDADES
import ai_strategy as estrategia
import combat
import siege
import urban
import modernization
import ai_quality
import strategic_resources


class ControladorIA:
    """IA econômica e expansionista; cada yield devolve controle à interface."""
    def __init__(self,jogador_id):
        self.jogador_id=jogador_id

    def iterar_turno(self,jogo,jogador):
        jogo.atualizar_visibilidade_jogador(jogador)
        unidades=list(jogador.unidades)
        # Civis liberam espaços e executam projetos antes da reserva militar.
        def prioridade(u):
            tags=UNIDADES.get(u.tipo,{}).get('tags',[])
            return 0 if 'expansao' in tags else 1 if 'trabalho' in tags else 2 if 'trabalho_naval' in tags else 3 if 'reconhecimento' in tags else 4
        unidades.sort(key=prioridade)
        for indice,u in enumerate(unidades,1):
            if u not in jogador.unidades or u.esta_embarcada or u.movimento<=0:
                yield f'unidade {indice}/{len(unidades)}: aguardando'
                continue
            r=modernization.regra(u,jogador)
            if (not jogador.humano and r and jogador.ouro>=r['custo_ouro']+20
                    and all(strategic_resources.saldo_livre_planejamento(jogador,k)>=q
                            for k,q in strategic_resources.custo_unidade(r['destino']).items())):
                ok,_=modernization.executar(jogo,jogador,u)
                if ok:
                    yield f'unidade {indice}/{len(unidades)}: modernizada'
                    continue
            if combat.atacar_alvo_ia(jogo,jogador,u):
                yield f'unidade {indice}/{len(unidades)}: combate'
                continue
            if siege.atacar_cidade_ia(jogo,jogador,u):
                yield f'unidade {indice}/{len(unidades)}: cerco'
                continue
            custos,pais=estrategia.mapa_local(jogo,jogador,u)
            tags=UNIDADES.get(u.tipo,{}).get('tags',[])
            if not any(t in tags for t in ('expansao','trabalho','trabalho_naval')) and not ai_quality.aproveitar(jogo,jogador):
                yield f'unidade {indice}/{len(unidades)}: oportunidade ignorada'
                continue
            if 'expansao' in tags:
                detalhe=estrategia.agir_colono(jogo,jogador,u,custos,pais)
            elif 'trabalho' in tags or 'trabalho_naval' in tags:
                detalhe=estrategia.agir_trabalhador(jogo,jogador,u,custos,pais)
            elif 'reconhecimento' in tags:
                detalhe=estrategia.agir_explorador(jogo,jogador,u,custos,pais)
            else:
                detalhe=estrategia.agir_militar(jogo,jogador,u,custos,pais)
            yield f'unidade {indice}/{len(unidades)}: {detalhe}'
        cidades=list(jogador.cidades)
        for indice,c in enumerate(cidades,1):
            if not jogador.humano and c.felicidade<=-3:
                urban.celebrar(jogo,jogador,c)
            if not jogador.humano and c.producao_tipo=='unidade' and c.producao_investida>=c.custo_producao_atual:
                if not strategic_resources.verificar_unidade(jogador,c.producao_nome)[0]:
                    # The original progress is retained in paused projects.
                    c.cancelar_producao(jogador)
            escolha=estrategia.escolher_producao(jogo,jogador,c)
            if escolha:
                c.iniciar_producao(*escolha,jogador,jogo.rendimentos_cidade(c)['producao'],jogo)
            yield f'cidade {indice}/{len(cidades)}: {c.nome} — {c.producao_nome or "aguardando"}'

    def jogar_turno(self,jogo,jogador):
        for _ in self.iterar_turno(jogo,jogador):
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
        # Todos os povos são alvos potenciais, sem preferência pelo humano.
        alvos=set()
        for outro in jogo.jogadores:
            if outro.tipo=='barbaro': continue
            alvos.update((c.x,c.y) for c in outro.cidades)
            alvos.update((u.x,u.y) for u in outro.unidades if not u.esta_embarcada)
        return sorted(alvos)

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
        for p in jogo.mundo.vizinhos(unidade.x,unidade.y):
            if not jogo.mundo.passavel_para(*p, unidade.dominio):
                continue
            if jogo.mundo.distancia(p,acampamento) > 2:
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
        for p in jogo.mundo.vizinhos(unidade.x,unidade.y):
            if not jogo.mundo.passavel_para(*p, unidade.dominio):
                continue
            ocupante = jogo.unidade_em(*p)
            if ocupante is not None and ocupante is not unidade:
                continue
            # Aproximação não invade o centro urbano ou o tile do alvo.
            if p == alvo or jogo.cidade_em(*p) is not None:
                continue
            nova_dist = jogo.mundo.distancia(alvo,p)
            custo = jogo.mundo.custo_movimento((unidade.x, unidade.y), p, unidade.dominio)
            candidatos.append((nova_dist, custo, jogo.random.random(), p))

        if not candidatos:
            return
        candidatos.sort(key=lambda item: (item[0], item[1], item[2]))
        jogo.ordenar_movimento_unidade(unidade, candidatos[0][3])

    def iterar_turno(self, jogo, jogador):
        jogo.atualizar_visibilidade_jogador(jogador)
        alvos = self._alvos(jogo)
        unidades = list(jogador.unidades)
        total = len(unidades)
        if total == 0:
            yield 'sem unidades ativas'
            return

        for indice, unidade in enumerate(unidades, 1):
            if unidade not in jogador.unidades or unidade.movimento <= 0 or unidade.esta_embarcada:
                yield f'unidade {indice}/{total}: aguardando'
                continue

            camp=self._acampamento_origem(jogo,unidade)
            turno_ativacao = camp.turno_agressividade if camp else self._turno_agressividade_padrao(jogo)
            if jogo.turno < turno_ativacao:
                self._mover_perto_acampamento(jogo,unidade,camp)
                yield f'unidade {indice}/{total}: territorial até T{turno_ativacao}'
                continue

            if combat.atacar_alvo_ia(jogo,jogador,unidade):
                yield f'unidade {indice}/{total}: combate'
                continue
            if siege.atacar_cidade_ia(jogo,jogador,unidade):
                yield f'unidade {indice}/{total}: ataque urbano'
                continue
            if alvos:
                alvo=min(alvos,key=lambda p:(jogo.mundo.distancia(p,unidade),p))
                self._mover_em_direcao(jogo,unidade,alvo)
                yield f'unidade {indice}/{total}: agressiva'
            else:
                yield f'unidade {indice}/{total}: sem alvo'

    def jogar_turno(self, jogo, jogador):
        for _ in self.iterar_turno(jogo, jogador):
            pass
