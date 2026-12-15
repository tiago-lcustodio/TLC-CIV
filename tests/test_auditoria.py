import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade, Unidade
import auditoria
import diplomacy
from events import GerenciadorEventos


class TestAuditoria(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.c.tiles_territorio={(1,1),(1,2)}
        self.c.capital=True
        self.a.cidades=[self.c]
        self.a.capital_id='C1'
        self.u=Unidade('Guerreiro',1,2,0,'U1')
        self.a.unidades=[self.u]
        self.g=SimpleNamespace(turno=1,jogadores=[self.a,self.b],cidades=[self.c],
            unidades=[self.u],mundo=SimpleNamespace(dentro=lambda x,y:0<=x<10 and 0<=y<10,
            melhoria_em=lambda x,y:None),territorio_cidade=lambda c:c.tiles_territorio,
            eventos=GerenciadorEventos())

    def test_estado_consistente(self):
        self.assertEqual(auditoria.verificar(self.g),[])

    def test_dono_capital_e_vida_inconsistentes(self):
        self.a.capital_id='C9'
        self.u.vida=0
        self.u.dono_id=1
        erros=auditoria.verificar(self.g)
        self.assertTrue(any('capital inconsistente' in e for e in erros))
        self.assertTrue(any('vida inválida' in e for e in erros))
        self.assertTrue(any('registro inconsistente' in e for e in erros))

    def test_contatos_reciprocos(self):
        diplomacy.registrar(self.g,self.a,self.b)
        self.assertEqual(auditoria.verificar(self.g),[])
        self.b.contatos_diplomaticos.clear()
        self.assertTrue(any('não recíproco' in e for e in auditoria.verificar(self.g)))

    def test_territorio_sobreposto(self):
        d=Cidade('Atenas',1,2,1,'C2')
        d.capital=True; d.tiles_territorio={(1,2)}
        self.b.cidades=[d]; self.b.capital_id=d.id
        self.g.cidades.append(d)
        self.assertTrue(any('território sobreposto' in e for e in auditoria.verificar(self.g)))

    def test_metricas_e_eventos(self):
        linhas=auditoria.medir(self.g,0)
        self.assertEqual(len(linhas),2)
        self.assertEqual(linhas[0]['cidades'],1)
        self.assertEqual(linhas[0]['turno_concluido'],0)
        self.assertEqual(auditoria.resumo_eventos([{'tipo':'a'},{'tipo':'a'},{'tipo':'b'}]),{'a':2,'b':1})

    def test_politica_e_pressao_invalidas(self):
        self.a.politicas={'Agrarismo','Artesanato'}
        self.c.pressao_religiosa={'inexistente':101}
        erros=auditoria.verificar(self.g)
        self.assertTrue(any('excesso de políticas' in e for e in erros))
        self.assertTrue(any('pressão religiosa inválida' in e for e in erros))
