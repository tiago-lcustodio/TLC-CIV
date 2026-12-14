import unittest
from types import SimpleNamespace
from players import Jogador
from events import GerenciadorEventos
import diplomacy as d


class TestDiplomacy(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(0,0,0),'Romanos')
        self.b=Jogador(1,'B',(1,1,1),'Gregos',humano=False)
        self.a.ouro=40
        self.g=SimpleNamespace(turno=1,eventos=GerenciadorEventos(),jogadores=[self.a,self.b],
                               cidades=[],territorio_cidade=lambda c:c.tiles,
                               jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i))

    def test_contato_reciproco(self):
        self.assertFalse(d.conhecidos(self.a,self.b))
        self.assertTrue(d.registrar(self.g,self.a,self.b))
        self.assertTrue(d.conhecidos(self.a,self.b))
        self.assertFalse(d.registrar(self.g,self.b,self.a))
        self.assertEqual(len(self.g.eventos.historico),1)

    def test_presente_e_intervalo(self):
        d.registrar(self.g,self.a,self.b)
        self.assertTrue(d.presentear(self.g,self.a,self.b)[0])
        self.assertEqual((self.a.ouro,self.b.ouro),(30,10))
        self.assertEqual(self.b.humor_com(self.a.uid),15)
        self.assertFalse(d.presentear(self.g,self.a,self.b)[0])
        self.g.turno+=10
        self.assertTrue(d.presentear(self.g,self.a,self.b)[0])
        self.assertEqual(self.a.ouro+self.b.ouro,40)

    def test_sem_ouro_e_limite_humor(self):
        d.registrar(self.g,self.a,self.b)
        self.a.ouro=9
        self.assertFalse(d.presentear(self.g,self.a,self.b)[0])
        self.assertEqual(self.b.ouro,0)
        d.alterar_humor(self.b,self.a,120)
        self.assertEqual(self.b.humor_com(self.a.uid),100)

    def test_acordo_bilateral(self):
        d.registrar(self.g,self.a,self.b)
        self.assertFalse(d.propor_fronteiras(self.g,self.a,self.b)[0])
        d.presentear(self.g,self.a,self.b)
        self.assertTrue(d.propor_fronteiras(self.g,self.a,self.b)[0])
        self.assertTrue(d.fronteiras_abertas(self.b,self.a))
        self.assertTrue(d.encerrar_fronteiras(self.g,self.b,self.a)[0])
        self.assertFalse(d.fronteiras_abertas(self.a,self.b))

    def test_bloqueios_e_retirada(self):
        self.b.cidades=[SimpleNamespace(dono_id=1,tiles={(2,2),(2,3)})]
        self.g.cidades=self.b.cidades
        self.assertEqual(d.bloqueios_fronteira(self.g,self.a,(1,2)),{(2,2),(2,3)})
        self.assertEqual(d.bloqueios_fronteira(self.g,self.a,(2,2)),set())
        d.registrar(self.g,self.a,self.b)
        d.presentear(self.g,self.a,self.b)
        d.propor_fronteiras(self.g,self.a,self.b)
        self.assertEqual(d.bloqueios_fronteira(self.g,self.a),set())
        self.a.unidades=[SimpleNamespace(x=2,y=2,esta_embarcada=False)]
        self.assertFalse(d.encerrar_fronteiras(self.g,self.a,self.b)[0])
        self.a.unidades.clear()
        self.assertTrue(d.encerrar_fronteiras(self.g,self.a,self.b)[0])

    def test_barbaros(self):
        self.b.tipo='barbaro'
        self.assertFalse(d.registrar(self.g,self.a,self.b))
        self.assertFalse(d.presentear(self.g,self.a,self.b)[0])
        self.assertTrue(d.pode_entrar(self.b,self.a))

    def test_cpu_cpu(self):
        self.a.humano=False
        self.g.turno=10
        d.registrar(self.g,self.a,self.b)
        d.processar_cpu(self.g)
        self.assertTrue(d.fronteiras_abertas(self.a,self.b))
        self.assertEqual(self.a.ouro,30)

    def test_cpu_nao_decide_pelo_humano(self):
        self.g.turno=10
        d.registrar(self.g,self.a,self.b)
        d.alterar_humor(self.b,self.a,20)
        d.processar_cpu(self.g)
        self.assertFalse(d.fronteiras_abertas(self.a,self.b))

    def test_rota_nao_reentra_em_fronteira_fechada(self):
        self.b.cidades=[SimpleNamespace(dono_id=1,tiles={(2,2),(2,3)})]
        self.g.cidades=self.b.cidades
        self.assertEqual(d.limitar_rota(self.g,self.a,(2,2),[(1,2),(2,3)]),[(1,2)])
