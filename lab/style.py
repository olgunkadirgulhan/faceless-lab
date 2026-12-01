"""Her video farklı görünsün (YouTube 'tekrarlayan/seri üretim' riskine karşı):
görünüm (renk+yazı tipi+arka plan+altyazı+giriş animasyonu), karakter(ler)+ses, Short formatı.
Her eksende en uzun süredir kullanılmayan seçilir → aynı gün iki Short hiçbir eksende aynı olmaz."""

LOOKS = {
    'neon': dict(vars='--bg:#0b0a1a;--card:rgba(26,23,48,.85);--ink:#fff;--mute:#a9a6c8;--pink:#ff3d81;--orange:#ff6a2b;--peach:#fdba74;--green:#4ade80;--capbg:rgba(11,10,26,.85);--capink:#fff',
                 font='Inter,"DejaVu Sans",sans-serif', bg='glow', cap='box', anim='up'),
    'paper': dict(vars='--bg:#f3ede2;--card:rgba(255,255,255,.92);--ink:#1f1a14;--mute:#6b6152;--pink:#c2410c;--orange:#b91c1c;--peach:#9a3412;--green:#15803d;--capbg:#1f1a14;--capink:#f3ede2',
                  font='"DejaVu Serif",Georgia,serif', bg='lines', cap='box', anim='left'),
    'terminal': dict(vars='--bg:#05110a;--card:rgba(10,32,18,.92);--ink:#d9ffe4;--mute:#7fb895;--pink:#a3e635;--orange:#22c55e;--peach:#86efac;--green:#a3e635;--capbg:rgba(0,0,0,.8);--capink:#a3e635',
                     font='"DejaVu Sans Mono",Menlo,monospace', bg='grid', cap='mono', anim='type'),
    'pop': dict(vars='--bg:#ffd60a;--card:#fff;--ink:#111;--mute:#3d3d3d;--pink:#ff006e;--orange:#3a86ff;--peach:#111;--green:#06a77d;--capbg:#111;--capink:#ffd60a',
                font='Inter,"DejaVu Sans",sans-serif', bg='dots', cap='tilt', anim='scale'),
    'blueprint': dict(vars='--bg:#0b2a4a;--card:rgba(11,42,74,.9);--ink:#fff;--mute:#9cc3e6;--pink:#facc15;--orange:#38bdf8;--peach:#facc15;--green:#facc15;--capbg:transparent;--capink:#fff',
                      font='"DejaVu Sans Condensed","DejaVu Sans",sans-serif', bg='grid', cap='outline', anim='left'),
    'sunset': dict(vars='--bg:#1a0b2e;--card:rgba(45,20,70,.85);--ink:#fff7ed;--mute:#e9c7f5;--pink:#f43f5e;--orange:#f97316;--peach:#fde047;--green:#fde047;--capbg:rgba(26,11,46,.75);--capink:#fde047',
                   font='Lato,"DejaVu Sans",sans-serif', bg='stripes', cap='underline', anim='blur'),
}

# Karakterler: basit SVG, ağız (.mouth) konuşurken açılıp kapanır. Kokoro sesleri.
CAST = {
    'bolt': dict(name='Bolt', desc='an upbeat little robot who loves checklists', voice='am_puck', lang='en-us', c1='#60a5fa', c2='#1e3a8a'),
    'juno': dict(name='Juno', desc='a sharp, curious fennec fox (our mascot) who asks the viewer questions', voice='af_heart', lang='en-us', c1='#fb923c', c2='#7c2d12'),
    'hoot': dict(name='Professor Hoot', desc='a calm, nerdy owl who explains the why with numbers', voice='bm_george', lang='en-gb', c1='#a78bfa', c2='#3b0764'),
    'pip': dict(name='Pip', desc='an excitable blob creature who tries things and makes beginner mistakes', voice='am_adam', lang='en-us', c1='#34d399', c2='#064e3b'),
    'nova': dict(name='Nova', desc='a confident creator-coach star character, short and direct', voice='bf_emma', lang='en-gb', c1='#f472b6', c2='#831843'),
    'max': dict(name='Max', desc='a laid-back cat who is skeptical and tests every claim', voice='am_michael', lang='en-us', c1='#fbbf24', c2='#78350f'),
}

SHORT_FORMATS = {
    'myth_fact': (1, "MYTH vs FACT: 2-3 common beliefs about this topic, each stated as 'Myth:' then busted with 'Fact:' (use compare or bullets scenes)."),
    'mistakes': (1, "3 MISTAKES: count down three beginner mistakes, the fix for each (step scenes with n=3,2,1)."),
    'quiz': (1, "QUIZ: ask the viewer a question in the first scene ('Can you guess...?'), give 2-3 options, pause line, then reveal + explain."),
    'before_after': (1, "BEFORE / AFTER: show a weak version of something (hook, title, script line) then the improved version, explain why (compare scenes)."),
    'dialogue': (2, "DIALOGUE: the two characters talk. Character a asks/doubts, character b answers. Alternate 'who' every scene. Natural, short lines, no names spoken every line."),
    'story': (1, "MINI STORY: the character tells a short story of trying one thing as a beginner (clearly a fictional character, no fake stats), what went wrong, the lesson."),
    'checklist': (1, "CHECKLIST: a fast 'before you post' checklist the viewer can screenshot (bullets scenes), one tip per item."),
    'hot_take': (2, "HOT TAKE: character a states a popular opinion, character b pushes back with reasons, they end on a balanced verdict. Alternate 'who'."),
}


def _lru(options, used):
    """options sırasıyla; hiç kullanılmayan ya da en eski kullanılan."""
    last = {}
    for k, v in enumerate(used):
        last[v] = k
    return min(options, key=lambda o: (last.get(o, -1), list(options).index(o)))


def pick(kind, history):
    looks = [h.get('look') for h in history if h.get('look')]
    casts = [c for h in history for c in (h.get('cast') or [])]
    fmts = [h.get('format') for h in history if h.get('format')]
    look = _lru(LOOKS, looks)
    fmt = _lru(SHORT_FORMATS, fmts) if kind == 'short' else 'long'
    n = SHORT_FORMATS[fmt][0] if kind == 'short' else 1
    cast = []
    for _ in range(n):
        c = _lru([x for x in CAST if x not in cast], casts + cast)
        cast.append(c)
    return {'look': look, 'format': fmt, 'cast': cast}


def avatar_svg(key):
    c = CAST[key]
    c1, c2 = c['c1'], c['c2']
    eyes = (f'<circle cx="78" cy="96" r="13" fill="#fff"/><circle cx="122" cy="96" r="13" fill="#fff"/>'
            f'<circle cx="80" cy="98" r="6" fill="{c2}"/><circle cx="124" cy="98" r="6" fill="{c2}"/>')
    mouth = f'<ellipse class="mouth" cx="100" cy="132" rx="16" ry="7" fill="{c2}"/>'
    head = {
        'bolt': f'<line x1="100" y1="20" x2="100" y2="46" stroke="{c2}" stroke-width="6"/><circle cx="100" cy="18" r="9" fill="#f43f5e"/>'
                f'<rect x="38" y="46" width="124" height="110" rx="26" fill="{c1}" stroke="{c2}" stroke-width="6"/>',
        'juno': f'<path d="M48 90 L36 14 L92 60 Z" fill="{c1}" stroke="{c2}" stroke-width="6"/><path d="M152 90 L164 14 L108 60 Z" fill="{c1}" stroke="{c2}" stroke-width="6"/>'
                f'<ellipse cx="100" cy="108" rx="64" ry="56" fill="{c1}" stroke="{c2}" stroke-width="6"/><ellipse cx="100" cy="128" rx="34" ry="26" fill="#fff7ed"/>',
        'hoot': f'<path d="M50 60 L60 30 L80 52 Z M150 60 L140 30 L120 52 Z" fill="{c2}"/><circle cx="100" cy="104" r="64" fill="{c1}" stroke="{c2}" stroke-width="6"/>'
                f'<circle cx="78" cy="96" r="20" fill="none" stroke="{c2}" stroke-width="5"/><circle cx="122" cy="96" r="20" fill="none" stroke="{c2}" stroke-width="5"/>'
                f'<line x1="98" y1="96" x2="102" y2="96" stroke="{c2}" stroke-width="5"/>',
        'pip': f'<path d="M100 36 C160 36 170 90 166 128 C162 160 136 168 100 168 C64 168 38 160 34 128 C30 90 40 36 100 36 Z" fill="{c1}" stroke="{c2}" stroke-width="6"/>',
        'nova': f'<path d="M100 22 L120 70 L172 74 L132 106 L146 158 L100 130 L54 158 L68 106 L28 74 L80 70 Z" fill="{c1}" stroke="{c2}" stroke-width="6" stroke-linejoin="round"/>',
        'max': f'<path d="M44 80 L50 26 L88 54 Z M156 80 L150 26 L112 54 Z" fill="{c1}" stroke="{c2}" stroke-width="6"/>'
               f'<ellipse cx="100" cy="106" rx="66" ry="58" fill="{c1}" stroke="{c2}" stroke-width="6"/>'
               f'<path d="M40 118 L8 112 M40 128 L8 134 M160 118 L192 112 M160 128 L192 134" stroke="{c2}" stroke-width="4"/>',
    }[key]
    if key == 'nova':
        eyes = eyes.replace('cy="96"', 'cy="100"').replace('cy="98"', 'cy="102"')
    return f'<svg viewBox="0 0 200 180" width="100%" height="100%">{head}{eyes}{mouth}</svg>'


BG_CSS = {
    'glow': '',
    'lines': '#root{background-image:repeating-linear-gradient(0deg,rgba(0,0,0,.05) 0 2px,transparent 2px 64px)}',
    'grid': '#root{background-image:linear-gradient(rgba(255,255,255,.06) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.06) 2px,transparent 2px);background-size:80px 80px}',
    'dots': '#root{background-image:radial-gradient(rgba(0,0,0,.14) 4px,transparent 5px);background-size:48px 48px}',
    'stripes': '#root{background-image:linear-gradient(180deg,#1a0b2e 0%,#4a1942 55%,#c2410c 130%)}',
}
CAP_CSS = {
    'box': '',
    'mono': '.cap span{border-radius:0;border-left:8px solid var(--green)}',
    'tilt': '.cap span{transform:rotate(-2deg);border-radius:6px;box-shadow:8px 8px 0 var(--pink)}',
    'outline': '.cap span{-webkit-text-stroke:3px #000;paint-order:stroke fill;font-weight:900}',
    'underline': '.cap span{border-radius:0;border-bottom:6px solid var(--orange)}',
}
# GSAP giriş animasyonu (from durumu)
ANIM = {
    'up': '{ y: 40, opacity: 0 }',
    'left': '{ x: -70, opacity: 0 }',
    'scale': '{ scale: .7, opacity: 0 }',
    'blur': '{ opacity: 0, filter: "blur(14px)" }',
    'type': '{ opacity: 0, x: 18 }',
}
