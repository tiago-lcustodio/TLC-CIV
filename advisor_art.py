"""Retratos vetoriais procedurais dos conselheiros."""
import pygame
import advisors

_CACHE={}


def retrato(area,tamanho=(92,118)):
    chave=(area,tuple(tamanho))
    if chave in _CACHE:return _CACHE[chave]
    d=advisors.AREAS[area]; w,h=tamanho
    base=pygame.Surface((92,118),pygame.SRCALPHA)
    cor=d['cor']; pele=(184,132,101) if area in ('economia','cultura') else (221,179,145)
    cabelo=(45,31,28) if area in ('administracao','economia','diplomacia') else (104,67,43)
    pygame.draw.ellipse(base,(20,25,31),(5,5,82,112))
    pygame.draw.polygon(base,cor,[(12,112),(22,76),(46,67),(70,76),(80,112)])
    pygame.draw.rect(base,pele,(38,60,16,18))
    pygame.draw.ellipse(base,cabelo,(25,15,42,55))
    pygame.draw.ellipse(base,pele,(28,20,36,48))
    if d['genero']=='F':
        pygame.draw.arc(base,cabelo,(22,17,48,67),1.8,5.8,7)
    else:
        pygame.draw.polygon(base,cabelo,[(27,28),(31,14),(59,15),(66,29),(56,23),(43,27)])
    pygame.draw.circle(base,(35,38,42),(39,41),2); pygame.draw.circle(base,(35,38,42),(54,41),2)
    pygame.draw.arc(base,(126,68,60),(40,48,13,9),.2,2.9,1)
    pygame.draw.line(base,(235,225,205),(46,76),(46,110),2)
    # Símbolo profissional torna cada área reconhecível sem depender do rosto.
    if area=='economia': pygame.draw.circle(base,(241,205,87),(67,91),9,2); pygame.draw.line(base,(241,205,87),(67,84),(67,98),2)
    elif area=='ciencia': pygame.draw.circle(base,(184,221,245),(67,91),8,2); pygame.draw.line(base,(184,221,245),(63,99),(71,99),2)
    elif area=='militar': pygame.draw.polygon(base,(225,225,230),[(67,81),(74,85),(72,98),(67,103),(62,98),(60,85)],2)
    elif area=='diplomacia': pygame.draw.circle(base,(225,235,228),(67,90),8,2); pygame.draw.line(base,(225,235,228),(61,96),(57,101),2)
    elif area=='cultura': pygame.draw.polygon(base,(238,203,244),[(67,80),(70,88),(78,88),(72,93),(74,101),(67,96),(60,101),(62,93),(56,88),(64,88)],2)
    else: pygame.draw.rect(base,(220,229,235),(59,82,16,20),2); pygame.draw.line(base,(220,229,235),(62,87),(72,87),2)
    _CACHE[chave]=pygame.transform.smoothscale(base,tamanho)
    return _CACHE[chave]
