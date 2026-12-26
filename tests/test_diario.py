import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import diario
import research
from entities import Cidade
from players import Jogador
from events import (GerenciadorEventos, ON_TECH_RESEARCHED, ON_CITY_FOUNDED,
                    ON_CITY_CAPTURED, ON_TURN_START, ON_DIPLOMACY)
from timeline import CalendarioJogo


class TestDiario(unittest.TestCase):
    def setUp(self):
        self.h=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',False)
        self.c=Cidade('Roma',1,1,0,'C1')
        self.h.cidades=[self.c]
        self.g=SimpleNamespace(turno=1,calendario=CalendarioJogo(),jogador_humano=self.h,
                               jogadores=[self.h,self.b],eventos=GerenciadorEventos(),
                               cidade_por_id=lambda i:self.c if i==self.c.id else None)
        diario.inicializar(self.g)

    def test_avisos_nao_descartados_ao_ler(self):
        a=diario.avisar(self.g,'Pesquisa concluída','tecnologia')
        b=diario.avisar(self.g,'Combate','combate',atacante='Guerreiro',defensor='Arqueiro')
        self.assertEqual(diario.nao_lidos(self.g),2)
        a['lido']=True
        self.assertEqual(diario.nao_lidos(self.g),1)
        diario.marcar_todos(self.g)
        self.assertEqual(diario.nao_lidos(self.g),0)
        self.assertEqual(self.g.notificacoes,[a,b])
        self.assertEqual(b['defensor'],'Arqueiro')

    def test_rotina_agrupada_sem_ocultar_eventos_importantes(self):
        a=diario.avisar_rotina(self.g,'obras','Fazenda em Roma','unidade')
        diario.avisar(self.g,'Combate','combate')
        b=diario.avisar_rotina(self.g,'obras','Mina em Roma','unidade')
        self.assertIs(a,b)
        self.assertEqual(diario.nao_lidos(self.g),2)
        self.assertIn('Fazenda em Roma',a['texto'])
        self.assertIn('Mina em Roma',a['texto'])
        self.assertEqual(diario._carregar(json.loads(json.dumps(self.g.notificacoes)),100,True),self.g.notificacoes)
        a['lido']=True
        diario.avisar_rotina(self.g,'obras','Pasto em Roma','unidade')
        self.g.turno+=1
        diario.avisar_rotina(self.g,'obras','Mina em Atenas','unidade')
        self.assertEqual(len(self.g.notificacoes),4)

    def test_limite_prioriza_nao_lidos(self):
        with patch('diario.LIMITE_AVISOS',2):
            a=diario.avisar(self.g,'1')
            b=diario.avisar(self.g,'2')
            b['lido']=True
            c=diario.avisar(self.g,'3')
            self.assertEqual(self.g.notificacoes,[a,c])

    def test_cronica_nao_revela_povo_desconhecido(self):
        e=self.g.eventos
        e.emitir(ON_TECH_RESEARCHED,1,jogador_id=1,tecnologia='Navegação')
        e.emitir(ON_TURN_START,1,ano=-4000)
        self.assertEqual(self.g.cronicas,[])
        self.h.contatos_diplomaticos.add(self.b.uid)
        e.emitir(ON_TECH_RESEARCHED,1,jogador_id=1,tecnologia='Escrita')
        self.assertIn('Gregos',self.g.cronicas[0]['texto'])

    def test_cronica_cidade_preserva_nome_e_turno(self):
        self.g.eventos.emitir(ON_CITY_FOUNDED,1,cidade_id='C1')
        self.c.nome='Nova Roma'
        self.g.turno=2; self.g.calendario.avancar()
        self.assertIn('Roma.',self.g.cronicas[0]['texto'])
        self.assertEqual(diario.data_texto(self.g.cronicas[0]),'T1 · 4000 a.C.')

    def test_perda_de_cidade_registrada_sem_contato(self):
        self.c.dono_id=1
        self.g.eventos.emitir(ON_CITY_CAPTURED,1,cidade_id='C1',antigo_dono=self.h.uid,novo_dono=self.b.uid)
        self.assertIn('Roma',self.g.cronicas[0]['texto'])
        self.assertNotIn('Gregos',self.g.cronicas[0]['texto'])

    def test_guerra_e_paz(self):
        self.h.contatos_diplomaticos.add(self.b.uid)
        for acao in ('guerra','paz'):
            self.g.eventos.emitir(ON_DIPLOMACY,1,acao=acao,origem=self.h.uid,destino=self.b.uid)
        self.assertEqual(len(self.g.cronicas),2)
        self.assertIn('firmou paz',self.g.cronicas[-1]['texto'])

    def test_desbloqueios_por_pesquisa_sem_repetir(self):
        antes=diario.desbloqueios(self.h)
        research.selecionar(self.h,'Navegação')
        self.h.ciencia=8
        self.assertEqual(research.processar(self.h,1,self.g.eventos),'Navegação')
        novos=diario.desbloqueios(self.h)-antes
        self.assertEqual(novos,{('unidade','Galé'),('melhoria','Barco de Pesca')})
        self.assertIn('Galé',diario.texto_desbloqueios(novos))

    def test_desbloqueios_politica_e_tecnologia(self):
        antes=diario.desbloqueios(self.h)
        self.h.tecnologias.add('Agricultura')
        novos=diario.desbloqueios(self.h)-antes
        self.assertIn(('política','Agrarismo'),novos)
        self.assertIn(('pesquisa','Cerâmica'),novos)
        self.assertNotIn(('construção','Celeiro'),novos)

    def test_persistencia_e_save_legado(self):
        self.g.ativ_auto=True
        diario.avisar(self.g,'Lido')['lido']=True
        diario.avisar(self.g,'Novo')
        self.g.eventos.emitir(ON_CITY_FOUNDED,1,cidade_id=self.c.id)
        raw=json.loads(json.dumps({k:getattr(self.g,k) for k in ('ativ_auto','notificacoes','cronicas')}))
        self.g.eventos=GerenciadorEventos()
        diario.inicializar(self.g,raw)
        self.assertTrue(self.g.ativ_auto)
        self.assertEqual(diario.nao_lidos(self.g),1)
        self.assertEqual(self.g.cronicas,raw['cronicas'])
        self.g.eventos=GerenciadorEventos()
        diario.inicializar(self.g,{})
        self.assertTrue(self.g.ativ_auto)
        self.assertFalse(self.g.notificacoes)
        self.assertFalse(self.g.cronicas)


@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para integração')
class TestDiarioUI(unittest.TestCase):
    def test_interface_e_save_real(self):
        import pygame
        import activities_ui
        from game import Jogo
        from simular import configuracao
        from savegame import salvar_jogo
        pygame.init()
        try:
            jogo=Jogo(pygame.display.set_mode((1100,720)),configuracao(12345,cpus=1))
            jogo.modal=None
            jogo.ativ_auto=False
            jogo._solicitar_atividades_auto()
            self.assertIsNone(jogo.modal)
            jogo.ativ_auto=True
            jogo._solicitar_atividades_auto()
            self.assertEqual(jogo.modal,'atividades')
            aviso=diario.avisar(jogo,'Aviso longo '*100,'combate',atacante='Guerreiro',defensor='Arqueiro')
            for w,h in ((1100,720),(640,480)):
                jogo.tela=pygame.display.set_mode((w,h))
                jogo._atualizar_layout()
                for aba,_ in activities_ui.TABS:
                    activities_ui.abrir(jogo,aba)
                    activities_ui.desenhar(jogo)
                    self.assertTrue(all(jogo.tela.get_rect().contains(r) for r,_,_ in jogo.ativ_acoes))
                activities_ui.abrir(jogo,'avisos')
                activities_ui.desenhar(jogo)
                rect=next(r for r,a,v in jogo.ativ_acoes if a=='detalhe' and v is aviso)
                activities_ui.tratar_evento(jogo,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=rect.center))
                activities_ui.desenhar(jogo)
                self.assertTrue(aviso['lido'])
            with tempfile.TemporaryDirectory() as tmp:
                caminho=str(Path(tmp)/'partida.json')
                salvar_jogo(jogo,caminho)
                carregado=Jogo.carregar_salvo(jogo.tela,caminho)
                self.assertEqual(carregado.notificacoes,jogo.notificacoes)
                self.assertEqual(carregado.cronicas,jogo.cronicas)
                self.assertTrue(carregado.ativ_auto)
        finally:
            pygame.quit()
