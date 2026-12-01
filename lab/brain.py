"""Faceless Lab senaryo beyni (2026-11-30).

Sütunlar (kullanıcı onaylı içerik planı, tekrar yok): tutorial · teardown · money · compare (+ experiments elle).
Trend: YouTube arama önerileri (konuya özel tohumlar). Gemini yazar, ikinci geçiş dürüstlük denetimi yapar.
Kural: uydurma istatistik/deney/kişi/kanal adı YOK; Fennec Studio için sadece FACTS'teki özellikler.
"""
import json
import os
import re
import time

import requests

MODELS = ('gemini-flash-latest', 'gemini-3.5-flash', 'gemini-flash-lite-latest')

FACTS = """FENNEC STUDIO (our product, fennecvideo.com) — ONLY these facts may be claimed:
- Type one sentence / idea → Studio writes the script, voice-over, visuals, word-by-word captions and the edit.
- The script is editable before rendering.
- Length 15 seconds to 5 minutes; vertical (Shorts/TikTok/Reels) or horizontal (YouTube).
- 10 languages (UI, script, voice, captions).
- Natural AI voices, or record your own voice once and narrate in it.
- Formats/templates: your own story with consistent characters, talking selfie (your photo talks, lips move),
  two-person chat (two characters talk), talking cartoon skits (characters walk, talk, react), Who would win?,
  Cat vs Dog, Then vs Now, The real cost, How long would it take?, Bigger than you think, Character chat,
  If you lived back then, Funny skit, Top 5 countdown, Can you guess? quiz.
- Upload your own photos and clips per scene.
- Video is assembled on your own phone/computer; download and share.
- Free trial: 3 short (7 s) videos with a watermark. Paid plans are billed in minutes per month
  (Starter, Pro, Agency) — tell viewers to check current prices on the site, never state a price.
- Built by the team that runs its own animated Shorts channels (do not invent their names or numbers)."""

SHOTS = {
    'hero': 'shots/scroll-000.png',      # "Write your idea, your video is ready" ana ekran
    'features': 'shots/scroll-022.png',  # "What can you make?" özellik kartları
    'templates': 'shots/scroll-045.png',  # "What kind of video?" şablon galerisi
    'templates2': 'shots/scroll-067.png',  # şablonların devamı + fiyatlandırma başı
    'pricing': 'shots/scroll-090.png',   # Starter/Pro/Agency
    'faq': 'shots/scroll-100.png',       # SSS
}
CLIPS = {'vertical_sample': 'fennec-10-stil.mp4', 'horizontal_sample': 'fennec-yatay-ornek.mp4'}

PILLARS = {
    'tutorial': ("Step-by-step tutorial: make ONE specific faceless video format with Fennec Studio from idea to upload "
                 "(pick a different template/feature each time). Include hook writing, the exact settings, and how to "
                 "post it (title, thumbnail, first comment). Use 'screen' scenes with the right screenshot."),
    'teardown': ("Viral teardown: explain WHY a type of faceless Short/video format works (hook in the first second, "
                 "loop, curiosity gap, pacing, captions, payoff), using general patterns — never name or quote a real "
                 "channel or creator, never invent view counts. End: how to make your own version (one Fennec scene)."),
    'money': ("Money/niche breakdown: how YouTube pays faceless channels (YPP requirements, RPM vs CPM, Shorts vs long-form, "
              "why US/finance/tech audiences pay more, what kills monetization: reused/inauthentic content). Give RPM only "
              "as wide commonly-reported ranges and say they vary. No income promises."),
    'compare': ("Honest comparison of two METHODS a faceless creator can choose (e.g. Shorts vs long-form, AI voice vs own "
                "voice, stock footage vs animation, daily vs weekly uploads, one niche vs many). Pros/cons both sides, "
                "a clear recommendation. Do not compare named competitor products."),
}
LONG_ROTATION = ['tutorial', 'teardown', 'money', 'tutorial', 'compare']
SEEDS = ['faceless youtube channel', 'ai animation', 'youtube automation', 'how to make youtube shorts',
         'faceless channel ideas', 'ai video', 'youtube rpm', 'viral shorts']

POLICY = ("Rules: honest, practical, no hype or get-rich-quick claims, no invented statistics, experiments, testimonials, "
          "people, channels or quotes. If unsure, say 'it depends' and why. Policy-safe for YouTube (no misleading "
          "titles, no clickbait lies). English (US), simple spoken words, short sentences.")

SCENE_DOC = """Scene types (JSON objects, field "t"):
- {"t":"title","kicker":"2-3 words","h":"headline ≤7 words","sub":"≤12 words","vo":"..."}
- {"t":"bullets","h":"≤6 words","items":["≤6 words", ... 2-4 items],"vo":"..."}
- {"t":"stat","big":"short number or symbol like 3s or 40%","label":"≤6 words","note":"≤12 words","vo":"..."}
- {"t":"step","n":1,"h":"≤6 words","sub":"≤12 words","vo":"..."}
- {"t":"screen","h":"≤6 words","sub":"≤12 words","shot":"one of SHOT_KEYS","vo":"..."}
- {"t":"clip","h":"≤6 words","sub":"≤12 words","clip":"vertical_sample|horizontal_sample","vo":"..."}
- {"t":"compare","h":"≤6 words","left":"label","right":"label","l":["≤5 words",...],"r":["≤5 words",...],"vo":"..."}
- {"t":"cta","h":"≤6 words","sub":"≤10 words","vo":"..."}
"vo" is the narration for that scene: 1-3 sentences, 12-45 words. On-screen text must NOT repeat vo word-for-word."""


def _post(prompt, temp=0.9):
    keys = [k for k in (os.environ.get('GEMINI_API_KEY'), os.environ.get('GEMINI_API_KEY_2')) if k]
    last = None
    for model in MODELS:
        for key in keys:
            try:
                r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                  params={'key': key}, timeout=180, json={
                                      'contents': [{'parts': [{'text': prompt}]}],
                                      'generationConfig': {'temperature': temp, 'responseMimeType': 'application/json'}})
                if r.status_code == 200:
                    txt = r.json()['candidates'][0]['content']['parts'][0]['text']
                    return json.loads(re.sub(r'^```(json)?|```$', '', txt.strip()))
                last = f'{model} {r.status_code} {r.text[:200]}'
            except Exception as e:  # noqa: BLE001
                last = f'{model} {e}'
            time.sleep(4)
    raise RuntimeError(f'Gemini failed: {last}')


def trends():
    out = []
    for q in SEEDS:
        try:
            r = requests.get('https://suggestqueries.google.com/complete/search',
                             params={'client': 'firefox', 'ds': 'yt', 'hl': 'en', 'q': q}, timeout=10)
            out += r.json()[1][:8]
        except Exception:  # noqa: BLE001
            pass
    return list(dict.fromkeys(out))[:60]


def pick_pillar(kind, history):
    if kind == 'short':
        return ['tutorial', 'teardown', 'money', 'compare'][sum(1 for h in history if h.get('kind') == 'short') % 4]
    return LONG_ROTATION[sum(1 for h in history if h.get('kind') == 'long') % len(LONG_ROTATION)]


def write(kind, history, pillar=None, st=None):
    from lab import style as S
    pillar = pillar or pick_pillar(kind, history)
    st = st or S.pick(kind, history)
    cast = st.get('cast') or []
    who = ' '.join(f'Character {"ab"[k]} = {S.CAST[c]["name"]}, {S.CAST[c]["desc"]}.' for k, c in enumerate(cast))
    fmt = (f"FORMAT for this Short (must follow, makes it look different from our other Shorts): {S.SHORT_FORMATS[st['format']][1]}" if kind == 'short' else '')
    host = (f"On-screen cartoon host(s) narrate in first person, in their own personality (clearly fictional cartoon characters; never claim real-life experiences, earnings or results). {who} "
            'Give every scene a field "who": "a" or "b" (the speaker).')
    used = [h['title'] for h in history][-80:]
    if kind == 'long':
        shape = ("LONG-FORM horizontal video, 6-9 minutes: 32-45 scenes. Structure: hook (title + clip or stat, promise "
                 "what they get), short why-it-matters, the main body as clear numbered sections (use step/bullets/"
                 "screen/compare/stat), one mid-video recap, 1 cta near the end (soft: try it free at fennecvideo.com), "
                 "final title scene with a question for the comments.")
    else:
        shape = ("YouTube SHORT vertical, 35-55 seconds: 6-9 scenes. First scene = strongest hook (stat or title) in "
                 "under 2 seconds of speech. One idea only, fast payoff, last scene a cta whose vo says the link is in our channel profile (fennecvideo.com).")
    prompt = f"""You write videos for the YouTube channel "Faceless Lab" (build & grow a faceless YouTube channel).
Audience: US/UK beginners who want to start a faceless or AI-animated channel. Pillar for this video: {pillar}.
{PILLARS[pillar]}
{shape}
{fmt}
{host}
{POLICY}
{FACTS}
SHOT_KEYS: {list(SHOTS)} (hero=homepage idea box, features=what you can make, templates=format gallery,
templates2=more formats, pricing=plans page, faq=questions).
{SCENE_DOC}
Current YouTube search suggestions in this niche (use one ONLY if it fits honestly, to pick a searched topic):
{json.dumps(trends())}
Already made — the topic and angle MUST be clearly different from all of these: {json.dumps(used)}
Return JSON: {{"topic":"...","title":"YouTube title ≤70 chars, honest, searchable","thumb":"2-4 word thumbnail text",
"thumb_kicker":"1-2 words","thumb_shot":"one SHOT_KEY or empty","description":"3-5 sentences + 3 hashtags",
"tags":["8-12 tags"],"first_comment":"a question to viewers","scenes":[...]}}"""
    s = _obj(_post(prompt))
    s = review(s)
    s['pillar'], s['kind'], s['style'] = pillar, kind, st
    for x in s.get('scenes', []):
        if isinstance(x, dict) and x.get('who') not in ('a', 'b'):
            x['who'] = 'a'
    validate(s)
    return s


def _obj(x):
    while isinstance(x, list) and x:
        x = x[0]
    if not isinstance(x, dict):
        raise RuntimeError(f'Gemini returned non-object: {str(x)[:120]}')
    return x


def review(s):
    prompt = f"""Fact-check and fix this video script JSON for honesty. {POLICY}
{FACTS}
Remove or rewrite: any invented number presented as fact (keep only widely known ranges, phrased as ranges that vary),
any named real channel/creator/person, any Fennec Studio claim not in the facts, any stated price, any income promise,
any misleading title. Keep the same JSON shape and scene count roughly. Return the corrected JSON only.
{json.dumps(s, ensure_ascii=False)}"""
    try:
        r = _post(prompt, temp=0.2)
        r = r[0] if isinstance(r, list) and r and isinstance(r[0], dict) else r
        return r if isinstance(r, dict) and r.get('scenes') else s
    except Exception as e:  # noqa: BLE001
        print('review skipped:', e)
        return s


def validate(s):
    sc = [x for x in s.get('scenes', []) if isinstance(x, dict) and x.get('vo') and x.get('t')]
    for x in sc:
        if x['t'] == 'screen' and x.get('shot') not in SHOTS:
            x['shot'] = 'hero'
        if x['t'] == 'clip' and x.get('clip') not in CLIPS:
            x['clip'] = 'vertical_sample'
        for k in ('items', 'l', 'r'):
            if k in x:
                x[k] = [str(i) for i in x[k]][:4]
    lo = 25 if s['kind'] == 'long' else 5
    if len(sc) < lo:
        raise RuntimeError(f'too few scenes: {len(sc)}')
    s['scenes'] = sc
    if s.get('thumb_shot') not in SHOTS:
        s['thumb_shot'] = ''
