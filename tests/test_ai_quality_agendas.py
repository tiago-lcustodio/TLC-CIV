import unittest
from types import SimpleNamespace

import agendas
import ai_quality
import leaders
from players import Jogador


class Rng:
    def __init__(self,valores): self.valores=iter(valores)
    def random(self): return next(self.valores)
    def randrange(self,a,b=None): return a


class TestAIQualityAgendas(unittest.TestCase):
    def jogador(self,dificuldade='Padrão',civ='Romanos',lider='Marcus'):
        return Jogador(1,'CPU',(1,2,3),civ,False,dificuldade,lider_id=f'{civ}:{lider}')

    def test_dificil_sempre_escolhe_melhor(self):
        j=self.jogador('Difícil')
        self.assertEqual(ai_quality.escolher(SimpleNamespace(random=Rng([])),j,['ótima','regular','ruim']),'ótima')

    def test_padrao_pode_escolher_segunda_opcao(self):
        j=self.jogador('Padrão')
        g=SimpleNamespace(random=Rng([.9,.9]))
        self.assertEqual(ai_quality.escolher(g,j,['ótima','regular','ruim']),'regular')

    def test_facil_pode_perder_oportunidade(self):
        j=self.jogador('Fácil')
        self.assertIsNone(ai_quality.escolher(SimpleNamespace(random=Rng([.1])),j,['ótima']))

    def test_decisao_critica_nao_e_omitida(self):
        j=self.jogador('Fácil')
        g=SimpleNamespace(random=Rng([.9,.9]))
        self.assertEqual(ai_quality.escolher(g,j,['ótima','regular'],critica=True),'regular')

    def test_agendas_combinam_povo_e_lider(self):
        agendas.validar_catalogo()
        militar=self.jogador(civ='Romanos',lider='Marcus')
        construtor=self.jogador(civ='Romanos',lider='Lucius')
        self.assertEqual(agendas.civilizacao(militar)['nome'],'Ordem imperial')
        self.assertNotEqual(agendas.lider(militar)['nome'],agendas.lider(construtor)['nome'])
        self.assertIn('•',agendas.resumo(militar))

    def test_agenda_civilizacional_altera_preferencia_nao_rendimento(self):
        romano=self.jogador(civ='Romanos',lider='Marcus')
        fenicio=self.jogador(civ='Fenícios',lider='Hiram')
        self.assertGreater(agendas.bonus_producao(fenicio,{'tags':['ouro']}),
                           agendas.bonus_producao(romano,{'tags':['ouro']}))
        self.assertFalse(any(m.get('origem')=='agenda' for m in romano.modificadores()))
        self.assertIn('Ordem imperial',agendas.resumo(romano))

    def test_cidade_estado_nao_exibe_agenda_ausente(self):
        estado=Jogador(2,'Esparta',(1,2,3),'Cidade-Estado',False,tipo='cidade_estado')
        self.assertEqual(agendas.resumo(estado),'Cidade-estado independente')


if __name__=='__main__': unittest.main()
