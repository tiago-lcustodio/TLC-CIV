import unittest
from types import SimpleNamespace
from unittest.mock import patch
from entities import Unidade, Cidade
from players import Jogador
import movement


class TestMovement(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(1,2,3),'Romanos')
        self.b=Jogador(1,'B',(4,5,6),'Gregos',humano=False)
        self.u=Unidade('Guerreiro',1,1,0,'U1')
        self.v=Unidade('Trabalhador',1,2,0,'U2')
        self.j.unidades=[self.u,self.v]
        self.m=SimpleNamespace(dentro=lambda x,y:0<=x<10 and 0<=y<10,
            passavel_para=lambda x,y,dom:True,
            custo_movimento=lambda a,b,dom:1.0,
            caminho=lambda a,b,dom,bloqueados=None:[(x,a[1]) for x in range(a[0]+1,b[0]+1)])
        self.g=SimpleNamespace(jogador_humano=self.j,unidades=[self.u,self.v],
            cidades=[],acampamentos_barbaros=[],mundo=self.m,
            jogador_por_id=lambda i:[self.j,self.b][i],
            territorio_cidade=lambda c:c.tiles_territorio,
            cidade_em=lambda x,y:next((c for c in self.g.cidades if (c.x,c.y)==(x,y)),None))

    def test_ordem_multiturno(self):
        self.assertTrue(movement.ordenar(self.g,self.u,(4,1))[0])
        self.assertEqual((self.u.x,self.u.movimento),(2,0))
        self.assertEqual(self.u.rota,[(3,1),(4,1)])
        for x in (3,4):
            self.u.novo_turno(preservar_rota=True)
            movement.avancar(self.g,self.u)
            self.assertEqual(self.u.x,x)
        self.assertFalse(self.u.rota)

    def test_ordem_sem_movimento(self):
        self.u.movimento=0
        self.assertTrue(movement.ordenar(self.g,self.u,(3,1))[0])
        self.assertEqual(self.u.x,1)
        self.u.novo_turno(preservar_rota=True)
        movement.avancar(self.g,self.u)
        self.assertEqual(self.u.x,2)

    def test_nova_ordem_substitui(self):
        movement.ordenar(self.g,self.u,(4,1))
        self.assertTrue(movement.ordenar(self.g,self.u,(2,2))[0])
        self.assertEqual(self.u.rota,[(2,2)])
        self.u.cancelar_rota()
        self.u.novo_turno(preservar_rota=True)
        self.assertFalse(self.u.rota)

    def test_bloqueio_por_unidade_estrangeira(self):
        movement.ordenar(self.g,self.u,(4,1))
        self.g.unidades.append(Unidade('Guerreiro',3,1,1,'U3'))
        self.u.novo_turno(preservar_rota=True)
        self.assertIn('interrompida',movement.avancar(self.g,self.u))
        self.assertEqual(self.u.x,2)
        self.assertFalse(self.u.rota)
        self.assertTrue(movement.disponivel(self.u))

    def test_bloqueio_diplomatico(self):
        movement.ordenar(self.g,self.u,(4,1))
        self.u.novo_turno(preservar_rota=True)
        with patch('movement.diplomacy.bloqueios_fronteira',return_value={(3,1)}):
            self.assertIn('interrompida',movement.avancar(self.g,self.u))
        self.assertEqual(self.u.x,2)

    def test_fortificar_ao_chegar(self):
        c=Cidade('Roma',3,1,0,'C1')
        self.g.cidades=[c]
        movement.ordenar(self.g,self.u,(3,1),fortificar=True)
        self.assertTrue(self.u.fortificar_ao_chegar)
        self.u.novo_turno(preservar_rota=True)
        movement.avancar(self.g,self.u)
        self.assertTrue(self.u.fortificada)
        self.assertFalse(self.u.rota)

    def test_selecao_e_espera(self):
        self.assertIs(movement.proxima(self.j),self.u)
        self.assertIs(movement.proxima(self.j,self.u),self.v)
        self.u.aguardar()
        self.v.fortificar()
        self.assertIsNone(movement.proxima(self.j))
        self.u.novo_turno(preservar_rota=True)
        self.v.novo_turno(preservar_rota=True)
        self.assertIs(movement.proxima(self.j),self.u)

    def test_ia_continua_descartando_rota(self):
        self.u.definir_rota([(2,1)])
        self.u.novo_turno()
        self.assertFalse(self.u.rota)

    def test_carregar_rota_valida_e_invalida(self):
        movement.carregar_rota(self.m,self.u,[[2,1],[3,1]],True)
        self.assertEqual(self.u.rota,[(2,1),(3,1)])
        self.assertTrue(self.u.fortificar_ao_chegar)
        movement.carregar_rota(self.m,self.u,[[9,9]],False)
        self.assertFalse(self.u.rota)
        self.assertFalse(self.u.fortificar_ao_chegar)

    def test_movimento_fracionario(self):
        self.m.custo_movimento=lambda a,b,dom:0.5
        movement.ordenar(self.g,self.u,(4,1))
        self.assertEqual(self.u.x,3)
        self.assertEqual(self.u.movimento,0)
        self.assertEqual(self.u.rota,[(4,1)])
