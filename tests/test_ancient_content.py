import unittest
from types import SimpleNamespace

from data import UNIDADES, CONSTRUCOES, TECNOLOGIAS, ERAS, normalizar_era
from entities import Cidade, Unidade
from modifiers import MotorModificadores
from players import Jogador
from requirements import MotorRequisitos
import research


class TestAncientContent(unittest.TestCase):
    def setUp(self):
        self.j = Jogador(0,'Teste',(0,0,0),'Romanos')
        self.c = Cidade('Roma',1,1,0,'C1')
        self.j.cidades = [self.c]

    def test_catalogo_completo(self):
        research.validar_catalogo()
        for nome,dados in UNIDADES.items():
            self.assertGreater(dados['custo_producao'],0)
            self.assertGreater(dados['movimento'],0)
            self.assertIn(dados['dominio'],('terra','mar_raso','mar'))
            if dados.get('tecnologia'):
                self.assertIn(dados['tecnologia'],TECNOLOGIAS)
            u=Unidade(nome,1,1,0)
            self.assertEqual(u.vida,u.vida_max)
        for nome,dados in CONSTRUCOES.items():
            self.assertGreater(dados['custo_producao'],0)
            if dados.get('tecnologia'):
                self.assertIn(dados['tecnologia'],TECNOLOGIAS)

    def test_progressao_compacta_e_migracao(self):
        self.assertEqual(ERAS,['Antiga','Medieval','Renascentista','Industrial','Contemporânea'])
        esperadas={'Clássica':'Antiga','Renascimento':'Renascentista','Moderna':'Contemporânea',
                   'Atômica':'Contemporânea','Informação':'Contemporânea'}
        self.assertEqual({k:normalizar_era(k) for k in esperadas},esperadas)

    def test_expansao_da_era_antiga(self):
        novos={'Montaria','Alvenaria','Filosofia','Moeda','Construção Naval','Táticas Militares','Engenharia'}
        self.assertTrue(novos.issubset(TECNOLOGIAS))
        self.assertTrue(all(TECNOLOGIAS[n]['era']=='Antiga' for n in novos))
        self.assertEqual(UNIDADES['Lanceiro']['modernizacao']['destino'],'Espadachim')
        self.assertEqual(UNIDADES['Galé']['modernizacao']['destino'],'Trirreme')
        self.j.tecnologias.update(n for n,d in TECNOLOGIAS.items() if d['era']=='Antiga')
        self.assertTrue(MotorRequisitos.verificar_item('unidade','Espadachim',self.j)[0])
        self.c.construcoes=['Biblioteca','Mercado']
        self.assertTrue(MotorRequisitos.verificar_item('construcao','Academia',self.j,cidade=self.c)[0])
        self.assertTrue(MotorRequisitos.verificar_item('construcao','Casa da Moeda',self.j,cidade=self.c)[0])
    def test_novas_unidades_desbloqueadas(self):
        for nome in ('Batedor','Lanceiro','Arqueiro'):
            self.assertFalse(MotorRequisitos.verificar_item('unidade',nome,self.j)[0])
            self.j.tecnologias.add(UNIDADES[nome]['tecnologia'])
            self.assertTrue(MotorRequisitos.verificar_item('unidade',nome,self.j)[0])
            c=Cidade('Roma',1,1,0,'C1')
            self.assertTrue(c.iniciar_producao('unidade',nome,self.j)[0])
            self.assertEqual(c.avancar_producao(100),('unidade',nome))

    def test_novos_edificios_efeitos(self):
        for nome,atributo,bonus in [('Celeiro','alimento_por_turno',2),
                                    ('Oficina','producao_por_turno',1),
                                    ('Biblioteca','ciencia_por_turno',2),
                                    ('Mercado','ouro_por_turno',2)]:
            c=Cidade('Roma',1,1,0,'C1')
            self.assertFalse(c.iniciar_producao('construcao',nome,self.j)[0])
            self.j.tecnologias.add(CONSTRUCOES[nome]['tecnologia'])
            self.assertTrue(c.iniciar_producao('construcao',nome,self.j)[0])
            self.assertEqual(c.avancar_producao(100),('construcao',nome))
            self.assertIn(nome,c.construcoes)
            mods=CONSTRUCOES[nome]['modificadores']
            self.assertEqual(MotorModificadores.aplicar(1,atributo,mods,'cidade'),1+bonus)
            self.assertFalse(c.iniciar_producao('construcao',nome,self.j)[0])

    def test_ramos_de_pesquisa(self):
        self.assertFalse(research.selecionar(self.j,'Metalurgia')[0])
        for nome in ('Agricultura','Cerâmica','Metalurgia'):
            self.assertTrue(research.selecionar(self.j,nome)[0])
            self.j.ciencia=TECNOLOGIAS[nome]['custo_ciencia']
            self.assertEqual(research.processar(self.j,1),nome)
        self.assertTrue(MotorRequisitos.verificar_item('unidade','Lanceiro',self.j)[0])
        self.assertTrue(MotorRequisitos.verificar_item('construcao','Oficina',self.j)[0])

    def test_progresso_legado(self):
        self.j.tecnologias.update(['Agricultura','Cerimonial','Navegação','Escrita'])
        self.assertTrue(research.selecionar(self.j,'Organização Cívica')[0])
        self.j.ciencia=18
        self.assertEqual(research.processar(self.j,1),'Organização Cívica')
        self.assertEqual(self.j.era,'Antiga')


if __name__=='__main__':
    unittest.main()
