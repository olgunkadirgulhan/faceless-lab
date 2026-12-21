"""Faceless Lab hattı: senaryo (Gemini) → ses (Kokoro) → kurgu (HyperFrames) → render → küçük resim → YouTube.

python run.py --kind long|short [--pillar tutorial] [--no-upload] [--script file.json]
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from lab import brain, compose, thumb  # noqa: E402

HIST = ROOT / 'history.json'
HF = os.environ.get('HF_CLI', 'hyperframes@0.10.0')


def load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except Exception:  # noqa: BLE001
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kind', choices=['long', 'short'], default='short')
    ap.add_argument('--pillar', choices=list(brain.PILLARS), default=None)
    ap.add_argument('--no-upload', action='store_true')
    ap.add_argument('--script', help='hazır senaryo JSON (Gemini atlanır)')
    ap.add_argument('--auto', action='store_true', help='zamanlı: bugün bu tür zaten yüklendiyse atla')
    a = ap.parse_args()

    history = load(HIST, [])
    now = dt.datetime.utcnow()
    if a.auto:
        if a.kind == 'long' and now.weekday() not in (0, 2, 4):
            print('auto: uzun video günü değil'); return
        done = sum(1 for h in history if h.get('kind') == a.kind and h.get('id') and h.get('date', '').startswith(now.strftime('%Y%m%d')))
        if done >= (2 if a.kind == 'short' else 1):
            print('auto: bugünkü kota dolu'); return
    stamp = dt.datetime.utcnow().strftime('%Y%m%d-%H%M')
    out = ROOT / 'output' / f'{a.kind}-{stamp}'
    out.mkdir(parents=True, exist_ok=True)

    script = load(a.script, None) if a.script else brain.write(a.kind, history, a.pillar)
    script.setdefault('kind', a.kind)
    print('TITLE:', script['title'], '| pillar:', script.get('pillar'), '| style:', script.get('style'), '| scenes:', len(script['scenes']), flush=True)

    from lab import voice
    (out / 'assets' / 'vo').mkdir(parents=True, exist_ok=True)
    from lab import style as S
    cast = (script.get('style') or {}).get('cast') or []

    def spk(sc):
        if not cast:
            return {}
        c = S.CAST[cast[1 if (sc.get('who') == 'b' and len(cast) > 1) else 0]]
        return {'voice': c['voice'], 'lang': c['lang']}
    durs = [voice.say(sc['vo'], out / 'assets' / 'vo' / f's{i}.wav', **spk(sc)) for i, sc in enumerate(script['scenes'])]
    total = compose.build(script, durs, out, port=(a.kind == 'short'))
    print(f'duration {total:.1f}s', flush=True)
    if a.kind == 'short' and total > 59:
        print('WARNING: short > 59 s', flush=True)

    mp4 = out / 'video.mp4'
    env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY='1')
    subprocess.run(['npx', '--yes', HF, 'render', str(out), '-o', str(mp4), '--quiet'], check=True, env=env)
    shot = ROOT / 'assets' / brain.SHOTS[script['thumb_shot']] if script.get('thumb_shot') else None
    png = thumb.make(out / 'thumb.png', script.get('thumb') or script['title'], script.get('thumb_kicker', ''), shot)

    entry = {'id': None, 'kind': a.kind, 'pillar': script.get('pillar'), 'title': script['title'],
             'topic': script.get('topic'), 'date': stamp, **{k: (script.get('style') or {}).get(k) for k in ('look', 'format', 'cast')}, 'duration': round(total, 1)}
    if a.no_upload:
        print('no-upload: ', mp4)
        return
    import upload
    desc = script.get('description', '') + '\n\n🎬 Made with Fennec Studio: https://fennecvideo.com'
    if a.kind == 'short':
        desc += '\n#shorts'
    privacy = os.environ.get('YT_PRIVACY') or 'public'
    vid = upload.upload(mp4, script['title'], desc, script.get('tags', [])[:12], privacy, category='27')
    entry['id'] = vid
    print('UPLOADED https://youtu.be/' + vid, flush=True)
    # 12-20 kullanıcı: Shorts'u arada @fennecvideo IG'ye de at (Pzt/Çar/Cum/Paz akşam Short'u) → social-hub publish.yml 'social-*' artifact'ı alır
    if a.kind == 'short' and dt.datetime.utcnow().weekday() in (0, 2, 4, 6) and dt.datetime.utcnow().hour >= 17:
        try:
            soc = ROOT / 'social'; soc.mkdir(exist_ok=True)
            shutil.copy(mp4, soc / 'video.mp4')
            cap = (script['title'] + '\n\n' + (script.get('description', '').split('\n')[0])[:300] +
                   '\n\n🎬 Made with Fennec Studio, link in bio 👉 fennecvideo.com\n💬 Comment PROMPTS and I\'ll DM you my free prompt pack 🦊')
            (soc / 'post.json').write_text(json.dumps({'title': 'Faceless Lab: ' + script['title'], 'instagram': cap, 'tiktok': script['title'] + ' 🦊 Made with Fennec Studio: fennecvideo.com #facelessyoutube #aivideo #contentcreator #youtubeshorts'}, ensure_ascii=False))
            print('SOCIAL: IG kopyası hazır', flush=True)
        except Exception as e:  # noqa: BLE001
            print('social failed:', str(e)[:200])
    if a.kind == 'long':
        try:
            upload.set_thumbnail(vid, png)
        except Exception as e:  # noqa: BLE001  (telefon doğrulaması yoksa özel küçük resim olmaz)
            print('thumbnail failed:', str(e)[:200])
    pls = load(ROOT / 'playlists.json', {})
    for key in ([script.get('pillar')] if a.kind == 'long' else ['shorts']):
        if pls.get(key):
            try:
                upload.add_to_playlist(pls[key], vid)
            except Exception as e:  # noqa: BLE001
                print('playlist failed:', str(e)[:200])
    history = load(HIST, [])
    history.append(entry)
    HIST.write_text(json.dumps(history, indent=1, ensure_ascii=False) + '\n')
    # ilk yorum sorusu auto_reply için
    q = load(ROOT / 'first_questions.json', {})
    if script.get('first_comment'):
        q[vid] = script['first_comment'] + ('\n\n🎬 Try it free: https://fennecvideo.com' if a.kind == 'long' else '')
        (ROOT / 'first_questions.json').write_text(json.dumps(q, indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
