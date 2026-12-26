import importlib.util
import unittest
from types import SimpleNamespace
from entities import Cidade, Unidade
from players import Jogador
from world import Mundo
import movement
import unit_view
import worker_automation as auto
import modernization as mod

class TestAutomacaoModernizacao(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',False,tipo='barbaro')
        self.c=Cidade('Roma',2,2,0,'C1')
        self.c.tiles_territorio={(x,y) for x in range(1,5) for y in range(1,5)}
        self.j.cidades=[self.c]
        self.w=Mundo.__new__(Mundo)
        self.w.largura=self.w.altura=10
        self.w.tiles=[['Grama']*10 for _ in range(10)]
        self.w.melhorias={}; self.w.estradas=set(); self.w.variantes={}
        self.w.tile_adjacente_rio=lambda x,y:False
        self.j.explorado={(x,y) for x in range(10) for y in range(10)}
        self.j.visivel=set(self.j.explorado)
        self.g=SimpleNamespace(turno=1,mundo=self.w,jogador_humano=self.j,
            jogadores=[self.j,self.b],unidades=[],cidades=[self.c],acampamentos_barbaros=[],
            jogador_por_id=lambda i:{0:self.j,1:self.b}.get(i),
            territorio_cidade=lambda c:c.tiles_territorio,
            cidade_em=lambda x,y:self.c if (x,y)==(2,2) else None,
            cidade_dona_tile=lambda x,y:self.c if (x,y) in self.c.tiles_territorio else None,
            acampamento_em=lambda x,y:None,
            unidades_em=lambda x,y:[u for u in self.g.unidades if (u.x,u.y)==(x,y)],
            atualizar_visibilidade_jogador=lambda j:None,
            rendimentos_cidade=lambda c:{'alimento':1,'producao':2})
        def remover(u):
            self.g.unidades.remove(u); self.j.unidades.remove(u)
        self.g._remover_unidade=remover

    def unidade(self,tipo='Trabalhador',x=2,y=2,j=None):
        j=j or self.j
        u=Unidade(tipo,x,y,j.id,f'U{len(self.g.unidades)+1}')
        self.g.unidades.append(u); j.unidades.append(u)
        return u

    def test_ativar_executa_obra_sem_estrada(self):
        u=self.unidade()
        ok,txt=auto.alternar(self.g,self.j,u)
        self.assertTrue(ok)
        self.assertTrue(u.automatizada)
        self.assertEqual(u.melhorias_restantes,2)
        self.assertEqual(u.movimento,0)
        self.assertFalse(self.w.estradas)
        self.assertFalse(movement.disponivel(u))
        self.assertEqual(unit_view.estado(u),'auto')

    def test_automacao_respeita_cargas_e_remove(self):
        u=self.unidade(); u.melhorias_construidas=2
        self.assertTrue(auto.alternar(self.g,self.j,u)[0])
        self.assertNotIn(u,self.j.unidades)

    def test_replanejar_e_trabalhar_proximo_turno(self):
        u=self.unidade()
        self.w.melhorias[(2,2)]='Fazenda'
        auto.alternar(self.g,self.j,u)
        self.assertNotEqual((u.x,u.y),(2,2))
        self.assertIn((u.x,u.y),self.c.tiles_territorio)
        self.assertEqual(u.melhorias_restantes,3)
        u.novo_turno(preservar_rota=True)
        auto.agir(self.g,self.j,u)
        self.assertEqual(u.melhorias_restantes,2)

    def test_ameaca_visivel_pausa_sem_gastar_carga(self):
        u=self.unidade(); b=self.unidade('Guerreiro Bárbaro',4,2,self.b)
        self.assertTrue(auto.alternar(self.g,self.j,u)[0])
        self.assertEqual((u.x,u.y,u.melhorias_restantes),(2,2,3))
        self.assertIn('ameaça',unit_view.rotulo_estado(u))
        self.j.visivel.remove((b.x,b.y))
        self.assertTrue(auto.agir(self.g,self.j,u).startswith(('Pasto','Fazenda','Mina')))
        self.assertEqual(u.melhorias_restantes,2)

    def test_nao_sair_do_territorio(self):
        u=self.unidade()
        self.c.tiles_territorio={(2,2)}
        self.w.melhorias[(2,2)]='Pasto'
        auto.alternar(self.g,self.j,u)
        self.assertEqual((u.x,u.y),(2,2))
        self.assertEqual(u.melhorias_restantes,3)

    def test_controle_manual_cancela_auto(self):
        u=self.unidade(); u.automatizada=True
        self.assertTrue(movement.ordenar(self.g,u,(3,2))[0])
        self.assertFalse(u.automatizada)
        u.automatizada=True; u.novo_turno(); u.aguardar()
        self.assertFalse(u.automatizada)
        u.automatizada=True; u.fortificar()
        self.assertFalse(u.automatizada)

    def test_persistencia_e_legacy(self):
        u=self.unidade()
        auto.carregar(self.j,u,True)
        self.assertTrue(u.automatizada)
        auto.carregar(self.j,u,False)
        self.assertFalse(u.automatizada)
        guerreiro=self.unidade('Guerreiro')
        auto.carregar(self.j,guerreiro,True)
        self.assertFalse(guerreiro.automatizada)
        u.fortificar(); auto.carregar(self.j,u,True)
        self.assertFalse(u.automatizada)

    def test_modernizar_preserva_identidade(self):
        u=self.unidade('Guerreiro')
        self.j.tecnologias.add('Metalurgia'); self.j.ouro=20
        u.experiencia=9; u.nivel=3; u.vida=57; u.modificadores_temporarios=[{'duracao':2}]
        ident=u.id
        ok,txt=mod.executar(self.g,self.j,u)
        self.assertTrue(ok,txt)
        self.assertIs(self.j.unidades[0],u)
        self.assertEqual((u.id,u.tipo,u.experiencia,u.nivel,u.vida,u.movimento),(ident,'Lanceiro',9,3,57,0))
        self.assertEqual((u.forca,u.defesa,self.j.ouro),(14,12,5))
        self.assertEqual(u.modificadores_temporarios,[{'duracao':2}])
        self.assertFalse(mod.executar(self.g,self.j,u)[0])

    def test_modernizacao_requer_tecnologia_ouro_e_cidade(self):
        u=self.unidade('Guerreiro')
        self.j.ouro=20
        self.assertFalse(mod.executar(self.g,self.j,u)[0])
        self.j.tecnologias.add('Metalurgia'); self.j.ouro=14
        self.assertFalse(mod.executar(self.g,self.j,u)[0])
        self.j.ouro=20; u.x=3
        self.assertFalse(mod.executar(self.g,self.j,u)[0])
        u.x=2; self.c.em_revolta=True
        self.assertFalse(mod.executar(self.g,self.j,u)[0])
        self.assertEqual((self.j.ouro,u.tipo),(20,'Guerreiro'))

    def test_modernizacao_consumo_estrategico_atomico(self):
        u=self.unidade('Lanceiro')
        self.j.tecnologias.update({'Metalurgia','Táticas Militares'})
        self.j.ouro=100
        self.assertFalse(mod.executar(self.g,self.j,u)[0])
        self.assertEqual(self.j.ouro,100)
        self.j.recursos_estrategicos={'Ferro':1}
        self.assertTrue(mod.executar(self.g,self.j,u)[0])
        self.assertEqual(u.tipo,'Espadachim')
        self.assertEqual(self.j.recursos_estrategicos['Ferro'],0)

    def test_modernizacao_sem_barbaro_ou_movimento(self):
        u=self.unidade('Guerreiro Bárbaro',2,2,self.b)
        self.assertIsNone(mod.regra(u))
        u=self.unidade('Guerreiro')
        self.j.tecnologias.add('Metalurgia'); self.j.ouro=20
        u.movimento=0
        self.assertFalse(mod.executar(self.g,self.j,u)[0])
        u.movimento=1; self.c.ocupacao_ate=5
        self.assertFalse(mod.executar(self.g,self.j,u)[0])

    def test_guerreiro_continua_produzivel(self):
        self.j.tecnologias.add('Metalurgia')
        self.assertTrue(self.c.verificar_producao('unidade','Guerreiro',self.j,self.g)[0])

@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para integração')
class TestAutomacaoUpgradeUI(unittest.TestCase):
    def test_painel_e_save(self):
        import pygame
        from game import Jogo
        from simular import configuracao
        from savegame import serializar_jogo
        import modernization_ui as ui
        pygame.init()
        try:
            g=Jogo(pygame.display.set_mode((640,480)),configuracao(12345,cpus=1))
            j=g.jogador_humano
            colono=j.unidades[0]
            u=Unidade('Guerreiro',colono.x,colono.y,j.id)
            g._adicionar_unidade(u)
            g._adicionar_cidade(Cidade('Roma',u.x,u.y,j.id))
            j.tecnologias.add('Metalurgia'); j.ouro=20
            g.selecionar_unidade(u); ui.abrir(g); ui.desenhar(g)
            rect=next(r for r,acao in g.modernizar_acoes if acao=='confirmar')
            ui.tratar_evento(g,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=rect.center))
            self.assertEqual(u.tipo,'Lanceiro')
            trabalhador=Unidade('Trabalhador',u.x,u.y,j.id)
            g._adicionar_unidade(trabalhador); trabalhador.automatizada=True
            estado=next(d for d in serializar_jogo(g)['unidades'] if d['id']==trabalhador.id)
            self.assertTrue(estado['automatizada'])
        finally:
            pygame.quit()
