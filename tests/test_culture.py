import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade, Unidade
from events import GerenciadorEventos, ON_BORDER_EXPANDED
import culture
from timeline import CalendarioJogo

class TestCulture(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(120,60,40),'Romanos')
        self.b=Jogador(1,'B',(40,100,180),'Gregos',humano=False)
        self.c=Cidade('Roma',2,2,0,'C1')
        self.d=Cidade('Atenas',6,2,1,'C2')
        self.c.tiles_territorio={(2,2)}
        self.d.tiles_territorio={(6,2)}
        self.a.cidades=[self.c]; self.b.cidades=[self.d]
        self.g=SimpleNamespace(turno=1,jogadores=[self.a,self.b],cidades=[self.c,self.d],
            mundo=SimpleNamespace(dentro=lambda x,y:0<=x<9 and 0<=y<5,terreno=lambda x,y:'Grama'),
            unidades=[],acampamentos_barbaros=[],eventos=GerenciadorEventos(),notificacoes=[],calendario=CalendarioJogo(),adicionar_notificacao=lambda *a:None)

    def test_cultura_componentes(self):
        self.c.populacao=9
        self.c.construcoes=['Monumento','Templo','Biblioteca','Praça Pública']
        self.c.festival_ate=5
        self.assertEqual(culture.taxa(self.g,self.c),11)
        self.c.em_revolta=True
        self.assertEqual(culture.taxa(self.g,self.c),0)

    def test_expansao_gradual(self):
        self.c.cultura_total=40; self.c.cultura_reserva=40
        p=culture.proximo(self.g,self.c)
        culture.processar(self.g)
        self.assertEqual(len(self.c.tiles_territorio),2)
        self.assertIn(p,self.c.tiles_territorio)
        self.assertEqual(self.c.cultura_reserva,40-culture.custo(self.c,p))
        self.assertTrue(any(e.tipo==ON_BORDER_EXPANDED for e in self.g.eventos.historico))
        self.assertFalse(self.c.tiles_territorio & self.d.tiles_territorio)

    def test_lealdade_nao_expande(self):
        _,expansoes=self.c.adicionar_recursos(lealdade=1000)
        self.assertEqual(expansoes,0)
        self.assertEqual(self.c.raio_territorio,1)

    def test_empate_e_disputa_por_tile_unico(self):
        self.g.mundo.dentro=lambda x,y:y==2 and 2<=x<=4
        self.d.x=4; self.d.tiles_territorio={(4,2)}
        self.c.cultura_total=self.d.cultura_total=20
        self.c.cultura_reserva=self.d.cultura_reserva=20
        culture.processar(self.g)
        self.assertNotIn((3,2),self.c.tiles_territorio|self.d.tiles_territorio)
        self.d.construcoes=['Monumento']
        culture.processar(self.g)
        self.assertIn((3,2),self.d.tiles_territorio)
        self.assertNotIn((3,2),self.c.tiles_territorio)

    def test_sem_aquisicao_em_campamento_ou_unidade_rival(self):
        self.g.unidades=[Unidade('Guerreiro',2,1,1)]
        self.g.acampamentos_barbaros=[SimpleNamespace(x=1,y=2,ativo=True)]
        pts=culture.candidatos(self.g,self.c)
        self.assertNotIn((2,1),pts); self.assertNotIn((1,2),pts)
        self.assertNotIn((6,2),pts)

    def test_pressao_rival_e_limite(self):
        self.c.pressao_cultural={self.a.uid:5,self.b.uid:18}
        self.assertEqual(culture.pressao(self.g,self.c),(2,self.b.uid))
        self.assertEqual(culture.saldo_lealdade(self.g,self.c),-2)
        self.c.ocupacao_ate=5
        self.assertEqual(culture.saldo_lealdade(self.g,self.c),0)
        self.c.ocupacao_ate=0
        self.c.pressao_cultural[self.a.uid]=15
        self.assertEqual(culture.saldo_lealdade(self.g,self.c),0)

    def test_ocupacao_preserva_reserva(self):
        self.c.cultura_total=20; self.c.cultura_reserva=20
        self.c.ocupacao_ate=3
        culture.processar(self.g)
        self.assertEqual((self.c.cultura_total,self.c.cultura_reserva),(20,20))
        self.assertEqual(len(self.c.tiles_territorio),1)
        self.assertNotIn(self.a.uid,self.d.pressao_cultural)

    def test_save_legado_e_normalizacao(self):
        tiles=set(self.c.tiles_territorio)
        culture.carregar(self.g,self.c,{})
        self.assertEqual(self.c.cultura_total,0)
        self.assertEqual(self.c.tiles_territorio,tiles)
        culture.carregar(self.g,self.c,{'cultura_total':30,'cultura_reserva':90,'pressao_cultural':{self.a.uid:90,'invalido':10}})
        self.assertEqual(self.c.cultura_reserva,30)
        self.assertEqual(self.c.pressao_cultural,{self.a.uid:60})

    def test_contiguidade_e_agua_profunda(self):
        self.g.mundo.terreno=lambda x,y:'Água Profunda' if x==1 else 'Grama'
        pts=culture.candidatos(self.g,self.c)
        self.assertTrue(all(culture.distancia(self.c,p)==1 and p[0]!=1 for p in pts))
