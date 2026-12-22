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


def head(t, chip, mark='kpopVerse'):
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;position:relative">'
            f'<div style="display:flex;align-items:center;gap:14px"><img src="{A}logo.png" style="width:56px;height:56px;'
            f'border-radius:16px;border:3px solid #fff;box-sizing:border-box"><span style="font-family:U;font-weight:800;'
            f'font-size:28px">{e(mark)}</span></div><span style="background:{t["deep"]};border-radius:999px;padding:10px 20px;'
            f'font-family:U;font-weight:800;font-size:18px;letter-spacing:2px">{e(chip)}</span></div>')


def foot(left, right, t):
    return (f'<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;position:relative">'
            f'<span style="font-family:U;font-weight:800;font-size:22px">{e(left)}</span>'
            f'<span style="background:#fff;color:{t["deep"]};border-radius:999px;padding:14px 24px;font-size:22px;'
            f'font-weight:800">{e(right)}</span></div>')


def star(t):
    pts = '80,2 96.6,18.2 119,12.5 125.3,34.7 147.5,41 141.8,63.4 158,80 141.8,96.6 147.5,119 125.3,125.3 119,147.5 96.6,141.8 80,158 63.4,141.8 41,147.5 34.7,125.3 12.5,119 18.2,96.6 2,80 18.2,63.4 12.5,41 34.7,34.7 41,12.5 63.4,18.2'
    return (f'<svg width="150" height="150" viewBox="0 0 160 160" style="position:absolute;left:-26px;top:-34px;'
            f'transform:rotate(-10deg)"><polygon points="{pts}" fill="{t["deep"]}" stroke="#fff" stroke-width="4"/>'
            f'<text x="80" y="95" text-anchor="middle" font-family="U" font-weight="800" font-size="40" fill="#fff">NEW</text></svg>')


def cover(s, t):
    big = ''.join(f'<div style="font-size:{s.get("big_size", 92)}px;letter-spacing:-2px;line-height:1.02">{e(x)}</div>'
                  for x in s['big'])
    return (f'<div style="position:absolute;right:-140px;top:150px;width:520px;height:520px;border-radius:50%;'
            f'background:rgba(255,255,255,.12)"></div>{head(t, s.get("chip", "NEWS"))}'
            f'<div style="margin-top:28px;height:452px;position:relative"><div style="position:absolute;inset:0;'
            f'border-radius:44px;background:{t["deep"]};display:flex;flex-direction:column;align-items:center;'
            f'justify-content:center;gap:6px;font-family:U;font-weight:800;text-align:center;padding:0 40px">{big}'
            f'<div style="margin-top:18px;font-family:I;font-weight:700;font-size:26px;color:{t["hi"]}">{e(s.get("big_sub", ""))}</div>'
            f'</div>{star(t)}<img src="{A}mascot-celebrate.png" style="position:absolute;right:18px;bottom:-34px;width:112px;height:112px"></div>'
            f'<div style="margin-top:22px;background:{t["soft"]};color:{t["deep"]};border-radius:48px;padding:40px 48px 44px;'
            f'display:flex;flex-direction:column;gap:18px">'
            f'<span style="align-self:flex-start;background:{t["bg"]};color:#fff;border-radius:999px;padding:10px 20px;'
            f'font-family:U;font-weight:800;font-size:18px;letter-spacing:2px">{e(s["tag"])}</span>'
            f'<div style="font-family:U;font-weight:800;font-size:52px;line-height:1.08;letter-spacing:-1px">{e(s["title"])}</div>'
            f'<div style="font-size:28px;line-height:1.42;font-weight:500;color:{t["ink"]}">{e(s["body"])}</div>'
            f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">'
            f'<div style="border:3px solid {t["bg"]};background:#fff;border-radius:28px;padding:16px 22px">'
            f'<div style="font-size:14px;font-weight:800;letter-spacing:2px;color:{t["bg"]}">SOURCE</div>'
            f'<div style="font-size:23px;font-weight:700;margin-top:4px">{e(s["source"])}</div></div>'
            f'<div style="background:{t["deep"]};color:#fff;border-radius:28px;padding:16px 22px;display:flex;align-items:center;'
            f'justify-content:space-between"><div><div style="font-size:14px;font-weight:800;letter-spacing:2px;color:{t["hi"]}">'
            f'TEST YOURSELF</div><div style="font-size:23px;font-weight:700;margin-top:4px">{e(s["quiz"])}</div></div>'
            f'<img src="{A}mascot-think.png" style="width:60px;height:60px"></div></div></div>'
            f'{foot(s.get("cta", "Swipe"), s["path"], t)}')


def listing(s, t):
    rows = ''.join(f'<div style="background:#fff;color:{t["deep"]};border-radius:36px;padding:26px 36px">'
                   f'<div style="font-family:U;font-weight:800;font-size:42px;letter-spacing:-1px">{e(r[0])}</div>'
                   f'<div style="font-size:24px;font-weight:600;color:{t["ink"]};margin-top:6px">{e(r[1])}</div></div>'
                   for r in s['rows'])
    return (f'<div style="position:absolute;left:-160px;bottom:-160px;width:560px;height:560px;border-radius:50%;'
            f'background:rgba(255,255,255,.12)"></div>{head(t, s.get("chip", "NEWS"))}'
            f'<div style="margin-top:70px;font-family:U;font-weight:800;font-size:76px;line-height:1.02;letter-spacing:-2px">{e(s["title"])}</div>'
            f'<div style="margin-top:50px;display:flex;flex-direction:column;gap:22px">{rows}</div>'
            f'<div style="margin-top:34px;font-size:28px;font-weight:600;color:#FFE3EC">{e(s.get("note", ""))}</div>'
            f'<img src="{A}mascot-think.png" style="position:absolute;right:60px;bottom:130px;width:170px;height:170px">'
            f'{foot("Source: " + s["source"], s.get("right", "Swipe"), t)}')


def question(s, t):
    return (f'<div style="position:absolute;right:-180px;top:240px;width:600px;height:600px;border-radius:50%;'
            f'background:rgba(255,255,255,.12)"></div>{head(t, s.get("chip", "NEWS"))}'
            f'<div style="margin-top:90px;font-family:U;font-weight:800;font-size:34px;letter-spacing:3px;color:{t["hi"]}">{e(s["kicker"])}</div>'
            f'<div style="margin-top:24px;font-family:U;font-weight:800;font-size:82px;line-height:1.05;letter-spacing:-2px">{e(s["question"])}</div>'
            f'<div style="margin-top:40px;font-size:32px;font-weight:600;color:#FFE3EC;max-width:720px">{e(s.get("sub", ""))}</div>'
            f'<img src="{A}rabbit.png" style="position:absolute;right:40px;bottom:150px;height:360px">'
            f'<div style="margin-top:auto;position:relative;display:flex;flex-direction:column;gap:18px;align-items:flex-start">'
            f'<span style="border:2px solid #fff;border-radius:999px;padding:9px 18px;font-weight:600;font-size:22px">Source: {e(s["source"])}</span>'
            f'<span style="background:#fff;color:{t["deep"]};border-radius:999px;padding:16px 28px;font-size:26px;font-weight:800">{e(s["path"])}</span></div>')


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
            f'font-weight:800;font-size:34px">Answer + free quizzes</span><span style="align-self:flex-start;background:#fff;'
            f'color:{t["bg"]};border-radius:999px;padding:18px 30px;font-size:32px;font-weight:800">{e(s["path"])}</span></div>'
            f'<img src="{A}rabbit.png" style="position:absolute;right:30px;bottom:40px;height:300px">')


KINDS = {'cover': cover, 'list': listing, 'question': question}


def main(spec_path, out):
    spec = json.load(open(spec_path))
    os.makedirs(out, exist_ok=True)
    jobs = []
    for i, s in enumerate(spec['instagram'], 1):
        t = THEMES[s.get('theme', spec['theme'])]
        jobs.append((page(1080, 1350, t['bg'], KINDS[s['kind']](s, t)), 1080, 1350, f'{spec["id"]}_instagram_slide{i:02d}.jpg'))
    if spec.get('reddit') == 'cover':
        jobs.append((jobs[0][0], 1080, 1350, f'{spec["id"]}_reddit_image.jpg'))
    if spec.get('pinterest'):
        p = spec['pinterest']; t = THEMES[p.get('theme', 'violet')]
        jobs.append((page(1000, 1500, t['bg'], pin(p, t)), 1000, 1500, f'{spec["id"]}_pinterest_pin.jpg'))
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
