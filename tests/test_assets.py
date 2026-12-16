import importlib.util
import json
import struct
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from data import UNIDADES, CONSTRUCOES, MELHORIAS, TECNOLOGIAS, VARIANTES_TERRENO, ICONES_RECURSOS

ARTE = Path(__file__).resolve().parents[1] / 'art'


class TestAtlas(unittest.TestCase):
    def setUp(self):
        self.manifesto = json.loads((ARTE / 'atlas.json').read_text(encoding='utf-8'))
        self.items = self.manifesto['items']

    def test_catalogo_coberto(self):
        esperados = {f'terreno/{n}' for n in VARIANTES_TERRENO}
        for categoria, catalogo in [('unidade', UNIDADES), ('construcao', CONSTRUCOES),
                                     ('melhoria', MELHORIAS), ('tecnologia', TECNOLOGIAS),
                                     ('recurso', ICONES_RECURSOS)]:
            esperados.update(f"{categoria}/{catalogo[n].get('sprite',n) if categoria in ('unidade','construcao') else n}"
                             for n in catalogo if not isinstance(catalogo[n],dict) or not catalogo[n].get('arte_procedural'))
        esperados.update(f'variante/{v["nome"]}' for lista in VARIANTES_TERRENO.values()
                         for v in lista if v.get('nome') and not v.get('arte_procedural'))
        esperados.update(['cidade/Comum', 'cidade/Capital', 'cidade/Acampamento'])
        self.assertFalse(esperados-self.items.keys())
        self.assertGreaterEqual(len(self.items),49)

    def test_regioes_atlas(self):
        tamanho=self.manifesto['celula']
        largura=tamanho*self.manifesto['colunas']
        altura=tamanho*self.manifesto['linhas']
        ocupados=set()
        for x,y,w,h in self.items.values():
            self.assertEqual((w,h),(tamanho,tamanho))
            self.assertEqual((x%tamanho,y%tamanho),(0,0))
            self.assertTrue(0<=x<=largura-w and 0<=y<=altura-h)
            self.assertNotIn((x,y),ocupados)
            ocupados.add((x,y))

    def test_png_integridade(self):
        dados=(ARTE/'atlas.png').read_bytes()
        self.assertEqual(dados[:8],b'\x89PNG\r\n\x1a\n')
        offset=8
        partes=[]
        tipos=[]
        while offset<len(dados):
            n=struct.unpack_from('>I',dados,offset)[0]
            tipo=dados[offset+4:offset+8]
            conteudo=dados[offset+8:offset+8+n]
            crc=struct.unpack_from('>I',dados,offset+8+n)[0]
            self.assertEqual(zlib.crc32(tipo+conteudo)&0xffffffff,crc)
            tipos.append(tipo)
            if tipo==b'IHDR':
                w,h=struct.unpack_from('>II',conteudo)
                self.assertEqual(w,self.manifesto['celula']*self.manifesto['colunas'])
                self.assertEqual(h,self.manifesto['celula']*self.manifesto['linhas'])
            if tipo==b'IDAT':
                partes.append(conteudo)
            offset+=12+n
        self.assertEqual(tipos[-1],b'IEND')
        self.assertTrue(zlib.decompress(b''.join(partes)))

    def test_svg_corresponde_ao_manifesto(self):
        root=ET.parse(ARTE/'atlas.svg').getroot()
        ns={'s':'http://www.w3.org/2000/svg'}
        nomes={g.find('s:title',ns).text for g in root.findall('s:g',ns)}
        self.assertEqual(nomes,set(self.items))


@unittest.skipUnless(importlib.util.find_spec('pygame'), 'Pygame não instalado')
class TestCacheAssets(unittest.TestCase):
    def test_cache_e_fallback(self):
        from assets import GerenciadorAssets
        assets=GerenciadorAssets()
        self.assertTrue(assets.disponivel,assets.erro)
        a=assets.obter('unidade','Guerreiro',25)
        self.assertEqual(a.get_size(),(25,25))
        self.assertIs(a,assets.obter('unidade','Guerreiro',25))
        self.assertIsNot(a,assets.obter('unidade','Guerreiro',25,escuro=True))
        self.assertIsNone(assets.obter('unidade','Inexistente',25))
        with tempfile.TemporaryDirectory() as pasta:
            faltante=GerenciadorAssets(pasta)
            self.assertFalse(faltante.disponivel)
            self.assertIsNone(faltante.obter('unidade','Guerreiro'))


if __name__=='__main__':
    unittest.main()
