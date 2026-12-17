from types import SimpleNamespace

import combat
import culture
import map_view
import religion
import trade
from entities import Unidade
from game import Jogo
from players import Jogador
from world import Mundo


def mundo_plano(largura=8,altura=5):
    m=Mundo.__new__(Mundo)
    m.largura=largura; m.altura=altura
    m.tiles=[['Grama']*largura for _ in range(altura)]
    m.estradas=set(); m.melhorias={}; m.variantes={}; m.rios=set()
    return m


def test_leste_e_oeste_sao_vizinhos_mas_polos_nao():
    m=mundo_plano()
    assert m.normalizar(-1,2)==(7,2)
    assert m.normalizar(8,2)==(0,2)
    assert m.normalizar(3,-1) is None
    assert m.adjacentes((0,2),(7,2))
    assert m.distancia((0,2),(6,3))==2
    assert (7,2) in m.vizinhos(0,2)


def test_caminho_atravessa_a_costura_em_um_passo():
    m=mundo_plano()
    assert m.caminho((0,2),(7,2))==[(7,2)]
    assert m.caminho((7,2),(0,2))==[(0,2)]


def test_visao_revela_o_outro_lado_do_mundo():
    m=mundo_plano(); revelado=set()
    Jogo.revelar_area(SimpleNamespace(mundo=m),0,2,1,revelado)
    assert (7,1) in revelado and (7,2) in revelado and (7,3) in revelado
    assert all(0<=x<8 and 0<=y<5 for x,y in revelado)


def test_alcances_usam_distancia_cilindrica():
    m=mundo_plano()
    a=SimpleNamespace(x=0,y=2); b=SimpleNamespace(x=7,y=2)
    assert combat.distancia(a,b,m)==1
    assert religion.distancia(a,b,m)==1
    assert culture.distancia(a,(7,2),m)==1
    assert trade.distancia(a,b,m)==1


def test_comercio_e_save_aceitam_trajeto_na_costura():
    m=mundo_plano(); a=SimpleNamespace(x=0,y=2,id='A',dono_id=1); b=SimpleNamespace(x=7,y=2,id='B',dono_id=1)
    j=SimpleNamespace(id=1,uid='J',explorado={(0,2),(7,2)})
    g=SimpleNamespace(mundo=m,cidades=[a,b],acampamentos_barbaros=[],territorio_cidade=lambda c:set(),
                      jogador_por_id=lambda _id:j)
    assert trade.caminho(g,j,a,b,3,True)==[(0,2),(7,2)]
    raw=[dict(tipo='local',origem='A',destino='B',parceiro='J',caminho=[[0,2],[7,2]])]
    assert trade.carregar_rotas(raw,local=True,mundo=m)==raw


def test_fronteira_na_costura_reconhece_mesmo_territorio():
    territorios={(0,2):1,(7,2):1}; explorado=set(territorios)
    bordas=list(map_view.bordas_territorio(territorios,explorado,8))
    assert ((0,2),'O',1) not in bordas
    assert ((7,2),'L',1) not in bordas


def test_rota_de_unidade_pode_cruzar_leste_oeste():
    m=mundo_plano(); u=Unidade('Guerreiro',0,2,1)
    j=Jogador(1,'A',(1,2,3),'Romanos'); j.unidades=[u]
    g=SimpleNamespace(mundo=m,jogador_humano=j,jogadores=[j],unidades=[u],cidades=[],
        acampamentos_barbaros=[],jogador_por_id=lambda _id:j,territorio_cidade=lambda c:set())
    import movement
    assert movement.ordenar(g,u,(7,2))[0]
    assert (u.x,u.y)==(7,2)
