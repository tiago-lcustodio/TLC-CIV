import unittest
from types import SimpleNamespace

from ai import ControladorIA
import ai_strategy as ai
from data import UNIDADES, TECNOLOGIAS
from entities import Cidade, Unidade
from players import Jogador
from world import Mundo


class TestAIStrategy(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(1,'CPU',(10,20,30),'Romanos',humano=False)
        self.c=Cidade('Roma',2,2,1,'C1')
        self.c.tiles_territorio={(x,y) for x in range(1,4) for y in range(1,4)}
        self.j.cidades=[self.c]
        self.w=Mundo.__new__(Mundo)
        self.w.largura=12; self.w.altura=12
        self.w.tiles=[['Grama']*12 for _ in range(12)]
        self.w.melhorias={}; self.w.estradas=set(); self.w.variantes={}
        self.w.tile_adjacente_rio=lambda x,y: False
        self.j.explorado={(x,y) for x in range(12) for y in range(12)}
        self.j.visivel=set(self.j.explorado)
        self.g=SimpleNamespace(
            mundo=self.w, unidades=self.j.unidades, cidades=self.j.cidades,
            acampamentos_barbaros=[], territorio_cidade=lambda c:c.tiles_territorio,
            cidade_em=lambda x,y:next((c for c in self.j.cidades if (c.x,c.y)==(x,y)),None),
            cidade_dona_tile=lambda x,y:next((c for c in self.j.cidades if (x,y) in c.tiles_territorio),None),
            acampamento_em=lambda x,y:None,
            unidades_em=lambda x,y:[u for u in self.j.unidades if (u.x,u.y)==(x,y)],
            atualizar_visibilidade_jogador=lambda j:None,
            rendimentos_cidade=lambda c:{'producao':2},
            cidade_tem_agua_rasa_adjacente=lambda c:False,
            _remover_unidade=self.j.unidades.remove,
            pode_fundar_unidade=lambda j,u:bool(u.movimento>0 and self.g.cidade_dona_tile(u.x,u.y) is None))
        def fundar(j,u):
            c=Cidade('Nova',u.x,u.y,j.id,'C2')
            c.tiles_territorio={(u.x,u.y)}
            j.cidades.append(c)
            j.unidades.remove(u)
            return True
        self.g.fundar_cidade_cpu=fundar

    def unidade(self,nome,x,y):
        u=Unidade(nome,x,y,self.j.id)
        self.j.unidades.append(u)
        return u

    def test_rotas_limitadas_e_ocupacao(self):
        u=self.unidade('Batedor',2,2)
        bloqueio=self.unidade('Guerreiro',3,2)
        self.j.explorado={(2,2),(3,2),(2,3),(3,3),(4,3)}
        custos,pais=ai.mapa_local(self.g,self.j,u)
        self.assertNotIn((3,2),custos)
        self.assertNotIn((5,3),custos)
        self.assertIn((4,3),custos)
        self.assertTrue(ai.deslocar(self.g,self.j,u,(4,3),pais))
        self.assertNotEqual((u.x,u.y),(bloqueio.x,bloqueio.y))
        self.assertEqual((u.x,u.y),(4,3))

    def test_colono_funda_segunda_cidade(self):
        u=self.unidade('Colono',6,2)
        custos={(6,2):0}; pais={(6,2):None}
        self.assertEqual(ai.agir_colono(self.g,self.j,u,custos,pais),'fundou cidade')
        self.assertEqual(len(self.j.cidades),2)
        self.assertNotIn(u,self.j.unidades)

    def test_colono_respeita_distancia(self):
        self.assertFalse(ai.local_fundacao(self.g,self.j,(4,2)))
        self.assertFalse(ai.local_fundacao(self.g,self.j,(3,2)))
        self.assertTrue(ai.local_fundacao(self.g,self.j,(6,2)))
        self.j.explorado.discard((6,2))
        self.assertFalse(ai.local_fundacao(self.g,self.j,(6,2)))

    def test_trabalhador_explora_minerio(self):
        self.j.tecnologias.add('Metalurgia')
        self.w.tiles[2][3]='Montanha'
        self.w.variantes[(3,2)]={'nome':'Minério','modificadores':{'producao':1},'melhorias_ativadoras':['Mina']}
        u=self.unidade('Trabalhador',2,2)
        self.assertTrue(ai.executar_obra_local(self.g,self.j,u))
        self.assertEqual(self.w.melhoria_em(3,2),'Mina')
        self.assertEqual(u.melhorias_restantes,2)

    def test_producao_prioriza_expansao_e_conta_filas(self):
        self.c.populacao=2
        self.assertEqual(ai.escolher_producao(self.g,self.j,self.c),('unidade','Colono'))
        self.c.producao_tipo='unidade'; self.c.producao_nome='Colono'
        self.assertEqual(ai.contagem_unidades(self.j)['Colono'],1)
        self.assertIsNone(ai.escolher_producao(self.g,self.j,self.c))

    def test_trabalhador_prioritario(self):
        self.assertEqual(ai.escolher_producao(self.g,self.j,self.c),('unidade','Trabalhador'))
        self.unidade('Trabalhador',1,1)
        self.assertEqual(ai.escolher_producao(self.g,self.j,self.c),('unidade','Guerreiro'))

    def test_ia_emprega_unidade_nova_por_funcao(self):
        self.j.tecnologias.update(TECNOLOGIAS)
        self.j.guerras={'rival':1}
        self.unidade('Trabalhador',1,1)
        self.assertEqual(ai.escolher_producao(self.g,self.j,self.c),('unidade','Infantaria Mecanizada'))
        self.j.recursos_estrategicos={'Petróleo':2,'Ferro':1}
        self.assertEqual(ai.escolher_producao(self.g,self.j,self.c),('unidade','Tanque'))

    def test_automacao_nao_pavimenta_territorio_inutilmente(self):
        self.c.populacao=1
        for x,y in [(1,1),(1,2)]:
            self.w.melhorias[(x,y)]='Fazenda'
            self.c.melhorias.append(('Fazenda',x,y))
        self.assertFalse(list(ai.alvos_obras(self.g,self.j)))
        self.c.populacao=2
        self.assertTrue(list(ai.alvos_obras(self.g,self.j)))

    def test_turno_incremental(self):
        self.unidade('Trabalhador',2,2)
        etapas=list(ControladorIA(self.j.id).iterar_turno(self.g,self.j))
        self.assertEqual(len(etapas),2)
        self.assertTrue(self.c.melhorias)
        self.assertIsNotNone(self.c.producao_nome)
