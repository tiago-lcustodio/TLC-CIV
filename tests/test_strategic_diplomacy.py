import random
import unittest
from types import SimpleNamespace

from entities import Cidade
from events import GerenciadorEventos
from ids import GeradorIDs
from players import Jogador
from world import Mundo
import barbaros
import diplomacy
import diplomatic_trade
import strategic_resources


class TestStrategicDiplomacy(unittest.TestCase):
    def setUp(self):
        self.a=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',False)
        self.ca=Cidade('Roma',1,1,0,'C1'); self.cb=Cidade('Atenas',5,1,1,'C2')
        self.ca.tiles_territorio={(1,1)}; self.cb.tiles_territorio={(5,1)}
        self.a.cidades=[self.ca]; self.b.cidades=[self.cb]
        self.w=Mundo.__new__(Mundo); self.w.largura=8; self.w.altura=6
        self.w.tiles=[['Grama']*8 for _ in range(6)]; self.w.melhorias={(1,1):'Mina'}; self.w.estradas=set()
        self.w.variantes={(1,1):{'nome':'Ferro','recurso_estrategico':'Ferro','melhorias_ativadoras':['Mina'],'modificadores':{'producao':2}}}
        self.g=SimpleNamespace(turno=8,jogadores=[self.a,self.b],cidades=[self.ca,self.cb],mundo=self.w,
                               eventos=GerenciadorEventos())
        diplomacy.registrar(self.g,self.a,self.b)

    def test_fonte_produz_e_acumula(self):
        self.a.tecnologias.add('Metalurgia')
        strategic_resources.processar(self.g); strategic_resources.processar(self.g)
        self.assertEqual(self.a.recursos_estrategicos,{'Ferro':2})
        self.w.melhorias.clear(); strategic_resources.processar(self.g)
        self.assertEqual(self.a.recursos_estrategicos,{'Ferro':2})

    def test_troca_atomica_de_todos_os_termos(self):
        self.a.ouro=30; self.a.recursos_estrategicos={'Ferro':2}; self.a.explorado={(1,1)}
        self.b.tecnologias.add('Agricultura'); self.b.explorado={(5,1)}
        ok,_=diplomatic_trade.executar(self.g,self.a,self.b,
            {'ouro':10,'recursos':{'Ferro':1},'mapa':True},{'tecnologias':['Agricultura'],'mapa':True},True)
        self.assertTrue(ok)
        self.assertEqual((self.a.ouro,self.b.ouro),(20,10))
        self.assertEqual((self.a.recursos_estrategicos['Ferro'],self.b.recursos_estrategicos['Ferro']),(1,1))
        self.assertIn('Agricultura',self.a.tecnologias)
        self.assertEqual(self.a.explorado,self.b.explorado,{(1,1),(5,1)})

    def test_falha_nao_transfere_parcialmente(self):
        self.a.ouro=5; self.a.recursos_estrategicos={'Ferro':1}
        ok,_=diplomatic_trade.executar(self.g,self.a,self.b,{'ouro':10,'recursos':{'Ferro':1}},{},True)
        self.assertFalse(ok); self.assertEqual(self.a.ouro,5); self.assertEqual(self.a.recursos_estrategicos['Ferro'],1)

    def test_ressurgimento_so_na_era_antiga(self):
        barb=Jogador(2,'Bárbaros',(0,0,0),'Bárbaros',False,'Padrão','PB',tipo='barbaro')
        unidades=[]
        self.w.largura=16; self.w.altura=12; self.w.tiles=[['Grama']*16 for _ in range(12)]
        g=SimpleNamespace(turno=8,jogadores=[self.a,self.b,barb],jogador_barbaro=barb,
            configuracao={'densidade_barbaros':'Médio','dificuldade':'Padrão'},mundo=self.w,
            cidades=[self.ca,self.cb],unidades=unidades,acampamentos_barbaros=[],random=random.Random(3),
            gerador_ids=GeradorIDs(),_adicionar_unidade=lambda u,emitir_evento=False:unidades.append(u))
        self.a.visivel={(1,1)}; self.b.visivel={(5,1)}
        self.a.era='Medieval'; self.assertIsNone(barbaros.tentar_ressurgimento(g))
        self.a.era='Antiga'; self.b.era='Antiga'
        self.assertIsNotNone(barbaros.tentar_ressurgimento(g))
        self.assertEqual(len(unidades),1)


if __name__=='__main__': unittest.main()
