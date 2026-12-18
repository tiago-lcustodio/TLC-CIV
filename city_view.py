"""Projeção urbana somente de leitura; nenhum estado novo no save."""
from collections import Counter
from dataclasses import dataclass
from data import ERAS, CONSTRUCOES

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
    tiles=[]
    for x,y in sorted(c.tiles_territorio,key=lambda p:(p[1],p[0])):
        terreno=jogo.mundo.terreno(x,y) if hasattr(jogo.mundo,'terreno') else 'Desconhecido'
        variante=jogo.mundo.variante_em(x,y) if hasattr(jogo.mundo,'variante_em') else None
        melhoria=jogo.mundo.melhoria_em(x,y)
        base=jogo.mundo.rendimentos_base_tile(x,y) if hasattr(jogo.mundo,'rendimentos_base_tile') else {}
        bonus=(jogo.mundo.bonus_melhoria_tile(x,y)[0]
               if melhoria and hasattr(jogo.mundo,'bonus_melhoria_tile') else {})
        rend=tuple((k,base.get(k,0)+bonus.get(k,0)) for k in
                   ('alimento','producao','ouro','ciencia','fe') if base.get(k,0)+bonus.get(k,0))
        tiles.append(TileUrbano(x,y,terreno,(variante or {}).get('nome',''),melhoria or '',
                               bool(jogo.mundo.tem_estrada(x,y)),
                               bool(jogo.mundo.floresta_em(x,y)) if hasattr(jogo.mundo,'floresta_em') else False,
                               (x,y)==(c.x,c.y),rend))
    return Vista(miniatura(c,dono),c.populacao,tuple(sorted(set(c.construcoes))),
                 tuple(sorted(melhorias.items())),estradas,
                 tuple((tipo,fortificada,n) for (tipo,fortificada),n in sorted(guarnicao.items())),
                 c.resistencia,c.resistencia_max,c.em_revolta,c.ocupada(jogo.turno),tuple(tiles))
