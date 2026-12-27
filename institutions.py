"""Efeitos institucionais não aditivos por cidade: custos, comércio e influência."""
from data import GOVERNOS, POLITICAS

def efeito(j,chave):
    g=GOVERNOS.get(j.governo,{}).get('estrategia',{}).get(chave,0)
    return g+sum(POLITICAS.get(n,{}).get('estrategia',{}).get(chave,0) for n in j.politicas)
