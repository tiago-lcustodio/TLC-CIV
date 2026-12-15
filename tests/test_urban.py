import unittest
from types import SimpleNamespace
from entities import Cidade
from players import Jogador
from data import CONSTRUCOES, POLITICAS
import urban


class TestUrban(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'A',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.g=SimpleNamespace(turno=20,modificadores_cidade=lambda c:
            [m for n in c.construcoes for m in CONSTRUCOES[n].get('modificadores',[])])

    def test_consumo_e_crescimento_pago(self):
        c=self.c
        self.assertEqual(urban.consumo(c),2)
        c.alimento=29
        self.assertTrue(urban.avancar_demografia(c,2))
        self.assertEqual((c.populacao,c.alimento),(2,1))
        self.assertEqual(urban.consumo(c),4)
        self.assertEqual(urban.custo_crescimento(2),45)

    def test_crescimento_unico_e_reserva_limitada(self):
        c=self.c
        urban.avancar_demografia(c,1000)
        self.assertEqual(c.populacao,2)
        self.assertEqual(c.alimento,90)

    def test_contencao_e_deficit(self):
        c=self.c; c.alimento=50; c.conter_crescimento=True
        self.assertFalse(urban.avancar_demografia(c,3))
        c.conter_crescimento=False
        self.assertFalse(urban.avancar_demografia(c,-1))
        c.felicidade=-1
        self.assertFalse(urban.avancar_demografia(c,10))
        self.assertEqual(c.populacao,1)

    def test_fome_reduz_populacao(self):
        c=self.c; c.populacao=3; c.alimento=0; c.dano_cerco=139
        for _ in range(3): urban.avancar_demografia(c,-1)
        self.assertEqual((c.populacao,c.alimento,c.turnos_fome),(2,0,0))
        self.assertLess(c.dano_cerco,c.resistencia_max)

    def test_fome_com_reserva_e_minimo(self):
        c=self.c; c.alimento=2
        urban.avancar_demografia(c,-1)
        self.assertEqual(c.turnos_fome,0)
        for _ in range(10): urban.avancar_demografia(c,-2)
        self.assertEqual(c.populacao,1)
        urban.avancar_demografia(c,1)
        self.assertEqual(c.turnos_fome,0)

    def test_melhorias_prioridade_alimentar(self):
        itens=[('Mina',1,1,{'producao':5}),('Fazenda',2,1,{'alimento':2}),('Fazenda',3,1,{'alimento':1})]
        ativos,inativos=urban.selecionar_melhorias(itens,1,0)
        self.assertEqual(ativos,[itens[1]])
        self.assertEqual(len(inativos),2)
        ativos,_=urban.selecionar_melhorias(itens,1,5)
        self.assertEqual(ativos,[itens[0]])

    def test_felicidade_reversivel(self):
        c=self.c; c.populacao=12
        self.assertEqual(urban.felicidade(c,[],20),-5)
        c.construcoes=['Praça Pública','Templo']
        mods=self.g.modificadores_cidade(c)+POLITICAS['Bem-estar cívico']['modificadores']
        self.assertEqual(urban.felicidade(c,mods,20),1)
        c.turnos_fome=1; c.ocupacao_ate=30
        self.assertEqual(urban.felicidade(c,mods,20),-4)

    def test_festival_em_revolta_e_intervalo(self):
        c=self.c; c.populacao=12; c.felicidade=-5; c.em_revolta=True
        self.j.ouro=30
        self.assertTrue(urban.celebrar(self.g,self.j,c)[0])
        self.assertEqual((self.j.ouro,c.felicidade,c.em_revolta),(15,0,False))
        self.assertFalse(urban.celebrar(self.g,self.j,c)[0])
        self.assertEqual(urban.felicidade(c,[],28),-5)
        self.g.turno=32
        self.assertTrue(urban.celebrar(self.g,self.j,c)[0])
        self.assertEqual(self.j.ouro,0)

    def test_festival_sem_recursos_ou_propriedade(self):
        self.assertFalse(urban.celebrar(self.g,self.j,self.c)[0])
        self.j.ouro=15; self.c.dono_id=2
        self.assertFalse(urban.celebrar(self.g,self.j,self.c)[0])
        self.assertEqual(self.j.ouro,15)

    def test_migracao_sem_mutar_save_novo(self):
        c=self.c; c.populacao=9; c.alimento=1000
        urban.carregar(c,{},legado=True)
        self.assertEqual(c.alimento,149)
        c.alimento=150
        urban.carregar(c,{'turnos_fome':1,'conter_crescimento':True,'festival_ate':28,'festival_disponivel':32})
        self.assertEqual((c.alimento,c.turnos_fome,c.conter_crescimento,c.festival_ate,c.festival_disponivel),(150,1,True,28,32))
