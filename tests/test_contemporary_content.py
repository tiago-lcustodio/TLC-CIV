import unittest
from types import SimpleNamespace

from data import ERAS, TECNOLOGIAS, POLITICAS, GOVERNOS
from entities import Cidade, Unidade
from players import Jogador
from requirements import MotorRequisitos
import government
import modernization
import policy
import research


class TestContemporaryContent(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.techs_todas=set(TECNOLOGIAS)

    def test_catalogo_contemporaneo_coerente(self):
        research.validar_catalogo(); policy.validar_catalogo(); government.validar_catalogo()
        techs={n for n,d in TECNOLOGIAS.items() if d['era']=='Contemporânea'}
        self.assertEqual(techs,{'Combustão','Aviação','Comunicações de Massa','Computação','Medicina Avançada',
                                'Energia Nuclear','Guerra Moderna','Operações Especiais','Foguetes','Globalização'})
        self.assertEqual(ERAS[-1],'Contemporânea')

    def test_primeira_pesquisa_avanca_era_final(self):
        self.j.era='Industrial'
        industriais=[n for n,d in TECNOLOGIAS.items() if d['era']=='Industrial']
        self.j.tecnologias.update(industriais[:7]+['Industrialização','Ferrovias'])
        self.assertTrue(research.selecionar(self.j,'Combustão')[0])
        self.j.ciencia=TECNOLOGIAS['Combustão']['custo_ciencia']
        self.assertEqual(research.processar(self.j,20),'Combustão')
        self.assertEqual(self.j.era,'Contemporânea')

    def test_cadeias_finais_de_unidades(self):
        self.j.tecnologias.update(self.techs_todas)
        for antigo,novo in [('Fuzileiro','Infantaria Mecanizada'),('Metralhadora','Forças Especiais'),
                            ('Cavalaria Moderna','Tanque'),('Artilharia','Artilharia de Foguetes')]:
            self.assertFalse(MotorRequisitos.verificar_item('unidade',antigo,self.j)[0])
            self.assertTrue(MotorRequisitos.verificar_item('unidade',novo,self.j)[0])
        costa=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        self.assertFalse(MotorRequisitos.verificar_item('unidade','Encouraçado',self.j,costa,self.c)[0])
        self.assertTrue(MotorRequisitos.verificar_item('unidade','Cruzador',self.j,costa,self.c)[0])

    def test_cadeias_urbanas_finais(self):
        self.j.tecnologias.update(self.techs_todas)
        self.c.construcoes=['Fábrica','Tipografia','Observatório','Hospital','Usina Elétrica','Bolsa de Valores']
        jogo=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        for nome in ('Aeroporto','Centro de Mídia','Centro de Pesquisa','Hospital Moderno',
                     'Usina Nuclear','Centro Financeiro'):
            self.assertTrue(MotorRequisitos.verificar_item('construcao',nome,self.j,jogo,self.c)[0],nome)

    def test_modernizacao_da_primeira_a_ultima_era(self):
        self.j.tecnologias.update(self.techs_todas)
        r=modernization.regra(Unidade('Guerreiro',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Infantaria Mecanizada',246))
        r=modernization.regra(Unidade('Galé',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Cruzador',246))

    def test_politicas_e_governos_contemporaneos(self):
        self.j.tecnologias.update(self.techs_todas)
        self.assertTrue({'Estado de bem-estar','Economia global','Revolução digital',
                         'Complexo industrial-militar','Defesa integrada'}.issubset(policy.disponiveis(self.j)))
        governos={'Democracia liberal','Estado social','Tecnocracia'}
        self.assertTrue(governos.issubset(government.disponiveis(self.j)))
        self.assertTrue(all(GOVERNOS[n]['vagas']==6 for n in governos))
        self.assertEqual(len(POLITICAS),29)


if __name__=='__main__':
    unittest.main()
