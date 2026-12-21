"""Assemble the V2.0.1 bilingual package: index.html, assets, captions, timestamped scripts.
Usage: python3 -I build_site.py AUDIO_BUILD_DIR REF_PACKAGE_DIR OUT_DIR"""
import json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from narration import CUES, SCENES, TOTAL, cap, mathml_lite
from narration_ar import AR

AUD, REF, OUT = map(Path, sys.argv[1:4]); HERE = Path(__file__).parent
if OUT.exists(): shutil.rmtree(OUT)
for d in ('assets/audio', 'assets/captions', 'assets/fonts', 'assets/img', 'docs', 'source'): (OUT / d).mkdir(parents=True)

TLS = {l: json.load(open(AUD / f'timeline-{l}.json')) for l in ('en', 'ar')}
AR_NAMES = {'s1': 'العنوان', 's2': 'اللغز', 's3': 'قانون غراهام', 's4': 'مثال محلول', 's5': 'خطأ شائع', 's6': 'دورك', 's7': 'الخاتمة'}
EN_NAMES = {'s1': 'Title', 's2': 'The puzzle', 's3': "Graham's law", 's4': 'Worked example', 's5': 'Common mistake', 's6': 'Your turn', 's7': 'Closing'}

cues = []
AR_CAP_FIX = {'s2.puzzle': 'إليكم هذا اللغز.', 's3.inv': 'فالمعدل يتناسب عكسيًا مع الجذر التربيعي للكتلة المولية.'}
for c in CUES:
    a = AR[c['id']]; arc = a.get('cap') or AR_CAP_FIX.get(c['id']) or c['ar']
    cues.append(dict(id=c['id'], scene=c['scene'], en=cap(c['en']), ar=cap(arc),
                     t={l: TLS[l]['cues'][c['id']] for l in TLS}))
timeline = dict(title="Understanding Graham's Law of Effusion",
                scenes=[dict(id=i, name=EN_NAMES[i], nameAr=AR_NAMES[i], t={'en': [s, e], 'ar': TLS['ar']['scenes'][i]}) for i, _, s, e in SCENES],
                cues=cues, marks={l: TLS[l]['marks'] for l in TLS},
                total={'en': TOTAL, 'ar': TLS['ar']['total']}, think={'en': [71.8, 76.8], 'ar': TLS['ar']['think']},
                lab={'en': {'A': dict(t0=5, t1=30, gate=15.4), 'B': dict(t0=65, t1=85, gate=77.0)}, 'ar': TLS['ar']['lab']})

# ---- index.html ----
html = (HERE / 'template.html').read_text()
head, sep, tail = html.partition('<script>')
head = re.sub(r'\{\{(.*?)\|\|(.*?)\}\}', lambda m: f'<span class="en">{m.group(1)}</span><span class="ar" lang="ar">{m.group(2)}</span>', head, flags=re.S)
head = re.sub(r'\[\[(.+?)\]\]', lambda m: f'<span class="m">{mathml_lite(m.group(1))}</span>', head)
tail = tail.replace('/*TIMELINE*/null', json.dumps(timeline, ensure_ascii=False)).replace('/*SIM*/', (HERE / 'sim.js').read_text().split("if (typeof module")[0])
(OUT / 'index.html').write_text(head + sep + tail)

# ---- assets ----
for f in (REF / 'assets/fonts').glob('*.woff2'): shutil.copy(f, OUT / 'assets/fonts' / f.name)
shutil.copy(REF / 'assets/img/logo.webp', OUT / 'assets/img/logo.webp')
for l in ('en', 'ar'): shutil.copy(AUD / f'narration-{l}.mp3', OUT / f'assets/audio/narration-{l}.mp3')


def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60); return f'{int(h):02d}:{int(m):02d}:{s:06.3f}'


def strip(h): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


# ---- WebVTT (each language is timed to its own narration track) + timestamped scripts ----
for l in ('en', 'ar'):
    lines = ['WEBVTT', '']; script = [f'KLEVRO | Understanding Graham\u2019s Law of Effusion | {"English" if l == "en" else "Arabic (Modern Standard)"} narration script', 'Timestamps are seconds into the lesson (measured from narration-%s.mp3).' % l, '']
    for k, c in enumerate(CUES):
        s, e = TLS[l]['cues'][c['id']]
        a = AR[c['id']]
        text = cap(c['en'], True) if l == 'en' else cap(a.get('cap') or AR_CAP_FIX.get(c['id']) or c['ar'], True)
        lines += [str(k + 1), f'{ts(s)} --> {ts(e)}', text, '']
        spoken = c['say'] if l == 'en' else a['say']
        script.append(f'[{s:6.2f} - {e:6.2f}] ({c["id"]})\n   spoken : {spoken}\n   caption: {text}')
    (OUT / f'assets/captions/{l}.vtt').write_text('\n'.join(lines), encoding='utf-8')
    (OUT / f'docs/narration-script-{l}.txt').write_text('\n'.join(script) + '\n', encoding='utf-8')

shutil.copy(HERE / 'README.template.md', OUT / 'README.md')
# ---- source for reproducibility (no model files) ----
for f in ('narration.py', 'narration_ar.py', 'build_audio.py', 'build_ar_el.py', 'build_site.py', 'sim.js', 'template.html'): shutil.copy(HERE / f, OUT / 'source' / f)
print('built', OUT, 'cues', len(cues))
for bad in ('skill' + 'hub', 'skill' + ' hub', 'skill' + '-hub'):
    for p in OUT.rglob('*'):
        if p.is_file() and p.suffix in ('.html', '.vtt', '.txt', '.py', '.js', '.md', '.json') and bad in p.read_text(errors='ignore').lower(): print('FOUND', bad, p)
