"""Retratos vetoriais procedurais (primitivas Pygame), sem imagens externas."""
import hashlib
import pygame

_CACHE={}
PALETAS={
    'Romanos':((143,57,55),(221,192,124)),
    'Egípcios':((45,125,138),(233,193,78)),
    'Gregos':((66,105,157),(230,221,189)),
    'Persas':((110,72,137),(222,167,83)),
    'Fenícios':((117,59,120),(217,183,128)),
    'Celtas':((65,115,86),(198,172,109)),
    'Chineses':((155,53,47),(225,184,69)),
    'Indianos':((202,119,42),(226,195,104)),
    'Japoneses':((172,50,58),(229,220,196)),
    'Astecas':((42,125,105),(218,166,63)),
}
PELES=((230,184,140),(193,137,94),(154,101,68),(211,163,118),(239,205,169))
CABELOS=((54,39,31),(91,58,36),(154,99,49),(45,43,42),(163,159,150))

def parametros(civ,nome,genero):
    """Estáveis entre processos, independentes do RNG da partida."""
    h=hashlib.sha256(f'{civ}|{nome}|{genero}'.encode('utf-8')).digest()
    return dict(pele=PELES[h[0]%len(PELES)],cabelo=CABELOS[h[1]%len(CABELOS)],
                rosto=19+h[2]%7,olhos=8+h[3]%4,nariz=3+h[4]%5,
                barba=genero=='M' and h[5]%3!=0,
                cabelo_longo=(genero=='F' or h[6]%4==0),
                adorno=h[7]%3,expressao=h[8]%5-2,
                veste=PALETAS.get(civ,((73,100,118),(196,177,131))))


def retrato(civ,nome,genero=None,tamanho=(120,150),postura='neutra'):
    chave=(civ,nome,genero,tuple(tamanho),postura)
    if chave in _CACHE: return _CACHE[chave]
    p=parametros(civ,nome,genero); pele=p['pele']; cabelo=p['cabelo']
    veste,metal=p['veste']; sombra=tuple(max(0,c-30) for c in pele)
    s=pygame.Surface((120,150),pygame.SRCALPHA)
    d=pygame.draw
    d.rect(s,(32,42,52),(0,0,120,150),border_radius=9)
    d.circle(s,tuple(min(255,c+12) for c in veste),(60,57),46)
    d.circle(s,metal,(60,57),46,2)
    # Silhueta, cabelo traseiro, pescoço e manto.
    if p['cabelo_longo']: d.ellipse(s,cabelo,(28,20,64,100))
    d.polygon(s,veste,[(7,149),(10,122),(32,108),(47,101),(73,101),(88,108),(110,122),(113,149)])
    d.rect(s,sombra,(48,82,24,25),border_radius=5)
    d.polygon(s,pele,[(48,96),(72,96),(79,109),(60,121),(41,109)])
    d.polygon(s,metal,[(12,125),(25,114),(87,149),(68,149)])
    d.polygon(s,tuple(max(0,c-27) for c in veste),[(88,110),(110,124),(113,149),(97,149)])
    # Cabeça, orelhas, contorno de cabelo.
    rw=p['rosto']
    d.ellipse(s,sombra,(60-rw-6,51,13,22)); d.ellipse(s,sombra,(60+rw-7,51,13,22))
    d.ellipse(s,pele,(60-rw,29,2*rw,65))
    d.polygon(s,cabelo,[(60-rw-2,55),(60-rw-4,36),(42,22),(60,18),(79,23),(60+rw+4,38),(60+rw+1,54),(77,38),(48,34),(38,48)])
    if p['barba']:
        d.polygon(s,cabelo,[(60-rw+2,70),(46,79),(60,84),(74,79),(60+rw-2,70),(77,90),(60,99),(43,90)])
    # Sobrancelhas, olhos e nariz.
    e=p['olhos']; exp={'feliz':-2,'brava':3}.get(postura,p['expressao'])
    for x in (60-e,60+e):
        d.line(s,cabelo,(x-5,53+exp),(x+5,53-exp),2)
        d.ellipse(s,(246,230,207),(x-5,58,10,5))
        d.circle(s,(41,36,32),(x,60),2)
    d.lines(s,sombra,False,[(60,60),(60-p['nariz']//2,69),(63,71)],2)
    if postura=='feliz': d.arc(s,(111,63,54),(53,73,14,11),0.15,2.99,2)
    elif postura=='brava': d.arc(s,(111,63,54),(53,77,14,8),3.25,6.05,2)
    else: d.line(s,(111,63,54),(54,79),(66,79+exp//2),2)
    # Adornos de fantasia inspirados na civilização, não reconstruções históricas.
    if p['adorno']==0:
        d.arc(s,metal,(30,20,60,35),0.2,2.94,4)
        d.circle(s,metal,(60,25),4)
    elif p['adorno']==1:
        d.polygon(s,metal,[(34,39),(39,20),(49,30),(60,15),(71,30),(82,20),(86,39)])
        d.line(s,veste,(39,35),(81,35),3)
    else:
        d.line(s,metal,(33,42),(87,42),4)
        d.circle(s,metal,(60,42),4)
    d.circle(s,metal,(31,118),5)
    d.rect(s,(110,129,140),(1,1,118,148),1,border_radius=9)
    out=pygame.transform.smoothscale(s,tamanho) if tuple(tamanho)!=(120,150) else s
    if len(_CACHE)>=160: _CACHE.clear()
    _CACHE[chave]=out
    return out
