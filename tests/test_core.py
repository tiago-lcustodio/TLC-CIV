import json
import tempfile
import unittest
from pathlib import Path

from catalog import tem_tag, manutencao_ouro
from events import GerenciadorEventos, ON_TURN_START
from ids import GeradorIDs
from modifiers import MotorModificadores
from players import Jogador
from requirements import MotorRequisitos
from savegame import ler_save, SAVE_VERSION
from timeline import CalendarioJogo
from ui_text import quebrar_texto
from world import Mundo


class FonteFake:
    def size(self, texto):
        return len(texto), 1


class TestCore(unittest.TestCase):
    def test_ids(self):
        ids = GeradorIDs()
        self.assertEqual(ids.novo('U'), 'U000001')
        ids.observar('U000010')
        self.assertEqual(ids.novo('U'), 'U000011')

    def test_eventos(self):
        motor = GerenciadorEventos()
        vistos = []
        motor.registrar(ON_TURN_START, vistos.append)
        evento = motor.emitir(ON_TURN_START, 1)
        self.assertEqual(vistos, [evento])

    def test_catalogo(self):
        self.assertTrue(tem_tag('unidade', 'Guerreiro', 'militar'))
        self.assertEqual(manutencao_ouro('unidade', 'Guerreiro'), 0)

    def test_requisitos_e_pesquisa(self):
        jogador = Jogador(0, 'Teste', (0, 0, 0), 'Romanos')
        item = {'tecnologia': 'Escrita'}
        self.assertFalse(MotorRequisitos.verificar(item, jogador)[0])
        jogador.definir_pesquisa('Escrita')
        self.assertEqual(jogador.investir_ciencia(4), 4)
        self.assertEqual(jogador.ciencia_investida, 4)
        jogador.tecnologias.add('Escrita')
        self.assertTrue(MotorRequisitos.verificar(item, jogador)[0])

    def test_modificadores_por_tag(self):
        mods = [{'atributo': 'forca', 'valor': 2, 'tags_alvo': ['militar']}]
        self.assertEqual(MotorModificadores.aplicar(10, 'forca', mods, contexto={'tags': ['militar']}), 12)
        self.assertEqual(MotorModificadores.aplicar(10, 'forca', mods, contexto={'tags': ['civil']}), 10)

    def test_calendario(self):
        calendario = CalendarioJogo()
        self.assertEqual(calendario.ano, -4000)
        self.assertEqual(calendario.avancar(), -3925)
        calendario.ano = -25
        self.assertEqual(calendario.avancar(), 50)
        calendario.alinhar_era('Medieval')
        self.assertEqual(calendario.ano,500)

    def test_versoes_save(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / 'save.json'
            for versao in (1, 2, 3, SAVE_VERSION):
                caminho.write_text(json.dumps({'save_version': versao}), encoding='utf-8')
                self.assertEqual(ler_save(caminho)['save_version'], versao)
            caminho.write_text(json.dumps({'save_version': 999}), encoding='utf-8')
            with self.assertRaises(ValueError):
                ler_save(caminho)

    def test_mapa_seed(self):
        percentuais = {'Grama': 40, 'Água': 30, 'Montanha': 10, 'Deserto': 10, 'Neve': 10}
        a = Mundo(36, 36, percentuais, seed=42)
        b = Mundo(36, 36, percentuais, seed=42)
        self.assertEqual(a.tiles, b.tiles)
        self.assertEqual(a.florestas, b.florestas)
        self.assertEqual(a.variantes, b.variantes)
        self.assertEqual(a.rios, b.rios)

    def test_florestas_configuraveis_e_produtivas(self):
        percentuais={'Grama':70,'Água':10,'Montanha':5,'Deserto':10,'Neve':5}
        poucas=Mundo(36,36,percentuais,seed=17,densidade_florestas='Poucas')
        muitas=Mundo(36,36,percentuais,seed=17,densidade_florestas='Muitas')
        self.assertLess(len(poucas.florestas),len(muitas.florestas))
        x,y=next(iter(muitas.florestas))
        self.assertIn(muitas.terreno(x,y),('Grama','Neve'))
        self.assertGreaterEqual(muitas.rendimentos_base_tile(x,y)['producao'],1)

    def test_quebra_texto(self):
        fonte = FonteFake()
        self.assertEqual(quebrar_texto('abc de', fonte, 4), ['abc', 'de'])
        self.assertEqual(quebrar_texto('abcdef', fonte, 3), ['abc', 'def'])
        self.assertEqual(quebrar_texto('a\n\nb', fonte, 4), ['a', '', 'b'])
        self.assertEqual(quebrar_texto(None, fonte, 4), [''])


if __name__ == '__main__':
    unittest.main()
