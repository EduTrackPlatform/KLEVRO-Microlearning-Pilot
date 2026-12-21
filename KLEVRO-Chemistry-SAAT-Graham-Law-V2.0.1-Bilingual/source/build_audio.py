"""Build narration-en.mp3 and narration-ar.mp3 plus measured timelines (build time only; nothing runs in the student's browser).

Engines (both open-weight, run locally, no paid API):
  EN  Kokoro-82M (ONNX, voice af_heart)           via kokoro-onnx
  AR  Piper ar_JO-kareem-medium (VITS, ONNX)       via eSpeak-NG phonemes + onnxruntime
Usage: python3 -I build_audio.py OUTDIR [--only en|ar]
"""
import hashlib, json, re, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from narration import CUES, SCENES, TOTAL
from narration_ar import AR

MODELS = Path('/tmp/tts')
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
GAP = 0.22
SCENE_END = {s[0]: s[3] for s in SCENES}


CACHE = Path('/tmp/tts/cache'); CACHE.mkdir(exist_ok=True)
EN_SPEED, AR_LENGTH = 1.05, float(__import__('os').environ.get('AR_LS', '0.75'))

def cached(fn):
    def w(text, par=None):
        key = CACHE / (hashlib.md5((fn.__name__ + repr((EN_SPEED, AR_LENGTH, par)) + text).encode()).hexdigest() + '.npz')
        if key.exists():
            z = np.load(key); return z['a'], int(z['sr'])
        a, sr = fn(text, par); np.savez(key, a=a, sr=sr); return a, sr
    return w

def trim(x, sr, pad=.03, thr=.012):
    a = np.abs(x); idx = np.where(a > thr * max(1e-6, a.max()))[0]
    if not len(idx): return x
    return x[max(0, idx[0] - int(pad * sr)): idx[-1] + int(pad * sr)]


# ---------- English: Kokoro ----------
_k = None
def synth_en(text, par=None):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(str(MODELS / 'kokoro-v1.0.int8.onnx'), str(MODELS / 'voices-v1.0.bin'))
    s, sr = _k.create(text, voice='af_heart', speed=par or EN_SPEED, lang='en-us')
    return np.asarray(s, dtype=np.float32), sr


# ---------- Arabic: Piper kareem ----------
_p = None
def synth_ar(text, par=None):
    length_scale = par or AR_LENGTH
    global _p
    if _p is None:
        import onnxruntime as ort, espeakng_loader
        from phonemizer.backend import EspeakBackend
        import phonemizer.backend.espeak.wrapper as w
        w.EspeakWrapper.set_library(espeakng_loader.get_library_path()); w.EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
        d = MODELS / 'vits-piper-ar_JO-kareem-medium'
        cfg = json.load(open(d / 'ar_JO-kareem-medium.onnx.json'))
        _p = dict(sess=ort.InferenceSession(str(d / 'ar_JO-kareem-medium.onnx')), cfg=cfg,
                  be=EspeakBackend('ar', preserve_punctuation=True, with_stress=True), sr=cfg['audio']['sample_rate'])
    cfg = _p['cfg']; idm = cfg['phoneme_id_map']; inf = cfg['inference']
    parts = [q.strip() for q in re.split(r'(?<=[.؟!:])\s+', text.strip()) if q.strip()]
    out = []
    for part in parts:
        ph = unicodedata.normalize('NFD', _p['be'].phonemize([part])[0].strip())
        ids = list(idm['^'])
        for ch in ph:
            if ch in idm: ids += idm[ch] + idm['_']
        ids += idm['$']
        a = _p['sess'].run(None, dict(input=np.array([ids], dtype=np.int64), input_lengths=np.array([len(ids)], dtype=np.int64),
                                      scales=np.array([inf['noise_scale'], length_scale, inf['noise_w']], dtype=np.float32)))[0]
        a = trim(np.asarray(a, dtype=np.float32).reshape(-1), _p['sr'])
        out.append(a); out.append(np.zeros(int(_p['sr'] * (.1 if part.endswith(':') else .16)), np.float32))
    return np.concatenate(out[:-1]), _p['sr']


def build(lang):
    synth = cached(synth_en) if lang == 'en' else cached(synth_ar)
    cues_out, marks, mix, sr, prev_end = {}, {}, None, None, 0.0
    for c in CUES:
        a = AR[c['id']] if lang == 'ar' else c
        say, start = a['say'], a['start']
        par = a.get('speed' if lang == 'en' else 'ls')
        sp, sr = synth(say, par); sp = trim(sp, sr)
        if mix is None: mix = np.zeros(int(TOTAL * sr) + sr, np.float32)
        if start < prev_end + GAP:
            print(f'   (pushed {c["id"]}: {start:.2f} -> {prev_end + GAP:.2f})'); start = prev_end + GAP
        i0 = int(start * sr); mix[i0:i0 + len(sp)] += sp
        dur = len(sp) / sr; prev_end = start + dur
        cues_out[c['id']] = [round(start, 3), round(start + dur, 3)]
        marks[c['id']] = round(start, 3)
        for name, prefix in (a.get('marks') or c.get('marks') if lang == 'en' else a.get('marks', [])) or []:
            off = 0.0
            if prefix:
                pa, _ = synth(prefix, par); off = max(0.0, len(trim(pa, sr)) / sr - .06)
            marks[f"{c['id']}.{name}"] = round(start + off, 3)
        print(f"[{lang}] {c['id']:11s} {start:6.2f} -> {start + dur:6.2f}  ({dur:4.1f}s)", flush=True)
    peak = np.abs(mix).max(); mix = mix / peak * .9
    wav = OUT / f'mix-{lang}.wav'
    with wave.open(str(wav), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((mix[:int(TOTAL * sr)] * 32767).astype('<i2').tobytes())
    mp3 = OUT / f'narration-{lang}.mp3'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(wav), '-af',
                    f'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={TOTAL}', '-t', str(TOTAL), '-ac', '1',
                    '-codec:a', 'libmp3lame', '-b:a', '96k', str(mp3)], check=True)
    json.dump(dict(cues=cues_out, marks=marks), open(OUT / f'timeline-{lang}.json', 'w'), ensure_ascii=False, indent=1)
    # timing report
    ids = [c['id'] for c in CUES]
    for k, cid in enumerate(ids):
        s, e = cues_out[cid]; scene = cid.split('.')[0]
        nxt = cues_out[ids[k + 1]][0] if k + 1 < len(ids) else TOTAL
        flags = []
        if e > SCENE_END[scene] - .1: flags.append('PAST SCENE END')
        if e > nxt - .15: flags.append('TOO CLOSE TO NEXT')
        if flags: print(f'  !! [{lang}] {cid}: ends {e:.2f}, scene end {SCENE_END[scene]}, next {nxt:.2f}: {", ".join(flags)}')


for L in ([ONLY] if ONLY else ['en', 'ar']):
    build(L)
print('done')
