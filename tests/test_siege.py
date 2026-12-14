import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Unidade, Cidade
from events import GerenciadorEventos, ON_CITY_CAPTURED
import diplomacy
import siege


class TestSiege(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.c=Cidade('Atenas',2,1,1,'C1')
        self.c.tiles_territorio={(2,1),(2,2)}
        self.c.melhorias=[('Fazenda',2,2)]
        self.b.cidades=[self.c]
        self.b.capital_id=self.c.id
        self.u=Unidade('Lanceiro',1,1,0,'U1')
        self.a.unidades=[self.u]
        self.a.visivel={(2,1)}
        self.g=SimpleNamespace(turno=20,jogadores=[self.a,self.b],jogador_humano=self.a,
            cidades=[self.c],unidades=[self.u],eventos=GerenciadorEventos(),
            jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i),
            mundo=SimpleNamespace(terreno=lambda x,y:'Grama'),
            cidade_em=lambda x,y:self.c if (x,y)==(2,1) else None,
            adicionar_notificacao=lambda t:None,atualizar_visibilidade_todos=lambda:None)
        self.g.unidades_em=lambda x,y:[u for u in self.g.unidades if (u.x,u.y)==(x,y) and not u.esta_embarcada]
        self.g._sincronizar_capitais=lambda: setattr(self.c,'capital',self.g.jogador_por_id(self.c.dono_id).capital_id==self.c.id)
        def remover(u):
            self.g.unidades.remove(u)
            self.g.jogador_por_id(u.dono_id).unidades.remove(u)
        self.g._remover_unidade=remover
        diplomacy.registrar(self.g,self.a,self.b)

    def guerra(self):
        self.assertTrue(diplomacy.declarar_guerra(self.g,self.a,self.b)[0])

    def test_requer_guerra_e_guarnicao(self):
        self.assertFalse(siege.executar(self.g,self.u,self.c)[0])
        self.guerra()
        defesa=Unidade('Guerreiro',2,1,1)
        self.g.unidades.append(defesa)
        self.assertFalse(siege.executar(self.g,self.u,self.c)[0])
        self.assertEqual(self.c.resistencia,100)

    def test_muralha(self):
        self.guerra()
        golpe=siege.prever(self.g,self.u,self.c)[0][0]
        self.c.construcoes=['Muralha']
        self.assertEqual(self.c.resistencia_max,140)
        self.assertLess(siege.prever(self.g,self.u,self.c)[0][0],golpe)

    def test_arqueiro_nao_captura(self):
        self.guerra()
        arq=Unidade('Arqueiro',1,1,0)
        self.g.unidades.append(arq)
        self.c.dano_cerco=95
        self.assertTrue(siege.executar(self.g,arq,self.c)[0])
        self.assertEqual(self.c.resistencia,1)
        self.assertEqual(self.c.dono_id,1)

    def test_captura_preserva_territorio_e_capital(self):
        self.guerra()
        outra=Cidade('Esparta',4,4,1,'C2')
        self.b.cidades.append(outra)
        self.c.construcoes=['Muralha']
        self.c.dano_cerco=139
        self.c.producao_nome='Guerreiro'
        self.assertTrue(siege.executar(self.g,self.u,self.c)[0])
        self.assertEqual(self.c.dono_id,0)
        self.assertEqual(self.b.capital_id,'C2')
        self.assertEqual(self.a.capital_id,'C1')
        self.assertNotIn(self.c,self.b.cidades)
        self.assertIn(self.c,self.a.cidades)
        self.assertEqual(self.c.melhorias,[('Fazenda',2,2)])
        self.assertEqual(self.c.tiles_territorio,{(2,1),(2,2)})
        self.assertIn('Muralha',self.c.construcoes)
        self.assertIsNone(self.c.producao_nome)
        self.assertEqual((self.u.x,self.u.y),(2,1))
        self.assertTrue(self.c.ocupada(24))
        self.assertFalse(self.c.ocupada(25))
        self.assertTrue(any(e.tipo==ON_CITY_CAPTURED for e in self.g.eventos.historico))

    def test_atacante_morto_nao_captura(self):
        self.guerra()
        self.u.vida=1
        self.c.dano_cerco=99
        self.assertTrue(siege.executar(self.g,self.u,self.c)[0])
        self.assertEqual(self.c.dono_id,1)
        self.assertNotIn(self.u,self.g.unidades)

    def test_reparo(self):
        self.c.dano_cerco=40
        self.c.ultimo_ataque=20
        siege.reparar_cidades(self.g)
        self.assertEqual(self.c.dano_cerco,40)
        self.g.turno=21
        siege.reparar_cidades(self.g)
        self.assertEqual(self.c.dano_cerco,30)
        self.c.ocupacao_ate=25
        siege.reparar_cidades(self.g)
        self.assertEqual(self.c.dano_cerco,30)

    def test_ia_captura(self):
        self.guerra()
        self.c.dano_cerco=99
        self.assertTrue(siege.atacar_cidade_ia(self.g,self.a,self.u))
        self.assertEqual(self.c.dono_id,0)
