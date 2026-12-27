"""Projeção urbana somente de leitura; nenhum estado novo no save."""
from collections import Counter
from dataclasses import dataclass
from data import ERAS, CONSTRUCOES
import trade

PORTES=('Povoado','Vila','Cidade','Metrópole')
MURALHAS=('Sem muralha','Muralha baixa','Muralha com torres','Muralha monumental')
ROOFS={'Romanos':(167,79,57),'Gregos':(86,122,157),'Egípcios':(193,151,69),
       'Persas':(129,88,151),'Fenícios':(155,75,115),'Celtas':(104,128,75)}
ROOFS.update({'Chineses':(176,60,48),'Indianos':(207,132,52),'Japoneses':(83,91,103),'Astecas':(65,126,105)})

@dataclass(frozen=True)
class Miniatura:
    porte: int
    estilo: int
    muralha: int
    capital: bool
    cor: tuple
    telhado: tuple

@dataclass(frozen=True)
class Vista:
    miniatura: Miniatura
    populacao: int
    edificios: tuple
    melhorias: tuple
    estradas: int
    guarnicao: tuple
    resistencia: int
    resistencia_max: int
    revolta: bool
    ocupada: bool
    tiles: tuple = ()

@dataclass(frozen=True)
class TileUrbano:
    x: int
    y: int
    terreno: str
    variante: str
    melhoria: str
    estrada: bool
    floresta: bool
    central: bool
    rendimentos: tuple
    territorio: bool = True
    conexoes_estrada: tuple = ()
    rotas: tuple = ()
    unidades: tuple = ()

@dataclass(frozen=True)
class RotaUrbana:
    tipo: str
    situacao: str
    conexoes: tuple

@dataclass(frozen=True)
class UnidadeUrbana:
    tipo: str
    civilizacao: str
    cor: tuple
    propria: bool
    inimiga: bool
    vida: int
    fortificada: bool

def porte(populacao):
    return 0 if populacao<=2 else 1 if populacao<=5 else 2 if populacao<=9 else 3

def estilo(era):
    indice=ERAS.index(era) if era in ERAS else 0
    return 0 if indice==0 else 1 if indice<=2 else 2

def miniatura(c,dono):
    p=porte(c.populacao)
    e=estilo(dono.era)
    defesas=[n for n in c.construcoes if CONSTRUCOES.get(n,{}).get('resistencia_bonus',0)>0]
    m=3 if any(n in ('Castelo','Fortaleza') for n in defesas) else min(3,1+max(p-1,0,e)) if defesas else 0
    return Miniatura(p,e,m,bool(c.capital),tuple(dono.cor),ROOFS.get(dono.civilizacao,(137,104,72)))

def descrever(jogo,c):
    """Apenas cidades próprias: não consulta dados privados de povos estrangeiros."""
    dono=jogo.jogador_por_id(c.dono_id)
    if dono is None or dono.id!=jogo.jogador_humano.id:
        raise ValueError('Vista detalhada disponível apenas em cidade própria.')
    melhorias=Counter(tipo for tipo,x,y in c.melhorias
                      if (x,y) in c.tiles_territorio and jogo.mundo.melhoria_em(x,y)==tipo)
    estradas=sum(jogo.mundo.tem_estrada(x,y) for x,y in c.tiles_territorio)
    presentes=[u for u in dono.unidades if (u.x,u.y)==(c.x,c.y) and not u.esta_embarcada]
    guarnicao=Counter((u.tipo,bool(u.fortificada)) for u in presentes)
    territorio=set(c.tiles_territorio)
    def vizinhos(x,y):
        if hasattr(jogo.mundo,'vizinhos'):return jogo.mundo.vizinhos(x,y)
        return [(x+dx,y+dy) for dy in (-1,0,1) for dx in (-1,0,1) if dx or dy]
    exibidos=set(territorio)
    explorado=getattr(jogo.jogador_humano,'explorado',set())
    if explorado:
        for x,y in list(territorio):
            exibidos.update(p for p in vizinhos(x,y) if p in explorado)
    caminhos={}
    cache={}
    relacionadas=trade.relacionadas(jogo,dono) if hasattr(jogo,'jogadores') else (
        (dono,r) for r in dono.rotas_locais+dono.rotas_comerciais)
    for origem,rota in relacionadas:
        pontos=[tuple(p) for p in rota.get('caminho',[])]
        situacao,_,_=trade.estado(jogo,origem,rota,cache)
        if situacao=='encerrada':continue
        for i,p in enumerate(pontos):
            if p not in exibidos:continue
            viz=[]
            if i:viz.append(pontos[i-1])
            if i+1<len(pontos):viz.append(pontos[i+1])
            caminhos.setdefault(p,[]).append(RotaUrbana(rota.get('tipo','local'),situacao,tuple(viz)))
    from strategic_resources import variante_conhecida, filtrar_bonus
    tiles=[]
    for x,y in sorted(exibidos,key=lambda p:(p[1],p[0])):
        terreno=jogo.mundo.terreno(x,y) if hasattr(jogo.mundo,'terreno') else 'Desconhecido'
        variante=variante_conhecida(jogo.mundo,dono,x,y)
        melhoria=jogo.mundo.melhoria_em(x,y)
        base=jogo.mundo.rendimentos_base_tile(x,y) if hasattr(jogo.mundo,'rendimentos_base_tile') else {}
        bonus=(filtrar_bonus(jogo.mundo,dono,x,y,melhoria,jogo.mundo.bonus_melhoria_tile(x,y))[0]
               if melhoria and hasattr(jogo.mundo,'bonus_melhoria_tile') else {})
        rend=tuple((k,base.get(k,0)+bonus.get(k,0)) for k in
                   ('alimento','producao','ouro','ciencia','fe') if base.get(k,0)+bonus.get(k,0))
        estrada=bool(jogo.mundo.tem_estrada(x,y))
        conexoes=tuple(p for p in vizinhos(x,y) if jogo.mundo.tem_estrada(*p)) if estrada else ()
        unidades=[]
        for u in getattr(jogo,'unidades',dono.unidades):
            if (u.x,u.y)!=(x,y) or u.esta_embarcada:continue
            j=jogo.jogador_por_id(u.dono_id)
            propria=u.dono_id==dono.id
            if not propria and (x,y) not in dono.visivel:continue
            unidades.append(UnidadeUrbana(u.tipo,j.civilizacao,tuple(j.cor),propria,
                                           j.uid in dono.guerras,u.vida,bool(u.fortificada)))
        tiles.append(TileUrbano(x,y,terreno,(variante or {}).get('nome',''),melhoria or '',
                               estrada,
                               bool(jogo.mundo.floresta_em(x,y)) if hasattr(jogo.mundo,'floresta_em') else False,
                               (x,y)==(c.x,c.y),rend,(x,y) in territorio,conexoes,
                               tuple(caminhos.get((x,y),())),tuple(unidades)))
    return Vista(miniatura(c,dono),c.populacao,tuple(sorted(set(c.construcoes))),
                 tuple(sorted(melhorias.items())),estradas,
                 tuple((tipo,fortificada,n) for (tipo,fortificada),n in sorted(guarnicao.items())),
                 c.resistencia,c.resistencia_max,c.em_revolta,c.ocupada(jogo.turno),tuple(tiles))
