import unittest
import importlib.util
from types import SimpleNamespace
from data import CIVILIZACOES
from players import Jogador
from modifiers import MotorModificadores
import leaders
import research
import combat
from entities import Cidade, Unidade


class TestLeaders(unittest.TestCase):
    def jogador(self,nome='Marcus',humano=True):
        return Jogador(0,'A',(1,2,3),'Romanos',humano=humano,lider_id='Romanos:'+nome)

    def test_catalogo(self):
        leaders.validar_catalogo()
        self.assertEqual(len(CIVILIZACOES),10)
        self.assertEqual(len(leaders.LIDERES),60)
        for civ in CIVILIZACOES:
            self.assertEqual(len(leaders.opcoes(civ)),6)
            self.assertEqual(len({d['perfil'] for d in leaders.opcoes(civ)}),6)

    def test_identidade_e_legado(self):
        j=self.jogador('Livia')
        self.assertEqual((j.lider_nome,j.lider_genero,j.lider_id),('Livia','F','Romanos:Livia'))
        antigo=Jogador(0,'A',(1,2,3),'Romanos',lider_nome='Livia')
        self.assertIsNone(antigo.lider_id)
        self.assertFalse(leaders.modificadores(antigo))
        invalido=Jogador(0,'A',(1,2,3),'Romanos',lider_id='Gregos:Péricles')
        self.assertIsNone(invalido.lider_id)

    def test_bonus_igual_humano_cpu(self):
        for humano in (True,False):
            j=self.jogador('Lucius',humano)
            self.assertEqual(MotorModificadores.aplicar(2,'producao_por_turno',j.modificadores(),'cidade'),3)
            self.assertEqual(MotorModificadores.aplicar(2,'ciencia_por_turno',j.modificadores(),'cidade'),2)

    def test_forca_militar_nao_civil(self):
        j=self.jogador()
        g=SimpleNamespace(jogador_por_id=lambda i:j)
        self.assertEqual(combat.atributo(g,Unidade('Guerreiro',1,1,0),'forca'),12)
        self.assertEqual(combat.atributo(g,Unidade('Colono',1,1,0),'forca'),0)

    def test_preferencias_ia(self):
        a=self.jogador('Marcus',False)
        b=self.jogador('Julia',False)
        a.cidades=[Cidade('Roma',1,1,0)]
        b.cidades=[Cidade('Roma',1,1,0)]
        self.assertEqual(research.escolher_ia(a),'Reconhecimento')
        self.assertEqual(research.escolher_ia(b),'Agricultura')
        self.assertGreater(leaders.bonus_prioridade(a,'Guerreiro'),leaders.bonus_prioridade(b,'Guerreiro'))
        self.assertLess(leaders.limites_guerra(a)[1],leaders.limites_guerra(b)[1])

    def test_nao_civilizacao(self):
        j=Jogador(0,'A',(1,2,3),'Romanos',tipo='cidade_estado',lider_id='Romanos:Marcus')
        self.assertFalse(leaders.modificadores(j))
        self.assertEqual(leaders.limites_guerra(j),(-20,1.5))

    @unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para retrato')
    def test_retratos_deterministicos(self):
        import pygame
        import leader_art
        a=leader_art.retrato('Romanos','Marcus','M',(80,100))
        b=leader_art.retrato('Romanos','Livia','F',(80,100))
        self.assertEqual(a.get_size(),(80,100))
        self.assertIs(a,leader_art.retrato('Romanos','Marcus','M',(80,100)))
        self.assertNotEqual(pygame.image.tobytes(a,'RGBA'),pygame.image.tobytes(b,'RGBA'))
        leader_art._CACHE.clear()
        c=leader_art.retrato('Romanos','Marcus','M',(80,100))
        self.assertEqual(pygame.image.tobytes(a,'RGBA'),pygame.image.tobytes(c,'RGBA'))
