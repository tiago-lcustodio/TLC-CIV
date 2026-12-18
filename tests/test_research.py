import unittest
from types import SimpleNamespace
from unittest.mock import patch

from data import TECNOLOGIAS
from entities import Cidade
from events import GerenciadorEventos, ON_TECH_RESEARCHED
from modifiers import MotorModificadores
from players import Jogador
from requirements import MotorRequisitos
import research


class TestResearch(unittest.TestCase):
    def setUp(self):
        self.j = Jogador(0, 'Teste', (0, 0, 0), 'Romanos')
        self.c = Cidade('Roma', 1, 1, 0, 'C1')
        self.j.cidades=[self.c]

    def test_sem_cidade_nao_pesquisa(self):
        self.j.cidades.clear()
        self.assertFalse(research.selecionar(self.j,'Agricultura')[0])
        self.assertFalse(research.disponiveis(self.j))
        self.j.cidades=[self.c]
        self.assertTrue(research.selecionar(self.j,'Agricultura')[0])

    def test_catalogo(self):
        research.validar_catalogo()
        ciclo = {'A': {'era': 'Antiga', 'custo_ciencia': 1, 'pre_requisitos': ['B']},
                 'B': {'era': 'Antiga', 'custo_ciencia': 1, 'pre_requisitos': ['A']}}
        with self.assertRaises(ValueError):
            research.validar_catalogo(ciclo)
        with self.assertRaises(ValueError):
            research.validar_catalogo({'A': {'era': 'Antiga', 'custo_ciencia': 1, 'pre_requisitos': ['X']}})

    def test_pre_requisitos(self):
        self.assertFalse(research.selecionar(self.j, 'Escrita')[0])
        self.assertFalse(research.selecionar(self.j, 'Inexistente')[0])
        self.assertTrue(research.selecionar(self.j, 'Agricultura')[0])
        self.assertFalse(research.selecionar(self.j, 'Escrita')[0])
        self.assertEqual(self.j.pesquisa_atual, 'Agricultura')
        self.j.tecnologias.update(['Agricultura', 'Cerimonial'])
        self.assertTrue(research.selecionar(self.j, 'Escrita')[0])

    def test_ciencia_conservada_e_evento(self):
        j = self.j
        eventos = GerenciadorEventos()
        self.assertTrue(research.selecionar(j, 'Agricultura')[0])
        j.ciencia = 2
        self.assertIsNone(research.processar(j, 1, eventos))
        self.assertEqual((j.ciencia, j.progresso_pesquisa), (0, 2))
        j.ciencia = 7
        self.assertEqual(research.processar(j, 2, eventos), 'Agricultura')
        self.assertEqual((j.ciencia, j.progresso_pesquisa), (3, 0))
        self.assertIsNone(j.pesquisa_atual)
        self.assertEqual(eventos.historico[0].tipo, ON_TECH_RESEARCHED)
        self.assertIsNone(research.processar(j, 3, eventos))
        self.assertEqual(len(eventos.historico), 1)

    def test_trocar_e_pausar(self):
        j = self.j
        research.selecionar(j, 'Agricultura')
        j.ciencia = 3
        research.processar(j, 1)
        research.selecionar(j, 'Agricultura')
        self.assertEqual(j.progresso_pesquisa, 3)
        research.selecionar(j, 'Navegação')
        self.assertEqual((j.ciencia, j.progresso_pesquisa), (3, 0))
        research.processar(j, 2)
        research.selecionar(j, None)
        self.assertEqual((j.ciencia, j.progresso_pesquisa), (3, 0))
        self.assertIsNone(j.pesquisa_atual)

    def test_desbloqueio_real(self):
        self.assertFalse(self.c.iniciar_producao('construcao', 'Templo', self.j)[0])
        research.selecionar(self.j, 'Cerimonial')
        self.j.ciencia = 8
        self.assertEqual(research.processar(self.j, 1), 'Cerimonial')
        self.assertTrue(self.c.iniciar_producao('construcao', 'Templo', self.j)[0])
        jogo = SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c: True)
        self.assertFalse(MotorRequisitos.verificar_item('unidade', 'Galé', self.j, jogo, self.c)[0])
        self.j.tecnologias.add('Navegação')
        self.assertTrue(MotorRequisitos.verificar_item('unidade', 'Galé', self.j, jogo, self.c)[0])

    def test_desbloqueio_declarativo(self):
        dados = {'era': 'Antiga', 'custo_ciencia': 1, 'desbloqueios': [{'tipo': 'melhoria', 'id': 'Fazenda'}]}
        with patch.dict(TECNOLOGIAS, {'Teste': dados}):
            self.assertFalse(MotorRequisitos.verificar_item('melhoria', 'Fazenda', self.j)[0])
            self.j.tecnologias.add('Teste')
            self.assertTrue(MotorRequisitos.verificar_item('melhoria', 'Fazenda', self.j)[0])

    def test_modificador_e_era(self):
        j = self.j
        j.tecnologias.add('Agricultura')
        self.assertEqual(MotorModificadores.aplicar(2, 'alimento_por_turno', j.modificadores(), 'cidade'), 3)
        j.tecnologias.update(['Cerimonial', 'Navegação', 'Escrita'])
        self.assertTrue(research.selecionar(j, 'Organização Cívica')[0])
        j.ciencia = 18
        self.assertEqual(research.processar(j, 1), 'Organização Cívica')
        self.assertEqual(j.era, 'Antiga')
        self.assertFalse(research.selecionar(j, 'Organização Cívica')[0])

    def test_ia(self):
        self.j.humano = False
        custo = sum(d['custo_ciencia'] for n,d in TECNOLOGIAS.items() if n not in self.j.tecnologias)
        quantidade = len(TECNOLOGIAS)-len(self.j.tecnologias)
        self.j.ciencia = custo + 48
        concluidas = []
        for turno in range(1, quantidade+1):
            self.assertIsNotNone(research.escolher_ia(self.j))
            concluidas.append(research.processar(self.j, turno))
        self.assertEqual(len(set(concluidas)), quantidade)
        self.assertEqual(self.j.era, 'Contemporânea')
        self.assertEqual(self.j.ciencia, 48)
        self.assertIsNone(research.escolher_ia(self.j))

    def test_estimativa(self):
        self.assertIsNone(research.estimativa(self.j, 'Agricultura', 0))
        self.assertEqual(research.estimativa(self.j, 'Agricultura', 2), 3)
        self.j.ciencia = 10
        self.assertEqual(research.estimativa(self.j, 'Agricultura', 0), 1)

    def test_ritmo_padrao_e_cobertura_minima_da_era(self):
        jogo=SimpleNamespace(configuracao={'ritmo_partida':'Padrão'})
        self.assertEqual(research.custo_ciencia('Agricultura',jogo),11)
        self.j.tecnologias.update(['Organização Cívica','Montaria'])
        ok,motivo=research.verificar_pesquisa(self.j,'Feudalismo',jogo)
        self.assertFalse(ok); self.assertIn('domínio da Era Antiga',motivo)
        antigas=[n for n,d in TECNOLOGIAS.items() if d['era']=='Antiga']
        self.j.tecnologias.update(antigas[:12])
        self.assertTrue(research.verificar_pesquisa(self.j,'Feudalismo',jogo)[0])


if __name__ == '__main__':
    unittest.main()
