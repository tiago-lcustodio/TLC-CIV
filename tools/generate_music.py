"""Renderiza as seis composições originais do TLC CIV em OGG.

Requer NumPy e ffmpeg apenas para regenerar os arquivos; o jogo não depende deles.
"""
from pathlib import Path
import subprocess
import wave
import numpy as np

SR=44100
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'music'
RNG=np.random.default_rng(504)


def hz(midi):return 440.0*2**((midi-69)/12)


def tone(midi,dur,kind='flute',velocity=.5):
    n=max(1,int(SR*dur)); t=np.arange(n)/SR; f=hz(midi)
    if kind=='flute':
        y=np.sin(2*np.pi*f*t)+.18*np.sin(4*np.pi*f*t)+.06*np.sin(6*np.pi*f*t)
        env=np.minimum(1,t/.08)*np.minimum(1,(dur-t)/.16)
    elif kind=='recorder':
        y=np.sin(2*np.pi*f*t)+.28*np.sin(4*np.pi*f*t)+.08*np.sin(6*np.pi*f*t)
        y*=1+.025*np.sin(2*np.pi*5.1*t); env=np.minimum(1,t/.055)*np.minimum(1,(dur-t)/.13)
    elif kind in ('lute','lyre','harpsichord','piano'):
        weights={'lute':(.68,.25,.12),'lyre':(.72,.18,.08),'harpsichord':(.55,.3,.18),'piano':(.8,.16,.07)}[kind]
        y=sum(w*np.sin(2*np.pi*f*(i+1)*t) for i,w in enumerate(weights))
        decay={'lute':3.8,'lyre':4.8,'harpsichord':3.0,'piano':2.4}[kind]
        env=np.minimum(1,t/.008)*np.exp(-decay*t/max(.2,dur))
    elif kind=='strings':
        y=sum(w*np.sin(2*np.pi*f*r*t) for w,r in ((.62,1),(.2,2),(.1,3),(.06,.997),(.06,1.003)))
        env=np.minimum(1,t/.28)*np.minimum(1,(dur-t)/.38)
    elif kind=='choir':
        y=.65*np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t)
        y*=1+.035*np.sin(2*np.pi*4.3*t); env=np.minimum(1,t/.35)*np.minimum(1,(dur-t)/.45)
    elif kind=='brass':
        y=.58*np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t)+.08*np.sin(8*np.pi*f*t)
        env=np.minimum(1,t/.06)*np.minimum(1,(dur-t)/.2)
    elif kind=='synth':
        y=.65*np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*f*2.01*t)+.12*np.sin(2*np.pi*f*.5*t)
        env=np.minimum(1,t/.18)*np.minimum(1,(dur-t)/.25)
    else:
        y=np.sin(2*np.pi*f*t); env=np.minimum(1,t/.02)*np.minimum(1,(dur-t)/.08)
    return (y*env*velocity).astype(np.float32)


def drum(kind,dur=.5,velocity=.6):
    n=int(SR*dur); t=np.arange(n)/SR; noise=RNG.normal(0,1,n)
    if kind=='deep':y=np.sin(2*np.pi*(92-54*t)*t)*np.exp(-9*t)+.08*noise*np.exp(-18*t)
    elif kind=='frame':y=np.sin(2*np.pi*(128-55*t)*t)*np.exp(-14*t)+.17*noise*np.exp(-19*t)
    elif kind=='snare':y=.55*noise*np.exp(-18*t)+.18*np.sin(2*np.pi*180*t)*np.exp(-16*t)
    elif kind=='hat':y=.3*noise*np.exp(-45*t)
    elif kind=='metal':y=(np.sin(2*np.pi*760*t)+.55*np.sin(2*np.pi*1130*t))*np.exp(-18*t)
    else:y=noise*np.exp(-20*t)
    return (y*velocity).astype(np.float32)


def add(track,sound,start,pan=0):
    i=int(start*SR); n=min(len(sound),len(track)-i)
    if n<=0:return
    left=np.sqrt((1-pan)/2); right=np.sqrt((1+pan)/2)
    track[i:i+n,0]+=sound[:n]*left; track[i:i+n,1]+=sound[:n]*right


def render(name,bpm,progression,melody,lead,style):
    beat=60/bpm; bars=32; duration=bars*4*beat
    track=np.zeros((int(duration*SR),2),np.float32)
    dedilhado={'menu':'piano','ancient':'lyre','medieval':'lute','renaissance':'harpsichord',
               'industrial':'piano','modern':'synth'}[style]
    resposta={'menu':'choir','ancient':'lyre','medieval':'lute','renaissance':'strings',
              'industrial':'strings','modern':'piano'}[style]
    for bar in range(bars):
        secao=bar//4
        # Cada bloco de quatro compassos muda a ordem harmônica: introdução,
        # tema, variação, respiro, clímax e reprise não repetem o mesmo ciclo.
        deslocamentos=(0,0,2,1,3,2,1,0)
        chord=progression[(bar+deslocamentos[secao])%len(progression)]; start=bar*4*beat
        pad='choir' if style=='menu' else ('strings' if style not in ('ancient','medieval') else lead)
        volume_pad=(.08,.12,.14,.07,.18,.15,.09,.12)[secao]+(.03 if style=='menu' else 0)
        for k,note in enumerate(chord):add(track,tone(note,4*beat,pad,volume_pad),start,(-.45,0,.45)[k%3])
        baixos={0:(0,),1:(0,2),2:(0,1.5,3),3:(0,2),4:(0,1,2,3),5:(0,.5,2,2.5),6:(0,),7:(0,2)}[secao]
        for b in baixos:
            add(track,tone(chord[0]-12,.82*beat if secao in (2,4) else 1.7*beat,
                           'synth' if style=='modern' else 'strings',.16+.018*min(secao,5)),start+b*beat,-.18)

        # O motivo reaparece transformado: esparso, completo, deslocado, grave,
        # dobrado no clímax e finalmente retomado com outra resposta.
        offsets=(0,0,4,8,0,12,6,8); trans=(0,0,0,-12,0,12,-12,0)
        for step in range(8):
            if (secao==0 and step%2) or (secao in (3,6) and step not in (0,3,4,7)):continue
            note=melody[(bar*8+step+offsets[secao])%len(melody)]
            if note is not None:
                note+=trans[secao]; vel=(.27,.38,.4,.27,.46,.42,.25,.36)[secao]
                add(track,tone(note,.88*beat,lead,vel),start+step*beat/2,.18+(.18 if step%2 else 0))
                if secao in (4,5): add(track,tone(note-12,.78*beat,resposta,.16),start+step*beat/2,-.3)

        # Dedilhado e contramelodia entram e saem, criando camadas audíveis.
        if secao in (1,2,4,5,7):
            for step in range(8):
                nota=chord[(step+(1 if secao==2 else 0))%len(chord)]+(12 if secao in (2,4) else 0)
                add(track,tone(nota,.43*beat,dedilhado,.12 if secao!=4 else .17),start+step*beat/2,-.38)
        if secao in (2,4,5):
            for b,nota in ((0,chord[2]+12),(2,chord[1]+12)):
                add(track,tone(nota,1.7*beat,resposta,.13 if secao==2 else .19),start+b*beat,.42)

        # Ritmos historicamente sugestivos, sem tentar reproduzir tradição específica.
        ritmo=(.35,1,.78,.22,1.18,1.32,.18,.68)[secao]
        if style=='ancient':
            for b,v in ((0,.65),(1.5,.38),(2,.58),(3.25,.42)):add(track,drum('deep',.55,v*ritmo),start+b*beat,-.25)
            if secao not in (0,3):
                for b in (1,3):add(track,drum('frame',.35,.25*ritmo),start+b*beat,.3)
        elif style=='medieval':
            for b,v in ((0,.46),(2,.42),(3,.28)):add(track,drum('frame',.42,v*ritmo),start+b*beat,-.2)
        elif style=='renaissance':
            for b in (0,1,2,3):add(track,drum('frame',.3,(.28 if b%2 else .4)*ritmo),start+b*beat,-.2)
            if secao in (2,4):
                for b in np.arange(.5,4,.5):add(track,drum('hat',.16,.12*ritmo),start+b*beat,.45)
        elif style=='industrial':
            for b in (0,1,2,3):add(track,drum('deep',.4,.42*ritmo),start+b*beat,-.25)
            if secao not in (0,3):
                for b in (1,3):add(track,drum('snare',.32,.34*ritmo),start+b*beat,.2)
                add(track,drum('metal',.45,.2*ritmo),start+3.5*beat,.5)
        elif style=='modern':
            for b in (0,1,2,3):add(track,drum('deep',.36,.38*ritmo),start+b*beat,-.2)
            if secao not in (0,3):
                for b in (1,3):add(track,drum('snare',.3,.3*ritmo),start+b*beat,.15)
            if secao in (2,4):
                for b in np.arange(.5,4,.5):add(track,drum('hat',.13,.1*ritmo),start+b*beat,.5)
    # Reverberação estéreo curta, fade nas pontas e normalização conservadora.
    dry=track.copy()
    for delay,gain,swap in ((.17,.18,True),(.31,.11,False),(.47,.065,True)):
        d=int(delay*SR)
        track[d:]+=dry[:-d,::-1] * gain if swap else dry[:-d]*gain
    # Apenas 20 ms nas emendas: remove cliques sem criar silêncio perceptível no loop.
    fade=int(.02*SR); track[:fade]*=np.linspace(0,1,fade)[:,None]; track[-fade:]*=np.linspace(1,0,fade)[:,None]
    peak=max(.001,float(np.max(np.abs(track)))); track=np.tanh(track*(.88/peak)*1.25)/np.tanh(1.25)*.88
    OUT.mkdir(exist_ok=True); wav=OUT/(name+'.wav'); ogg=OUT/(name+'.ogg')
    pcm=(track*32767).astype('<i2')
    with wave.open(str(wav),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(wav),'-c:a','libvorbis','-q:a','4',str(ogg)],check=True)
    wav.unlink(); print(f'{ogg.name}: {duration:.1f}s')


def main():
    render('menu',72,[(57,60,64),(53,57,60),(55,59,62),(52,55,59)],
           [69,None,72,71,69,64,67,None,65,64,60,None,64,67,69,None],'piano','menu')
    render('antiga',94,[(50,53,57),(48,53,57),(46,50,55),(50,55,57)],
           [74,77,79,81,79,77,74,None,74,77,81,79,77,74,72,None],'flute','ancient')
    render('medieval',104,[(50,53,57),(48,52,55),(46,50,53),(43,47,50)],
           [74,76,77,79,81,79,77,76,74,77,79,83,81,79,76,None],'recorder','medieval')
    render('renascimento',122,[(55,59,62),(57,60,64),(52,55,59),(55,59,62)],
           [79,83,86,83,81,84,88,84,79,81,83,86,84,83,81,None],'harpsichord','renaissance')
    render('industrial',112,[(40,43,47),(43,47,50),(38,42,45),(40,43,47)],
           [64,None,64,67,64,None,70,67,64,None,71,70,67,64,62,None],'brass','industrial')
    render('contemporanea',124,[(45,48,52),(48,52,55),(41,45,48),(43,47,50)],
           [69,72,76,74,72,76,79,None,69,72,76,81,79,76,74,None],'synth','modern')


if __name__=='__main__':main()
