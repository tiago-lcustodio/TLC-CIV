"""Preferências locais da aplicação; independentes das regras e do save."""
import json
import os
from pathlib import Path

PASTA=Path(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'TLC-CIV'
ARQUIVO=PASTA/'preferences.json'
PADRAO={'som':True,'musica':.52,'efeitos':.55,'movimento_reduzido':False,
        'alto_contraste':False,'tutorial_inicial':True}


def carregar(caminho=None):
    p=Path(caminho) if caminho is not None else ARQUIVO
    try:
        raw=json.loads(p.read_text(encoding='utf-8'))
    except (OSError,ValueError): raw={}
    if not isinstance(raw,dict):raw={}
    d=dict(PADRAO)
    for k,v in raw.items():
        if k not in d:continue
        if type(d[k]) is bool and type(v) is bool:d[k]=v
        elif type(d[k]) is float and type(v) in (int,float) and 0<=v<=1:d[k]=float(v)
    return d


def salvar(dados=None,caminho=None):
    p=Path(caminho) if caminho is not None else ARQUIVO
    try:
        p.parent.mkdir(parents=True,exist_ok=True)
        tmp=p.with_suffix('.tmp')
        tmp.write_text(json.dumps(DADOS if dados is None else dados,indent=2),encoding='utf-8')
        tmp.replace(p)
        return True
    except OSError:return False


DADOS=carregar()

def definir(chave,valor,persistir=True):
    if chave not in DADOS: return False
    DADOS[chave]=valor
    return salvar() if persistir else True
