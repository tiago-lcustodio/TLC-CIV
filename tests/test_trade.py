import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade
from events import GerenciadorEventos
import diplomacy
import trade


class TestTrade(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.d=Cidade('Atenas',6,1,1,'C2')
        self.a.cidades=[self.c]; self.b.cidades=[self.d]
        self.a.ouro=30; self.a.tecnologias.add('Comércio')
        self.c.construcoes=['Mercado']; self.a.explorado={(6,1)}
        self.g=SimpleNamespace(turno=10,jogadores=[self.a,self.b],
            cidades=[self.c,self.d],eventos=GerenciadorEventos(),
            cidade_por_id=lambda i:{'C1':self.c,'C2':self.d}.get(i),
            jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i),
            territorio_cidade=lambda c:c.tiles_territorio,
            adicionar_notificacao=lambda t:None)
        diplomacy.registrar(self.g,self.a,self.b)
        diplomacy.alterar_humor(self.b,self.a,15)
        diplomacy.propor_fronteiras(self.g,self.a,self.b)

    def criar(self):
        self.assertTrue(trade.criar(self.g,self.a,self.c,self.d)[0])

    def test_custo_e_limite(self):
        self.criar()
        self.assertEqual(self.a.ouro,20)
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])
        self.assertEqual(self.a.ouro,20)

    def test_requisitos(self):
        self.c.construcoes=[]
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])
        self.c.construcoes=['Mercado']
        self.a.tecnologias.discard('Comércio')
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])
        self.a.tecnologias.add('Comércio')
        self.a.explorado.clear()
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])

    def test_fronteiras(self):
        diplomacy.encerrar_fronteiras(self.g,self.a,self.b)
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])

    def test_receita_e_prazo(self):
        self.criar()
        self.assertEqual(trade.rendimentos(self.g),{0:3,1:1})
        self.assertEqual(self.a.ouro,20)
        for t in range(10,30):
            self.g.turno=t
            trade.processar(self.g)
        self.assertEqual((self.a.ouro,self.b.ouro),(80,20))
        self.g.turno=30
        trade.processar(self.g)
        self.assertEqual((self.a.ouro,self.b.ouro),(80,20))
        self.assertFalse(self.a.rotas_comerciais)

    def test_guerra_cancela(self):
        self.criar()
        diplomacy.declarar_guerra(self.g,self.a,self.b)
        self.assertFalse(self.a.rotas_comerciais)
        self.assertEqual(trade.rendimentos(self.g),{})

    def test_ocupacao_suspende(self):
        self.criar()
        self.d.ocupacao_ate=15
        self.assertEqual(trade.rendimentos(self.g),{})
        trade.processar(self.g)
        self.assertEqual(len(self.a.rotas_comerciais),1)
        self.g.turno=15
        self.assertEqual(trade.rendimentos(self.g),{0:3,1:1})

    def test_transferencia(self):
        self.criar()
        trade.cancelar_cidade(self.g,self.d)
        self.assertFalse(self.a.rotas_comerciais)
        self.assertEqual(self.a.ouro,20)

    def test_cpu(self):
        self.b.tecnologias.add('Comércio')
        self.d.construcoes=['Mercado']
        self.b.explorado={(1,1)}
        self.b.ouro=20
        trade.processar_cpu(self.g)
        self.assertEqual(len(self.b.rotas_comerciais),1)
        self.assertEqual(self.b.ouro,10)
