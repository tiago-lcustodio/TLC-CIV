import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Unidade
from events import GerenciadorEventos
import diplomacy as d
import combat


class TestWar(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.a.ouro=30
        self.a.unidades=[Unidade('Guerreiro',1,1,0)]
        self.b.unidades=[Unidade('Guerreiro',2,1,1)]
        self.a.visivel={(1,1),(2,1)}
        self.g=SimpleNamespace(turno=10,jogadores=[self.a,self.b],eventos=GerenciadorEventos(),
            unidades=self.a.unidades+self.b.unidades,jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i),
            adicionar_notificacao=lambda t:None,cidades=[],territorio_cidade=lambda c:c.tiles)
        d.registrar(self.g,self.a,self.b)

    def test_guerra_bilateral_e_combate(self):
        a,b=self.a.unidades[0],self.b.unidades[0]
        self.assertFalse(combat.verificar(self.g,a,b)[0])
        self.assertTrue(d.declarar_guerra(self.g,self.a,self.b)[0])
        self.assertTrue(d.em_guerra(self.b,self.a))
        self.assertTrue(combat.verificar(self.g,a,b)[0])
        self.assertFalse(d.declarar_guerra(self.g,self.a,self.b)[0])

    def test_cancela_acordos(self):
        d.presentear(self.g,self.a,self.b)
        self.assertTrue(d.propor_fronteiras(self.g,self.a,self.b)[0])
        d.declarar_guerra(self.g,self.a,self.b)
        self.assertNotIn(self.b.uid,self.a.fronteiras_abertas)
        self.assertNotIn(self.a.uid,self.b.fronteiras_abertas)
        self.assertFalse(d.presentear(self.g,self.a,self.b)[0])
        self.assertFalse(d.propor_fronteiras(self.g,self.a,self.b)[0])
        self.assertTrue(d.pode_entrar(self.a,self.b))

    def test_paz_e_tregua(self):
        d.declarar_guerra(self.g,self.a,self.b)
        self.assertFalse(d.propor_paz(self.g,self.a,self.b)[0])
        self.g.turno=15
        self.assertTrue(d.propor_paz(self.g,self.a,self.b)[0])
        self.assertFalse(d.em_guerra(self.a,self.b))
        self.assertFalse(d.pode_entrar(self.a,self.b))
        self.assertFalse(combat.hostis(self.g,0,1))
        self.assertEqual(d.tregua_restante(self.g,self.a,self.b),10)
        self.assertFalse(d.declarar_guerra(self.g,self.b,self.a)[0])
        self.g.turno=25
        self.assertTrue(d.declarar_guerra(self.g,self.b,self.a)[0])

    def test_recusa_paz(self):
        self.b.unidades.append(Unidade('Guerreiro',3,1,1))
        d.declarar_guerra(self.g,self.a,self.b)
        self.g.turno=15
        self.assertFalse(d.propor_paz(self.g,self.a,self.b)[0])
        self.g.turno=25
        self.assertTrue(d.propor_paz(self.g,self.a,self.b)[0])

    def test_nao_impoe_paz_humano(self):
        d.declarar_guerra(self.g,self.b,self.a)
        self.g.turno=40
        self.assertFalse(d.propor_paz(self.g,self.b,self.a)[0])
        self.assertTrue(d.em_guerra(self.a,self.b))

    def test_retirada_depois_da_paz(self):
        self.b.cidades=[SimpleNamespace(dono_id=1,tiles={(2,1),(2,2)})]
        self.g.cidades=self.b.cidades
        d.declarar_guerra(self.g,self.a,self.b)
        self.assertEqual(d.bloqueios_fronteira(self.g,self.a),set())
        self.g.turno=15
        d.propor_paz(self.g,self.a,self.b)
        self.assertEqual(d.limitar_rota(self.g,self.a,(2,1),[(1,1),(2,2)]),[(1,1)])

    def test_cpu_declara_por_rivalidade(self):
        self.a.cidades=[SimpleNamespace(dono_id=0,tiles={(1,1)})]
        self.b.cidades=[SimpleNamespace(dono_id=1,tiles={(2,1)})]
        self.b.unidades.extend(Unidade('Guerreiro',3,i,1) for i in range(3))
        self.b.humor_relacoes[self.a.uid]=-20
        self.g.turno=50
        d.processar_guerras_cpu(self.g)
        self.assertTrue(d.em_guerra(self.a,self.b))
