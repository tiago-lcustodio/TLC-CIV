import unittest

from data import TECNOLOGIAS
from tech_layout import gerar_layout, limitar_scroll, centralizar_no, dependencias


class TestTechLayout(unittest.TestCase):
    def test_catalogo_real(self):
        a = gerar_layout(TECNOLOGIAS)
        self.assertEqual(set(a['nos']), set(TECNOLOGIAS))
        self.assertEqual(len(a['arestas']), sum(len(dependencias(d)) for d in TECNOLOGIAS.values()))
        self.assertEqual(a, gerar_layout(TECNOLOGIAS))
        for origem, destino, pontos in a['arestas']:
            ox, oy, ow, oh = a['nos'][origem]
            dx, dy, dw, dh = a['nos'][destino]
            self.assertEqual(pontos[0], (ox+ow, oy+oh//2))
            self.assertEqual(pontos[-1], (dx,dy+dh//2))
            self.assertLess(ox,dx)

    def test_nos_sem_sobreposicao(self):
        layout = gerar_layout(TECNOLOGIAS)
        nos = list(layout['nos'].values())
        for i,(x,y,w,h) in enumerate(nos):
            self.assertGreaterEqual(x,0)
            self.assertGreaterEqual(y,0)
            self.assertLessEqual(x+w,layout['largura'])
            self.assertLessEqual(y+h,layout['altura'])
            for a,b,c,d in nos[i+1:]:
                self.assertTrue(x+w<=a or a+c<=x or y+h<=b or b+d<=y)

    def test_eras_ordenadas(self):
        catalogo = {'Futura': {'era':'Contemporânea','custo_ciencia':1,'pre_requisitos':['Antiga']},
                    'Antiga': {'era':'Antiga','custo_ciencia':1}}
        layout = gerar_layout(catalogo)
        self.assertEqual([n for n,_,_ in layout['eras']], ['Antiga','Contemporânea'])
        self.assertLess(layout['nos']['Antiga'][0],layout['nos']['Futura'][0])

    def test_scroll(self):
        layout = gerar_layout(TECNOLOGIAS)
        self.assertEqual(limitar_scroll(-20,-40,300,200,layout),(0,0))
        self.assertEqual(limitar_scroll(99999,99999,300,200,layout),
                         (max(0,layout['largura']-300),max(0,layout['altura']-200)))
        self.assertEqual(limitar_scroll(40,40,99999,99999,layout),(0,0))
        sx,sy = centralizar_no('Organização Cívica',300,200,layout)
        x,y,w,h = layout['nos']['Organização Cívica']
        self.assertLessEqual(sx,x)
        self.assertGreaterEqual(sx+300,x+w)
        self.assertLessEqual(sy,y)
        self.assertGreaterEqual(sy+200,y+h)

    def test_catalogo_vazio(self):
        self.assertEqual(gerar_layout({})['nos'],{})
        self.assertEqual(limitar_scroll(1,1,300,200,gerar_layout({})),(0,0))

    def test_dependencias_duplicadas(self):
        catalogo = {'A': {'era':'Antiga','custo_ciencia':1},
                    'B': {'era':'Antiga','custo_ciencia':1,'pre_requisitos':['A'],
                          'requisitos':[{'tipo':'tecnologia','id':'A'}]}}
        self.assertEqual(len(gerar_layout(catalogo)['arestas']),1)

    def test_arestas_longas_contornam_cartoes(self):
        layout = gerar_layout(TECNOLOGIAS)
        for origem,destino,pontos in layout['arestas']:
            for nome,(x,y,w,h) in layout['nos'].items():
                if nome in (origem,destino):
                    continue
                for (a,b),(c,d) in zip(pontos,pontos[1:]):
                    if a==c:
                        cruza = x<a<x+w and max(min(b,d),y)<min(max(b,d),y+h)
                    else:
                        cruza = y<b<y+h and max(min(a,c),x)<min(max(a,c),x+w)
                    self.assertFalse(cruza, (origem,destino,nome))


if __name__ == '__main__':
    unittest.main()
