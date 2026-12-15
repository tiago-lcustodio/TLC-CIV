import unittest
from types import SimpleNamespace
from data import GOVERNOS
from players import Jogador
from entities import Cidade, Unidade
from events import GerenciadorEventos, ON_GOVERNMENT_CHANGED
from modifiers import MotorModificadores
import government
import policy
import combat


class TestGovernment(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(1,2,3),'Romanos')
        self.j.cidades=[Cidade('Roma',1,1,0,'C1')]
        self.g=SimpleNamespace(turno=10,jogadores=[self.j],eventos=GerenciadorEventos(),
                               jogador_por_id=lambda i:self.j if i==0 else None)

    def desbloquear(self):
        self.j.tecnologias.update(['Organização Cívica','Cerimonial','Agricultura',
                                   'Arco e Flecha','Comércio','Escrita','Metalurgia'])

    def test_inicial_e_requisitos(self):
        government.validar_catalogo()
        self.assertEqual(self.j.governo,government.INICIAL)
        self.assertEqual(policy.vagas(self.j),1)
        self.assertEqual(government.disponiveis(self.j),[government.INICIAL])
        self.assertFalse(government.adotar(self.g,self.j,'Monarquia')[0])
        self.desbloquear()
        self.assertEqual(set(government.disponiveis(self.j)),
                         {'Organização tribal','Monarquia','Oligarquia','República'})

    def test_governo_e_intervalo(self):
        self.desbloquear()
        self.assertTrue(government.adotar(self.g,self.j,'Monarquia')[0])
        self.assertEqual(policy.vagas(self.j),2)
        self.assertEqual(self.g.eventos.historico[-1].tipo,ON_GOVERNMENT_CHANGED)
        self.assertFalse(government.adotar(self.g,self.j,'República')[0])
        self.g.turno=30
        self.assertTrue(government.adotar(self.g,self.j,'República')[0])

    def test_duas_politicas_e_substituicao_explicita(self):
        self.desbloquear()
        government.adotar(self.g,self.j,'Monarquia')
        self.assertTrue(policy.adotar(self.g,self.j,'Agrarismo')[0])
        self.g.turno=20
        self.assertTrue(policy.adotar(self.g,self.j,'Artesanato')[0])
        self.assertEqual(self.j.politicas,{'Agrarismo','Artesanato'})
        self.g.turno=30
        self.assertFalse(policy.adotar(self.g,self.j,'Mercantilismo')[0])
        self.assertTrue(policy.adotar(self.g,self.j,'Mercantilismo','Artesanato')[0])
        self.assertEqual(self.j.politicas,{'Agrarismo','Mercantilismo'})

    def test_reducao_de_vagas_exige_escolha(self):
        self.desbloquear()
        government.adotar(self.g,self.j,'Monarquia')
        self.j.politicas={'Agrarismo','Artesanato'}
        self.g.turno=30
        self.assertFalse(government.adotar(self.g,self.j,government.INICIAL)[0])
        self.assertFalse(government.adotar(self.g,self.j,government.INICIAL,['Mercantilismo'])[0])
        self.assertEqual(self.j.governo,'Monarquia')
        self.assertTrue(government.adotar(self.g,self.j,government.INICIAL,['Agrarismo'])[0])
        self.assertEqual(self.j.politicas,{'Agrarismo'})
        self.assertEqual(policy.vagas(self.j),1)

    def test_bonuses_e_remocao(self):
        self.desbloquear()
        aplicar=lambda atributo:MotorModificadores.aplicar(1,atributo,self.j.modificadores(),'cidade')
        p,o=aplicar('producao_por_turno'),aplicar('ouro_por_turno')
        government.adotar(self.g,self.j,'Monarquia')
        self.assertEqual(aplicar('producao_por_turno'),p+1)
        self.g.turno=30
        government.adotar(self.g,self.j,'República')
        self.assertEqual(aplicar('producao_por_turno'),p)
        self.assertEqual(aplicar('ouro_por_turno'),o+1)

    def test_oligarquia_e_tag_militar(self):
        self.desbloquear()
        u=Unidade('Guerreiro',1,1,0); c=Unidade('Colono',1,1,0)
        du,dc=combat.atributo(self.g,u,'defesa'),combat.atributo(self.g,c,'defesa')
        government.adotar(self.g,self.j,'Oligarquia')
        self.assertEqual(combat.atributo(self.g,u,'defesa'),du+2)
        self.assertEqual(combat.atributo(self.g,c,'defesa'),dc)

    def test_ia_e_vagas(self):
        self.desbloquear()
        self.j.humano=False
        self.j.guerras={'P2':10}
        self.assertTrue(government.escolher_ia(self.g,self.j))
        self.assertEqual(self.j.governo,'Oligarquia')
        self.assertTrue(policy.escolher_ia(self.g,self.j))
        self.g.turno=20
        self.assertTrue(policy.escolher_ia(self.g,self.j))
        self.assertEqual(len(self.j.politicas),2)

    def test_normalizacao_legado(self):
        self.j.governo='República'
        self.j.politicas={'Agrarismo','Artesanato'}
        self.j.tecnologias.add('Agricultura')
        government.normalizar(self.j)
        policy.normalizar(self.j)
        self.assertEqual(self.j.governo,government.INICIAL)
        self.assertEqual(self.j.politicas,{'Agrarismo'})

    def test_sem_cidade_e_cidade_estado(self):
        self.desbloquear()
        self.assertFalse(government.escolher_ia(self.g,self.j))
        self.j.cidades.clear()
        self.assertFalse(government.adotar(self.g,self.j,'Monarquia')[0])
        self.j.tipo='cidade_estado'
        self.assertEqual(policy.vagas(self.j),0)
        self.assertFalse(government.disponiveis(self.j))
