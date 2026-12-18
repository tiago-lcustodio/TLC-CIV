import unittest
from types import SimpleNamespace

from data import ERAS, TECNOLOGIAS, UNIDADES, CONSTRUCOES, POLITICAS, GOVERNOS
from entities import Cidade, Unidade
from players import Jogador
from requirements import MotorRequisitos
import government
import modernization
import policy
import research


class TestIndustrialContent(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.techs_ate_industrial={n for n,d in TECNOLOGIAS.items()
                                  if ERAS.index(d['era'])<=ERAS.index('Industrial')}

    def test_catalogo_industrial_coerente(self):
        research.validar_catalogo(); policy.validar_catalogo(); government.validar_catalogo()
        techs={n for n,d in TECNOLOGIAS.items() if d['era']=='Industrial'}
        self.assertEqual(techs,{'Iluminismo','Máquina a Vapor','Industrialização','Ferrovias','Eletricidade',
                                'Medicina Moderna','Nacionalismo','Artilharia Industrial',
                                'Produção em Massa','Blindagem Naval'})
        self.assertEqual(ERAS[3],'Industrial')

    def test_primeira_pesquisa_avanca_era(self):
        self.j.era='Renascentista'
        renascentistas=[n for n,d in TECNOLOGIAS.items() if d['era']=='Renascentista']
        self.j.tecnologias.update(renascentistas[:7]+['Humanismo','Imprensa'])
        self.assertTrue(research.selecionar(self.j,'Iluminismo')[0])
        self.j.ciencia=TECNOLOGIAS['Iluminismo']['custo_ciencia']
        self.assertEqual(research.processar(self.j,20),'Iluminismo')
        self.assertEqual(self.j.era,'Industrial')

    def test_cadeias_de_unidades_e_obsolescencia(self):
        self.j.tecnologias.update(self.techs_ate_industrial)
        for antigo,novo in [('Mosqueteiro','Fuzileiro'),('Arcabuzeiro','Metralhadora'),
                            ('Couraceiro','Cavalaria Moderna'),('Canhão','Artilharia')]:
            self.assertFalse(MotorRequisitos.verificar_item('unidade',antigo,self.j)[0])
            self.assertTrue(MotorRequisitos.verificar_item('unidade',novo,self.j)[0])
        costa=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        self.assertFalse(MotorRequisitos.verificar_item('unidade','Caravela',self.j,costa,self.c)[0])
        self.assertTrue(MotorRequisitos.verificar_item('unidade','Encouraçado',self.j,costa,self.c)[0])

    def test_cadeias_urbanas(self):
        self.j.tecnologias.update(self.techs_ate_industrial)
        self.c.construcoes=['Teatro','Oficina','Banco','Aqueduto','Doca','Fábrica']
        jogo=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        for nome in ('Ópera','Fábrica','Bolsa de Valores','Usina Elétrica','Hospital','Estaleiro'):
            self.assertTrue(MotorRequisitos.verificar_item('construcao',nome,self.j,jogo,self.c)[0],nome)

    def test_modernizacao_salta_toda_a_cadeia(self):
        self.j.tecnologias.update(self.techs_ate_industrial)
        r=modernization.regra(Unidade('Guerreiro',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Fuzileiro',168))
        r=modernization.regra(Unidade('Galé',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Encouraçado',160))

    def test_politicas_e_governos_industriais(self):
        self.j.tecnologias.update(self.techs_ate_industrial)
        self.assertTrue({'Liberdade de imprensa','Liberalismo econômico','Sindicalismo',
                         'Mobilização nacional','Supremacia naval'}.issubset(policy.disponiveis(self.j)))
        governos={'Monarquia constitucional','República industrial','Estado nacional'}
        self.assertTrue(governos.issubset(government.disponiveis(self.j)))
        self.assertTrue(all(GOVERNOS[n]['vagas']==5 for n in governos))
        self.assertEqual(len([n for n,d in POLITICAS.items() if d['tecnologia'] in self.techs_ate_industrial]),24)


if __name__=='__main__':
    unittest.main()
