import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade, Unidade
from events import GerenciadorEventos, ON_GAME_END
from timeline import CalendarioJogo
import victory


class TestVictory(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.d=Cidade('Atenas',5,1,1,'C2')
        self.a.cidades=[self.c]; self.b.cidades=[self.d]
        self.g=SimpleNamespace(turno=1,configuracao={'limite_turnos':100},
            calendario=CalendarioJogo(),jogadores=[self.a,self.b],
            jogador_humano=self.a,cidades=[self.c,self.d],
            territorio_cidade=lambda c:c.tiles_territorio,
            mundo=SimpleNamespace(melhoria_em=lambda x,y:'Fazenda',
                rendimentos_base_tile=lambda x,y:{'alimento':1},tile_adjacente_rio=lambda x,y:False,
                bonus_melhoria_tile=lambda x,y:({'alimento':2},[])),
            eventos=GerenciadorEventos(),resultado_partida=None)

    def test_pontuacao_componentes(self):
        self.c.populacao=3
        self.c.tiles_territorio={(1,1),(1,2)}
        self.c.construcoes=['Templo']
        self.c.melhorias=[('Fazenda',1,2),('Fazenda',1,2),('Fazenda',9,9)]
        self.a.tecnologias.add('Cerimonial')
        self.a.ouro=1000
        self.a.unidades=[Unidade('Guerreiro',1,1,0)]
        self.a.religiao_fundada={'nome':'Tradição de Roma','crenca':'Hospitalidade','cidade_sagrada':'C1'}
        self.d.pressao_religiosa={self.a.uid:20}
        p=victory.componentes(self.g,self.a)
        self.assertEqual(p,{'cidades':12,'populacao':24,'territorio':0,'tecnologias':10,
            'edificios':3,'melhorias':2,'rotas':0,'religiao':5,'tesouro':20,'militar':2})
        self.assertEqual(victory.classificacao(self.g)[0]['pontos'],78)

    def test_limite_e_vitoria(self):
        self.c.populacao=2
        self.g.turno=99
        self.assertIsNone(victory.avaliar(self.g))
        self.g.turno=100
        r=victory.avaliar(self.g)
        self.assertEqual(r['motivo'],'pontuacao')
        self.assertTrue(r['vitoria'])
        self.assertEqual(r['vencedores'],[self.a.uid])

    def test_derrota_por_pontos(self):
        self.d.populacao=3
        self.g.turno=100
        self.assertFalse(victory.avaliar(self.g)['vitoria'])

    def test_empate_compartilhado(self):
        self.g.turno=100
        r=victory.avaliar(self.g)
        self.assertEqual(set(r['vencedores']),{self.a.uid,self.b.uid})
        self.assertTrue(r['vitoria'])
        self.assertEqual([l['posicao'] for l in r['classificacao']],[1,1])

    def test_colono_e_eliminacao(self):
        self.a.cidades.clear()
        self.a.unidades=[Unidade('Colono',1,1,0)]
        self.assertIsNone(victory.avaliar(self.g))
        self.a.unidades=[Unidade('Guerreiro',1,1,0)]
        r=victory.avaliar(self.g)
        self.assertEqual(r['motivo'],'eliminacao')
        self.assertFalse(r['vitoria'])

    def test_dominio_e_cidades_estado(self):
        self.b.cidades.clear()
        self.b.unidades=[]
        terceiro=Jogador(2,'C',(7,8,9),'Corinto',humano=False,tipo='cidade_estado')
        terceiro.cidades=[Cidade('Corinto',8,8,2,'C3')]
        self.g.jogadores.append(terceiro)
        r=victory.avaliar(self.g)
        self.assertEqual(r['motivo'],'dominio')
        self.assertEqual(len(r['classificacao']),2)
        self.assertIsNone(r['classificacao'][1]['posicao'])

    def test_solo_e_sem_limite(self):
        self.g.jogadores=[self.a]
        self.g.turno=1
        self.assertIsNone(victory.avaliar(self.g))
        self.g.configuracao['limite_turnos']=0
        self.g.turno=1000
        self.assertIsNone(victory.avaliar(self.g))
        self.g.configuracao['limite_turnos']=100
        self.assertTrue(victory.avaliar(self.g)['vitoria'])

    def test_resultado_congelado_e_evento_unico(self):
        self.c.populacao=2
        self.g.turno=100
        self.assertTrue(victory.encerrar_se_necessario(self.g))
        r=self.g.resultado_partida
        self.d.populacao=20
        self.assertTrue(victory.encerrar_se_necessario(self.g))
        self.assertIs(self.g.resultado_partida,r)
        self.assertEqual(len([e for e in self.g.eventos.historico if e.tipo==ON_GAME_END]),1)
        self.assertEqual(victory.carregar_resultado(r),r)
        self.assertIsNone(victory.carregar_resultado(None))

    def test_derrota_sem_vencedor_definido(self):
        self.a.cidades.clear()
        self.a.unidades=[]
        c=Jogador(2,'C',(7,8,9),'Egípcios',humano=False)
        c.cidades=[Cidade('Tebas',8,8,2,'C3')]
        self.g.jogadores.append(c)
        self.assertEqual(victory.avaliar(self.g)['vencedores'],[])

    def test_rotas_ativas_pontuam_e_guerra_cancela(self):
        import diplomacy
        import trade
        self.a.tecnologias.add('Comércio')
        self.a.ouro=30
        self.c.construcoes=['Mercado']
        self.a.explorado={(5,1)}
        self.g.cidade_por_id=lambda i:{'C1':self.c,'C2':self.d}.get(i)
        self.g.jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i)
        self.g.adicionar_notificacao=lambda t:None
        diplomacy.registrar(self.g,self.a,self.b)
        diplomacy.alterar_humor(self.b,self.a,15)
        self.assertTrue(diplomacy.propor_fronteiras(self.g,self.a,self.b)[0])
        self.a.rotas_comerciais=[dict(origem='C1',destino='C2',parceiro=self.b.uid,inicio=1,fim=21)]
        self.assertEqual(victory.componentes(self.g,self.a)['rotas'],4)
        diplomacy.declarar_guerra(self.g,self.a,self.b)
        self.assertEqual(victory.componentes(self.g,self.a)['rotas'],0)

    def test_turn_manager_nao_inicia_turno_101(self):
        from turn_manager import sequencia_proximo_turno
        from events import ON_TURN_START
        self.g.turno=100
        ano=self.g.calendario.ano
        self.g.controladores_ia={}
        self.g._mensagens_processamento_turno=[]
        self.g.custo_manutencao_jogador=lambda j:0
        self.g.iterar_cidades_jogador=lambda *a,**kw:iter(())
        self.g._rotulo_jogador_processamento=lambda j:j.nome
        self.g.atualizar_visibilidade_jogador=lambda j:None
        self.g._avancar_efeitos_temporarios=lambda:None
        self.g.adicionar_notificacao=lambda t:None
        list(sequencia_proximo_turno(self.g))
        self.assertEqual(self.g.turno,100)
        self.assertEqual(self.g.calendario.ano,ano)
        self.assertIsNotNone(self.g.resultado_partida)
        self.assertFalse(any(e.tipo==ON_TURN_START for e in self.g.eventos.historico))
