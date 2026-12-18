import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade, Unidade
import activities
import activities_ui


class TestActivities(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.u=Unidade('Colono',1,1,0,'U1')
        self.j.unidades=[self.u]
        self.g=SimpleNamespace(jogador_humano=self.j,turno=1,unidades=[self.u],resultado_partida=None)

    def test_primeira_cidade(self):
        self.assertEqual([a['tipo'] for a in activities.listar(self.g)],['unidade'])
        self.j.cidades=[self.c]
        self.assertEqual([a['tipo'] for a in activities.listar(self.g)],['tecnologia','cidade'])

    def test_atividade_resolvida_e_nova_pendencia(self):
        self.j.cidades=[self.c]
        self.j.definir_pesquisa('Agricultura')
        self.c.iniciar_producao('unidade','Guerreiro',self.j,2)
        self.assertFalse(activities.listar(self.g))
        self.c.avancar_producao(12)
        self.assertEqual([a['tipo'] for a in activities.listar(self.g)],['cidade'])

    def test_ferimento_e_fim_partida(self):
        self.u.vida=50
        self.assertTrue(any('ferido' in a['titulo'] for a in activities.listar(self.g)))
        self.g.resultado_partida={}
        self.assertFalse(activities.listar(self.g))

    def test_politica_e_religiao(self):
        self.j.cidades=[self.c]
        self.j.tecnologias.add('Cerimonial')
        self.j.fe=40
        self.c.construcoes=['Templo']
        tipos=[a['tipo'] for a in activities.listar(self.g)]
        self.assertIn('politica',tipos)
        self.assertIn('religiao',tipos)

    def test_inimigo_proximo_avisa_uma_vez_por_contexto(self):
        barbaro=Jogador(1,'B',(80,50,40),'Bárbaros',False,tipo='barbaro')
        inimigo=Unidade('Guerreiro Bárbaro',2,1,1,'U2'); barbaro.unidades=[inimigo]
        self.j.visivel={(1,1),(2,1)}; self.g.unidades=[self.u,inimigo]
        self.g.jogador_por_id=lambda i:self.j if i==0 else barbaro if i==1 else None
        self.g.atividades_contextos_lidos=set()
        primeira=activities.listar(self.g)
        aviso=next(a for a in primeira if 'inimigo próximo' in a['titulo'])
        activities.marcar_contextos_lidos(self.g,[aviso])
        self.assertFalse(any('inimigo próximo' in a['titulo'] for a in activities.listar(self.g)))
        inimigo.x=8; activities.listar(self.g)
        inimigo.x=2
        self.assertTrue(any('inimigo próximo' in a['titulo'] for a in activities.listar(self.g)))

    def test_fechar_painel_adia_autoabertura_ate_proximo_turno(self):
        self.g.modal='atividades'; self.g.ativ_snapshot=[{'tipo':'unidade'}]
        self.g._ativ_auto_pendente=True
        activities_ui.fechar(self.g)
        self.assertIsNone(self.g.modal)
        self.assertIsNone(self.g.ativ_snapshot)
        self.assertFalse(self.g._ativ_auto_pendente)
        self.assertEqual(self.g._ativ_auto_suspenso_turno,self.g.turno)
