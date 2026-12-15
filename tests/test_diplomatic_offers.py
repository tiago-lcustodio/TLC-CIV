import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade, Unidade
from events import GerenciadorEventos, ON_DIPLOMATIC_OFFER
import diplomacy
import diplomatic_offers as o
import city_states

class TestDiplomaticOffers(unittest.TestCase):
    def setUp(self):
        self.h=Jogador(0,'A',(1,2,3),'Romanos')
        self.a=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.h.cidades=[Cidade('Roma',1,1,0,'C1')]
        self.a.cidades=[Cidade('Atenas',5,1,1,'C2')]
        self.h.ouro=40; self.a.ouro=40
        self.g=SimpleNamespace(turno=20,jogadores=[self.h,self.a],jogador_humano=self.h,
            cidades=self.h.cidades+self.a.cidades,unidades=[],eventos=GerenciadorEventos(),
            adicionar_notificacao=lambda *a:None,territorio_cidade=lambda c:c.tiles_territorio)
        o.inicializar(self.g)
        diplomacy.registrar(self.g,self.a,self.h)

    def criar(self,tipo):
        r=o.criar_registro(self.g,self.a,self.h,tipo)
        self.g.propostas_diplomaticas.append(r)
        self.g.ultimas_propostas[self.a.uid]=self.g.turno
        return r

    def test_fronteiras_exigem_consentimento(self):
        diplomacy.alterar_humor(self.a,self.h,20)
        self.assertFalse(diplomacy.propor_fronteiras(self.g,self.a,self.h)[0])
        o.processar(self.g)
        r=o.pendentes(self.g)[0]
        self.assertEqual(r['tipo'],'fronteiras')
        self.assertFalse(diplomacy.fronteiras_abertas(self.a,self.h))
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        self.assertTrue(diplomacy.fronteiras_abertas(self.a,self.h))
        self.assertFalse(o.pendentes(self.g))
        self.assertFalse(o.responder(self.g,r['id'],True)[0])

    def test_recusar_e_intervalo(self):
        diplomacy.alterar_humor(self.a,self.h,20)
        o.processar(self.g)
        r=o.pendentes(self.g)[0]
        self.assertTrue(o.responder(self.g,r['id'],False)[0])
        self.assertFalse(diplomacy.fronteiras_abertas(self.a,self.h))
        self.assertEqual((self.h.ouro,self.a.ouro),(40,40))
        self.g.turno+=o.INTERVALO-1
        o.processar(self.g)
        self.assertFalse(o.pendentes(self.g))
        self.g.turno+=1
        o.processar(self.g)
        self.assertTrue(o.pendentes(self.g))

    def test_expiracao_sem_efeito(self):
        r=self.criar('presente')
        self.g.turno+=o.VALIDADE
        self.assertFalse(o.responder(self.g,r['id'],True)[0])
        self.assertEqual((self.h.ouro,self.a.ouro),(40,40))
        self.assertFalse(o.registros(self.g))
        self.assertEqual(self.g.eventos.historico[-1].dados['situacao'],'expirada')

    def test_presente_e_ajuda_revalidam_tesouro(self):
        r=self.criar('presente')
        self.a.ouro=5
        self.assertFalse(o.responder(self.g,r['id'],True)[0])
        self.assertEqual(self.h.ouro,40)
        self.a.ouro=30
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        self.assertEqual((self.h.ouro,self.a.ouro),(50,20))
        self.assertEqual(self.a.humor_com(self.h.uid),5)
        r=self.criar('ajuda')
        self.h.ouro=9
        self.assertFalse(o.responder(self.g,r['id'],True)[0])
        self.h.ouro=30
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        self.assertEqual((self.h.ouro,self.a.ouro),(20,30))
        self.assertEqual(self.a.humor_com(self.h.uid),20)

    def test_paz_proposta_e_trégua(self):
        diplomacy.declarar_guerra(self.g,self.a,self.h)
        o.processar(self.g)
        self.assertFalse(o.registros(self.g))
        self.g.turno+=20
        o.processar(self.g)
        r=o.registros(self.g)[0]
        self.assertEqual(r['tipo'],'paz')
        self.assertTrue(diplomacy.em_guerra(self.a,self.h))
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        self.assertFalse(diplomacy.em_guerra(self.a,self.h))
        self.assertEqual(diplomacy.tregua_restante(self.g,self.a,self.h),10)

    def test_guerra_invalida_fronteira(self):
        r=self.criar('fronteiras')
        diplomacy.declarar_guerra(self.g,self.a,self.h)
        self.assertFalse(o.responder(self.g,r['id'],True)[0])
        o.processar(self.g)
        self.assertFalse(o.registros(self.g))
        self.assertTrue(diplomacy.em_guerra(self.a,self.h))

    def test_protecao_e_vassalagem_consentidas(self):
        self.a.tipo='cidade_estado'
        diplomacy.alterar_humor(self.a,self.h,65)
        diplomacy.propor_fronteiras(self.g,self.h,self.a)
        self.a.influencia[self.h.uid]=60
        o.processar(self.g)
        r=o.registros(self.g)[0]
        self.assertEqual(r['tipo'],'protecao')
        self.assertIsNone(self.a.pacto_estado)
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        self.assertEqual(self.a.pacto_estado['tipo'],'protecao')
        self.g.turno+=15
        o.processar(self.g)
        r=o.registros(self.g)[0]
        self.assertEqual(r['tipo'],'vassalagem')
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        self.assertEqual(self.a.pacto_estado['tipo'],'vassalagem')

    def test_save_e_limites(self):
        r=self.criar('fronteiras')
        raw={'propostas_diplomaticas':[r,r,{'origem':[]}],'ultimas_propostas':{self.a.uid:20,'invalido':10}}
        o.carregar(self.g,raw)
        self.assertEqual(o.registros(self.g),[r])
        self.assertEqual(self.g.ultimas_propostas,{self.a.uid:20})
        self.assertTrue(o.responder(self.g,r['id'],True)[0])
        o.carregar(self.g,{})
        self.assertFalse(o.registros(self.g))

    def test_uma_nova_por_turno_e_maximo_tres(self):
        for i in range(2,7):
            a=Jogador(i,str(i),(4,5,6),'Gregos',humano=False)
            a.cidades=[Cidade(str(i),5,i,i,'C'+str(i+2))]
            diplomacy.registrar(self.g,a,self.h)
            diplomacy.alterar_humor(a,self.h,20)
            self.g.jogadores.append(a)
        diplomacy.alterar_humor(self.a,self.h,20)
        for i in range(3):
            o.processar(self.g); o.processar(self.g)
            self.assertEqual(len(o.registros(self.g)),i+1)
            self.g.turno+=1
        o.processar(self.g)
        self.assertEqual(len(o.registros(self.g)),3)

    def test_sem_cidade_e_partida_encerrada(self):
        self.h.cidades.clear()
        o.processar(self.g)
        self.assertFalse(o.registros(self.g))
        self.h.cidades=[Cidade('Roma',1,1,0,'C1')]
        self.g.resultado_partida={'motivo':'pontuacao'}
        o.processar(self.g)
        self.assertFalse(o.registros(self.g))
