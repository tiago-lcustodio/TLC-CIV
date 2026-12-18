import unittest
from types import SimpleNamespace

import map_view
from players import Jogador


class TestMapView(unittest.TestCase):
    def test_bordas_externas_e_divisa_rival(self):
        territorios={(1,1):0,(2,1):0,(3,1):1}
        bordas=list(map_view.bordas_territorio(territorios,set(territorios)))
        self.assertNotIn(((1,1),'L',0),bordas)
        self.assertIn(((2,1),'L',0),bordas)
        self.assertIn(((3,1),'O',1),bordas)
        self.assertEqual(len(bordas),10)

    def test_fronteira_nao_revela_tile_desconhecido(self):
        bordas=list(map_view.bordas_territorio({(1,1):0,(2,1):0},{(1,1)}))
        self.assertTrue(bordas)
        self.assertFalse(any(tile==(2,1) for tile,_,_ in bordas))

    def test_minimapa_cabe_no_viewport(self):
        viewport=(0,102,1100,560)
        r=map_view.retangulo_minimapa(viewport,72,36)
        self.assertEqual(r[0]+r[2],viewport[0]+viewport[2]-10)
        self.assertEqual(r[1]+r[3],viewport[1]+viewport[3]-10)
        self.assertGreaterEqual(r[0],viewport[0])
        self.assertGreaterEqual(r[1],viewport[1])
        self.assertLessEqual(r[0]+r[2],viewport[0]+viewport[2])
        self.assertLessEqual(r[1]+r[3],viewport[1]+viewport[3])
        self.assertGreater(r[2],r[3])

    def test_clique_minimapa_mapeia_extremos(self):
        r=(10,20,180,90)
        self.assertEqual(map_view.mundo_no_minimapa((10,20),r,72,36),(0,0))
        self.assertEqual(map_view.mundo_no_minimapa((189,109),r,72,36),(71,35))

    def test_identifica_rio_estrada_e_trajeto_sem_revelar_nevoa(self):
        j=Jogador(0,'A',(1,2,3),'Romanos')
        j.explorado={(2,2)}; j.rotas_locais=[]; j.rotas_comerciais=[]
        unidade=SimpleNamespace(rota=[(2,2)])
        j.unidades=[unidade]
        mundo=SimpleNamespace(tile_adjacente_rio=lambda x,y:True,tem_estrada=lambda x,y:True)
        g=SimpleNamespace(mundo=mundo,jogador_humano=j,jogadores=[j],unidade_selecionada=unidade)
        self.assertEqual(map_view.linhas_no_tile(g,j,(1,1)),[])
        itens=map_view.linhas_no_tile(g,j,(2,2))
        self.assertIn(('Rio','azul'),itens)
        self.assertIn(('Estrada','marrom'),itens)
        self.assertIn(('Trajeto da unidade selecionada','amarelo'),itens)


if __name__=='__main__': unittest.main()
