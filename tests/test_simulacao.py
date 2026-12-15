import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


@unittest.skipUnless(importlib.util.find_spec('pygame'),'Pygame necessário para integração')
class TestSimulacao(unittest.TestCase):
    def test_partida_curta_e_relatorios(self):
        from simular import configuracao, executar
        with tempfile.TemporaryDirectory() as tmp:
            pasta=Path(tmp)/'sim'
            r=executar(configuracao(12345,turnos=3,cpus=1),pasta,checkpoint=1)
            self.assertIsNone(r['excecao'],r['excecao'])
            self.assertEqual(r['turnos_concluidos'],3)
            self.assertIsNotNone(r['resultado'])
            self.assertEqual(r['resultado']['turno'],3)
            self.assertTrue((pasta/'metricas.csv').is_file())
            self.assertTrue((pasta/'eventos.json').is_file())
            self.assertEqual(len(r['save_load']),3)
            self.assertEqual(json.loads((pasta/'resumo.json').read_text(encoding='utf-8'))['turnos_concluidos'],3)
            self.assertTrue(r['ok'],r['falhas'])
