"""Assemble narration-ar.mp3 + timeline-ar.json from the ElevenLabs recording (no speed change, only silence trimming).
Usage: python3 -I build_ar_el.py SEGS_JSON SOURCE_MP3 OUTDIR"""
import json, sys, subprocess, numpy as np, soundfile as sf
from pathlib import Path
S = json.load(open(sys.argv[1])); SRC = sys.argv[2]; OUT = Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
CUES=[('s1.welcome','s1',0,1),('s2.puzzle','s2',2,2),('s2.q','s2',3,3),('s2.same','s2',4,6),('s3.eff','s3',7,8),('s3.temp','s3',9,10),('s3.law','s3',11,14),('s3.inv','s3',15,17),
('s4.ex','s4',18,22),('s4.set','s4',23,23),('s4.calc','s4',24,26),('s4.res','s4',27,28),('s5.think','s5',29,30),('s5.wrong','s5',31,32),('s5.sqrt','s5',33,33),
('s6.turn','s6',34,39),('s6.set','s6',40,41),('s6.ans','s6',42,43),('s7.close','s7',44,46)]
PADH, PADT, G_IN, G_CUE, G_SC, THINK, START, TAIL, SR = .03, .06, .14, .30, .50, 5.15, .30, 1.0, 44100
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',SRC,'-ac','1','-ar',str(SR),str(OUT/'src.wav')],check=True)
x,_ = sf.read(OUT/'src.wav'); x = x.astype(np.float32)
# placement
t = START; pos = {}; prev_end = None; prev_sc = None; think = None; cue_win = {}
for cid, sc, a, b in CUES:
    if prev_end is not None:
        t = think[1] + .15 if cid == 's6.set' else prev_end + (G_SC if sc != prev_sc else G_CUE)
    for i in range(a, b+1):
        if i > a: t += min(S[i][0] - S[i-1][1], G_IN)
        d = S[i][1] - S[i][0] + PADH + PADT; pos[i] = (t, d); t += d
    cue_win[cid] = (pos[a][0], pos[b][0] + pos[b][1]); prev_end = t; prev_sc = sc
    if cid == 's6.turn': think = (t + .12, t + .12 + THINK)
total = float(np.ceil((t + TAIL) * 10) / 10)
y = np.zeros(int(total * SR) + SR, np.float32)
for i, (ts, d) in pos.items():
    a = max(0, int((S[i][0] - PADH) * SR)); b = a + int(d * SR); seg = x[a:b].copy(); n = int(.008 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
    o = int(ts * SR); y[o:o+len(seg)] += seg
sf.write(OUT/'ar-mix.wav', y[:int(total*SR)], SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(OUT/'ar-mix.wav'),'-af',f'loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR},apad=whole_dur={total}','-t',str(total),'-ac','1','-c:a','libmp3lame','-b:a','96k',str(OUT/'narration-ar.mp3')],check=True)
P = lambda i, f=0.0: pos[i][0] + f * pos[i][1]
marks = {cid: cue_win[cid][0] for cid, *_ in CUES}
marks.update({'s2.q.he': P(3,.30), 's2.q.ch4': P(3,.74), 's2.same.temp': P(4), 's2.same.open': P(5), 's2.same.diff': P(6),
 's3.temp.fast': P(10), 's3.law.lhs': P(11), 's3.law.eq': P(12), 's3.law.rhs': P(12,.5),
 's4.ex.he': P(19), 's4.ex.ch4': P(21), 's4.set.lhs': P(23), 's4.set.rhs': P(23,.3), 's4.set.sub': P(23,.6), 's4.calc.four': P(25), 's4.calc.two': P(26),
 's5.wrong.invert': P(32), 's5.sqrt.ke': P(33,.5), 's6.turn.he': P(35), 's6.turn.o2': P(37), 's6.set.eight': P(41,.5), 's6.ans.fast': P(42)})
marks = {k: round(v, 3) for k, v in marks.items()}
scn = {}
for cid, sc, a, b in CUES: scn.setdefault(sc, cue_win[cid][0])
ids = ['s1','s2','s3','s4','s5','s6','s7']; starts = [0.0] + [round(scn[s] - G_SC/2 + .1, 2) for s in ids[1:]]
scenes = {s: [starts[k], starts[k+1] if k < 6 else total] for k, s in enumerate(ids)}
lab = {'A': dict(t0=scenes['s2'][0], t1=scenes['s4'][0], gate=round(marks['s3.eff'] + .3, 2)), 'B': dict(t0=scenes['s6'][0], t1=scenes['s7'][0], gate=round(marks['s6.set'], 2))}
json.dump(dict(cues={k: [round(a, 3), round(b, 3)] for k, (a, b) in cue_win.items()}, marks=marks, total=total, scenes=scenes, lab=lab, think=[round(think[0], 2), round(think[1], 2)]), open(OUT/'timeline-ar.json','w'), ensure_ascii=False, indent=1)
print('total', total, 'think', think, 'scenes', scenes)
