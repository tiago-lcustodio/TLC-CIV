import unittest
from types import SimpleNamespace
from unittest.mock import patch

import economy
from data import UNIDADES, CONSTRUCOES, MELHORIAS
from entities import Cidade
from players import Jogador
from timeline import CalendarioJogo
from events import GerenciadorEventos, ON_TURN_START, ON_TURN_END
from turn_manager import sequencia_proximo_turno


class TestEconomy(unittest.TestCase):
    def setUp(self):
        self.jogador = Jogador(0, 'Teste', (0, 0, 0), 'Romanos')
        self.cidade = Cidade('Roma', 1, 1, 0, 'C1')
        self.jogador.cidades.append(self.cidade)

    def test_producao_dinamica(self):
        c = self.cidade
        self.assertTrue(c.iniciar_producao('construcao', 'Muralha', self.jogador, 2)[0])
        self.assertIsNone(c.avancar_producao(2))
        self.assertEqual(c.producao_investida, 2)
        self.assertIsNone(c.avancar_producao(0))
        self.assertEqual(c.producao_investida, 2)
        self.assertIsNone(c.avancar_producao(7))
        self.assertEqual(c.producao_investida, 9)
        self.assertEqual(c.avancar_producao(7), ('construcao', 'Muralha'))
        self.assertEqual(c.construcoes, ['Muralha'])
        self.assertEqual(c.producao_investida, 0)

    def test_unidade_sem_espaco(self):
        c = self.cidade
        self.assertTrue(c.iniciar_producao('unidade', 'Guerreiro', self.jogador)[0])
        self.assertIsNone(c.avancar_producao(100, pode_concluir=False))
        self.assertEqual(c.producao_investida, UNIDADES['Guerreiro']['custo_producao'])
        self.assertEqual(c.avancar_producao(0), ('unidade', 'Guerreiro'))
        self.assertIsNone(c.avancar_producao(100))

    def test_revolta_pausa(self):
        c = self.cidade
        c.em_revolta = True
        self.assertFalse(c.iniciar_producao('unidade', 'Guerreiro', self.jogador)[0])
        c.em_revolta = False
        self.assertTrue(c.iniciar_producao('unidade', 'Guerreiro', self.jogador)[0])
        c.avancar_producao(2)
        c.em_revolta = True
        self.assertIsNone(c.avancar_producao(100))
        self.assertEqual(c.producao_investida, 2)

    def test_estimativa_e_save_legado(self):
        self.assertIsNone(economy.estimar_turnos(12, 2, 0))
        self.assertEqual(economy.estimar_turnos(12, 2, 3), 4)
        self.assertEqual(economy.progresso_legado(12, 6, 2, 2), 8)
        self.assertEqual(economy.progresso_legado(12, 6, 0, 2), 12)

    def test_manutencao_e_deficit(self):
        c = self.cidade
        c.construcoes = ['Muralha']
        c.melhorias = [('Fazenda', 1, 1), ('Fazenda', 9, 9)]
        c.tiles_territorio = {(1, 1)}
        self.jogador.unidades = [SimpleNamespace(tipo='Guerreiro')]
        with patch.dict(UNIDADES['Guerreiro'], manutencao_ouro=2), patch.dict(CONSTRUCOES['Muralha'], manutencao_ouro=1), patch.dict(MELHORIAS['Fazenda'], manutencao_ouro=3):
            self.assertEqual(economy.custo_manutencao(self.jogador), 6)
        self.jogador.ouro = 4
        economy.aplicar_manutencao(self.jogador, 6)
        self.assertEqual(self.jogador.ouro, -2)
        self.assertFalse(self.jogador.gastar_recurso_global('ouro', 1))
        self.assertFalse(self.jogador.gastar_recurso_global('ouro', -3))
        self.jogador.adicionar_recursos_globais(ouro=5)
        self.assertTrue(self.jogador.gastar_recurso_global('ouro', 2))
        self.assertEqual(self.jogador.ouro, 1)

    def test_administracao_e_expansao_progressivas(self):
        j=self.jogador
        base=economy.custo_producao('unidade','Colono',j)
        for n in range(2,7):
            j.cidades.append(Cidade(str(n),n,1,j.id))
        self.assertEqual(economy.custo_administrativo(j),10)
        self.assertEqual(economy.custo_producao('unidade','Colono',j),base*2)
        self.assertEqual(economy.custo_manutencao(j),10)
        c=self.cidade
        c.populacao=1
        c.tiles_territorio={(x,2) for x in range(9)}
        c.melhorias=[('Fazenda',x,2) for x in range(9)]
        self.assertEqual(economy.custo_infraestrutura_ociosa(j),2)

    def test_politica_reduz_manutencao_militar(self):
        self.jogador.unidades=[SimpleNamespace(tipo='Cavalaria'),SimpleNamespace(tipo='Catapulta')]
        self.assertEqual(economy.custo_manutencao(self.jogador),2)
        self.jogador.politicas={'Exército profissional'}
        self.assertEqual(economy.custo_manutencao(self.jogador),1)

    def test_validacao_producao(self):
        c = self.cidade
        outro = Jogador(1, 'Outro', (1, 1, 1), 'Gregos')
        self.assertFalse(c.iniciar_producao('unidade', 'Guerreiro', outro)[0])
        self.assertFalse(c.iniciar_producao('invalida', 'Muralha', self.jogador)[0])
        self.assertFalse(c.iniciar_producao('unidade', 'Colono', self.jogador)[0])
        self.assertEqual(c.populacao, 1)

    def test_turno_incremental_manutencao(self):
        j = self.jogador
        j.ouro = 5
        j.cidades.clear()
        outro = Jogador(1, 'Outro', (1, 1, 1), 'Gregos', humano=False)
        vistos = []
        motor = GerenciadorEventos()
        motor.registrar(ON_TURN_START, lambda e: vistos.append(e.tipo))
        motor.registrar(ON_TURN_END, lambda e: vistos.append(e.tipo))
        jogo = SimpleNamespace(jogadores=[j, outro], jogador_humano=j, eventos=motor,
                               turno=1, calendario=CalendarioJogo(), controladores_ia={},
                               _mensagens_processamento_turno=[],
                               custo_manutencao_jogador=lambda jogador: 2,
                               iterar_cidades_jogador=lambda *a, **kw: iter(()),
                               _rotulo_jogador_processamento=lambda jogador: jogador.nome,
                               atualizar_visibilidade_jogador=lambda jogador: None,
                               _avancar_efeitos_temporarios=lambda: None,
                               atualizar_visibilidade_todos=lambda: None,
                               verificar_primeiros_contatos=lambda: None)
        etapas = list(sequencia_proximo_turno(jogo))
        self.assertGreater(len(etapas), 1)
        self.assertEqual(jogo.turno, 2)
        self.assertEqual(j.ouro, 3)
        self.assertEqual(outro.ouro, -2)
        self.assertEqual(vistos, [ON_TURN_END, ON_TURN_START])
