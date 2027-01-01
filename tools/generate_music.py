"""Partituras originais em seis movimentos; render offline (NumPy + FFmpeg).

A distribuição contém OGG prontos. Não há sintetizador pesado no loop do jogo,
nem samples de terceiros. python tools/generate_music.py [nome ...]
"""
from dataclasses import dataclass
from pathlib import Path
import math
import subprocess
import sys
import numpy as np

SR = 32000
OUT = Path(__file__).resolve().parents[1] / 'music'
MAJOR = (0, 2, 4, 5, 7, 9, 11)
MINOR = (0, 2, 3, 5, 7, 8, 10)
DORIAN = (0, 2, 3, 5, 7, 9, 10)
MIXOLYDIAN = (0, 2, 4, 5, 7, 9, 10)
PHRYGIAN = (0, 1, 3, 5, 7, 8, 10)


@dataclass(frozen=True)
class Score:
    title: str
    tonic: int
    scale: tuple
    bpm: int
    meter: int
    style: str
    instruments: tuple  # solista A, solista B, dedilhado, cordas/pad, baixo
    motif: tuple        # graus relativos à tônica
    phrases: tuple      # progressões de oito compassos
    bars: int = 8
    movements: int = 6


# Cada tema tem material melódico e progressões próprias, não uma transposição
# do mesmo loop. As seis progressões são introdução, tema, ponte, dança, ápice,
# retorno; a ponte usa outro registro, outro andamento e outra voz.
SCORES = {
    'menu': Score('Horizonte das civilizações', 57, MINOR, 94, 4, 'orchestral',
        ('horn','cello','piano','strings','bass'), (0,4,2,5,3,7,6,4,2,1,3,0),
        ((0,5,2,6,0,3,4,0),(0,2,5,6,3,0,4,0),(5,3,1,4,5,2,6,4),
         (0,6,5,3,2,5,4,0),(0,3,5,6,2,3,4,0),(5,2,3,4,0,6,4,0))),
    'antiga': Score('Rios e primeiras muralhas', 50, DORIAN, 101, 4, 'ancient',
        ('ney','dulcimer','lyre','drone','bass'), (0,2,4,3,1,4,5,2,0,1,-1,0),
        ((0,0,6,0,3,6,1,0),(0,3,6,0,2,3,1,0),(3,2,0,6,3,4,6,0),
         (0,6,0,3,1,6,4,0),(0,3,4,6,0,2,3,0),(3,6,0,1,0,3,6,0))),
    'medieval': Score('As estradas do reino', 55, MIXOLYDIAN, 112, 3, 'folk',
        ('recorder','fiddle','lute','choir','cello'), (4,2,0,1,3,4,6,5,3,2,1,0),
        ((0,4,0,3,0,6,3,0),(0,6,3,0,4,3,6,0),(5,3,0,4,5,2,3,4),
         (0,3,0,6,3,4,6,0),(0,4,5,3,6,3,4,0),(3,0,6,0,3,4,0,0))),
    'renascimento': Score('Cartas e oceanos', 60, MAJOR, 126, 3, 'chamber',
        ('oboe','violin','harpsichord','strings','cello'), (2,3,4,6,7,5,4,2,3,1,5,0),
        ((0,4,5,2,3,0,4,0),(0,2,3,4,5,1,4,0),(5,2,1,4,3,5,1,4),
         (0,5,1,4,2,3,4,0),(0,3,4,5,1,3,4,0),(3,2,5,4,0,3,4,0))),
    'industrial': Score('Ferro, vapor e horizontes', 52, MINOR, 110, 4, 'machine',
        ('brass','clarinet','piano','strings','bass'), (0,0,3,4,2,5,3,6,4,1,2,0),
        ((0,6,0,5,3,2,4,0),(0,3,6,5,0,2,4,0),(5,3,6,2,5,1,4,4),
         (0,0,3,6,5,2,4,0),(0,5,3,6,2,3,4,0),(5,6,3,4,0,2,4,0))),
    'contemporanea': Score('O mundo conectado', 57, DORIAN, 120, 4, 'modern',
        ('synthlead','piano','mallet','synthpad','synthbass'), (0,2,5,4,7,6,2,3,1,4,6,0),
        ((0,3,5,6,0,2,4,0),(0,5,3,6,2,5,4,0),(3,6,1,4,5,3,4,4),
         (0,2,6,3,0,5,4,0),(0,3,2,5,6,3,4,0),(5,3,6,4,0,2,4,0))),
    'diplomacia': Score('Entre bandeiras', 55, MAJOR, 92, 3, 'chamber',
        ('clarinet','violin','harpsichord','strings','cello'), (0,4,3,2,5,4,1,6,5,2,1,0),
        ((0,3,2,4,0,5,4,0),(0,5,1,4,2,3,4,0),(5,2,3,4,1,5,4,0),
         (0,3,5,4,0,1,4,0),(0,4,2,5,3,1,4,0),(3,2,5,4,0,3,4,0)), 6),
    'cidade': Score('Praças e oficinas', 62, MIXOLYDIAN, 105, 4, 'folk',
        ('lute','recorder','mallet','strings','cello'), (2,0,3,5,4,2,1,0,4,6,3,0),
        ((0,3,6,0,3,4,6,0),(0,4,3,6,5,3,4,0),(3,5,2,4,6,3,4,0),
         (0,6,3,0,2,4,6,0),(0,3,4,5,6,3,4,0),(3,6,0,4,3,6,4,0)), 6),
    'guerra': Score('O peso das fronteiras', 48, PHRYGIAN, 126, 4, 'battle',
        ('brass','cello','dulcimer','strings','bass'), (0,1,4,2,0,5,4,1,3,2,6,0),
        ((0,1,0,6,3,1,4,0),(0,3,1,6,0,5,4,0),(5,1,3,4,6,1,4,0),
         (0,1,0,3,6,1,4,0),(0,5,3,1,6,3,4,0),(1,6,3,4,0,1,4,0)), 6),
    'vitoria': Score('O legado permanece', 60, MAJOR, 100, 4, 'orchestral',
        ('horn','violin','piano','choir','bass'), (0,2,4,7,6,5,4,2,3,5,1,0),
        ((0,3,5,4,0,2,4,0),(0,2,3,4,5,3,4,0),(5,3,1,4,0,5,4,0),
         (0,5,3,4,2,3,4,0),(0,3,4,5,1,3,4,0),(3,2,5,4,0,3,4,0)), 6, 4),
    'derrota': Score('Uma página na história', 50, MINOR, 78, 3, 'chamber',
        ('cello','oboe','piano','strings','bass'), (4,2,1,0,-2,0,3,2,1,4,-1,0),
        ((0,5,3,4,0,6,4,0),(0,2,5,3,6,2,4,0),(5,3,1,4,0,2,4,0),
         (0,6,5,4,3,2,4,0),(0,3,5,6,2,3,4,0),(5,3,2,4,0,6,4,0)), 6, 4),
}

# Ganhos de sete vozes: solista, contraponto, harmonia, baixo, arpejo,
# percussão grave e percussão alta. A ponte e o retorno mudam densidade.
ARRANGEMENTS = (
    (.72, .38, .72, .64, .42, .20, .12),
    (1.0, .66, .83, .93, .88, .72, .58),
    (.62, .88, 1.0, .58, .22, .10, .05),
    (.90, .58, .62, 1.0, 1.0, 1.0, .85),
    (1.05, .92, 1.0, 1.0, .90, 1.0, .86),
    (.72, .48, .84, .65, .56, .38, .22),
)
TEMPOS = (.89, 1.0, .79, 1.14, 1.04, .94)
RHYTHMS = (
    ((0, 1.72), (2, .80), (3, .85)),
    ((0, .80), (1, .40), (1.5, 1.28), (3, .83)),
    ((0, 2.30), (2.5, 1.30)),
    ((0, .40), (.5, .40), (1, .82), (2, .40), (2.5, .40), (3, .84)),
    ((0, 1.35), (1.5, .42), (2, .80), (3, .85)),
    ((0, 1.80), (2, 1.75)),
)


def degree(s, d):
    return s.tonic + 12*(d//7) + s.scale[d%7]


def wave(midi, dur, kind, rng):
    t = np.arange(max(2, int(SR*dur)), dtype=np.float32)/SR
    f = 440*2**((midi-69+rng.uniform(-.025,.025))/12)
    p = 2*np.pi*f*t
    vibrato = .12*np.sin(2*np.pi*5.2*t)*(1-np.exp(-3*t))
    if kind in ('ney','recorder','oboe','clarinet'):
        h = {'ney':(1,.29,.12,.06),'recorder':(1,.12,.16,.04),
             'oboe':(.88,.44,.30,.17),'clarinet':(1,.04,.35,.03)}[kind]
        y = sum(a*np.sin((i+1)*p+vibrato) for i,a in enumerate(h))
        noise = rng.normal(0,1,len(t)).astype(np.float32)
        y += .04*(noise-np.roll(noise,1))*(.4+.6*np.exp(-7*t))
        env = np.minimum(1,t/.055)*np.minimum(1,(dur-t)/.13)
    elif kind in ('lyre','lute','dulcimer','harpsichord','piano','mallet'):
        h, decay = {'lyre':((1,.28,.14,.08),3.8),'lute':((1,.40,.18,.09),4.6),
          'dulcimer':((.78,.45,.22,.13),3.4),'harpsichord':((.75,.43,.25,.12),4.6),
          'piano':((1,.35,.15,.06),2.3),'mallet':((1,.18,.07,.13),3.2)}[kind]
        y = sum(a*np.sin((i+1)*(1+.0006*i*i)*p)*np.exp(-i*2*t)
                for i,a in enumerate(h))
        y += .025*rng.normal(0,1,len(t))*np.exp(-80*t)
        env = np.minimum(1,t/.006)*np.exp(-decay*t/max(.25,dur))*np.minimum(1,(dur-t)/.055)
    elif kind in ('violin','fiddle','strings','cello','choir','drone'):
        h = {'violin':(.80,.33,.24,.13),'fiddle':(.72,.42,.25,.19),
             'strings':(1,.31,.12,.08),'cello':(1,.55,.22,.13),
             'choir':(1,.26,.20,.08),'drone':(1,.25,.08,.03)}[kind]
        y = sum(a*(.72*np.sin((i+1)*p+vibrato)+.28*np.sin((i+1)*p*1.003-vibrato))
                for i,a in enumerate(h))
        env = np.minimum(1,t/(.18 if kind in ('strings','choir','drone') else .07))*np.minimum(1,(dur-t)/.18)
    elif kind in ('horn','brass'):
        y = np.sin(p+(.75 if kind=='horn' else 1.35)*np.sin(p)*(.5+.5*np.minimum(1,t/.18))+vibrato)
        y += .30*np.sin(2*p)+.14*np.sin(3*p)
        env = np.minimum(1,t/.065)*np.minimum(1,(dur-t)/.16)
    elif kind in ('synthlead','synthpad','synthbass'):
        y = .72*np.sin(p+.6*np.sin(2*p))+ .22*np.sin(p*1.004)+.19*np.sin(2*p*.997)
        if kind=='synthbass': y += .32*np.sin(p/2)
        env = np.minimum(1,t/(.20 if kind=='synthpad' else .025))*np.minimum(1,(dur-t)/.13)
    else:
        y = np.sin(p)+.34*np.sin(2*p)+.12*np.sin(3*p)
        env = np.minimum(1,t/.035)*np.minimum(1,(dur-t)/.12)
    return (y*np.maximum(0,env)).astype(np.float32)/1.65


def drum(kind, rng):
    dur = .65 if kind in ('deep','roll','cymbal') else .3
    t = np.arange(int(SR*dur), dtype=np.float32)/SR
    n = rng.normal(0,1,len(t)).astype(np.float32)
    high = (n-np.roll(n,1))*.5
    if kind == 'deep':
        y = np.sin(2*np.pi*(68*t+3*(1-np.exp(-30*t))))*np.exp(-8*t)+.16*n*np.exp(-25*t)
    elif kind == 'frame':
        y = .7*np.sin(2*np.pi*(115*t+1.1*(1-np.exp(-25*t))))*np.exp(-14*t)+.26*n*np.exp(-24*t)
    elif kind == 'snare':
        y = .6*high*np.exp(-17*t)+.22*np.sin(2*np.pi*188*t)*np.exp(-17*t)
    elif kind == 'metal':
        y = (.43*np.sin(2*np.pi*822*t)+.24*np.sin(2*np.pi*1349*t)+.2*high)*np.exp(-14*t)
    elif kind == 'cymbal':
        y = .35*high*np.exp(-4*t)
    else:
        y = .3*high*np.exp(-43*t)
    return (y*np.minimum(1,t/.003)).astype(np.float32)


def add(track, sound, start, gain, pan):
    i = max(0, int(start*SR))
    n = min(len(sound),len(track)-i)
    if n>0:
        track[i:i+n,0] += sound[:n]*gain*math.sqrt((1-pan)/2)
        track[i:i+n,1] += sound[:n]*gain*math.sqrt((1+pan)/2)


def render(name, s):
    rng = np.random.default_rng(1000 + sum((i+1)*ord(c) for i,c in enumerate(name)))
    beats = [60/(s.bpm*TEMPOS[i]) for i in range(s.movements)]
    duration = sum(b*s.meter*s.bars for b in beats)
    track = np.zeros((int(duration*SR),2),np.float32)
    position = 0.
    lead, answer, pluck, pad, bass = s.instruments
    drum_cache = {k:[drum(k,rng) for _ in range(3)] for k in ('deep','frame','snare','metal','hat','cymbal')}

    def note(midi, start, length, inst, gain, pan):
        if gain > .001:
            add(track,wave(midi,max(.035,length),inst,rng),
                start+float(rng.uniform(0,.009)), gain*float(rng.uniform(.91,1.06)),pan)

    def hit(kind, start, gain, pan):
        add(track,drum_cache[kind][int(rng.integers(3))],start,gain,pan)

    for sec, beat in enumerate(beats):
        g = ARRANGEMENTS[sec if s.movements==6 else (0,1,4,5)[sec]]
        rhythm = RHYTHMS[sec if s.movements==6 else (0,1,4,5)[sec]]
        progression = s.phrases[sec if s.movements==6 else (0,1,4,5)[sec]]
        # Último acorde de cada movimento conduz ao seguinte; último fecha a peça.
        for bar in range(s.bars):
            root = progression[bar] if bar<s.bars-1 else (0 if sec==s.movements-1 else 4)
            chords = (root,root+2,root+4)
            t0=position+bar*s.meter*beat
            last=bar==s.bars-1
            # Harmonia com inversões; sustentação e baixo se movem independentemente.
            for k,d in enumerate(chords):
                midi=degree(s,d-7 if k==0 and bar%3==1 else d)
                note(midi,t0,s.meter*beat*.98,pad,.125*g[2],(-.52,0,.52)[k])
            pattern = (0,) if sec in (0,2) else ((0,1.5,2.5) if s.meter==3 else (0,1.5,2,3.25))
            if sec==3: pattern=tuple(range(s.meter))
            for k,b in enumerate(pattern):
                d=root-7 if k%2==0 else root-3
                note(degree(s,d),t0+b*beat,min(s.meter-b,1.8 if sec in (0,2) else .72)*beat,bass,.24*g[3],-.12)
            # Solista em frases de dois compassos: motivo, resposta, nova frase,
            # cadência. Alteramos ritmo, intervalo, registro e instrumento.
            events=[(b,d) for b,d in rhythm if b<s.meter]
            if bar%4==1 and sec not in (2,5):
                events=[(0,.70),(1,1.30),(2.5,.42)] if s.meter==3 else [(0,.75),(1,1.25),(2.5,.50),(3.25,.65)]
            if bar%4==3 or last: events=[(0,.85),(1,1.8)] if s.meter==3 else [(0,1.55),(2,1.8)]
            if sec==2: events=[(0,1.65),(2,.75)]
            for idx,(b,ln) in enumerate(events):
                offset=(bar*3+idx+(sec*2 if sec not in (0,5) else 0))%len(s.motif)
                d=s.motif[offset]
                if sec==2: d=4-s.motif[(bar+idx+2)%len(s.motif)]
                elif sec==3: d=s.motif[(bar*2+idx*2+3)%len(s.motif)]
                elif sec==4: d+=2
                if idx==0 or idx==len(events)-1:
                    options=[c+7*o for c in chords for o in (-1,0,1)]
                    d=min(options,key=lambda c:abs(c-d))
                if last and idx==len(events)-1: d=0 if sec==s.movements-1 else 4
                instrument=answer if sec==2 or (sec==5 and bar%4<2) else lead
                note(degree(s,d+7),t0+b*beat,min(ln,s.meter-b)*beat,instrument,.32*g[0],.21)
                if sec==4 and idx%2==0:
                    note(degree(s,d),t0+b*beat,min(ln,s.meter-b)*beat,answer,.13*g[1],-.37)
            # A segunda voz tem linha própria em suspensões, não duplica tudo.
            starts=(.75,2.25) if s.meter==3 else (1,2.75)
            for k,b in enumerate(starts):
                if sec==0 and bar%2==0: continue
                d=chords[(bar+k+1)%3]+(7 if sec==2 else 0)
                note(degree(s,d),t0+b*beat,min(s.meter-b,.95 if sec!=2 else 1.4)*beat,
                     lead if sec==2 else answer,.18*g[1],-.42)
            # Dedilhado sincopado e ostinato variável, com interrupções nas cadências.
            for idx in range(s.meter*2):
                if (sec in (0,2,5) and idx%3!=0) or (last and idx>=s.meter):continue
                seq=(0,2,1,2,0,1,2,1) if bar%2==0 else (2,1,0,1,2,0,1,2)
                d=chords[seq[idx%8]]+ (7 if sec in (3,4) and idx%3==0 else 0)
                note(degree(s,d),t0+idx*.5*beat,.42*beat,pluck,.18*g[4],-.36 if idx%2==0 else .36)
            if s.style in ('ancient','folk'):
                pulse=((0,1),(1.5,.62),(2,.82),(3.25,.42)) if s.meter==4 else ((0,1),(1,.55),(2.5,.7))
                high='frame'
            elif s.style=='chamber':
                pulse=((0,.60),(2,.42)); high='frame'
            elif s.style=='orchestral':
                pulse=((0,.9),(2,.7));high='cymbal'
            else:
                pulse=tuple((b,1 if b%2==0 else .65) for b in range(s.meter)); high='snare'
            for b,v in pulse:
                if b<s.meter:hit('deep',t0+b*beat,.28*v*g[5],-.16)
            for b in range(1,s.meter,2):
                hit(high,t0+b*beat,.17*g[6],.24)
            if sec in (1,3,4):
                for idx in range(s.meter*2):
                    if idx%2 or sec==3:
                        hit('metal' if s.style=='machine' else 'hat',t0+idx*.5*beat,.085*g[6],.52)
            if last and sec not in (2,s.movements-1):
                for b in np.arange(s.meter-1,s.meter,.25):
                    hit('frame' if s.style in ('folk','ancient','chamber') else 'snare',
                        t0+b*beat,.14*g[5]*(b-s.meter+2),-.25)
        position+=s.bars*s.meter*beat
    # Reverberação estéreo e dinâmica conjunta; mistura offline dos sete planos.
    dry=track.copy()
    for delay,gain,swap in ((.071,.14,True),(.149,.11,False),(.263,.095,True),(.419,.045,False)):
        i=int(delay*SR)
        track[i:]+=dry[:-i,::-1]*gain if swap else dry[:-i]*gain
    del dry
    fade=int(SR*.06);track[:fade]*=np.linspace(0,1,fade)[:,None]
    fade=int(SR*.35);track[-fade:]*=np.linspace(1,0,fade)[:,None]
    peak=max(.001,float(np.max(np.abs(track))))
    track=np.tanh(track*(1.35/peak))*.82
    pcm=(track*32767).astype('<i2')
    OUT.mkdir(exist_ok=True)
    dest=OUT/(name+'.ogg')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','s16le',
                    '-ar',str(SR),'-ac','2','-i','pipe:0','-c:a','libvorbis','-q:a','1',
                    '-metadata','title='+s.title, '-metadata','artist=TLC Software',
                    str(dest)],input=pcm.tobytes(),check=True)
    print(f'{name}: {duration:.1f}s | {dest.stat().st_size//1024} KiB',flush=True)


if __name__=='__main__':
    for name in sys.argv[1:] or SCORES:
        render(name,SCORES[name])
