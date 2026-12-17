import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade
from events import GerenciadorEventos
import diplomacy
import trade
from world import Mundo
import victory


class TestTrade(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.d=Cidade('Atenas',6,1,1,'C2')
        self.a.cidades=[self.c]; self.b.cidades=[self.d]
        self.a.ouro=30; self.a.tecnologias.add('Comércio')
        self.c.construcoes=['Mercado']
        self.a.explorado={(x,y) for x in range(16) for y in range(8)}
        self.a.visivel=set(self.a.explorado)
        self.w=Mundo.__new__(Mundo); self.w.largura=16; self.w.altura=8
        self.w.tiles=[['Grama']*16 for _ in range(8)]; self.w.estradas=set(); self.w.melhorias={}
        self.c.tiles_territorio={(1,1)}; self.d.tiles_territorio={(6,1)}
        self.g=SimpleNamespace(turno=10,jogadores=[self.a,self.b],
            cidades=[self.c,self.d],eventos=GerenciadorEventos(),mundo=self.w,
            cidade_por_id=lambda i:next((c for c in self.g.cidades if c.id==i),None),
            jogador_por_id=lambda i:{0:self.a,1:self.b}.get(i),
            territorio_cidade=lambda c:c.tiles_territorio,
            adicionar_notificacao=lambda t:None)
        diplomacy.registrar(self.g,self.a,self.b)
        diplomacy.alterar_humor(self.b,self.a,15)
        diplomacy.propor_fronteiras(self.g,self.a,self.b)

    def criar(self):
        self.assertTrue(trade.criar(self.g,self.a,self.c,self.d)[0])

    def test_custo_e_limite(self):
        self.criar()
        self.assertEqual(self.a.ouro,20)
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])
        self.assertEqual(self.a.ouro,20)

    def test_requisitos(self):
        self.c.construcoes=[]
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])
        self.c.construcoes=['Mercado']
        self.a.tecnologias.discard('Comércio')
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])
        self.a.tecnologias.add('Comércio')
        self.a.explorado.clear()
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])

    def test_fronteiras(self):
        diplomacy.encerrar_fronteiras(self.g,self.a,self.b)
        self.assertFalse(trade.criar(self.g,self.a,self.c,self.d)[0])

    def test_receita_e_prazo(self):
        self.criar()
        self.assertEqual(trade.rendimentos(self.g),{})
        self.assertEqual(self.a.ouro,20)
        for t in range(10,13):
            self.g.turno=t; trade.processar(self.g)
        self.assertEqual(len(self.w.estradas),6)
        self.assertEqual(trade.rendimentos(self.g),{0:3,1:1})
        for t in range(13,33):
            self.g.turno=t
            trade.processar(self.g)
        self.assertEqual((self.a.ouro,self.b.ouro),(80,20))
        self.g.turno=33
        trade.processar(self.g)
        self.assertEqual((self.a.ouro,self.b.ouro),(80,20))
        self.assertFalse(self.a.rotas_comerciais)

    def test_guerra_cancela(self):
        self.criar()
        diplomacy.declarar_guerra(self.g,self.a,self.b)
        self.assertFalse(self.a.rotas_comerciais)
        self.assertEqual(trade.rendimentos(self.g),{})

    def test_ocupacao_suspende(self):
        self.criar()
        self.d.ocupacao_ate=15
        self.assertEqual(trade.rendimentos(self.g),{})
        trade.processar(self.g)
        self.assertEqual(len(self.a.rotas_comerciais),1)
        self.g.turno=15
        self.assertEqual(trade.estado(self.g,self.a,self.a.rotas_comerciais[0])[0],'em_viagem')
        for t in range(15,18):
            self.g.turno=t; trade.processar(self.g)
        self.assertEqual(trade.rendimentos(self.g),{0:3,1:1})

    def test_transferencia(self):
        self.criar()
        trade.cancelar_cidade(self.g,self.d)
        self.assertFalse(self.a.rotas_comerciais)
        self.assertEqual(self.a.ouro,20)

    def test_cpu(self):
        self.b.tecnologias.add('Comércio')
        self.d.construcoes=['Mercado']
        self.b.explorado=set(self.a.explorado)
        self.b.ouro=20
        trade.processar_cpu(self.g)
        self.assertEqual(len(self.b.rotas_comerciais),1)
        self.assertEqual(self.b.ouro,10)

    def test_estrada_progressiva_e_pontuacao_dos_dois(self):
        self.criar()
        self.assertEqual(self.w.estradas,{(1,1)})
        self.assertEqual(trade.contagens(self.g,self.a)['total'],0)
        trade.processar(self.g)
        self.assertEqual(len(self.w.estradas),3)
        self.assertEqual(self.a.rotas_comerciais[0]['passo'],2)
        self.g.turno+=1; trade.processar(self.g)
        self.g.turno+=1; trade.processar(self.g)
        self.assertEqual(trade.contagens(self.g,self.a)['enviadas'],1)
        self.assertEqual(trade.contagens(self.g,self.b)['recebidas'],1)
        self.assertEqual(victory.componentes(self.g,self.b)['rotas'],2)

    def test_local_automatico_sem_mercado(self):
        self.c.construcoes=[]
        nova=Cidade('Neapolis',4,1,0,'C3')
        nova.tiles_territorio={(4,1)}
        self.g.cidades.append(nova); self.a.cidades.append(nova)
        antes=self.a.ouro
        trade.sincronizar_locais(self.g)
        self.assertEqual(len(self.a.rotas_locais),1)
        self.assertEqual(self.a.ouro,antes)
        self.assertEqual(len(self.w.estradas),4)
        self.assertEqual(trade.rendimentos(self.g),{0:1})
        self.assertEqual(trade.contagens(self.g,self.a)['locais'],1)
        trade.sincronizar_locais(self.g)
        self.assertEqual(len(self.a.rotas_locais),1)
        trade.processar(self.g)
        self.assertEqual(self.a.ouro,antes+1)

    def test_caravana_interna_distante(self):
        nova=Cidade('Neapolis',11,1,0,'C3')
        nova.tiles_territorio={(11,1)}
        self.g.cidades.append(nova); self.a.cidades.append(nova)
        # A via pode passar por Atenas porque há acordo.
        self.assertTrue(trade.criar(self.g,self.a,self.c,nova)[0])
        for t in range(10,15):
            self.g.turno=t; trade.processar(self.g)
        self.assertEqual(trade.rendimentos(self.g),{0:4})
        self.assertEqual(trade.contagens(self.g,self.a)['internas'],1)

    def test_sem_trajeto_terrestre(self):
        # Num cilindro, uma única barreira pode ser contornada pela outra borda.
        for y in range(8):
            self.w.tiles[y][3]='Água Profunda'
            self.w.tiles[y][10]='Água Profunda'
        ok,motivo=trade.criar(self.g,self.a,self.c,self.d)
        self.assertFalse(ok)
        self.assertIn('trajeto terrestre',motivo)
        self.assertEqual(self.a.ouro,30)

    def test_migracao_legada(self):
        raw=[dict(origem='C1',destino='C2',parceiro=self.b.uid,inicio=10,fim=30)]
        self.a.rotas_comerciais=trade.carregar_rotas(raw)
        self.assertEqual(trade.rendimentos(self.g),{0:3,1:1})
        self.assertEqual(trade.carregar_rotas([dict(raw[0],tipo='caravana',caminho=[[1,1],[6,1]],passo=10)]),[])

    def test_local_sem_ciclo(self):
        for i,x in enumerate((3,4),3):
            c=Cidade('Vila',x,1,0,f'C{i}'); c.tiles_territorio={(x,1)}
            self.g.cidades.append(c); self.a.cidades.append(c)
        trade.sincronizar_locais(self.g)
        self.assertEqual(len(self.a.rotas_locais),2)

    def test_captura_local_preserva_estrada(self):
        nova=Cidade('Vila',4,1,0,'C3'); nova.tiles_territorio={(4,1)}
        self.a.cidades.append(nova); self.g.cidades.append(nova)
        trade.sincronizar_locais(self.g)
        anteriores=set(self.w.estradas)
        trade.cancelar_cidade(self.g,nova)
        self.a.cidades.remove(nova); nova.dono_id=1; self.b.cidades.append(nova)
        self.assertEqual(trade.rendimentos(self.g),{})
        self.assertEqual(self.w.estradas,anteriores)

    def test_save_caravana_preserva_progresso(self):
        import json
        self.criar(); trade.processar(self.g)
        raw=json.loads(json.dumps(self.a.rotas_comerciais))
        restaurado=trade.carregar_rotas(raw)
        self.assertEqual(restaurado,self.a.rotas_comerciais)
        self.assertEqual(restaurado[0]['passo'],2)

    def test_via_bloqueada_por_terceiro(self):
        self.criar()
        terceiro=Jogador(2,'C',(7,8,9),'Celtas',False)
        cidade=Cidade('Celta',3,1,2,'C3'); cidade.tiles_territorio={(3,1)}
        terceiro.cidades=[cidade]; self.g.cidades.append(cidade); self.g.jogadores.append(terceiro)
        self.g.jogador_por_id=lambda i:{0:self.a,1:self.b,2:terceiro}.get(i)
        self.assertEqual(trade.estado(self.g,self.a,self.a.rotas_comerciais[0])[0],'suspensa')
        trade.processar(self.g)
        self.assertEqual(self.a.rotas_comerciais[0]['passo'],0)
