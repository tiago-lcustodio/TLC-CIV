import unittest
from types import SimpleNamespace
from unittest.mock import Mock
import random
from entities import Unidade, Cidade
from players import Jogador
from events import GerenciadorEventos
import combat


class TestCombat(unittest.TestCase):
    def setUp(self):
        self.h=Jogador(0,'Humano',(1,2,3),'Romanos')
        self.b=Jogador(1,'Bárbaros',(4,5,6),'Bárbaros',humano=False,tipo='barbaro')
        self.h.visivel=self.b.visivel={(x,y) for x in range(5) for y in range(5)}
        self.g=SimpleNamespace(unidades=[],turno=30,jogador_humano=self.h,
                               random=Mock(uniform=Mock(return_value=1.0)),
                               mundo=SimpleNamespace(terreno=lambda x,y:'Grama'),
                               cidade_em=lambda x,y:None,
                               jogador_por_id=lambda i:{0:self.h,1:self.b}.get(i),
                               eventos=GerenciadorEventos(),
                               atualizar_visibilidade_todos=lambda:None,
                               adicionar_notificacao=lambda t:None)
        self.g.unidades_em=lambda x,y:[u for u in self.g.unidades if not u.esta_embarcada and (u.x,u.y)==(x,y)]
        def remover(u):
            self.g.unidades.remove(u)
            self.g.jogador_por_id(u.dono_id).unidades.remove(u)
            if u.embarcada_em and u in u.embarcada_em.carga:
                u.embarcada_em.carga.remove(u)
                u.embarcada_em=None
        self.g._remover_unidade=remover

    def unidade(self,tipo,x,y,dono):
        u=Unidade(tipo,x,y,dono,f'U{len(self.g.unidades)+1}')
        self.g.unidades.append(u)
        self.g.jogador_por_id(dono).unidades.append(u)
        return u

    def test_corpo_a_corpo(self):
        a=self.unidade('Guerreiro',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        self.assertTrue(combat.executar(self.g,a,b)[0])
        self.assertEqual(a.vida,62)
        self.assertEqual(b.vida,62)
        self.assertEqual(a.movimento,0)
        self.assertFalse(combat.executar(self.g,a,b)[0])

    def test_arqueiro_distancia(self):
        a=self.unidade('Arqueiro',1,1,0)
        b=self.unidade('Guerreiro',3,1,1)
        self.assertTrue(combat.executar(self.g,a,b)[0])
        self.assertEqual(a.vida,100)
        self.assertEqual(b.vida,55)

    def test_civil_e_alcance(self):
        a=self.unidade('Colono',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        self.assertFalse(combat.executar(self.g,a,b)[0])
        b.x=4
        self.assertFalse(combat.executar(self.g,b,a)[0])

    def test_fortificacao_e_cidade(self):
        a=self.unidade('Guerreiro',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        normal=combat.prever(self.g,a,b)[0][0]
        b.fortificar()
        cidade=Cidade('Defesa',2,1,1)
        cidade.construcoes=['Muralha']
        self.g.cidade_em=lambda x,y:cidade if (x,y)==(2,1) else None
        self.assertLess(combat.prever(self.g,a,b)[0][0],normal)

    def test_eliminacao_e_cura(self):
        a=self.unidade('Guerreiro',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        b.vida=10
        self.assertTrue(combat.executar(self.g,a,b)[0])
        self.assertNotIn(b,self.g.unidades)
        self.assertNotIn(b,self.b.unidades)
        a.fortificar()
        vida=a.vida
        combat.curar_unidades(self.h)
        self.assertEqual(a.vida,vida)
        a.novo_turno()
        combat.curar_unidades(self.h)
        self.assertEqual(a.vida,min(100,vida+15))

    def test_carga_destruida(self):
        a=self.unidade('Galé',1,1,0)
        b=self.unidade('Galé',2,1,1)
        c=self.unidade('Colono',2,2,1)
        self.assertTrue(b.embarcar(c))
        b.vida=1
        self.assertTrue(combat.executar(self.g,a,b)[0])
        self.assertNotIn(b,self.g.unidades)
        self.assertNotIn(c,self.g.unidades)

    def test_acampamento(self):
        a=self.unidade('Guerreiro',1,1,0)
        camp=SimpleNamespace(x=2,y=1,dono_id=1,ativo=True,id='A1')
        b=self.unidade('Guerreiro',2,1,1)
        self.assertFalse(combat.limpar_acampamento(self.g,a,camp)[0])
        self.g._remover_unidade(b)
        self.assertTrue(combat.limpar_acampamento(self.g,a,camp)[0])
        self.assertFalse(camp.ativo)

    def test_ia_e_visibilidade(self):
        a=self.unidade('Guerreiro',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        self.h.visivel=set()
        self.assertFalse(combat.atacar_alvo_ia(self.g,self.h,a))
        self.h.visivel={(2,1)}
        self.assertTrue(combat.atacar_alvo_ia(self.g,self.h,a))
        self.assertLess(b.vida,b.vida_max)

    def test_previsao_nao_consume_rng_e_execucao_varia(self):
        a=self.unidade('Guerreiro',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        self.g.random.uniform.side_effect=[1.2,0.8]
        self.assertEqual(combat.prever(self.g,a,b)[0],(38,38))
        self.g.random.uniform.assert_not_called()
        ok,texto=combat.executar(self.g,a,b)
        self.assertTrue(ok)
        self.assertEqual((a.vida,b.vida),(70,54))
        self.assertIn('Romanos',texto)
        self.assertIn('Bárbaros',texto)

    def test_ferimento_reduz_forca_e_retaliacao(self):
        a=self.unidade('Guerreiro',1,1,0)
        b=self.unidade('Guerreiro',2,1,1)
        a.vida=50
        self.assertLess(combat.prever(self.g,a,b)[0][0],38)
        b.vida=50
        self.assertLess(combat.prever(self.g,a,b)[0][1],38)

    def test_rng_reproduzivel(self):
        a=random.Random(123)
        b=random.Random(123)
        self.assertEqual([combat.variar_dano(30,a) for _ in range(20)],
                         [combat.variar_dano(30,b) for _ in range(20)])
