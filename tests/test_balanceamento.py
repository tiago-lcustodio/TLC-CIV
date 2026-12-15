import unittest
from types import SimpleNamespace
from players import Jogador
from entities import Cidade, Unidade
from requirements import MotorRequisitos
from events import GerenciadorEventos
import barbaros
import economy
import siege
from ai import ControladorBarbaro


class TestBalanceamento(unittest.TestCase):
    def test_producao_populacional(self):
        self.assertEqual([economy.bonus_producao_populacao(n) for n in (1,3,6,9,20)],[0,1,2,3,3])
        self.assertEqual(economy.RENDIMENTOS_BASE_CIDADE['producao'],2)

    def test_barbaros_por_dificuldade(self):
        for dificuldade,forca,defesa,limite in [('Fácil',5,5,1),('Padrão',7,6,2),('Difícil',10,8,3)]:
            b=Jogador(2,'B',(0,0,0),'Bárbaros',False,dificuldade,tipo='barbaro')
            u=barbaros.configurar_unidade(Unidade('Guerreiro Bárbaro',1,1,2),b)
            self.assertEqual((u.forca,u.defesa),(forca,defesa))
            self.assertEqual(barbaros.limite_acampamento('Médio',dificuldade),limite)

    def test_barbaro_nao_produzivel(self):
        j=Jogador(0,'A',(0,0,0),'Romanos')
        c=Cidade('Roma',1,1,0)
        self.assertFalse(MotorRequisitos.verificar_item('unidade','Guerreiro Bárbaro',j,cidade=c)[0])
        self.assertFalse(c.iniciar_producao('unidade','Guerreiro Bárbaro',j)[0])

    def test_alvos_incluem_todos_os_povos(self):
        a=Jogador(0,'A',(0,0,0),'Romanos')
        b=Jogador(1,'B',(1,1,1),'Gregos',False)
        a.cidades=[Cidade('Roma',1,1,0)]
        b.cidades=[Cidade('Atenas',3,3,1)]
        g=SimpleNamespace(jogadores=[a,b],jogador_humano=a)
        self.assertEqual(ControladorBarbaro(2)._alvos(g),[(1,1),(3,3)])

    def test_cerco_barbaro_sem_captura(self):
        j=Jogador(0,'A',(0,0,0),'Romanos')
        b=Jogador(1,'B',(1,1,1),'Bárbaros',False,tipo='barbaro')
        c=Cidade('Roma',2,1,0,'C1')
        u=Unidade('Guerreiro Bárbaro',1,1,1,'U1')
        b.visivel={(2,1)}
        g=SimpleNamespace(unidades=[u],cidades=[c],turno=50,jogador_humano=j,
            jogador_por_id=lambda i:[j,b][i],unidades_em=lambda x,y:[],
            cidade_em=lambda x,y:None,mundo=SimpleNamespace(terreno=lambda x,y:'Grama'),
            eventos=GerenciadorEventos(),adicionar_notificacao=lambda t:None,
            atualizar_visibilidade_todos=lambda:None)
        c.dano_cerco=99
        self.assertFalse(siege.executar(g,u,c)[0])
        c.dano_cerco=98
        self.assertTrue(siege.executar(g,u,c)[0])
        self.assertEqual(c.resistencia,1)
        self.assertEqual(c.dono_id,j.id)
