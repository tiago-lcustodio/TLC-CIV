import unittest
from players import Jogador
from entities import Cidade


class TestProjetos(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]

    def test_pausa_e_retomada(self):
        c=self.c
        self.assertTrue(c.iniciar_producao('unidade','Guerreiro',self.j,2)[0])
        c.avancar_producao(4)
        self.assertTrue(c.cancelar_producao(self.j)[0])
        self.assertIsNone(c.producao_nome)
        self.assertEqual(c.progresso_pausado('unidade','Guerreiro'),4)
        self.assertTrue(c.iniciar_producao('unidade','Guerreiro',self.j,2)[0])
        self.assertEqual(c.producao_investida,4)
        self.assertEqual(c.avancar_producao(8),('unidade','Guerreiro'))
        self.assertFalse(c.projetos_pausados)

    def test_troca_atomica(self):
        c=self.c
        c.iniciar_producao('unidade','Guerreiro',self.j)
        c.avancar_producao(3)
        self.assertFalse(c.iniciar_producao('unidade','Colono',self.j)[0])
        self.assertEqual((c.producao_nome,c.producao_investida),('Guerreiro',3))
        self.assertTrue(c.iniciar_producao('unidade','Trabalhador',self.j)[0])
        self.assertEqual(c.producao_investida,0)
        self.assertEqual(c.progresso_pausado('unidade','Guerreiro'),3)

    def test_colono_custo_na_conclusao(self):
        c=self.c; c.populacao=2
        self.assertTrue(c.iniciar_producao('unidade','Colono',self.j)[0])
        self.assertEqual(c.populacao,2)
        self.assertIsNone(c.avancar_producao(14,pode_concluir=False))
        self.assertEqual(c.populacao,2)
        c.populacao=1
        self.assertIsNone(c.avancar_producao(0))
        c.populacao=2
        self.assertEqual(c.avancar_producao(0),('unidade','Colono'))
        self.assertEqual(c.populacao,1)

    def test_legado_pago_e_cancelamento(self):
        c=self.c; c.populacao=2
        c.iniciar_producao('unidade','Colono',self.j)
        c.populacao=1; c.producao_populacao_paga=1
        c.cancelar_producao(self.j)
        self.assertEqual(c.populacao,2)
        self.assertFalse(c.cancelar_producao(self.j)[0])
        self.assertEqual(c.populacao,2)

    def test_transferencia_descarta_projetos(self):
        c=self.c
        c.iniciar_producao('unidade','Guerreiro',self.j)
        c.avancar_producao(5)
        c.iniciar_producao('unidade','Trabalhador',self.j)
        c.descartar_projetos()
        self.assertIsNone(c.producao_nome)
        self.assertFalse(c.projetos_pausados)
