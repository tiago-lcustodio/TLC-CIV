import unittest
from types import SimpleNamespace

from data import ERAS, TECNOLOGIAS, UNIDADES, CONSTRUCOES, POLITICAS, GOVERNOS
from entities import Cidade, Unidade
from players import Jogador
from requirements import MotorRequisitos
from world import Mundo
import government
import modernization
import policy
import research
import siege


class TestRenaissanceContent(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.techs_ate_renascimento={n for n,d in TECNOLOGIAS.items()
                                    if ERAS.index(d['era'])<=ERAS.index('Renascentista')}

    def test_catalogo_renascentista_coerente(self):
        research.validar_catalogo(); policy.validar_catalogo(); government.validar_catalogo()
        techs={n for n,d in TECNOLOGIAS.items() if d['era']=='Renascentista'}
        self.assertEqual(techs,{'Humanismo','Imprensa','Bancos','Cartografia','Astronomia','Pólvora',
                                'Balística','Engenharia Naval','Exércitos Permanentes','Estado Centralizado'})
        self.assertEqual(ERAS[2],'Renascentista')

    def test_primeira_pesquisa_avanca_era(self):
        self.j.era='Medieval'
        medievais=[n for n,d in TECNOLOGIAS.items() if d['era']=='Medieval']
        self.j.tecnologias.update(medievais[:6]+['Escolástica','Administração Real'])
        self.assertTrue(research.selecionar(self.j,'Humanismo')[0])
        self.j.ciencia=TECNOLOGIAS['Humanismo']['custo_ciencia']
        self.assertEqual(research.processar(self.j,20),'Humanismo')
        self.assertEqual(self.j.era,'Renascentista')

    def test_cadeias_de_unidades_e_navegacao_oceanica(self):
        self.j.tecnologias.update(self.techs_ate_renascimento)
        for antigo,novo in [('Homem de Armas','Mosqueteiro'),('Besteiro','Arcabuzeiro'),
                            ('Cavaleiro','Couraceiro'),('Trabuco','Canhão')]:
            self.assertFalse(MotorRequisitos.verificar_item('unidade',antigo,self.j)[0])
            self.assertTrue(MotorRequisitos.verificar_item('unidade',novo,self.j)[0])
        costa=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        self.assertFalse(MotorRequisitos.verificar_item('unidade','Coca',self.j,costa,self.c)[0])
        self.assertTrue(MotorRequisitos.verificar_item('unidade','Caravela',self.j,costa,self.c)[0])
        mundo=Mundo.__new__(Mundo); mundo.largura=1; mundo.altura=1; mundo.tiles=[['Água Profunda']]
        self.assertTrue(mundo.passavel_para(0,0,'mar'))
        self.assertFalse(mundo.passavel_para(0,0,'mar_raso'))

    def test_cadeias_urbanas_e_fortaleza(self):
        self.j.tecnologias.update(self.techs_ate_renascimento)
        self.c.construcoes=['Arena','Universidade','Casa da Moeda','Castelo','Porto']
        jogo=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        for nome in ('Teatro','Tipografia','Banco','Observatório','Fortaleza','Doca'):
            self.assertTrue(MotorRequisitos.verificar_item('construcao',nome,self.j,jogo,self.c)[0],nome)
        self.assertEqual(self.c.resistencia_max,140)
        self.c.construcoes.append('Fortaleza')
        self.assertEqual(self.c.resistencia_max,200)
        self.assertEqual(siege.defesa_cidade(self.c),23)

    def test_modernizacao_salta_toda_a_cadeia(self):
        self.j.tecnologias.update(self.techs_ate_renascimento)
        r=modernization.regra(Unidade('Guerreiro',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Mosqueteiro',110))
        r=modernization.regra(Unidade('Galé',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Caravela',94))

    def test_politicas_e_governos_renascentistas(self):
        self.j.tecnologias.update(self.techs_ate_renascimento)
        self.assertTrue({'Mecenato','Livre investigação','Companhias mercantis','Exército permanente','Doutrina oceânica'}
                        .issubset(policy.disponiveis(self.j)))
        governos={'Monarquia absoluta','República cívica','Império mercantil'}
        self.assertTrue(governos.issubset(government.disponiveis(self.j)))
        self.assertTrue(all(GOVERNOS[n]['vagas']==4 for n in governos))
        self.assertEqual(len([n for n,d in POLITICAS.items() if d['tecnologia'] in self.techs_ate_renascimento]),19)


if __name__=='__main__':
    unittest.main()
