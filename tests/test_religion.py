import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade
from events import GerenciadorEventos, ON_RELIGION_FOUNDED
import religion as r
import diplomacy


class TestReligion(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.d=Cidade('Atenas',5,1,1,'C2')
        self.a.cidades=[self.c]; self.b.cidades=[self.d]
        self.c.construcoes=['Templo']; self.a.tecnologias.add('Cerimonial')
        self.a.fe=100; self.a.explorado={(5,1)}
        self.g=SimpleNamespace(turno=20,jogadores=[self.a,self.b],cidades=[self.c,self.d],
            eventos=GerenciadorEventos(),jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i),
            adicionar_notificacao=lambda t:None)

    def fundar(self):
        self.assertTrue(r.fundar(self.g,self.a,self.c,'Colheitas sagradas')[0])

    def test_fundacao_e_custo(self):
        r.validar_catalogo()
        self.fundar()
        self.assertEqual(self.a.fe,60)
        self.assertEqual(r.predominante(self.c),self.a.uid)
        self.assertEqual(self.a.religiao_fundada['cidade_sagrada'],'C1')
        self.assertEqual(r.bonus_cidade(self.g,self.c),{'alimento':1})
        self.assertFalse(r.fundar(self.g,self.a,self.c,'Hospitalidade')[0])
        self.assertTrue(any(e.tipo==ON_RELIGION_FOUNDED for e in self.g.eventos.historico))

    def test_requisitos(self):
        self.c.construcoes=[]
        self.assertFalse(r.fundar(self.g,self.a,self.c,'Hospitalidade')[0])
        self.c.construcoes=['Templo']
        self.a.fe=39
        self.assertFalse(r.fundar(self.g,self.a,self.c,'Hospitalidade')[0])
        self.a.fe=100
        self.c.ocupacao_ate=25
        self.assertFalse(r.fundar(self.g,self.a,self.c,'Hospitalidade')[0])

    def test_passiva_simultanea(self):
        self.fundar()
        terceira=Cidade('Corinto',9,1,1,'C3')
        self.g.cidades.append(terceira)
        self.d.pressao_religiosa[self.a.uid]=9
        r.processar(self.g)
        self.assertEqual(r.predominante(self.d),self.a.uid)
        self.assertFalse(terceira.pressao_religiosa)
        r.processar(self.g)
        self.assertEqual(terceira.pressao_religiosa[self.a.uid],1)

    def test_ativa_diplomacia_e_limite(self):
        self.fundar()
        self.assertFalse(r.difundir(self.g,self.a,self.d)[0])
        diplomacy.registrar(self.g,self.a,self.b)
        diplomacy.alterar_humor(self.b,self.a,15)
        diplomacy.propor_fronteiras(self.g,self.a,self.b)
        self.assertTrue(r.difundir(self.g,self.a,self.d)[0])
        self.assertEqual(self.a.fe,40)
        self.assertEqual(r.predominante(self.d),self.a.uid)
        self.assertFalse(r.difundir(self.g,self.a,self.d)[0])
        self.assertEqual(r.bonus_cidade(self.g,self.d),{'alimento':1})

    def test_empate_e_limite(self):
        self.fundar()
        self.d.pressao_religiosa={self.a.uid:10,self.b.uid:10}
        self.assertIsNone(r.predominante(self.d))
        self.assertFalse(r.bonus_cidade(self.g,self.d))
        self.d.pressao_religiosa={self.a.uid:100}
        r.processar(self.g)
        self.assertEqual(self.d.pressao_religiosa[self.a.uid],100)

    def test_conquista_nao_muda_religiao(self):
        self.fundar()
        self.c.dono_id=self.b.id
        self.a.cidades.clear()
        self.b.cidades.append(self.c)
        self.assertEqual(r.predominante(self.c),self.a.uid)
        self.assertEqual(r.bonus_cidade(self.g,self.c),{'alimento':1})

    def test_cpu_funda(self):
        self.b.fe=40
        self.b.tecnologias.add('Cerimonial')
        self.d.construcoes=['Templo']
        r.processar_cpu(self.g)
        self.assertTrue(self.b.religiao_fundada)
        self.assertEqual(self.b.fe,0)
        self.assertIsNone(self.a.religiao_fundada)

    def test_save_legado_e_pressao(self):
        self.assertIsNone(r.carregar_fundacao(None))
        self.assertEqual(r.carregar_pressao(self.g,{}),{})
        self.fundar()
        self.assertEqual(r.carregar_fundacao(self.a.religiao_fundada),self.a.religiao_fundada)
        self.assertEqual(r.carregar_pressao(self.g,{self.a.uid:120,'invalida':50}),{self.a.uid:100})

    def test_revolta_suspende_difusao(self):
        self.fundar()
        self.c.em_revolta=True
        r.processar(self.g)
        self.assertFalse(self.d.pressao_religiosa)
