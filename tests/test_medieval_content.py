import unittest
from types import SimpleNamespace

from data import ERAS, TECNOLOGIAS, UNIDADES, CONSTRUCOES, POLITICAS, GOVERNOS
from entities import Cidade, Unidade
from players import Jogador
from requirements import MotorRequisitos
import government
import policy
import research
import modernization
import siege


class TestMedievalContent(unittest.TestCase):
    def setUp(self):
        self.j=Jogador(0,'Teste',(1,2,3),'Romanos')
        self.c=Cidade('Roma',1,1,0,'C1')
        self.j.cidades=[self.c]
        self.techs_ate_medieval={n for n,d in TECNOLOGIAS.items() if ERAS.index(d['era'])<=ERAS.index('Medieval')}

    def test_catalogo_medieval_coerente(self):
        research.validar_catalogo(); policy.validar_catalogo(); government.validar_catalogo()
        techs=[n for n,d in TECNOLOGIAS.items() if d['era']=='Medieval']
        self.assertEqual(len(techs),9)
        self.assertTrue({'Feudalismo','Teologia','Escolástica','Guildas','Bestas','Fortificações',
                         'Cavalaria Pesada','Navegação Medieval','Administração Real'}.issubset(techs))
        self.assertEqual(ERAS[1],'Medieval')

    def test_primeira_pesquisa_avanca_era(self):
        antigas=[n for n,d in TECNOLOGIAS.items() if d['era']=='Antiga']
        self.j.tecnologias.update(antigas[:12]+['Organização Cívica','Montaria'])
        self.assertTrue(research.selecionar(self.j,'Feudalismo')[0])
        self.j.ciencia=TECNOLOGIAS['Feudalismo']['custo_ciencia']
        self.assertEqual(research.processar(self.j,20),'Feudalismo')
        self.assertEqual(self.j.era,'Medieval')

    def test_cadeias_de_unidades_e_obsolescencia(self):
        self.j.tecnologias.update(self.techs_ate_medieval)
        for antigo,novo in [('Espadachim','Homem de Armas'),('Arqueiro','Besteiro'),
                            ('Cavalaria','Cavaleiro'),('Catapulta','Trabuco')]:
            self.assertFalse(MotorRequisitos.verificar_item('unidade',antigo,self.j)[0])
            self.assertTrue(MotorRequisitos.verificar_item('unidade',novo,self.j)[0])
        costa=SimpleNamespace(cidade_tem_agua_rasa_adjacente=lambda c:True)
        self.assertFalse(MotorRequisitos.verificar_item('unidade','Trirreme',self.j,costa,self.c)[0])
        self.assertTrue(MotorRequisitos.verificar_item('unidade','Coca',self.j,costa,self.c)[0])

    def test_cadeias_urbanas_e_defesa(self):
        self.j.tecnologias.update(self.techs_ate_medieval)
        self.c.construcoes=['Muralha','Academia','Templo','Oficina','Mercado']
        for nome in ('Castelo','Universidade','Catedral','Salão das Guildas'):
            self.assertTrue(MotorRequisitos.verificar_item('construcao',nome,self.j,cidade=self.c)[0],nome)
        self.assertEqual(self.c.resistencia_max,140)
        self.c.construcoes.append('Castelo')
        self.assertEqual(self.c.resistencia_max,180)
        self.assertEqual(siege.defesa_cidade(self.c),20)

    def test_modernizacao_salta_intermediarios_obsoletos(self):
        self.j.tecnologias.update(self.techs_ate_medieval)
        r=modernization.regra(Unidade('Guerreiro',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Homem de Armas',65))
        r=modernization.regra(Unidade('Galé',1,1,0),self.j)
        self.assertEqual((r['destino'],r['custo_ouro']),('Coca',50))

    def test_politicas_e_governos_medievais(self):
        self.j.tecnologias.update(self.techs_ate_medieval)
        self.assertTrue({'Vassalagem','Escolástica monástica','Privilégios das guildas','Código de cavalaria'}
                        .issubset(policy.disponiveis(self.j)))
        self.assertTrue({'Monarquia feudal','Teocracia','República mercantil'}
                        .issubset(government.disponiveis(self.j)))
        self.assertTrue(all(GOVERNOS[n]['vagas']==3 for n in ('Monarquia feudal','Teocracia','República mercantil')))


if __name__=='__main__':
    unittest.main()
