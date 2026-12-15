"""Arte vetorial procedural de cidades. Geometria pura e renderizador Pygame."""
from functools import lru_cache

# Paleta cartográfica, sem texturas ou arquivos externos.
TERRA=(138,153,100); GRAMA=(104,130,76); PEDRA=(215,195,151)
SOMBRA=(132,113,83); ESCURO=(67,64,51); VIDRO=(73,121,143)
OURO=(246,212,120); AGUA=(79,137,155)

def escurecer(c,k=.72):
    return tuple(int(v*k) for v in c)

class Formas:
    def __init__(self):
        self.itens=[]
    def poli(self,cor,pts):
        self.itens.append(('polygon',cor,tuple(pts)))
    def rect(self,cor,x,y,w,h):
        self.itens.append(('rect',cor,(x,y,w,h)))
    def ellipse(self,cor,x,y,w,h):
        self.itens.append(('ellipse',cor,(x,y,w,h)))
    def linha(self,cor,pts,w=2):
        self.itens.append(('line',cor,(tuple(pts),w)))

def casa(f,x,y,w,h,telhado,estilo=0,fachada=PEDRA):
    """Ponto (x,y) = base frontal esquerda; profundidade vista em perspectiva."""
    d=max(4,w//3); alto=y-h
    f.poli(escurecer(fachada),[(x+w,y),(x+w+d,y-d),(x+w+d,alto-d),(x+w,alto)])
    f.rect(fachada,x,alto,w,h)
    if estilo==2:
        f.poli(telhado,[(x,alto),(x+d,alto-d),(x+w+d,alto-d),(x+w,alto)])
        for yy in range(alto+4,y-5,8):
            for xx in range(x+3,x+w-3,9): f.rect(VIDRO,xx,yy,4,4)
    else:
        a=max(4,w//(3 if estilo==0 else 2))
        f.poli(telhado,[(x-2,alto),(x+w//2,alto-a),(x+w+2,alto)])
        f.poli(escurecer(telhado),[(x+w//2,alto-a),(x+w//2+d,alto-a-d),(x+w+d+2,alto-d),(x+w+2,alto)])
        f.rect(ESCURO,x+w//2-2,y-7,5,7)
        if w>=18: f.rect(escurecer(fachada,.57),x+3,alto+4,4,5)

def torre(f,x,y,w,h,telhado):
    f.rect(SOMBRA,x+2,y-h,w,h)
    f.rect(PEDRA,x,y-h,w-2,h)
    for xx in range(x-1,x+w,6): f.rect(PEDRA,xx,y-h-5,4,6)
    f.rect(ESCURO,x+w//2-2,y-h+9,4,8)

def bandeira(f,x,y,cor):
    f.linha(ESCURO,[(x,y),(x,y-22)],2)
    f.poli(cor,[(x+1,y-22),(x+17,y-18),(x+1,y-13)])
    f.rect(OURO,x-2,y-24,4,4)

@lru_cache(maxsize=256)
def geometria_mini(m):
    """Ícone de leitura rápida: 1–4 grupos de casas, anel defensivo e bandeira."""
    f=Formas()
    f.ellipse((49,69,45),7,28,82,62)
    f.ellipse(TERRA,11,30,74,53)
    if m.muralha:
        f.ellipse(SOMBRA,7,26,82,64)
        f.ellipse(PEDRA,8,24,80,61)
        f.ellipse(TERRA,15,30,66,48)
    slots=[(34,66,21,25),(17,55,19,21),(53,55,19,24),(35,44,18,24)]
    escolhidas=slots[:m.porte+1]
    for x,y,w,h in sorted(escolhidas,key=lambda p:p[1]):
        casa(f,x,y,w,h+(6 if m.estilo==2 else 0),m.telhado,m.estilo)
    if m.muralha:
        f.poli(PEDRA,[(9,62),(26,78),(68,78),(87,62),(87,70),(68,87),(27,87),(9,70)])
        f.rect(ESCURO,43,77,10,10)
        if m.muralha>=2:
            torre(f,12,74,11,20,m.telhado); torre(f,73,74,11,20,m.telhado)
        if m.muralha>=3:
            torre(f,27,86,10,18,m.telhado); torre(f,60,86,10,18,m.telhado)
    if m.capital: bandeira(f,47,28,m.cor)
    return tuple(f.itens)

def campo(f,x,y,cor):
    f.poli((113,89,49),[(x,y),(x+45,y-8),(x+63,y+18),(x+15,y+27)])
    for i in range(4):
        f.linha(cor,[(x+6+i*10,y+3-i*2),(x+20+i*10,y+23-i*2)],3)

def edificio(f,nome,x,y,telhado,estilo):
    # Todos são distintos; nenhum símbolo é desenhado para item não construído.
    if nome=='Templo':
        f.rect(SOMBRA,x-3,y-4,42,5)
        f.rect(PEDRA,x,y-22,35,18)
        for xx in range(x+3,x+34,9): f.rect((245,225,175),xx,y-23,5,19)
        f.poli(telhado,[(x-3,y-23),(x+18,y-39),(x+38,y-23)])
    elif nome=='Monumento':
        f.rect(SOMBRA,x-3,y-5,36,6)
        f.rect(PEDRA,x,y-10,30,5)
        f.rect(PEDRA,x+5,y-16,20,6)
        f.poli(OURO,[(x+9,y-16),(x+11,y-42),(x+15,y-48),(x+19,y-42),(x+21,y-16)])
        f.linha(ESCURO,[(x+15,y-44),(x+15,y-18)],1)
    elif nome=='Celeiro':
        casa(f,x,y,30,21,(161,104,52))
        for i in range(3): f.rect(OURO,x+3+i*8,y-15,5,6)
    elif nome=='Oficina':
        casa(f,x,y,27,23,(100,95,88),estilo)
        f.rect(SOMBRA,x+23,y-40,7,24)
        f.ellipse((159,151,137),x+20,y-46,13,7)
    elif nome=='Biblioteca':
        casa(f,x,y,34,25,(80,111,150),estilo)
        f.rect(OURO,x+8,y-19,17,10)
        f.linha(ESCURO,[(x+16,y-19),(x+16,y-9)],1)
    elif nome=='Mercado':
        f.rect(PEDRA,x,y-18,33,18)
        for i in range(5): f.rect(telhado if i%2==0 else OURO,x-2+i*7,y-23,7,8)
        f.rect(ESCURO,x+5,y-12,22,12)
    elif nome=='Praça Pública':
        f.ellipse(SOMBRA,x-5,y-10,42,20)
        f.ellipse(PEDRA,x-4,y-12,40,19)
        f.ellipse(AGUA,x+5,y-8,22,9)
        f.rect(PEDRA,x+14,y-21,5,16)
        f.ellipse(OURO,x+11,y-24,11,7)
    else:
        casa(f,x,y,30,25,telhado,estilo)

def guarda(f,x,y,cor,fort):
    f.ellipse(ESCURO,x-4,y+3,10,4)
    f.rect(cor,x-3,y-8,7,12)
    f.ellipse(PEDRA,x-4,y-14,8,8)
    if fort:
        f.ellipse(OURO,x+2,y-6,8,10)
        f.ellipse(escurecer(cor),x+4,y-4,4,6)
    else:
        f.linha(ESCURO,[(x+5,y+3),(x+5,y-12)],2)

@lru_cache(maxsize=64)
def geometria_vista(v):
    """Cena esquemática de 480×280, não mapa literal de tiles."""
    m=v.miniatura; f=Formas()
    f.ellipse((57,84,62),12,30,456,238)
    f.ellipse(GRAMA,17,28,446,232)
    f.ellipse(TERRA,78,47,324,179)
    tipos=dict(v.melhorias)
    if tipos.get('Fazenda',0): campo(f,17,127,OURO)
    if tipos.get('Fazenda',0)>1: campo(f,30,169,(207,181,75))
    if tipos.get('Pasto',0):
        f.ellipse((77,113,65),397,123,54,42)
        for x,y in [(406,134),(429,145),(414,155)]:
            f.ellipse((236,222,179),x,y,12,7)
    if tipos.get('Mina',0):
        f.poli(SOMBRA,[(393,210),(418,169),(448,207)])
        f.poli((166,161,144),[(418,169),(430,200),(407,188)])
        f.rect(ESCURO,414,194,15,12)
    if tipos.get('Barco de Pesca',0):
        f.ellipse(AGUA,14,218,75,37)
        f.poli(SOMBRA,[(35,233),(68,233),(60,241),(43,241)])
        f.linha(PEDRA,[(52,232),(52,220)],2)
    if v.estradas:
        f.linha((111,88,60),[(244,272),(244,200),(205,151),(205,72)],12)
        f.linha((195,166,107),[(244,272),(244,200),(205,151),(205,72)],8)
    # Anel posterior; o primeiro plano é desenhado após as edificações.
    if m.muralha:
        f.ellipse(SOMBRA,82,44,316,184)
        f.ellipse(PEDRA,83,40,314,184)
        f.ellipse(TERRA,96,51,288,160)
        if m.muralha>=2:
            torre(f,102,100,16,30,m.telhado); torre(f,359,100,16,30,m.telhado)
    # Ruas internas esquemáticas e praça central.
    f.linha((191,168,116),[(107,129),(366,129)],9)
    f.linha((191,168,116),[(242,74),(242,211)],9)
    slots=[(174,108),(277,108),(142,151),(309,151),(188,186),(271,186),
           (116,181),(342,181),(147,97),(321,97),(207,83),(249,83)]
    # 1/2/3/4 portes têm 3/5/8/12 casas, sem pretender equivalência demográfica.
    objetos=[(y,'casa',x,None) for x,y in slots[:(3,5,8,12)[m.porte]]]
    especiais=[(199,126),(250,126),(160,169),(286,169),(211,205),(249,205)]
    nomes=tuple(n for n in v.edificios if n!='Muralha')
    for (x,y),n in zip(especiais,nomes): objetos.append((y,'edificio',x,n))
    if m.capital: objetos.append((110,'capital',228,None))
    for y,t,x,nome in sorted(objetos,key=lambda a:a[0]):
        if t=='casa':
            casa(f,x,y,22,21+(12 if m.estilo==2 else 0),m.telhado,m.estilo)
        elif t=='edificio': edificio(f,nome,x,y,m.telhado,m.estilo)
        else:
            casa(f,x,y,30,31,m.telhado,m.estilo,(238,209,146))
            bandeira(f,x+15,y-32,m.cor)
    if m.muralha:
        # Frente com portão central e ameias. O estilo não altera a resistência.
        f.poli(SOMBRA,[(83,144),(120,193),(220,225),(260,225),(360,193),(397,144),(397,158),(362,209),(260,239),(220,239),(117,209),(83,158)])
        f.poli(PEDRA,[(83,144),(120,193),(220,225),(220,236),(118,205),(83,155)])
        f.poli(PEDRA,[(260,225),(360,193),(397,144),(397,155),(362,205),(260,236)])
        for x,y in [(105,175),(140,197),(175,209),(205,219),(275,219),(305,209),(340,197),(375,175)]:
            f.rect(PEDRA,x,y-6,9,9)
        f.rect(SOMBRA,220,214,40,25)
        f.rect(ESCURO,231,217,18,22)
        if m.muralha>=2:
            torre(f,111,207,18,39,m.telhado); torre(f,351,207,18,39,m.telhado)
        if m.muralha>=3:
            torre(f,211,239,14,45,m.telhado); torre(f,255,239,14,45,m.telhado)
    # Apenas presença real; três símbolos no máximo, números exatos na ficha.
    tipos_guardas=sorted((fort for _,fort,n in v.guarnicao for _ in range(min(3,n))),reverse=True)[:3]
    for i,fort in enumerate(tipos_guardas): guarda(f,224+i*16,196,m.cor,fort)
    if v.resistencia<v.resistencia_max:
        # Marca esquemática de dano urbano, não um diagnóstico separado de muralha.
        f.linha((173,79,61),[(340,176),(347,183),(340,191),(349,198)],3)
    return tuple(f.itens)

def _render(formas,base,tamanho):
    import pygame
    s=pygame.Surface(base,pygame.SRCALPHA)
    for tipo,cor,geom in formas:
        if tipo=='polygon': pygame.draw.polygon(s,cor,geom)
        elif tipo=='rect': pygame.draw.rect(s,cor,geom)
        elif tipo=='ellipse': pygame.draw.ellipse(s,cor,geom)
        else:
            pts,w=geom
            pygame.draw.lines(s,cor,False,pts,w)
    return s if tuple(tamanho)==base else pygame.transform.smoothscale(s,tamanho)

@lru_cache(maxsize=256)
def sprite(m,tamanho=30):
    return _render(geometria_mini(m),(96,96),(tamanho,tamanho))

@lru_cache(maxsize=64)
def panorama(v,tamanho):
    return _render(geometria_vista(v),(480,280),tuple(tamanho))
