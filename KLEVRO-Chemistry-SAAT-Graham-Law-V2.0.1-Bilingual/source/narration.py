"""KLEVRO lesson script: Understanding Graham's Law of Effusion (SAAT Chemistry, Grade 12).

Each cue = one narrated phrase.
  start : target start (seconds) inside the 90 s lesson; build_audio.py measures the real duration.
  say   : exact text sent to the TTS engine (spelled for pronunciation).
  marks : [(name, spoken-prefix)] -> visual sync points inside the phrase, measured from the audio.
  en/ar : caption markup. Math is written between double square brackets and converted by mathml_lite():
          *x* italic variable | _{..} subscript | ^{..} superscript | sqrt{..} radical | ~= approx | prop proportional-to
"""
import re

SCENES = [
    ("s1", "Title", 0, 5),
    ("s2", "The puzzle", 5, 15),
    ("s3", "Graham's law", 15, 30),
    ("s4", "Worked example", 30, 50),
    ("s5", "Common mistake", 50, 65),
    ("s6", "Your turn", 65, 85),
    ("s7", "Closing", 85, 90),
]
TOTAL = 90

SQ = ('<svg class="rs" viewBox="0 0 20 40" preserveAspectRatio="none" aria-hidden="true">'
      '<path vector-effect="non-scaling-stroke" d="M1 23 L5 20.5 L10.5 38 L19 1.5"/></svg>')
APPROX = ('<svg class="approx" viewBox="0 0 40 28" aria-hidden="true"><path d="M3 10c5-7 10-7 17-3s12 4 17-3M3 21c5-7 10-7 17-3s12 4 17-3" '
          'fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/></svg>')
PROP = ('<svg class="prop" viewBox="0 0 40 28" aria-hidden="true"><path d="M36 4C22 4 18 14 12 20C8 24 3 22 3 14C3 6 8 4 12 8C18 14 22 24 36 24" '
        'fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/></svg>')


def _find_close(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '{': d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0: return j
    raise ValueError('unbalanced braces: ' + s)


def mathml_lite(s, text=False):
    """Convert the caption math DSL to HTML (text=False) or to plain Unicode for WebVTT (text=True)."""
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if s.startswith('frac{', i):
            j = _find_close(s, i + 4); k = _find_close(s, j + 1)
            num, den = mathml_lite(s[i + 5:j], text), mathml_lite(s[j + 2:k], text)
            out.append(f'({num}/{den})' if text else f'<span class="frac"><span>{num}</span><span>{den}</span></span>'); i = k + 1
        elif s.startswith('sqrt{', i):
            j = _find_close(s, i + 4); inner = mathml_lite(s[i + 5:j], text)
            out.append('\u221a(' + inner + ')' if text else f'<span class="rad">{SQ}<span class="rb">{inner}</span></span>'); i = j + 1
        elif s.startswith('_{', i):
            j = _find_close(s, i + 1); inner = mathml_lite(s[i + 2:j], text)
            out.append(inner if text else f'<sub>{inner}</sub>'); i = j + 1
        elif s.startswith('^{', i):
            j = _find_close(s, i + 1); inner = mathml_lite(s[i + 2:j], text)
            out.append(inner if text else f'<sup>{inner}</sup>'); i = j + 1
        elif s.startswith('~=', i):
            out.append('\u2248' if text else APPROX); i += 2
        elif s.startswith('~p', i):
            out.append('\u221d' if text else PROP); i += 2
        elif c == '*':
            j = s.index('*', i + 1); inner = s[i + 1:j]
            out.append(inner if text else f'<i>{inner}</i>'); i = j + 1
        else:
            out.append(c); i += 1
    return ''.join(out)


def M(expr, text=False):
    return mathml_lite(expr, text) if text else f'<bdi dir="ltr" class="mx">{mathml_lite(expr)}</bdi>'


def cap(s, text=False):
    """Replace [[math]] groups. text=True gives the plain-text form used in the .vtt files."""
    return re.sub(r'\[\[(.+?)\]\]', lambda m: M(m.group(1), text), s)


CUES = [
    dict(id="s1.welcome", scene="s1", start=0.6,
         say="Welcome to Klevro. Understanding Graham's law of effusion.",
         en="Welcome to <bdi dir=\"ltr\" class=\"mx\">KLEVRO</bdi>. Understanding Graham\u2019s Law of Effusion.",
         ar="مرحبًا بكم في <bdi dir=\"ltr\" class=\"mx\">KLEVRO</bdi>. فهم قانون غراهام للتدفق."),

    dict(id="s2.puzzle", scene="s2", start=5.4, say="Here is a puzzle.",
         en="Here is a puzzle.", ar="إليكم لغزًا."),
    dict(id="s2.q", scene="s2", start=6.8, say="Why does helium effuse faster than methane?",
         marks=[("he", "Why does"), ("ch4", "Why does helium effuse faster than")],
         en="Why does helium effuse faster than methane?",
         ar="لماذا يتدفق الهيليوم أسرع من الميثان؟"),
    dict(id="s2.same", scene="s2", start=10.4, say="Same temperature. Same tiny opening. So what is different?",
         marks=[("temp", ""), ("open", "Same temperature."), ("diff", "Same temperature. Same tiny opening.")],
         en="Same temperature. Same tiny opening. So what is different?",
         ar="درجة الحرارة نفسها. الفتحة الدقيقة نفسها. فما الذي يختلف؟"),

    dict(id="s3.eff", speed=1.1, scene="s3", start=15.2, say="Effusion is gas escaping through a tiny opening.",
         en="Effusion is gas escaping through a tiny opening.",
         ar="التدفق هو تسرّب الغاز عبر فتحة دقيقة."),
    dict(id="s3.temp", speed=1.1, scene="s3", start=18.05, say="At the same temperature, lighter molecules move faster.",
         marks=[("fast", "At the same temperature, lighter molecules move")],
         en="At the same temperature, lighter molecules move faster.",
         ar="عند درجة الحرارة نفسها، تتحرك الجزيئات الأخف بسرعة أكبر."),
    dict(id="s3.law", speed=1.1, scene="s3", start=21.3,
         say="Graham's law: R A over R B equals the square root of M B over M A.",
         marks=[("lhs", "Graham's law:"), ("eq", "Graham's law: R A over R B"),
                ("rhs", "Graham's law: R A over R B equals")],
         en="Graham\u2019s law: [[*r*_{*A*} / *r*_{*B*} = sqrt{*M*_{*B*} / *M*_{*A*}}]]",
         ar="قانون غراهام: [[*r*_{*A*} / *r*_{*B*} = sqrt{*M*_{*B*} / *M*_{*A*}}]]"),
    dict(id="s3.inv", speed=1.1, scene="s3", start=26.1, say="Rate is inversely proportional to the square root of molar mass.",
         en="Rate is inversely proportional to the square root of molar mass.",
         ar="يتناسب معدل التدفق عكسيًا مع الجذر التربيعي للكتلة المولية."),

    dict(id="s4.ex", scene="s4", start=30.4,
         say="Example: helium is 4 grams per mole. Methane is 16 grams per mole.",
         marks=[("he", "Example:"), ("ch4", "Example: helium is 4 grams per mole.")],
         en="Example: helium is [[4 g/mol]]. Methane is [[16 g/mol]].",
         ar="مثال: الكتلة المولية للهيليوم [[4 g/mol]]، وللميثان [[16 g/mol]]."),
    dict(id="s4.set", scene="s4", start=35.1,
         say="Set up the ratio: R helium over R methane equals the square root of 16 over 4.",
         marks=[("lhs", "Set up the ratio:"), ("rhs", "Set up the ratio: R helium over R methane equals"),
                ("sub", "Set up the ratio: R helium over R methane equals the square root of")],
         en="Set up the ratio: [[*r*_{He} / *r*_{CH_{4}} = sqrt{16 / 4}]]",
         ar="نكتب النسبة: [[*r*_{He} / *r*_{CH_{4}} = sqrt{16 / 4}]]"),
    dict(id="s4.calc", scene="s4", start=40.8,
         say="Sixteen over four is four, and the square root of four is two.",
         marks=[("four", "Sixteen over four is four,"),
                ("two", "Sixteen over four is four, and the square root of four is")],
         en="[[16 / 4 = 4]], and [[sqrt{4} = 2]].",
         ar="[[16 / 4 = 4]]، والجذر التربيعي للعدد [[4]] هو [[2]]."),
    dict(id="s4.res", scene="s4", start=44.3, say="So helium effuses at twice the rate of methane.",
         en="So helium effuses at twice the rate of methane.",
         ar="إذن يتدفق الهيليوم بمعدل يساوي ضعف معدل الميثان."),

    dict(id="s5.think", scene="s5", start=50.4,
         say="A common mistake: treating the rate as directly proportional to molar mass.",
         en="A common mistake: treating the rate as directly proportional to molar mass.",
         ar="خطأ شائع: اعتبار المعدل يتناسب طرديًا مع الكتلة المولية."),
    dict(id="s5.wrong", scene="s5", start=54.9,
         say="That is wrong. Lighter gases are faster, so the ratio must be inverted,",
         marks=[("invert", "That is wrong. Lighter gases are faster, so the ratio must be")],
         en="That is wrong. Lighter gases are faster, so the ratio must be inverted,",
         ar="وهذا خطأ. الغازات الأخف أسرع، لذا يجب قلب النسبة،"),
    dict(id="s5.sqrt", scene="s5", start=59.4,
         say="and square-rooted, since kinetic energy depends on speed squared.",
         marks=[("ke", "and square-rooted, since")],
         en="and square-rooted, since kinetic energy depends on speed squared.",
         ar="وأخذ الجذر التربيعي، لأن الطاقة الحركية تعتمد على مربع السرعة."),

    dict(id="s6.turn", scene="s6", start=65.3,
         say="Your turn. Compare helium, 4 grams per mole, with oxygen, 32. How much faster is helium?",
         marks=[("he", "Your turn. Compare"), ("o2", "Your turn. Compare helium, 4 grams per mole, with")],
         en="Your turn. Compare helium ([[4 g/mol]]) with oxygen ([[32 g/mol]]). How much faster is helium?",
         ar="حان دورك. قارن بين الهيليوم ([[4 g/mol]]) والأكسجين ([[32 g/mol]]). كم مرة يتدفق الهيليوم أسرع؟"),
    dict(id="s6.set", scene="s6", start=77.0,
         say="The square root of 32 over 4 is the square root of 8,",
         marks=[("eight", "The square root of 32 over 4 is")],
         en="[[sqrt{32 / 4} = sqrt{8}]],",
         ar="[[sqrt{32 / 4} = sqrt{8}]]،"),
    dict(id="s6.ans", scene="s6", start=80.4, say="which is about 2.83. So helium is 2.83 times faster.",
         marks=[("fast", "which is about 2.83. So")],
         en="which is about [[2.83]]. So helium is [[2.83]] times faster.",
         ar="أي ما يقارب [[2.83]]. إذن يتدفق الهيليوم أسرع بـ [[2.83]] مرة."),

    dict(id="s7.close", scene="s7", start=85.4, say="Keep learning. Keep growing.",
         en="Keep Learning. Keep Growing.", ar="واصل التعلّم. واصل النموّ."),
]
