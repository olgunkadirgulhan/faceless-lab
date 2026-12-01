"""Senaryo JSON + sahne sesleri → HyperFrames projesi (index.html). Yatay 1920x1080 (uzun) / dikey 1080x1920 (Short)."""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAP = 0.35  # sahne sonunda nefes

CSS = """
:root{--bg:#0b0a1a;--card:#1a1730;--ink:#fff;--mute:#a9a6c8;--pink:#ff3d81;--orange:#ff6a2b;--peach:#fdba74;--green:#4ade80}
*{margin:0;padding:0;box-sizing:border-box}
html,body{margin:0;width:__W__px;height:__H__px;overflow:hidden;background:var(--bg)}
#root{width:100%;height:100%;position:relative;overflow:hidden;font-family:var(--font);color:var(--ink);background:var(--bg)}
#glow1,#glow2{position:absolute;display:block;border-radius:50%;opacity:.55}
#glow1{width:900px;height:900px;right:-250px;top:-350px;background:radial-gradient(circle,rgba(255,61,129,.75),rgba(255,61,129,0) 70%)}
#glow2{width:800px;height:800px;left:-300px;bottom:-100px;background:radial-gradient(circle,rgba(255,106,43,.6),rgba(255,106,43,0) 70%)}
.scene{position:absolute;inset:0}
.grad{background:linear-gradient(90deg,var(--orange),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent}
.txt{position:absolute;display:block}
.kick{display:block;font-size:var(--fk);font-weight:800;letter-spacing:.14em;color:var(--peach);text-transform:uppercase;margin-bottom:22px}
.h{display:block;font-size:var(--fh);font-weight:900;line-height:1.04;letter-spacing:-.03em}
.sub{display:block;font-size:var(--fs);font-weight:600;line-height:1.3;color:var(--mute);margin-top:26px}
.items{display:block;margin-top:36px}
.it{display:block;font-size:var(--fi);font-weight:800;margin-bottom:22px;padding:18px 28px;border-radius:20px;background:var(--card);border:2px solid rgba(255,255,255,.08)}
.it b{color:var(--green);margin-right:18px}
.big{display:block;font-size:var(--fb);font-weight:900;line-height:1;letter-spacing:-.04em}
.num{display:inline-block;font-size:var(--fk);font-weight:900;color:#fff;background:linear-gradient(90deg,var(--orange),var(--pink));border-radius:999px;padding:10px 30px;margin-bottom:26px}
.browser{position:absolute;display:block;border-radius:24px;overflow:hidden;background:#000;box-shadow:0 40px 90px rgba(0,0,0,.6),0 0 0 2px rgba(255,255,255,.08)}
.bar{position:absolute;left:0;right:0;top:0;height:46px;background:#222036}
.dot{position:absolute;top:16px;width:14px;height:14px;border-radius:50%}
.url{position:absolute;left:110px;top:9px;width:420px;height:28px;border-radius:14px;background:#34314e;font-size:17px;line-height:28px;padding-left:18px;color:#d9d6f2}
.shot{position:absolute;left:0;top:46px;right:0;bottom:0;overflow:hidden}
.shot img{position:absolute;left:0;top:0;width:100%;display:block}
.phone{position:absolute;display:block;border-radius:46px;border:12px solid #111;box-shadow:0 40px 90px rgba(0,0,0,.6);background:#000}
.vid{position:absolute;object-fit:cover}
.cols{position:absolute;display:block}
.col{position:absolute;top:0;display:block;border-radius:28px;padding:30px;background:var(--card);border:3px solid rgba(255,255,255,.08)}
.col .lab{display:block;font-size:var(--fi);font-weight:900;margin-bottom:24px}
.col .ci{display:block;font-size:var(--fc);font-weight:700;color:var(--ink);margin-bottom:16px}
.vs{position:absolute;display:block;font-size:var(--fh);font-weight:900}
.cta{position:absolute;display:block;text-align:center;border-radius:90px;font-weight:900;background:linear-gradient(90deg,var(--orange),var(--pink));white-space:nowrap}
.cap{position:absolute;left:0;right:0;display:block;text-align:center}
.cap span{display:inline-block;font-size:var(--fcap);font-weight:800;color:var(--capink);background:var(--capbg);padding:10px 26px;border-radius:14px;max-width:90%}
.av{position:absolute;display:block}
.av .nm{position:absolute;left:0;right:0;bottom:-34px;text-align:center;font-size:24px;font-weight:800;color:var(--ink)}
.brand{position:absolute;display:block;font-size:26px;font-weight:900;letter-spacing:.1em;opacity:.7}
"""

LAND = {'W': 1920, 'H': 1080, 'vars': '--fk:30px;--fh:80px;--fs:36px;--fi:40px;--fb:230px;--fc:34px;--fcap:40px',
        'txt': 'left:110px;top:150px;width:680px', 'txtwide': 'left:160px;top:200px;width:1600px',
        'browser': 'left:850px;top:150px;width:980px;height:640px', 'phone': (1240, 70, 500, 900),
        'cols': 'left:110px;top:430px;width:1700px;height:470px', 'colw': 800, 'cap': 'bottom:50px',
        'cta': 'left:460px;top:560px;width:1000px;height:150px;font-size:58px;line-height:150px',
        'brand': 'right:60px;top:44px',
        'av': ['left:40px;top:840px;width:170px;height:153px', 'left:1710px;top:840px;width:170px;height:153px']}
PORT = {'W': 1080, 'H': 1920, 'vars': '--fk:34px;--fh:84px;--fs:40px;--fi:40px;--fb:240px;--fc:36px;--fcap:46px',
        'txt': 'left:140px;top:520px;width:800px', 'txtwide': 'left:140px;top:540px;width:800px',
        'browser': 'left:140px;top:860px;width:800px;height:560px', 'phone': (330, 900, 420, 720),
        'cols': 'left:140px;top:680px;width:800px;height:820px', 'colw': 460, 'cap': 'bottom:430px',
        'cta': 'left:140px;top:1000px;width:800px;height:140px;font-size:44px;line-height:140px',
        'brand': 'left:140px;top:488px',
        'av': ['left:760px;top:200px;width:260px;height:234px', 'left:120px;top:200px;width:260px;height:234px']}


def e(s):
    return html.escape(str(s or ''))


def browser(i, shot, L):
    return (f'<div class="browser a" id="br{i}" style="{L["browser"]}"><div class="bar">'
            '<div class="dot" style="left:20px;background:#ff5f57"></div><div class="dot" style="left:44px;background:#febc2e"></div>'
            '<div class="dot" style="left:68px;background:#28c840"></div><div class="url">fennecvideo.com</div></div>'
            f'<div class="shot"><img id="im{i}" src="assets/{shot}" alt="" /></div></div>')


def scene_html(i, sc, L, port):
    t = sc['t']
    txtpos = L['txtwide'] if t in ('title', 'stat', 'cta', 'compare') or (t == 'bullets' and not port) else L['txt']
    if t in ('step', 'bullets') and port:
        txtpos = L['txtwide']
    parts = []
    if t == 'title':
        parts.append(f'<div class="kick a">{e(sc.get("kicker"))}</div><div class="h a" style="font-size:calc(var(--fh)*1.35)">'
                     f'<span class="grad">{e(sc.get("h"))}</span></div><div class="sub a">{e(sc.get("sub"))}</div>')
    elif t == 'stat':
        parts.append(f'<div class="big grad a pop">{e(sc.get("big"))}</div><div class="h a" style="margin-top:20px">{e(sc.get("label"))}</div>'
                     f'<div class="sub a">{e(sc.get("note"))}</div>')
    elif t == 'step':
        parts.append(f'<div class="num a">STEP {e(sc.get("n", ""))}</div><div class="h a">{e(sc.get("h"))}</div>'
                     f'<div class="sub a">{e(sc.get("sub"))}</div>')
    elif t == 'bullets':
        items = ''.join(f'<div class="it b"><b>✓</b>{e(x)}</div>' for x in sc.get('items', []))
        parts.append(f'<div class="h a">{e(sc.get("h"))}</div><div class="items">{items}</div>')
    elif t in ('screen', 'clip'):
        parts.append(f'<div class="h a">{e(sc.get("h"))}</div><div class="sub a">{e(sc.get("sub"))}</div>')
    elif t == 'compare':
        parts.append(f'<div class="h a" style="text-align:center">{e(sc.get("h"))}</div>')
    elif t == 'cta':
        parts.append(f'<div class="h a" style="text-align:center">{e(sc.get("h"))}</div>'
                     f'<div class="sub a" style="text-align:center">{e(sc.get("sub"))}</div>')
    out = f'<div class="txt" style="{txtpos}">{"".join(parts)}</div>'
    if t == 'screen':
        from lab.brain import SHOTS
        out += browser(i, SHOTS[sc['shot']], L)
    if t == 'compare':
        w = L['colw']
        if port:
            colsty = ['left:0;top:0;width:800px;height:290px', 'left:0;top:350px;width:800px;height:290px']
            vs = 'left:360px;top:290px;font-size:56px'
        else:
            colsty = [f'left:0;width:{w}px;height:470px', f'left:{1700 - w}px;width:{w}px;height:470px']
            vs = 'left:805px;top:180px;font-size:70px'
        cols = ''
        for k, (lab, key, col) in enumerate(((sc.get('left'), 'l', 'var(--orange)'), (sc.get('right'), 'r', 'var(--pink)'))):
            lis = ''.join(f'<div class="ci">• {e(x)}</div>' for x in sc.get(key, []))
            cols += (f'<div class="col b" style="{colsty[k]};border-color:{col}"><div class="lab" style="color:{col}">{e(lab)}</div>{lis}</div>')
        out += f'<div class="cols" style="{L["cols"]}">{cols}<div class="vs grad a" style="{vs}">VS</div></div>'
    if t == 'cta':
        out += f'<div class="cta a pop" style="{L["cta"]}">Try it free → fennecvideo.com</div>'
    return out


def captions(text, start, dur, max_words=6):
    words = text.split()
    chunks = [words[k:k + max_words] for k in range(0, len(words), max_words)]
    total = sum(len(' '.join(c)) + 3 for c in chunks) or 1
    t, out = start, []
    for c in chunks:
        d = dur * (len(' '.join(c)) + 3) / total
        out.append((t, d, ' '.join(c)))
        t += d
    return out


def build(script, durs, out_dir, port):
    from lab import style as S
    L = PORT if port else LAND
    st = script.get('style') or {'look': 'neon', 'cast': []}
    look = S.LOOKS[st['look']]
    cast = st.get('cast') or []
    out = Path(out_dir)
    (out / 'assets').mkdir(parents=True, exist_ok=True)
    for f in ('hyperframes.json', 'meta.json'):
        shutil.copy(ROOT / f, out / f)
    shots = out / 'assets' / 'shots'
    if not shots.exists():
        shutil.copytree(ROOT / 'assets' / 'shots', shots)
    from lab.brain import CLIPS
    body, audio, caps, tl = [], [], [], []
    t = 0.25
    for i, (sc, d) in enumerate(zip(script['scenes'], durs)):
        sd = round(d + GAP, 3)
        av = ''
        if cast:
            w = 1 if (sc.get('who') == 'b' and len(cast) > 1) else 0
            av = (f'<div class="av" id="av{i}" style="{L["av"][w]}">{S.avatar_svg(cast[w])}<div class="nm">{e(S.CAST[cast[w]]["name"])}</div></div>')
            tl.append(f'tl.fromTo("#av{i}",{{y:30,opacity:0}},{{y:0,opacity:1,duration:.35,ease:"back.out(2)"}},{t:.3f});')
            tl.append(f'tl.fromTo("#av{i} .mouth",{{scaleY:1}},{{scaleY:.25,transformOrigin:"50% 50%",duration:.13,repeat:{max(1, int(d / .13) // 2 * 2 - 1)},yoyo:true,ease:"none"}},{t + 0.1:.3f});')
        body.append(f'<div id="s{i}" class="clip scene" data-start="{t:.3f}" data-duration="{sd}" data-track-index="0">'
                    f'{scene_html(i, sc, L, port)}{av}</div>')
        audio.append(f'<audio id="vo{i}" src="assets/vo/s{i}.wav" data-start="{t + 0.1:.3f}" data-duration="{d:.3f}" data-track-index="4"></audio>')
        tl.append(f'up("#s{i} .a",{t + 0.05:.3f});')
        if sc['t'] in ('bullets', 'compare'):
            tl.append(f'up("#s{i} .b",{t + 0.5:.3f},{min(0.9, d / 5):.2f});')
        if sc['t'] == 'screen':
            tl.append(f'tl.fromTo("#im{i}",{{scale:1}},{{scale:1.25,transformOrigin:"{30 + (i * 17) % 40}% 30%",duration:{sd:.2f},ease:"sine.inOut"}},{t:.3f});')
        if sc['t'] in ('stat', 'cta'):
            tl.append(f'tl.fromTo("#s{i} .pop",{{scale:.6}},{{scale:1,duration:.6,ease:"back.out(2)"}},{t + 0.1:.3f});')
        if sc['t'] == 'clip':
            src = CLIPS[sc['clip']]
            if not (out / 'assets' / src).exists():
                shutil.copy(ROOT / 'assets' / src, out / 'assets' / src)
            if sc['clip'] == 'horizontal_sample':
                x, y, w, h = ((850, 220, 980, 551) if not port else (140, 900, 800, 450))
                body.append(f'<video id="v{i}" class="clip vid" src="assets/{src}" muted data-start="{t:.3f}" data-duration="{sd}" '
                            f'data-track-index="1" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:24px"></video>')
            else:
                x, y, w, h = L['phone']
                body.append(f'<div id="p{i}" class="clip phone" data-start="{t:.3f}" data-duration="{sd}" data-track-index="2" '
                            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>')
                body.append(f'<video id="v{i}" class="clip vid" src="assets/{src}" muted data-start="{t:.3f}" data-duration="{sd}" '
                            f'data-track-index="1" style="left:{x + 12}px;top:{y + 12}px;width:{w - 24}px;height:{h - 24}px;border-radius:34px"></video>')
        for k, (ct, cd, words) in enumerate(captions(sc['vo'], t + 0.1, d)):
            caps.append(f'<div class="clip cap" id="c{i}_{k}" data-start="{ct:.3f}" data-duration="{cd:.3f}" data-track-index="3" '
                        f'style="{L["cap"]}"><span>{e(words)}</span></div>')
        t += sd
    total = round(t + 0.4, 3)
    doc = f"""<!doctype html>
<html lang="en" data-resolution="{'portrait' if port else 'landscape'}">
<head><meta charset="UTF-8" /><meta name="viewport" content="width={L['W']}, height={L['H']}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS.replace('__W__', str(L['W'])).replace('__H__', str(L['H']))} #root{{{L['vars']};{look['vars']};--font:{look['font']}}} body{{background:var(--bg)}} html,body{{background:{look['vars'].split('--bg:')[1].split(';')[0]}}} {S.BG_CSS[look['bg']]} {S.CAP_CSS[look['cap']]} {'' if look['bg'] == 'glow' else '#glow1,#glow2{display:none}'}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{L['W']}" data-height="{L['H']}">
<div id="glow1"></div><div id="glow2"></div>
<div class="brand grad" style="{L['brand']}">FACELESS LAB</div>
{chr(10).join(body)}
{chr(10).join(caps)}
{chr(10).join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
const up = (sel, t, st) => tl.fromTo(sel, {S.ANIM[look['anim']]}, {{ x: 0, y: 0, scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.45, ease: "power3.out", stagger: st || 0.12 }}, t);
tl.fromTo("#glow1", {{ x: 0, y: 0 }}, {{ x: -260, y: 160, duration: {total}, ease: "sine.inOut" }}, 0);
tl.fromTo("#glow2", {{ x: 0 }}, {{ x: 300, duration: {total}, ease: "sine.inOut" }}, 0);
{chr(10).join(tl)}
window.__timelines["main"] = tl;
</script>
</body></html>
"""
    (out / 'index.html').write_text(doc)
    (out / 'script.json').write_text(json.dumps(script, indent=2, ensure_ascii=False))
    return total
