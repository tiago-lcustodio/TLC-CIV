import importlib.util
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from entities import Cidade
from players import Jogador
import city_management as m

class TestGestao(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(1,2,3),'Romanos',True)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.g=SimpleNamespace(turno=5)
        self.c.populacao=2

    def add(self,cat,nome):
        return m.enfileirar(self.c,self.j,self.g,cat,nome)[0]

    def proximo(self):
        return m.proximo(self.g,self.j,self.c,2)

    def test_default_manual(self):
        self.assertFalse(self.c.governador)
        self.assertIsNone(self.proximo())
        self.assertIsNone(self.c.producao_nome)

    def test_ordenacao_e_limite(self):
        for n in ['Guerreiro','Trabalhador','Guerreiro','Colono','Trabalhador']:
            self.assertTrue(self.add('unidade',n))
        self.assertFalse(self.add('unidade','Guerreiro'))
        self.assertTrue(m.editar(self.c,self.j,1,-1))
        self.assertEqual(self.proximo(),('Fila','Trabalhador'))
        self.assertEqual(len(self.c.fila_producao),4)
        self.assertIsNone(self.proximo())

    def test_repetir_unidade_ativa(self):
        self.c.iniciar_producao('unidade','Guerreiro',self.j,2)
        self.assertTrue(self.add('unidade','Guerreiro'))
        self.assertIsNone(self.proximo())

    def test_revalidacao_sem_saltar_fila(self):
        self.assertTrue(self.add('unidade','Colono'))
        self.assertTrue(self.add('unidade','Guerreiro'))
        self.c.populacao=1
        self.c.governador=True
        with patch('ai_strategy.escolher_producao') as ia:
            self.assertIsNone(self.proximo())
            ia.assert_not_called()
        self.assertEqual(len(self.c.fila_producao),2)
        self.assertTrue(m.editar(self.c,self.j,0))
        self.assertEqual(self.proximo(),('Fila','Guerreiro'))

    def test_respeita_pausa_revolta_ocupacao(self):
        self.add('unidade','Guerreiro')
        self.c.fila_suspensa=True
        self.assertIsNone(self.proximo())
        self.c.fila_suspensa=False
        self.c.em_revolta=True
        self.assertIsNone(self.proximo())
        self.c.em_revolta=False
        self.c.ocupacao_ate=6
        self.assertIsNone(self.proximo())
        self.g.turno=6
        self.assertEqual(self.proximo(),('Fila','Guerreiro'))

    def test_governador_apenas_ociosa(self):
        self.c.governador=True
        ouro=self.j.ouro
        with patch('ai_strategy.escolher_producao',return_value=('unidade','Trabalhador')) as ia:
            self.assertEqual(self.proximo(),('Governador','Trabalhador'))
            self.assertIsNone(self.proximo())
            ia.assert_called_once()
        self.assertEqual(self.j.ouro,ouro)

    def test_retomada_de_progresso(self):
        self.c.iniciar_producao('unidade','Guerreiro',self.j,2)
        self.c.avancar_producao(4)
        self.c.cancelar_producao(self.j)
        self.add('unidade','Guerreiro')
        self.proximo()
        self.assertEqual(self.c.producao_investida,4)
        self.assertFalse(self.c.projetos_pausados)

    def test_transferencia_e_propriedade(self):
        self.add('unidade','Guerreiro')
        self.c.governador=True
        self.c.fila_suspensa=True
        self.c.dono_id=1
        self.assertFalse(m.editar(self.c,self.j,0))
        self.assertIsNone(self.proximo())
        self.c.descartar_projetos()
        self.assertEqual((self.c.fila_producao,self.c.governador,self.c.fila_suspensa),([],False,False))

    def test_save_legado_e_dados_invalidos(self):
        m.carregar(self.c,{'fila_producao':[['unidade','Guerreiro'],None,['unidade','Inexistente'],['unidade','Trabalhador']], 'governador':True,'fila_suspensa':True})
        self.assertEqual(self.c.fila_producao,[('unidade','Guerreiro'),('unidade','Trabalhador')])
        self.assertTrue(self.c.governador and self.c.fila_suspensa)
        m.carregar(self.c,{})
        self.assertEqual((self.c.fila_producao,self.c.governador,self.c.fila_suspensa),([],False,False))

    def test_edificio_nao_duplica(self):
        self.j.tecnologias.add('Agricultura')
        self.j.tecnologias.add('Cerâmica')
        self.assertTrue(self.add('construcao','Celeiro'))
        self.assertFalse(self.add('construcao','Celeiro'))
        self.assertEqual(self.proximo(),('Fila','Celeiro'))
        self.assertFalse(self.add('construcao','Celeiro'))

    def test_sem_producao_nao_consumir_fila(self):
        self.add('unidade','Guerreiro')
        self.assertIsNone(m.proximo(self.g,self.j,self.c,0))
        self.assertEqual(len(self.c.fila_producao),1)

@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para integração')
class TestGestaoUI(unittest.TestCase):
    def test_interface_e_save(self):
        import pygame
        from game import Jogo
        from simular import configuracao
        from savegame import serializar_jogo
        import city_management_ui as ui
        pygame.init()
        try:
            g=Jogo(pygame.display.set_mode((640,480)),configuracao(12345,cpus=1))
            u=next(u for u in g.jogador_humano.unidades if u.tipo=='Colono')
            c=Cidade('Roma',u.x,u.y,g.jogador_humano.id)
            g._adicionar_cidade(c)
            g.abrir_cidade(c)
            ui.abrir(g)
            self.assertTrue(m.enfileirar(c,g.jogador_humano,g,'unidade','Guerreiro')[0])
            ui.desenhar(g)
            rect=next(r for r,a,_ in g.gestao_acoes if a=='governador')
            ui.tratar_evento(g,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=rect.center))
            self.assertTrue(c.governador)
            estado=next(d for d in serializar_jogo(g)['cidades'] if d['id']==c.id)
            self.assertEqual(estado['fila_producao'],[['unidade','Guerreiro']])
            self.assertTrue(estado['governador'])
            c2=Cidade('Roma',1,1,0)
            m.carregar(c2,estado)
            self.assertEqual(c2.fila_producao,c.fila_producao)
            self.assertTrue(c2.governador)
        finally:
            pygame.quit()
