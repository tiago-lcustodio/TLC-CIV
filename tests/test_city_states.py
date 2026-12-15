import unittest
from types import SimpleNamespace
from entities import Cidade, Unidade
from players import Jogador
from events import GerenciadorEventos
import city_states as ce
import diplomacy as d
import siege


class TestCityStates(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'Ur',(4,5,6),'Ur',humano=False,tipo='cidade_estado')
        self.c=Jogador(2,'C',(7,8,9),'Gregos',humano=False)
        self.ca=Cidade('Roma',1,1,0,'C1')
        self.cb=Cidade('Ur',2,1,1,'C2')
        self.cc=Cidade('Atenas',6,1,2,'C3')
        self.cb.felicidade=1; self.cb.lealdade=5
        for j,c in zip((self.a,self.b,self.c),(self.ca,self.cb,self.cc)):
            c.tiles_territorio={(c.x,c.y)}
            j.cidades=[c]; j.capital_id=c.id; c.capital=True
        self.g=SimpleNamespace(turno=10,jogadores=[self.a,self.b,self.c],
            cidades=[self.ca,self.cb,self.cc],unidades=[],eventos=GerenciadorEventos(),
            jogador_humano=self.a,adicionar_notificacao=lambda t:None,
            atualizar_visibilidade_todos=lambda:None,
            territorio_cidade=lambda c:c.tiles_territorio,
            jogador_por_id=lambda i:self.g.jogadores[i],
            cidade_por_id=lambda i:next((c for c in self.g.cidades if c.id==i),None))
        self.g._sincronizar_capitais=lambda:[setattr(c,'capital',self.g.jogador_por_id(c.dono_id).capital_id==c.id) for c in self.g.cidades]
        d.registrar(self.g,self.a,self.b)
        d.alterar_humor(self.b,self.a,80)
        d.propor_fronteiras(self.g,self.a,self.b)

    def proteger(self):
        self.b.influencia[self.a.uid]=20
        self.assertTrue(ce.firmar(self.g,self.a,self.b,'protecao')[0])

    def vassalizar(self):
        self.proteger()
        self.g.turno+=15; self.b.influencia[self.a.uid]=50
        self.assertTrue(ce.firmar(self.g,self.a,self.b,'vassalagem')[0])

    def test_influencia_tempo_e_comercio(self):
        ce.processar(self.g)
        self.assertEqual(ce.influencia(self.a,self.b),1)
        self.ca.construcoes=['Mercado']
        self.a.rotas_comerciais=[dict(origem='C1',destino='C2',parceiro=self.b.uid,inicio=10,fim=30)]
        self.g.turno+=1
        ce.processar(self.g)
        self.assertEqual(ce.influencia(self.a,self.b),3)
        self.a.rotas_comerciais.clear()
        d.encerrar_fronteiras(self.g,self.a,self.b)
        ce.processar(self.g)
        self.assertEqual(ce.influencia(self.a,self.b),1)

    def test_requisitos_e_exclusividade(self):
        self.assertFalse(ce.firmar(self.g,self.a,self.b,'protecao')[0])
        self.proteger()
        self.b.influencia[self.a.uid]=100
        self.assertFalse(ce.firmar(self.g,self.a,self.b,'vassalagem')[0])
        d.registrar(self.g,self.c,self.b); d.alterar_humor(self.b,self.c,100)
        d.propor_fronteiras(self.g,self.c,self.b); self.b.influencia[self.c.uid]=100
        self.assertFalse(ce.firmar(self.g,self.c,self.b,'protecao')[0])
        self.assertFalse(d.encerrar_fronteiras(self.g,self.a,self.b)[0])
        self.assertTrue(ce.renunciar(self.g,self.a,self.b)[0])
        self.assertEqual(ce.influencia(self.a,self.b),80)

    def test_defesa_automatica(self):
        self.proteger()
        d.registrar(self.g,self.c,self.b)
        self.assertTrue(d.declarar_guerra(self.g,self.c,self.b)[0])
        self.assertTrue(d.em_guerra(self.a,self.c))
        self.assertEqual(self.b.pacto_estado['patrono'],self.a.uid)

    def test_defesa_respeita_tregua(self):
        self.proteger()
        d.registrar(self.g,self.c,self.b)
        d.registrar(self.g,self.c,self.a)
        self.a.treguas[self.c.uid]=self.c.treguas[self.a.uid]=self.g.turno+10
        d.declarar_guerra(self.g,self.c,self.b)
        self.assertFalse(d.em_guerra(self.a,self.c))
        self.assertIsNone(self.b.pacto_estado)

    def test_vassalo_tributo_conserva_ouro(self):
        self.vassalizar()
        self.b.ouro=5
        ce.processar(self.g)
        self.assertEqual((self.a.ouro,self.b.ouro),(2,3))
        self.b.ouro=1
        ce.processar(self.g)
        self.assertEqual((self.a.ouro,self.b.ouro),(2,1))
        self.assertEqual(self.cb.dono_id,self.b.id)

    def test_integracao_e_limpeza(self):
        self.vassalizar()
        self.g.turno+=20; self.b.influencia[self.a.uid]=90
        self.assertFalse(ce.firmar(self.g,self.a,self.b,'integracao')[0])
        self.a.tecnologias.add('Organização Cívica')
        self.cb.construcoes=['Templo']
        self.cb.pressao_religiosa={self.a.uid:30}
        u=Unidade('Guerreiro',2,1,1,'U1')
        self.b.unidades=[u]; self.g.unidades=[u]
        self.assertTrue(ce.firmar(self.g,self.a,self.b,'integracao')[0])
        self.assertEqual(self.cb.dono_id,self.a.id)
        self.assertEqual(self.cb.construcoes,['Templo'])
        self.assertEqual(self.cb.pressao_religiosa,{self.a.uid:30})
        self.assertEqual(self.cb.ocupacao_ate,0)
        self.assertEqual(u.dono_id,self.a.id)
        self.assertEqual(self.a.capital_id,self.ca.id)
        self.assertFalse(self.b.cidades or self.b.unidades)
        self.assertFalse(d.conhecidos(self.a,self.b))
        self.assertEqual(self.b.integrada_a,self.a.uid)

    def test_perda_cidade_e_pacto(self):
        self.proteger()
        siege.transferir_propriedade(self.g,self.cb,self.c)
        self.assertIsNone(self.b.pacto_estado)

    def test_save_legado_e_normalizacao(self):
        ce.carregar(self.b,{})
        self.assertFalse(self.b.influencia)
        ce.carregar(self.b,{'influencia_estado':{self.a.uid:200,'inexistente':50},'pacto_estado':{'patrono':self.a.uid,'tipo':'protecao','desde':5}})
        ce.normalizar(self.g)
        self.assertEqual(self.b.influencia,{self.a.uid:100})
        self.assertEqual(self.b.pacto_estado['desde'],5)
