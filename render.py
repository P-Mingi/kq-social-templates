"""kpopquiz.org social templates. Usage: python3 render.py spec.json outdir
spec = {"id": "2026-12-22_news-mbc-collab", "theme": "pink"|"violet",
        "instagram": [slide, ...], "pinterest": pin or null, "reddit": "cover"|null}
slide kinds: cover, list, question. See example-spec.json."""
import sys, os, json, io, html, glob
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = 'file://' + os.path.join(HERE, 'assets') + '/'
THEMES = {'pink': dict(bg='#D13A6E', deep='#8A2A4C', soft='#FFF4F7', ink='#5A1F37', hi='#FFC6D9'),
          'violet': dict(bg='#5B3CC4', deep='#24145F', soft='#F1ECFF', ink='#24145F', hi='#FFC6D9')}
FONTS = (f'<style>@font-face{{font-family:U;font-weight:800;src:url({A}unb800.woff2)}}'
         f'@font-face{{font-family:U;font-weight:600;src:url({A}unb600.woff2)}}'
         f'@font-face{{font-family:I;font-weight:100 900;src:url({A}inter.woff2)}}body{{margin:0}}</style>')
e = html.escape


def page(w, h, bg, inner):
    return (f'<!doctype html><html><head><meta charset="utf-8">{FONTS}</head><body>'
            f'<div style="width:{w}px;height:{h}px;box-sizing:border-box;overflow:hidden;position:relative;'
            f'background:{bg};font-family:I,sans-serif;color:#fff;padding:60px 72px 56px;display:flex;flex-direction:column">'
            f'{inner}</div></body></html>')


def top(t, s):
    return (f'<div style="display:flex;align-items:center;gap:14px"><img src="{A}logo.png" style="width:52px;height:52px;'
            f'border-radius:14px;border:3px solid #fff;box-sizing:border-box"><span style="font-family:U;font-weight:800;'
            f'font-size:26px">kpopVerse</span></div>')


def bottom(t, left, right):
    return (f'<div style="border-top:2px solid rgba(255,255,255,.5);padding-top:26px;display:flex;'
            f'justify-content:space-between;align-items:center;gap:20px"><span style="font-weight:600;font-size:24px">{e(left)}</span>'
            f'<span style="font-weight:800;font-size:24px">{e(right)}</span></div>')


def label(t, text, date=''):
    d = f'<span style="font-weight:700;font-size:26px;opacity:.9">{e(date)}</span>' if date else ''
    return (f'<div style="display:flex;align-items:center;gap:20px"><span style="background:#fff;color:{t["deep"]};'
            f'padding:10px 20px;border-radius:10px;font-family:U;font-weight:800;font-size:24px;letter-spacing:3px">{e(text)}</span>{d}</div>')


def cover(s, t):
    return (f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:40px">'
            f'{label(t, s.get("tag", "K-POP NEWS"), s.get("date", ""))}'
            f'<div style="font-family:U;font-weight:800;font-size:{s.get("title_size", 92)}px;line-height:1.04;letter-spacing:-2px">{e(s["title"])}</div>'
            f'<div style="width:120px;height:8px;background:#fff;border-radius:4px"></div>'
            f'<div style="font-size:40px;line-height:1.35;font-weight:500;max-width:900px">{e(s["body"])}</div></div>'
            f'{bottom(t, "Source: " + s["source"], s.get("cta", "Swipe"))}')


def listing(s, t):
    rows = ''.join(f'<div style="padding:26px 0;border-bottom:2px solid rgba(255,255,255,.35)">'
                   f'<div style="font-family:U;font-weight:800;font-size:48px;letter-spacing:-1px">{e(r[0])}</div>'
                   f'<div style="font-size:28px;font-weight:600;margin-top:8px;opacity:.85">{e(r[1])}</div></div>'
                   for r in s['rows'])
    return (f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">{label(t, s.get("tag", "K-POP NEWS"), s.get("date", ""))}'
            f'<div style="font-family:U;font-weight:800;font-size:80px;line-height:1.02;letter-spacing:-2px">{e(s["title"])}</div>'
            f'<div style="border-top:2px solid rgba(255,255,255,.35)">{rows}</div>'
            f'<div style="font-size:30px;font-weight:500">{e(s.get("note", ""))}</div></div>'
            f'{bottom(t, "Source: " + s["source"], s.get("right", "Swipe"))}')


def question(s, t):
    return (f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:36px">{label(t, s.get("kicker", "YOUR TURN"), s.get("date", ""))}'
            f'<div style="font-family:U;font-weight:800;font-size:88px;line-height:1.05;letter-spacing:-2px">{e(s["question"])}</div>'
            f'<div style="font-size:38px;font-weight:500;line-height:1.35">{e(s.get("sub", ""))}</div></div>'
            f'{bottom(t, "Source: " + s["source"], s["path"])}')


def pin(s, t):
    return (f'<div style="position:absolute;right:-200px;top:-160px;width:640px;height:640px;border-radius:50%;'
            f'background:rgba(255,255,255,.10)"></div>'
            f'<div style="display:flex;align-items:center;gap:14px;position:relative"><img src="{A}logo.png" style="width:60px;'
            f'height:60px;border-radius:16px;border:3px solid #fff;box-sizing:border-box"><span style="font-family:U;font-weight:800;'
            f'font-size:30px">kpopquiz.org</span></div>'
            f'<div style="margin-top:90px;font-family:U;font-weight:800;font-size:44px;letter-spacing:3px;color:{t["hi"]}">{e(s["kicker"])}</div>'
            f'<div style="margin-top:28px;font-family:U;font-weight:800;font-size:{s.get("size", 84)}px;line-height:1.05;letter-spacing:-2px">{e(s["question"])}</div>'
            f'<div style="margin-top:56px;background:#fff;color:{t["deep"]};border-radius:40px;padding:36px 44px;display:flex;'
            f'align-items:center;justify-content:space-between"><span style="font-family:U;font-weight:800;font-size:72px;'
            f'letter-spacing:12px">? ? ?</span><img src="{A}mascot-think.png" style="width:120px;height:120px"></div>'
            f'<div style="margin-top:auto;display:flex;flex-direction:column;gap:16px;position:relative"><span style="font-family:U;'
            f'font-weight:800;font-size:34px">Play free quizzes</span><span style="align-self:flex-start;background:#fff;'
            f'color:{t["bg"]};border-radius:999px;padding:18px 30px;font-size:32px;font-weight:800">{e(s["path"])}</span></div>'
            f'<img src="{A}rabbit.png" style="position:absolute;right:30px;bottom:40px;height:300px">')


def versus(s, t):
    card = lambda x, k: (f'<div style="background:#fff;color:{t["deep"]};border-radius:28px;padding:34px 40px;display:flex;'
                         f'align-items:center;gap:28px"><span style="font-family:U;font-weight:800;font-size:40px;opacity:.5">{k}</span>'
                         f'<div><div style="font-family:U;font-weight:800;font-size:54px;letter-spacing:-1px;line-height:1.05">{e(x[0])}</div>'
                         f'<div style="font-size:26px;font-weight:600;margin-top:6px;opacity:.75">{e(x[1])}</div></div></div>')
    return (f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">{label(t, s.get("kicker", "THIS OR THAT"), s.get("date", ""))}'
            f'<div style="font-family:U;font-weight:800;font-size:64px;line-height:1.05;letter-spacing:-1px">{e(s["question"])}</div>'
            f'{card(s["a"], "A")}<div style="text-align:center;font-family:U;font-weight:800;font-size:34px">OR</div>{card(s["b"], "B")}'
            f'<div style="font-size:30px;font-weight:500">{e(s.get("sub", ""))}</div></div>'
            f'{bottom(t, s.get("left", ""), s.get("right", "Swipe"))}')


KINDS = {'cover': cover, 'list': listing, 'question': question, 'versus': versus}


def main(spec_path, out):
    spec = json.load(open(spec_path))
    os.makedirs(out, exist_ok=True)
    jobs = []
    first = spec.get('theme', 'auto')
    if first == 'auto':
        import datetime
        day = datetime.date.fromisoformat(spec['id'][:10])
        first = 'pink' if (day - datetime.date(2026, 12, 22)).days % 2 == 0 else 'violet'
    other = 'violet' if first == 'pink' else 'pink'
    for i, s in enumerate(spec['instagram'], 1):
        t = THEMES[s.get('theme', first if i % 2 else other)]
        jobs.append((page(1080, 1350, t['bg'], KINDS[s['kind']](s, t)), 1080, 1350, f'instagram_slide{i:02d}.jpg'))
    if spec.get('reddit') == 'cover':
        jobs.append((jobs[0][0], 1080, 1350, 'reddit_image.jpg'))
    if spec.get('pinterest'):
        p = spec['pinterest']; t = THEMES[p.get('theme', 'violet')]
        jobs.append((page(1000, 1500, t['bg'], pin(p, t)), 1000, 1500, 'pinterest_pin.jpg'))
    exe = next((c for c in ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'] if os.path.exists(c)), None)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        for h, w, hh, name in jobs:
            pg = b.new_page(viewport={'width': w, 'height': hh})
            tmp = os.path.join(HERE, '_render.html')
            open(tmp, 'w').write(h)
            pg.goto('file://' + tmp); pg.wait_for_timeout(500)
            Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save(os.path.join(out, name), quality=90)
            pg.close()
        b.close()
    print('\n'.join(sorted(os.listdir(out))))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
