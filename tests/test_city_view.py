import importlib.util
import random
import unittest
from copy import deepcopy
from types import SimpleNamespace
from entities import Cidade, Unidade
from players import Jogador
import city_view as v
import city_art as a

class TestVistaCidade(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(180,50,50),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.c.tiles_territorio={(1,1),(1,2),(2,1)}
        self.j.cidades=[self.c]
        self.u=Unidade('Guerreiro',1,1,0,'U1')
        self.j.unidades=[self.u]
        self.g=SimpleNamespace(turno=8,jogador_humano=self.j,
            jogador_por_id=lambda id:self.j if id==self.j.id else None,
            mundo=SimpleNamespace(melhoria_em=lambda x,y:'Fazenda' if (x,y)==(1,2) else None,
                                  tem_estrada=lambda x,y:(x,y)==(2,1),
                                  terreno=lambda x,y:'Grama', variante_em=lambda x,y:None,
                                  rendimentos_base_tile=lambda x,y:{'alimento':1},
                                  bonus_melhoria_tile=lambda x,y:({'alimento':2},['Fazenda'])))

    def test_porte_monotonico_e_limites(self):
        self.assertEqual([v.porte(p) for p in (1,2,3,5,6,9,10,50)],[0,0,1,1,2,2,3,3])
        for i,p in enumerate((1,3,6,10)):
            self.c.populacao=p
            self.assertEqual(v.miniatura(self.c,self.j).porte,i)

    def test_muralha_requer_edificio_real(self):
        self.c.populacao=25
        self.j.era='Medieval'
        self.assertEqual(v.miniatura(self.c,self.j).muralha,0)
        self.c.construcoes=['Muralha']
        self.assertEqual(v.miniatura(self.c,self.j).muralha,3)
        self.assertEqual(self.c.resistencia_max,100+20*24+40)
        self.c.populacao=1
        self.j.era='Antiga'
        self.assertEqual(v.miniatura(self.c,self.j).muralha,1)

    def test_era_e_capital_afetam_arte(self):
        m=v.miniatura(self.c,self.j)
        self.c.capital=True
        capital=v.miniatura(self.c,self.j)
        self.j.era='Industrial'
        moderno=v.miniatura(self.c,self.j)
        self.assertNotEqual(a.geometria_mini(m),a.geometria_mini(capital))
        self.assertNotEqual(a.geometria_mini(capital),a.geometria_mini(moderno))

    def test_contagem_real_de_melhorias_e_estradas(self):
        self.c.melhorias=[('Fazenda',1,2),('Mina',2,1),('Fazenda',9,9)]
        d=v.descrever(self.g,self.c)
        self.assertEqual(d.melhorias,(('Fazenda',1),))
        self.assertEqual(d.estradas,1)
        self.assertEqual([(t.x,t.y,t.melhoria,t.estrada) for t in d.tiles],
                         [(1,1,'',False),(2,1,'',True),(1,2,'Fazenda',False)])
        self.assertEqual(dict(d.tiles[-1].rendimentos)['alimento'],3)

    def test_guarnicao_propria_no_centro(self):
        self.u.fortificada=True
        sobra=Unidade('Guerreiro',2,1,0,'U2')
        self.j.unidades.append(sobra)
        self.assertEqual(v.descrever(self.g,self.c).guarnicao,(('Guerreiro',True,1),))

    def test_conexoes_reais_e_tropas_visiveis_nos_tiles(self):
        rival=Jogador(1,'B',(40,90,180),'Gregos',uid='P2')
        inimigo=Unidade('Arqueiro',2,1,1,'U3'); rival.unidades=[inimigo]
        self.j.guerras[rival.uid]=1; self.j.visivel={(1,1),(2,1)}
        self.g.jogadores=[self.j,rival]; self.g.unidades=[self.u,inimigo]
        self.g.jogador_por_id=lambda id:self.j if id==0 else rival if id==1 else None
        self.g.mundo.vizinhos=lambda x,y:[(1,1),(2,1)] if (x,y) in ((1,1),(2,1)) else []
        self.g.mundo.tem_estrada=lambda x,y:(x,y) in ((1,1),(2,1))
        d=v.descrever(self.g,self.c); centro=next(t for t in d.tiles if t.central); vizinho=next(t for t in d.tiles if (t.x,t.y)==(2,1))
        self.assertIn((2,1),centro.conexoes_estrada)
        self.assertTrue(vizinho.unidades[0].inimiga)
        self.assertEqual(vizinho.unidades[0].tipo,'Arqueiro')

    def test_inventario_e_danos_refletem_estado_sem_mutacao(self):
        self.c.construcoes=['Templo','Mercado','Muralha']
        self.c.dano_cerco=25
        self.c.em_revolta=True
        self.c.ocupacao_ate=10
        antes=deepcopy(vars(self.c)); rng=random.getstate()
        d=v.descrever(self.g,self.c)
        self.assertEqual(d.edificios,('Mercado','Muralha','Templo'))
        self.assertTrue(d.ocupada and d.revolta)
        self.assertEqual(d.resistencia,d.resistencia_max-25)
        self.assertTrue(a.geometria_vista(d))
        self.assertEqual(vars(self.c),antes)
        self.assertEqual(random.getstate(),rng)

    def test_cidade_estrangeira_nao_tem_vista_privada(self):
        self.g.jogador_humano=Jogador(1,'B',(50,100,150),'Gregos')
        with self.assertRaises(ValueError): v.descrever(self.g,self.c)

    def test_desenhos_diferem_por_populacao_e_edificios(self):
        antes=v.descrever(self.g,self.c)
        self.c.populacao=6
        crescida=v.descrever(self.g,self.c)
        self.c.construcoes=['Templo','Muralha']
        construida=v.descrever(self.g,self.c)
        self.assertNotEqual(a.geometria_mini(antes.miniatura),a.geometria_mini(crescida.miniatura))
        self.assertNotEqual(a.geometria_vista(crescida),a.geometria_vista(construida))
        self.assertIs(a.geometria_vista(construida),a.geometria_vista(construida))

    def test_geometria_permanece_nos_limites(self):
        self.c.populacao=30; self.c.capital=True
        self.c.construcoes=['Templo','Muralha','Celeiro','Oficina','Biblioteca','Mercado','Praça Pública']
        for era in ('Antiga','Medieval','Contemporânea'):
            self.j.era=era
            d=v.descrever(self.g,self.c)
            for formas,w,h in ((a.geometria_mini(d.miniatura),96,96),(a.geometria_vista(d),480,280)):
                for tipo,_,g in formas:
                    if tipo in ('rect','ellipse'):
                        x,y,l,alt=g
                        self.assertTrue(0<=x<=x+l<=w and 0<=y<=y+alt<=h,(tipo,g,era))
                    else:
                        pts=g if tipo=='polygon' else g[0]
                        self.assertTrue(all(0<=x<w and 0<=y<h for x,y in pts),(tipo,g,era))

@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para integração')
class TestVistaUI(unittest.TestCase):
    def test_painel_e_cache(self):
        import pygame
        import city_view_ui as ui
        from game import Jogo
        from simular import configuracao
        pygame.init()
        try:
            g=Jogo(pygame.display.set_mode((640,480)),configuracao(12345,cpus=1))
            u=next(u for u in g.jogador_humano.unidades if u.tipo=='Colono')
            c=Cidade('Roma',u.x,u.y,g.jogador_humano.id)
            g._adicionar_cidade(c)
            c.construcoes=['Templo','Muralha']; c.populacao=4
            g.abrir_cidade(c); g.desenhar_modal_cidade()
            self.assertTrue(g.tela.get_rect().contains(g.rect_vista_cidade))
            ui.abrir(g)
            for w,h in ((640,480),(1100,720)):
                g.tela=pygame.display.set_mode((w,h)); g._atualizar_layout()
                for aba,_ in ui.ABAS:
                    g.vista_aba=aba
                    ui.desenhar(g)
                    self.assertTrue(all(g.tela.get_rect().contains(r) for r,_,_ in g.vista_acoes))
            d=v.descrever(g,c)
            self.assertEqual(a.sprite(d.miniatura).get_size(),(30,30))
            self.assertIs(a.sprite(d.miniatura),a.sprite(d.miniatura))
            self.assertEqual(a.panorama(d,(360,210)).get_size(),(360,210))
            ui.tratar_evento(g,pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
            self.assertEqual(g.modal,'cidade')
        finally:
            pygame.quit()
