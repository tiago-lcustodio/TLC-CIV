"""Sequência incremental de turnos, independente do Pygame."""
from events import ON_TURN_START, ON_TURN_END
from economy import aplicar_manutencao
import research
import combat
import diplomacy
import diplomatic_offers
import siege
import trade
import policy
import government
import religion
import culture
import victory
import movement
import city_states
import diario
from catalog import descricao_modificadores
from data import TECNOLOGIAS
import worker_automation
import strategic_resources
import barbaros as sistema_barbaros


def sequencia_proximo_turno(self):
    """Gerador do Turn Manager. Cada yield devolve a UI ao Pygame."""
    outros=[j for j in self.jogadores if j is not self.jogador_humano]
    manutencoes=[(j, self.custo_manutencao_jogador(j)) for j in self.jogadores if j.tipo != 'barbaro']
    processadas=set()
    self.eventos.emitir(ON_TURN_END,self.turno,ano=self.calendario.ano)
    combat.curar_unidades(self.jogador_humano)
    self.status_processamento_turno='Encerrando seu turno — cidades humanas'
    for indice,total,cidade,novas in self.iterar_cidades_jogador(self.jogador_humano,notificar=True,processadas=processadas):
        self._mensagens_processamento_turno.extend(novas)
        self.status_processamento_turno=f'Encerrando seu turno — cidade {indice}/{total}: {cidade.nome}'
        yield
    if not self.jogador_humano.cidades:
        yield

    # Snapshot mantém a mesma semântica da v0.20: jogadores criados por
    # secessão durante este fechamento só começam a agir no turno seguinte.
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

            combat.curar_unidades(outro)
            if outro.tipo != 'barbaro':
                for indice_c,total_c,cidade,novas in self.iterar_cidades_jogador(outro,notificar=False,processadas=processadas):
                    self._mensagens_processamento_turno.extend(novas)
                    self.status_processamento_turno=(
                        f'{nome_grupo} — {rotulo}: cidade {indice_c}/{total_c} — {cidade.nome}'
                    )
                    yield

            self.status_processamento_turno=f'{nome_grupo} — {rotulo}: atualizando visão'
            self.atualizar_visibilidade_jogador(outro)
            yield

    # Pesquisa após todos os rendimentos: efeitos passam a valer no próximo turno.
    self.status_processamento_turno='Processando pesquisas...'
    for jogador in [self.jogador_humano] + outros:
        if jogador.tipo != 'civilizacao':
            continue
        if not jogador.humano:
            research.escolher_ia(jogador, self)
        antes = diario.desbloqueios(jogador,self) if jogador.humano and jogador.pesquisa_atual else set()
        era_anterior=jogador.era
        nome = research.processar(jogador, self.turno, self.eventos, self)
        if nome:
            texto=f'{jogador.civilizacao}: pesquisa concluída — {nome}.'
            self._mensagens_processamento_turno.append(texto)
            if jogador.humano:
                if jogador.era!=era_anterior:
                    self.calendario.alinhar_era(jogador.era)
                    self._nova_era_pendente={'era':jogador.era,'tecnologia':nome}
                sugestao=' Escolha a próxima pesquisa em Atividades.' if research.disponiveis(jogador,self) else ' Todas as tecnologias disponíveis foram pesquisadas.'
                novos=diario.desbloqueios(jogador,self)-antes
                desbloqueados=diario.texto_desbloqueios(novos)
                detalhe=f" Desbloqueios: {desbloqueados}." if desbloqueados else ""
                self.adicionar_notificacao(texto+detalhe+sugestao, tipo="tecnologia")
        yield

    self.status_processamento_turno='Processando rotas comerciais...'
    trade.processar(self)
    yield

    self.status_processamento_turno='Fechando balanços de ouro...'
    strategic_resources.processar(self)
    for jogador, custo in manutencoes:
        aplicar_manutencao(jogador, custo)
        yield

    self.status_processamento_turno='Atualizando efeitos temporários...'
    self._avancar_efeitos_temporarios()
    siege.reparar_cidades(self)
    self.status_processamento_turno='Difundindo religiões...'
    religion.processar(self)
    yield
    self.status_processamento_turno='Processando influência e vínculos de cidades-estado...'
    city_states.processar(self)
    yield
    self.status_processamento_turno='Difundindo cultura e expandindo fronteiras...'
    culture.processar(self)
    yield

    # Não iniciar o turno seguinte nem conceder ações extras após o resultado.
    if hasattr(self,'resultado_partida') and victory.encerrar_se_necessario(self):
        self.status_processamento_turno='Partida encerrada.'
        yield
        return

    self.status_processamento_turno='Avançando calendário e preparando o novo turno...'
    self.turno += 1
    self.calendario.avancar()
    unidades_humanas=list(self.jogador_humano.unidades)
    for indice,u in enumerate(unidades_humanas,1):
        u.novo_turno(preservar_rota=True)
        if indice % 12 == 0:
            yield
    self.eventos.emitir(ON_TURN_START,self.turno,ano=self.calendario.ano)
    yield

    self.status_processamento_turno='Atualizando mapa e Fog of War...'
    self.atualizar_visibilidade_todos()
    sistema_barbaros.tentar_ressurgimento(self)
    yield

    self.status_processamento_turno='Verificando novos contatos diplomáticos...'
    self.verificar_primeiros_contatos()
    diplomacy.contatos_cpu(self)
    diplomacy.processar_cpu(self)
    diplomatic_offers.processar(self)
    trade.sincronizar_locais(self)
    trade.processar_cpu(self)
    government.processar_cpu(self)
    policy.processar_cpu(self)
    religion.processar_cpu(self)
    yield

    self.status_processamento_turno='Continuando ordens de deslocamento...'
    houve_rotas=False
    for u in list(self.jogador_humano.unidades):
        if not u.rota: continue
        houve_rotas=True
        texto=movement.avancar(self,u)
        if not u.rota:
            if texto.startswith(f'{u.tipo} chegou') and not u.fortificada:
                diario.avisar_rotina(self,'rotas',f'{u.tipo}: {texto}')
            else:
                self.adicionar_notificacao(f'{u.tipo}: {texto}' if texto.startswith('Rota') else texto)
        self.atualizar_visibilidade_jogador(self.jogador_humano)
        yield
    if houve_rotas: self.verificar_primeiros_contatos()
    for u in list(self.jogador_humano.unidades):
        if not getattr(u,'automatizada',False): continue
        self.status_processamento_turno='Executando obras automatizadas...'
        anterior=getattr(u,'automacao_status','')
        texto=worker_automation.agir(self,self.jogador_humano,u)
        if texto.startswith(('Fazenda:','Pasto:','Mina:')):
            diario.avisar_rotina(self,'obras',f'Trabalhador: {texto}','unidade')
        elif texto.startswith('Automação pausada') and texto!=anterior:
            self.adicionar_notificacao(f'Trabalhador: {texto}','unidade')
        self.verificar_primeiros_contatos()
        yield
    self.status_processamento_turno='Turno concluído.'
    yield
