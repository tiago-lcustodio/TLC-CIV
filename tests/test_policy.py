import unittest
from types import SimpleNamespace
from data import POLITICAS, UNIDADES
from players import Jogador
from entities import Cidade, Unidade
from events import GerenciadorEventos, ON_POLICY_CHANGED
from modifiers import MotorModificadores
import policy
import combat


class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.g=SimpleNamespace(turno=10,jogadores=[self.j],eventos=GerenciadorEventos(),
                               jogador_por_id=lambda i:self.j if i==0 else None)

    def test_catalogo(self):
        policy.validar_catalogo()
        self.assertGreaterEqual(len(POLITICAS),10)
        self.assertIn("Bem-estar cívico",POLITICAS)
        self.assertFalse(policy.disponiveis(self.j))

    def test_requisitos(self):
        self.assertFalse(policy.adotar(self.g,self.j,'Agrarismo')[0])
        self.j.tecnologias.add('Agricultura')
        self.assertTrue(policy.adotar(self.g,self.j,'Agrarismo')[0])
        self.assertEqual(self.j.politicas,{'Agrarismo'})
        self.assertEqual(self.g.eventos.historico[-1].tipo,ON_POLICY_CHANGED)

    def test_troca_e_intervalo(self):
        self.j.tecnologias.update(['Agricultura','Escrita'])
        policy.adotar(self.g,self.j,'Agrarismo')
        self.assertFalse(policy.adotar(self.g,self.j,'Patrocínio do saber')[0])
        self.assertEqual(policy.restantes(self.g,self.j),10)
        self.g.turno=20
        self.assertTrue(policy.adotar(self.g,self.j,'Patrocínio do saber')[0])
        self.assertEqual(self.j.politicas,{'Patrocínio do saber'})
        self.assertFalse(policy.adotar(self.g,self.j,'Patrocínio do saber')[0])

    def test_efeito_economico_e_remocao(self):
        self.j.tecnologias.update(['Agricultura','Escrita'])
        aplicar=lambda atributo:MotorModificadores.aplicar(1,atributo,self.j.modificadores(),'cidade')
        base=aplicar('alimento_por_turno')
        ciencia=aplicar('ciencia_por_turno')
        policy.adotar(self.g,self.j,'Agrarismo')
        self.assertEqual(aplicar('alimento_por_turno'),base+1)
        self.g.turno=20
        policy.adotar(self.g,self.j,'Patrocínio do saber')
        self.assertEqual(aplicar('alimento_por_turno'),base)
        self.assertEqual(aplicar('ciencia_por_turno'),ciencia+1)

    def test_militar_e_civil(self):
        self.j.tecnologias.add('Arco e Flecha')
        u=Unidade('Guerreiro',1,1,0); c=Unidade('Colono',1,1,0)
        f= combat.atributo(self.g,u,'forca')
        d= combat.atributo(self.g,u,'defesa')
        fc=combat.atributo(self.g,c,'forca')
        policy.adotar(self.g,self.j,'Tradição marcial')
        self.assertEqual(combat.atributo(self.g,u,'forca'),f+2)
        self.assertEqual(combat.atributo(self.g,u,'defesa'),d+1)
        self.assertEqual(combat.atributo(self.g,c,'forca'),fc)

    def test_ia_escolhe_e_respeita_intervalo(self):
        self.j.humano=False
        self.j.tecnologias.update(['Agricultura','Arco e Flecha'])
        self.assertTrue(policy.escolher_ia(self.g,self.j))
        self.assertEqual(self.j.politicas,{'Agrarismo'})
        self.j.guerras={'P2':10}
        self.j.unidades=[Unidade('Guerreiro',1,1,0)]
        self.assertFalse(policy.escolher_ia(self.g,self.j))
        self.g.turno=20
        self.assertTrue(policy.escolher_ia(self.g,self.j))
        self.assertEqual(self.j.politicas,{'Tradição marcial'})

    def test_normaliza_save_e_cidades_estado(self):
        self.j.tecnologias.add('Agricultura')
        self.j.politicas={'Agrarismo','Desconhecida','Artesanato'}
        policy.normalizar(self.j)
        self.assertEqual(self.j.politicas,{'Agrarismo'})
        self.j.tipo='cidade_estado'
        policy.normalizar(self.j)
        self.assertFalse(self.j.politicas)
        self.assertFalse(policy.adotar(self.g,self.j,'Agrarismo')[0])

    def test_sem_cidade_e_sem_decidir_pelo_humano(self):
        self.j.tecnologias.add('Agricultura')
        self.assertFalse(policy.escolher_ia(self.g,self.j))
        self.j.cidades.clear()
        self.assertFalse(policy.adotar(self.g,self.j,'Agrarismo')[0])
