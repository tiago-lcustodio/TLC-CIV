"""Empacota binário portátil da plataforma local; em Windows, gera .exe."""
import importlib.util
import io
import os
from pathlib import Path
import struct
import subprocess
import sys
import shutil

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from identity import NOME,VERSAO


def gerar_icone():
    import pygame
    import presentation
    pasta=ROOT/'build';pasta.mkdir(exist_ok=True)
    ico=pasta/'game.ico'
    s=pygame.Surface((96,96),pygame.SRCALPHA);presentation.logo(s,(48,48),39)
    b=io.BytesIO();pygame.image.save(s,b,'logo.png');png=b.getvalue()
    ico.write_bytes(struct.pack('<HHHBBBBHHII',0,1,1,96,96,0,0,1,32,len(png),22)+png)
    return ico


def main():
    if importlib.util.find_spec('PyInstaller') is None:
        print('Instale o empacotador: python -m pip install pyinstaller')
        return 1
    nome=NOME.replace(' ','-');ico=gerar_icone()
    cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--windowed',
         '--name',nome,'--specpath',str(ROOT/'build'),'--workpath',str(ROOT/'build'/'pyinstaller'),
         '--distpath',str(ROOT/'dist'),'--icon',str(ico)]
    for pasta in ('art','music'):
        cmd.extend(['--add-data',f'{ROOT/pasta}{os.pathsep}{pasta}'])
    cmd.append(str(ROOT/'main.py'))
    subprocess.run(cmd,check=True,cwd=ROOT)
    origem=ROOT/'dist'/nome
    if not origem.is_dir():raise RuntimeError('Pasta portátil não localizada.')
    shutil.copy2(ROOT/'README.md',origem/'README.md')
    shutil.make_archive(str(ROOT/'dist'/f'{nome}-{VERSAO}-{sys.platform}'),'zip',origem)
    print('Distribuição portátil:',origem)
    return 0

if __name__=='__main__':raise SystemExit(main())
