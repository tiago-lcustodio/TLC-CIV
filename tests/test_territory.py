import unittest
from types import SimpleNamespace
from entities import Unidade, Cidade
from players import Jogador
from world import Mundo
import territory


class TestTerritory(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(0,0,0),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.c.tiles_territorio={(1,1),(2,1),(1,2),(2,2)}
        self.j.cidades=[self.c]
        self.w=Mundo.__new__(Mundo)
        self.w.largura=3; self.w.altura=3
        self.w.tiles=[['Grama']*3,['Grama','Grama','Montanha'],['Grama','Água Rasa','Água Profunda']]
        self.w.melhorias={}; self.w.estradas=set(); self.w.variantes={
            (2,1):{'nome':'Minério','modificadores':{'producao':1},'melhorias_ativadoras':['Mina']},
            (1,2):{'nome':'Peixes','modificadores':{'alimento':1},'melhorias_ativadoras':['Barco de Pesca']}}
        self.w.tile_adjacente_rio=lambda x,y: False
        self.u=Unidade('Trabalhador',1,1,0)
        self.j.unidades=[self.u]
        self.j.visivel=set(self.c.tiles_territorio)
        self.g=SimpleNamespace(mundo=self.w,cidade_dona_tile=lambda x,y: self.c if (x,y) in self.c.tiles_territorio else None,
                               unidades_em=lambda x,y: [u for u in self.j.unidades if (u.x,u.y)==(x,y)],
                               acampamento_em=lambda x,y: None,
                               _remover_unidade=self.j.unidades.remove)

    def test_mina_e_bonus(self):
        self.assertFalse(territory.executar(self.g,self.j,self.u,'Mina',(2,1))[0])
        self.j.tecnologias.add('Metalurgia')
        self.assertTrue(territory.executar(self.g,self.j,self.u,'Mina',(2,1))[0])
        self.assertEqual(self.w.bonus_melhoria_tile(2,1)[0]['producao'],2)
        self.assertFalse(self.w.passavel(2,1))
        self.assertEqual(self.u.melhorias_restantes,2)
        self.assertEqual(self.u.movimento,0)
        self.assertEqual(self.c.melhorias,[('Mina',2,1)])

    def test_pesca_custo_e_bonus(self):
        u=Unidade('Galé',1,2,0); self.j.unidades.append(u)
        self.j.tecnologias.add('Navegação')
        self.j.ouro=4
        self.assertFalse(territory.executar(self.g,self.j,u,'Barco de Pesca',(1,2))[0])
        self.j.ouro=5
        self.assertTrue(territory.executar(self.g,self.j,u,'Barco de Pesca',(1,2))[0])
        self.assertEqual(self.j.ouro,0)
        self.assertEqual(u.movimento,0)
        self.assertEqual(self.w.bonus_melhoria_tile(1,2)[0]['alimento'],2)

    def test_limites(self):
        self.j.tecnologias.add('Metalurgia')
        self.assertFalse(territory.executar(self.g,self.j,self.u,'Mina',(0,0))[0])
        self.assertFalse(territory.executar(self.g,self.j,self.u,'Fazenda',(2,1))[0])
        self.assertFalse(self.w.construir_melhoria(2,2,'Barco de Pesca'))
        self.assertFalse(self.w.construir_melhoria(1,1,'Inexistente'))
        self.assertEqual(self.u.melhorias_restantes,3)
        self.assertTrue(territory.executar(self.g,self.j,self.u,'Fazenda',(1,1))[0])
        self.u.novo_turno()
        self.assertFalse(territory.executar(self.g,self.j,self.u,'Pasto',(1,1))[0])
        self.assertEqual(self.u.melhorias_restantes,2)

    def test_previsao_sem_mutacao(self):
        self.assertEqual(self.w.prever_bonus_melhoria(2,1,'Mina')[0]['producao'],2)
        self.assertIsNone(self.w.melhoria_em(2,1))

    def test_estrada_coexiste(self):
        self.assertTrue(territory.executar(self.g,self.j,self.u,'Fazenda',(1,1))[0])
        self.u.novo_turno()
        self.assertFalse(territory.executar(self.g,self.j,self.u,'Estrada',(1,1))[0])
        self.assertTrue(self.w.construir_estrada(1,1))
        self.assertTrue(self.w.tem_estrada(1,1))
        self.assertEqual(self.w.melhoria_em(1,1),'Fazenda')
        self.assertEqual(self.u.melhorias_restantes,2)

    def test_montanha_nao_visivel(self):
        self.j.tecnologias.add('Metalurgia')
        self.j.visivel.discard((2,1))
        self.assertFalse(territory.executar(self.g,self.j,self.u,'Mina',(2,1))[0])
        self.assertIsNone(self.w.melhoria_em(2,1))
        self.assertEqual(self.u.melhorias_restantes,3)
