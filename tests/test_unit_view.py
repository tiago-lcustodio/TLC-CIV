import importlib.util
import unittest

import movement
import unit_view
from entities import Unidade
from players import Jogador


def separadas(a,b):
    ax,ay,aw,ah=a
    bx,by,bw,bh=b
    return ax+aw<=bx or bx+bw<=ax or ay+ah<=by or by+bh<=ay


class TestUnitView(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(30,100,200),'Romanos')
        self.u=Unidade('Guerreiro',1,1,0,'U1')
        self.v=Unidade('Trabalhador',1,2,0,'U2')
        self.j.unidades=[self.u,self.v]
        self.j.explorado={(x,y) for x in range(7) for y in range(7)}

    def test_estados_distintos(self):
        self.assertEqual(unit_view.estado(self.u),'livre')
        self.u.movimento=0
        self.assertEqual(unit_view.estado(self.u),'esgotada')
        self.u.aguardar()
        self.assertEqual(unit_view.estado(self.u),'espera')
        self.u.novo_turno()
        self.u.fortificar()
        self.u.novo_turno()
        self.assertEqual(unit_view.estado(self.u),'fortificada')
        self.u.definir_rota([(2,1)])
        self.u.movimento=0
        self.assertEqual(unit_view.estado(self.u),'rota')
        self.assertEqual(unit_view.rotulo_estado(self.u),'Em rota: 1 passo(s)')

    def test_embarcada_e_morta(self):
        barco=Unidade('Galé',1,1,0)
        barco.embarcar(self.u)
        self.assertEqual(unit_view.estado(self.u),'embarcada')
        self.u.vida=0
        self.assertEqual(unit_view.estado(self.u),'inativa')

    def test_sprite_em_pilha_prioriza_selecionada(self):
        self.v.x,self.v.y=self.u.x,self.u.y
        self.assertEqual(unit_view.sprites_visiveis(self.j.unidades,self.j.explorado),[self.v])
        self.assertEqual(unit_view.sprites_visiveis(self.j.unidades,self.j.explorado,self.u),[self.u])
        self.u.vida=0
        self.assertEqual(unit_view.sprites_visiveis(self.j.unidades,self.j.explorado,self.u),[self.v])

    def test_rotas_proprias_sem_selecao(self):
        self.u.definir_rota([(2,1),(3,1)])
        self.v.definir_rota([(2,2),(3,2)])
        rotas=list(unit_view.trajetorias(self.j))
        self.assertEqual([u for u,_,_ in rotas],[self.u,self.v])
        self.assertEqual(rotas[0][1],[(1,1),(2,1),(3,1)])
        self.assertTrue(all(completa for _,_,completa in rotas))

    def test_selecionada_renderizada_por_ultimo(self):
        self.u.definir_rota([(2,1)])
        self.v.definir_rota([(2,2)])
        self.assertEqual([u for u,_,_ in unit_view.trajetorias(self.j,self.u)],[self.v,self.u])

    def test_rota_na_nevoa_nao_revela_destino_nem_salta_lacuna(self):
        self.j.explorado={(1,1),(2,1),(4,1)}
        self.u.definir_rota([(2,1),(3,1),(4,1)])
        self.assertEqual(list(unit_view.trajetorias(self.j)),[(self.u,[(1,1),(2,1)],False)])
        self.j.explorado={(1,1),(4,1)}
        self.assertFalse(list(unit_view.trajetorias(self.j)))

    def test_rota_inimiga_embarcada_ou_cancelada_invisivel(self):
        self.u.definir_rota([(2,1)])
        self.v.definir_rota([(2,2)])
        self.v.dono_id=1
        self.assertEqual(len(list(unit_view.trajetorias(self.j))),1)
        self.u.cancelar_rota()
        self.assertFalse(list(unit_view.trajetorias(self.j)))
        self.u.definir_rota([(2,1)])
        self.u.embarcada_em=Unidade('Galé',1,1,0)
        self.assertFalse(list(unit_view.trajetorias(self.j)))

    def test_tab_so_avanca_para_outra_unidade_livre(self):
        self.assertIs(movement.proxima_manual(self.j,self.u),self.v)
        self.v.definir_rota([(2,2)])
        self.assertIsNone(movement.proxima_manual(self.j,self.u))
        self.assertIs(movement.proxima_manual(self.j,self.v),self.u)
        self.u.aguardar()
        self.assertIsNone(movement.proxima_manual(self.j,self.v))
        self.v.cancelar_rota()
        self.assertIs(movement.proxima_manual(self.j,None),self.v)

    def test_geometria_sem_sobreposicao(self):
        for w,h in ((1100,720),(640,480),(360,360),(1920,1080)):
            g=unit_view.geometria(w,h,102,True)
            p=g['painel']
            self.assertIsNotNone(p)
            self.assertEqual(p[0],8)
            self.assertGreaterEqual(w-(p[0]+p[2]),144)
            areas=list(g.values())
            for i,a in enumerate(areas):
                x,y,larg,alt=a
                self.assertTrue(x>=0 and y>=0 and x+larg<=w and y+alt<=h)
                self.assertTrue(all(separadas(a,b) for b in areas[i+1:]))
            for quantidade in (1,3,4,5):
                botoes=unit_view.botoes(p,quantidade)
                self.assertEqual(len(botoes),quantidade)
                for i,(x,y,larg,alt) in enumerate(botoes):
                    self.assertTrue(p[0]<=x and x+larg<=p[0]+p[2])
                    self.assertTrue(p[1]<=y and y+alt<=p[1]+p[3])
                    self.assertTrue(all(separadas(botoes[i],b) for b in botoes[i+1:]))

    def test_sem_selecao_restitui_area_do_mapa(self):
        com=unit_view.geometria(1100,720,102,True)
        sem=unit_view.geometria(1100,720,102,False)
        self.assertIsNone(sem['painel'])
        self.assertGreater(sem['mapa'][3],com['mapa'][3])
        self.assertEqual(sem['mensagem'],com['mensagem'])
        self.assertFalse(unit_view.botoes(sem['painel'],3))


@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para integração')
class TestUnitViewUI(unittest.TestCase):
    def test_tab_e_rodape_com_jogo_real(self):
        import pygame
        from simular import configuracao
        from game import Jogo
        import unit_ui
        pygame.init()
        try:
            g=Jogo(pygame.display.set_mode((1100,720)),configuracao(12345,cpus=1))
            g.modal=None
            u=g.jogador_humano.unidades[0]
            outro=Unidade('Trabalhador',u.x,u.y,g.jogador_humano.id)
            g._adicionar_unidade(outro)
            g.selecionar_unidade(u)
            painel=g.unit_geometria['painel']
            self.assertIsNotNone(painel)
            for v in g.jogador_humano.unidades: v.movimento=0
            camera=(g.offset_x,g.offset_y)
            self.assertIsNone(g.selecionar_proxima_unidade(u,manual=True))
            self.assertIs(g.unidade_selecionada,u)
            self.assertEqual((g.offset_x,g.offset_y),camera)
            u.movimento=u.movimento_max
            self.assertIsNone(g.selecionar_proxima_unidade(u,manual=True))
            self.assertEqual((g.offset_x,g.offset_y),camera)
            outro.movimento=outro.movimento_max
            self.assertIs(g.selecionar_proxima_unidade(u,manual=True),outro)
            for w,h in ((1100,720),(640,480)):
                g.tela=pygame.display.set_mode((w,h)); g._atualizar_layout()
                g.desenhar_mapa(); g.desenhar_barras_rolagem(); g.desenhar_interface()
                p=pygame.Rect(g.unit_geometria['painel'])
                self.assertFalse(g.viewport.colliderect(p))
                self.assertIsNone(g.tela_para_tile(p.center))
                for rect,_,_,_ in unit_ui.comandos(g):
                    self.assertTrue(p.contains(rect))
                g.selecionar_unidade(None)
                self.assertIsNone(g.unit_geometria['painel'])
                g.desenhar_interface()
                g.selecionar_unidade(outro)
            # Clicar em detalhes da ficha abre o modal correto e não dá ordem ao mapa.
            rect=next(r for r,_,a,_ in unit_ui.comandos(g) if a=='detalhes')
            self.assertTrue(unit_ui.tratar_clique(g,rect.center))
            self.assertEqual(g.modal,'ajuda')
        finally:
            pygame.quit()

    def test_trajetorias_renderizam_sem_selecao(self):
        import pygame
        from simular import configuracao
        from game import Jogo
        pygame.init()
        try:
            g=Jogo(pygame.display.set_mode((640,480)),configuracao(12345,cpus=1))
            u=g.jogador_humano.unidades[0]
            p=next((x,y) for x,y in g.jogador_humano.explorado
                   if max(abs(x-u.x),abs(y-u.y))==1)
            u.definir_rota([p])
            g.selecionar_unidade(None)
            g.desenhar_mapa()
            g.selecionar_unidade(u)
            g.desenhar_mapa()
            self.assertEqual(u.rota,[p])
        finally:
            pygame.quit()
