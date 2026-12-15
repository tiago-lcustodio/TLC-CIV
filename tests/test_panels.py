import importlib.util
import unittest
from types import SimpleNamespace

@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para interface')
class TestPanels(unittest.TestCase):
    def test_paginacao(self):
        from panel_ui import pagina
        self.assertEqual(pagina(0,0,9),(0,0,slice(0,1)))
        self.assertEqual(pagina(11,4,9),(2,2,slice(8,12)))
        self.assertEqual(pagina(11,4,-1),(0,2,slice(0,4)))

    def test_grade_sem_sobreposicao(self):
        import pygame
        from panel_ui import grade
        base=pygame.Rect(10,20,800,500)
        itens=grade(base,9,3,78)
        self.assertEqual(len(itens),9)
        for i,a in enumerate(itens):
            self.assertTrue(base.contains(a))
            self.assertFalse(any(a.colliderect(b) for b in itens[i+1:]))

    def test_filtros_militares(self):
        from entities import Unidade
        from dashboard_ui import filtro_unidades
        a=Unidade('Guerreiro',1,1,0)
        b=Unidade('Trabalhador',2,2,0)
        c=Unidade('Guerreiro',3,3,0)
        b.vida=50
        c.definir_rota([(4,3)])
        j=SimpleNamespace(unidades=[a,b,c])
        self.assertEqual(filtro_unidades(j,'todas'),[a,b,c])
        self.assertEqual(filtro_unidades(j,'livres'),[a,b])
        self.assertEqual(filtro_unidades(j,'feridas'),[b])
        self.assertEqual(filtro_unidades(j,'rotas'),[c])

    def test_estado_unidade(self):
        from entities import Unidade
        from dashboard_ui import estado_unidade
        u=Unidade('Guerreiro',1,1,0)
        self.assertEqual(estado_unidade(u),'Aguardando ordens')
        u.aguardar()
        self.assertEqual(estado_unidade(u),'Aguardando')
        u.novo_turno()
        u.fortificar()
        self.assertEqual(estado_unidade(u),'Fortificada')

    def test_renderizacao_paineis(self):
        import pygame
        from unittest.mock import patch
        from assets import GerenciadorAssets
        from players import Jogador
        import dashboard_ui, policy_ui, religion_ui, trade_ui, diplomacy_ui
        pygame.font.init()
        try:
            j=Jogador(0,'A',(50,100,150),'Romanos')
            j.visivel=set()
            j.explorado=set()
            g=SimpleNamespace(jogador_humano=j,jogadores=[j],cidades=[],turno=1,
                calendario=SimpleNamespace(texto='4000 a.C.'),mundo=SimpleNamespace(seed=123),
                assets=GerenciadorAssets(),
                fonte_grande=pygame.font.Font(None,25),fonte_negrito=pygame.font.Font(None,17),
                fonte_pequena=pygame.font.Font(None,15),
                capital_jogador=lambda j:None,
                totais_civilizacao=lambda j:{k:0 for k in ('alimento','ouro','ciencia','fe','lealdade')},
                taxas_civilizacao=lambda j:{k:0 for k in ('alimento','producao','ouro','ciencia','fe','lealdade')},
                felicidade_media=lambda j:0,custo_manutencao_jogador=lambda j:0,
                linhas_bonus_status=lambda j:['Nenhum bônus ativo.'],
                contatos_diplomacia_humano=lambda:[],
                desenhar_texto_quebrado=lambda *a,**kw:None)
            for w,h in ((1100,720),(640,480)):
                g.tela=pygame.Surface((w,h))
                g.largura_tela=w; g.altura_tela=h
                for tema in ('status','militar'):
                    dashboard_ui.abrir(g,tema)
                    dashboard_ui.desenhar(g,tema)
                    self.assertTrue(g.dash_acoes)
                for mod,acoes in ((policy_ui,'pol_acoes'),(religion_ui,'rel_acoes'),(trade_ui,'trade_acoes'),(diplomacy_ui,'dip_acoes')):
                    mod.abrir(g)
                    with patch('trade.rendimentos',return_value={}):
                        mod.desenhar(g)
                    self.assertTrue(getattr(g,acoes))
        finally:
            pygame.font.quit()
