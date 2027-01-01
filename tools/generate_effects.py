"""Banco original de efeitos, produzido offline, sem dependências no jogo."""
import subprocess
import zipfile
import numpy as np
from generate_music import SR, OUT, wave as instrument, drum

rng=np.random.default_rng(190100)

# (notas MIDI, timbre, intervalo entre notas, duração por nota, ganho)
CUES={
    'clique':([88],'mallet',.03,.075,.25),
    'confirmar':([67,74],'mallet',.055,.16,.48),
    'turno':([48,55,60],'lute',.055,.28,.36),
    'aviso':([77,75],'mallet',.09,.18,.48),
    'pesquisa':([60,65,69,76],'mallet',.095,.39,.47),
    'acordo':([55,62,67,71],'lute',.07,.46,.42),
    'era':([48,55,60,64,67,72],'horn',.12,.67,.47),
    'cidade':([55,60,64,67],'harpsichord',.065,.42,.43),
    'producao':([60,67,72],'mallet',.07,.29,.40),
    'upgrade':([55,60,67,76],'brass',.075,.33,.45),
    'vitoria_combate':([60,64,67,72],'horn',.075,.35,.46),
    'derrota_combate':([57,53,48],'cello',.12,.46,.47),
    'cidade_ganha':([48,55,60,64,72],'horn',.10,.55,.52),
    'cidade_perdida':([57,53,50,45],'cello',.13,.55,.50),
    'vitoria':([48,55,64,67,72],'horn',.12,.65,.44),
    'derrota':([57,53,48,45],'cello',.16,.67,.44),
}


def sweep(dur, f1, f2, decay=4):
    t=np.arange(int(SR*dur))/SR
    phase=2*np.pi*(f1*t+(f2-f1)*t*t/(2*dur))
    env=np.minimum(1,t/.008)*np.minimum(1,(dur-t)/.04)*np.exp(-decay*t/dur)
    return (np.sin(phase)*env).astype(np.float32)


def noise(dur, decay=4, bright=False):
    t=np.arange(int(SR*dur))/SR
    n=rng.normal(0,1,len(t))
    if bright:n=(n-np.roll(n,1))*.5
    else:n=np.convolve(n,np.ones(5)/5,mode='same')
    return (n*np.minimum(1,t/.004)*np.exp(-decay*t/dur)*np.minimum(1,(dur-t)/.025)).astype(np.float32)


def mix(track,start,sound,volume,pan=0):
    i=int(SR*start);n=min(len(track)-i,len(sound))
    if n>0:
        track[i:i+n,0]+=sound[:n]*volume*(1-pan*.4)
        track[i:i+n,1]+=sound[:n]*volume*(1+pan*.4)


def cue(name):
    if name in CUES:
        notes,kind,step,length,gain=CUES[name]
        t=np.zeros((int(SR*(step*(len(notes)-1)+length+.14)),2),np.float32)
        for j,n in enumerate(notes):
            mix(t,j*step,instrument(n,length,kind,rng),gain,(-.3,.3)[j%2])
        if name in ('era','cidade_ganha','vitoria','vitoria_combate'):
            mix(t,.03,drum('deep',rng),.19)
            mix(t,step*(len(notes)-1),instrument(notes[-1]-12,length,'strings',rng),.25)
        return t
    t=np.zeros((int(SR*.86),2),np.float32)
    if name=='inicio_combate':
        mix(t,0,drum('frame',rng),.45);mix(t,.10,drum('deep',rng),.35)
        mix(t,.04,sweep(.28,190,90),.20)
    elif name=='batalha_arco':
        mix(t,0,sweep(.21,910,270,2),.30,-.25)
        mix(t,.02,noise(.24,3,True),.22,-.3)
        mix(t,.24,drum('frame',rng),.33,.28)
    elif name=='batalha_fogo':
        mix(t,0,noise(.3,10,True),.65);mix(t,0,sweep(.25,190,58,5),.40)
        mix(t,.12,noise(.38,6),.19,.35)
    elif name=='batalha_cerco':
        mix(t,0,sweep(.44,330,85,2),.30)
        mix(t,.19,drum('deep',rng),.75);mix(t,.19,noise(.6,3),.45,.15)
    elif name=='batalha_naval':
        mix(t,0,drum('deep',rng),.66);mix(t,.10,noise(.65,2),.43)
        mix(t,.08,sweep(.36,250,60,2),.30)
    else: # choque metálico, golpe e deslocamento
        mix(t,0,noise(.12,5,True),.35,-.18);mix(t,.10,drum('metal',rng),.55,.24)
        mix(t,.12,drum('frame',rng),.38);mix(t,.23,noise(.2,5),.22)
    return t


def main():
    OUT.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT/'efeitos.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        for name in (*CUES,'inicio_combate','combate','batalha_arco','batalha_fogo','batalha_cerco','batalha_naval','batalha_corpo'):
            t=cue(name)
            # Pequeno reflexo estéreo, sem clipping e sem picos excessivos.
            d=int(.043*SR);t[d:]+=t[:-d,::-1].copy()*.11
            p=max(.001,float(np.max(np.abs(t))))
            t*=min(1,.67/p)
            ogg=subprocess.run(['ffmpeg','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2',
                                '-i','pipe:0','-c:a','libvorbis','-q:a','3','-f','ogg','pipe:1'],
                               input=(t*32767).astype('<i2').tobytes(),stdout=subprocess.PIPE,check=True).stdout
            info=zipfile.ZipInfo(name+'.ogg');info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,ogg)
    print('efeitos.zip gerado')


if __name__=='__main__':main()
