"""kpopquiz.org social templates. Usage: python3 render.py spec.json outdir
spec = {"id": "2026-12-22_news-mbc-collab", "theme": "pink"|"violet",
        "instagram": [slide, ...], "pinterest": pin or null, "reddit": "cover"|null}
slide kinds: cover, list, question, versus, dyk_cover, dyk_fact, guess_cover, guess_clues, guess_reveal,
tot_cover, tot_round, order_cover, order_tiles, order_timeline, week_cover, week_list, week_vote.
Models per weekday: previews/types/*/spec.json. Daily routine: ROUTINE.md."""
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


def page(w, h, bg, inner, pad=(60, 72, 56, 72)):
    pt, pr, pb, pl = pad
    return (f'<!doctype html><html><head><meta charset="utf-8">{FONTS}</head><body>'
            f'<div style="width:{w}px;height:{h}px;box-sizing:border-box;overflow:hidden;position:relative;--pt:{pt}px;--pr:{pr}px;--pb:{pb}px;--pl:{pl}px;'
            f'background:{bg};font-family:I,sans-serif;color:#fff;padding:{pt}px {pr}px {pb}px {pl}px;display:flex;flex-direction:column">'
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


vis = lambda i, s: 'visibility:hidden;' if i > s.get('show', 99) else ''


def listing(s, t):
    rows = ''.join(f'<div style="{vis(i, s)}padding:26px 0;border-bottom:2px solid rgba(255,255,255,.35)">'
                   f'<div style="font-family:U;font-weight:800;font-size:48px;letter-spacing:-1px">{e(r[0])}</div>'
                   f'<div style="font-size:28px;font-weight:600;margin-top:8px;opacity:.85">{e(r[1])}</div></div>'
                   for i, r in enumerate(s['rows'], 1))
    return (f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">{label(t, s.get("tag", "K-POP NEWS"), s.get("date", ""))}'
            f'<div style="font-family:U;font-weight:800;font-size:80px;line-height:1.02;letter-spacing:-2px">{e(s["title"])}</div>'
            f'<div style="border-top:2px solid rgba(255,255,255,.35)">{rows}</div>'
            f'{badge(s["badge"], t) if s.get("badge") else f"""<div style="font-size:30px;font-weight:500">{e(s.get("note", ""))}</div>"""}</div>'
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


# ---- distinct UIs per content type (24/12/2026) ----
PAPER = '#FFFBF5'
U = lambda size, text, extra='': f'<div style="font-family:U;font-weight:800;font-size:{size}px;line-height:1.04;letter-spacing:-1.5px;{extra}">{nb(e(text))}</div>'
nb = lambda x: '&nbsp;'.join(x.rsplit(' ', 1)) if ' ' in x and len(x.rsplit(' ', 1)[1]) <= 5 else x
other_t = lambda t: THEMES['violet'] if t is THEMES['pink'] else THEMES['pink']


def foot(left, right, ink='#fff', line='rgba(255,255,255,.5)'):
    return (f'<div style="border-top:2px solid {line};padding-top:26px;display:flex;justify-content:space-between;'
            f'gap:20px;color:{ink}"><span style="font-weight:600;font-size:24px">{e(left)}</span>'
            f'<span style="font-weight:800;font-size:24px">{e(right)}</span></div>')


def chip(text, bg, fg):
    return (f'<span style="align-self:flex-start;background:{bg};color:{fg};padding:10px 20px;border-radius:10px;font-family:U;'
            f'font-weight:800;font-size:24px;letter-spacing:3px">{e(text)}</span>')


def light(t, inner):  # light paper page, ink text
    return (PAPER, f'<div style="color:{t["ink"]};display:flex;flex-direction:column;height:100%">{inner}</div>')


# Did you know: light page, giant outlined number
def dyk_cover(s, t):
    return light(t, f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:34px">'
                    f'{U(170, "DID YOU", f"color:{t["bg"]};letter-spacing:-6px;line-height:.92")}'
                    f'{U(170, "KNOW?", f"color:{t["bg"]};letter-spacing:-6px;line-height:.92;margin-top:-34px")}'
                    f'{U(64, s["title"])}<div style="font-size:36px;line-height:1.35;font-weight:500">{e(s["body"])}</div></div>'
                    f'{foot("Source: " + s["source"], s.get("cta", "Swipe"), t["ink"], "rgba(0,0,0,.15)")}')


def dyk_fact(s, t):
    return light(t, f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">'
                    f'<div style="font-family:U;font-weight:800;font-size:300px;line-height:.85;color:transparent;'
                    f'-webkit-text-stroke:5px {t["bg"]};letter-spacing:-10px">{e(s["n"])}</div>'
                    f'<div style="width:120px;height:10px;background:{t["bg"]};border-radius:5px"></div>'
                    f'{U(80, s["title"])}<div style="font-size:38px;line-height:1.38;font-weight:500">{e(s["body"])}</div>'
                    f'{chip("SOURCE: " + s["source"].upper(), t["bg"], "#fff")}</div>'
                    f'{foot(s.get("left", ""), s.get("right", "Swipe"), t["ink"], "rgba(0,0,0,.15)")}')


# Guess the group: dark mystery page, numbered clue tiles, reveal with stamp
def guess_cover(s, t):
    return (t['deep'], f'<div style="position:absolute;right:-40px;top:250px;font-family:U;font-weight:800;font-size:760px;'
            f'line-height:1;color:{t["bg"]};opacity:.55">?</div><div style="position:relative;display:flex;flex-direction:column;height:100%">'
            f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:34px">{chip(s["tag"], t["hi"], t["deep"])}'
            f'{U(100, s["title"])}<div style="font-size:38px;line-height:1.35;font-weight:500;max-width:760px">{e(s["body"])}</div></div>'
            f'{foot("Source: " + s["source"], s.get("cta", "Swipe"))}</div>')


def badge(n, t):  # countdown circle used by video.py
    return (f'<div style="align-self:center;width:170px;height:170px;border-radius:50%;background:#fff;color:{t["deep"]};display:flex;'
            f'align-items:center;justify-content:center;font-family:U;font-weight:800;font-size:104px;margin-top:10px;'
            f'box-shadow:0 0 0 14px rgba(255,255,255,.3)">{n}</div>')


def guess_clues(s, t):
    note = f'<div style="font-size:32px;font-weight:500;opacity:.85">{e(s.get("note", ""))}</div>'
    show = s.get('show', 99)
    tiles = ''.join(f'<div style="visibility:{"visible" if i <= show else "hidden"};display:flex;gap:30px;align-items:center;background:rgba(255,255,255,.07);border:2px solid '
                    f'rgba(255,255,255,.22);border-radius:26px;padding:32px 34px"><span style="flex:none;width:84px;height:84px;'
                    f'border-radius:50%;background:{t["bg"]};display:flex;align-items:center;justify-content:center;font-family:U;'
                    f'font-weight:800;font-size:40px">{i}</span><span style="font-size:40px;font-weight:600;line-height:1.25">{e(c)}</span></div>'
                    for i, c in enumerate(s['clues'], 1))
    return (t['deep'], f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">'
            f'{chip(s.get("tag", "CLUES"), t["hi"], t["deep"])}{U(90, s["title"])}{tiles}'
            f'{badge(s["badge"], t) if s.get("badge") else note}</div>'
            f'{foot("Source: " + s["source"], s.get("right", "Swipe"))}')


def guess_reveal(s, t):
    return (t['bg'], f'{top(t, s)}<div style="position:absolute;right:80px;top:250px;transform:rotate(-9deg);border:6px solid #fff;'
            f'border-radius:16px;padding:12px 26px;font-family:U;font-weight:800;font-size:40px;letter-spacing:6px">ANSWER</div>'
            f'<div style="margin:auto 0;display:flex;flex-direction:column;gap:26px">'
            f'<div style="font-family:U;font-weight:800;font-size:48px;color:{t["hi"]}">It was...</div>'
            f'{U(s.get("size", 150), s["answer"], "letter-spacing:-5px;line-height:.95")}'
            f'<div style="background:#fff;color:{t["deep"]};border-radius:26px;padding:32px 36px;font-size:36px;line-height:1.35;'
            f'font-weight:600">{e(s["fact"])}</div></div>{foot("Source: " + s["source"], s["path"])}')


# This or That: split screen in both colours, VS badge
def _split(t, top_html, bot_html, mid='VS', ft=''):
    o = other_t(t)
    return (t['bg'], f'<div style="position:absolute;left:0;right:0;bottom:0;height:50%;background:{o["bg"]}"></div>'
            f'<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:150px;height:150px;border-radius:50%;'
            f'background:#fff;color:{t["deep"]};display:flex;align-items:center;justify-content:center;font-family:U;font-weight:800;'
            f'font-size:52px;z-index:2;box-shadow:0 0 0 14px rgba(255,255,255,.25)">{mid}</div>'
            f'<div style="position:absolute;left:var(--pl);right:var(--pr);top:var(--pt);bottom:calc(50% + 100px);display:flex;flex-direction:column">{top_html}</div>'
            f'<div style="position:absolute;left:var(--pl);right:var(--pr);top:calc(50% + 110px);bottom:var(--pb);display:flex;flex-direction:column">{bot_html}<div style="flex:1"></div>{ft}</div>')


def tot_cover(s, t):
    return _split(t, f'{top(t, s)}<div style="margin-top:auto">{chip(s["tag"], "#fff", t["deep"])}</div>'
                     f'{U(230, "THIS", "letter-spacing:-10px;margin-top:20px")}',
                  f'{U(230, "THAT", "letter-spacing:-10px")}<div style="font-family:U;font-weight:800;font-size:44px;margin-top:24px;'
                  f'line-height:1.15">{e(s["title"])}</div>', 'OR', foot(s.get("left", ""), s.get("cta", "Swipe to play")))


def tot_round(s, t):
    side = lambda k, x: (f'<div style="display:flex;align-items:baseline;gap:26px"><span style="font-family:U;font-weight:800;font-size:60px;'
                         f'opacity:.6">{k}</span><div>{U(104, x[0], "letter-spacing:-4px")}<div style="font-size:32px;font-weight:600;'
                         f'margin-top:12px;opacity:.85">{e(x[1])}</div></div></div>')
    return _split(t, f'{top(t, s)}<div style="display:flex;gap:20px;align-items:center;margin-top:34px">{chip(s["kicker"], "#fff", t["deep"])}'
                     f'<span style="font-family:U;font-weight:800;font-size:36px">{e(s["question"])}</span></div>'
                     f'<div style="margin-top:auto">{side("A", s["a"])}</div>',
                  f'{side("B", s["b"])}<div style="font-size:32px;font-weight:600;margin-top:30px">{e(s.get("sub", ""))}</div>',
                  'VS', foot(s.get("left", ""), s.get("right", "Swipe")))


# Put it in order: tilted white tickets, then a vertical timeline
def order_cover(s, t):
    cards = ''.join(f'<div style="position:absolute;left:{x}px;top:{y}px;width:250px;height:300px;background:#fff;border-radius:28px;'
                    f'transform:rotate({r}deg);box-shadow:0 20px 40px rgba(0,0,0,.18);display:flex;align-items:center;justify-content:center;'
                    f'font-family:U;font-weight:800;font-size:150px;color:{t["bg"]}">{k}</div>'
                    for k, x, y, r in [('?', 0, 30, -8), ('?', 220, 0, 5), ('?', 440, 40, -3), ('?', 660, 10, 7)])
    return (t['bg'], f'{top(t, s)}<div style="position:relative;height:360px;margin-top:60px">{cards}</div>'
            f'<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">{chip(s["tag"], "#fff", t["deep"])}'
            f'{U(88, s["title"])}<div style="font-size:38px;line-height:1.35;font-weight:500">{e(s["body"])}</div></div>'
            f'{foot("Source: " + s["source"], s.get("cta", "Swipe"))}')


def order_tiles(s, t):
    rows = ''.join(f'<div style="display:flex;align-items:center;gap:30px;background:#fff;color:{t["deep"]};border-radius:24px;'
                   f'padding:26px 32px;transform:rotate({[-1.6, 1.2, -0.8, 1.6][i % 4]}deg);margin-left:{[0, 40, 10, 50][i % 4]}px;'
                   f'box-shadow:0 14px 30px rgba(0,0,0,.15)"><span style="flex:none;width:80px;height:80px;border-radius:20px;background:{t["bg"]};'
                   f'color:#fff;display:flex;align-items:center;justify-content:center;font-family:U;font-weight:800;font-size:42px">{e(r[0])}</span>'
                   f'<span style="font-family:U;font-weight:800;font-size:50px;letter-spacing:-1px">{e(r[1])}</span></div>'
                   for i, r in enumerate(s['items']))
    return (t['bg'], f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:30px">{chip(s.get("tag", "YOUR TURN"), "#fff", t["deep"])}'
            f'{U(84, s["title"])}{rows}{badge(s["badge"], t) if s.get("badge") else f"""<div style="font-size:32px;font-weight:500;margin-top:10px">{e(s.get("note", ""))}</div>"""}</div>'
            f'{foot("Source: " + s["source"], s.get("right", "Swipe"))}')


def order_timeline(s, t):
    rows = ''.join(f'<div style="{vis(i, s)}position:relative;padding:0 0 46px 70px"><span style="position:absolute;left:-15px;top:6px;width:34px;height:34px;'
                   f'border-radius:50%;background:#fff;box-shadow:0 0 0 10px {t["bg"]}"></span>'
                   f'<div style="font-family:U;font-weight:800;font-size:30px;color:{t["hi"]};letter-spacing:2px">{e(r[1]).upper()}</div>'
                   f'{U(60, r[0], "margin-top:10px")}</div>' for i, r in enumerate(s['rows'], 1))
    return (t['bg'], f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:40px">'
            f'<div style="display:flex;align-items:center;gap:24px">{chip(s.get("tag", "ANSWER"), "#fff", t["deep"])}'
            f'<span style="font-family:U;font-weight:800;font-size:56px">{e(s["answer"])}</span></div>'
            f'<div style="border-left:4px solid rgba(255,255,255,.7);margin-left:20px;padding-top:6px">{rows}</div></div>'
            f'{foot("Source: " + s["source"], s.get("right", "Swipe"))}')


# Week in K-pop: paper page with a coloured masthead, big numbered stories
def _mast(t, s):
    return (f'<div style="margin:calc(-1 * var(--pt)) calc(-1 * var(--pr)) 0 calc(-1 * var(--pl));padding:var(--pt) var(--pr) 40px var(--pl);background:{t["bg"]};color:#fff;display:flex;flex-direction:column;gap:34px">'
            f'{top(t, s)}<div>'
            f'{U(64, "THE WEEK IN K-POP", "letter-spacing:-1px")}</div><span style="font-weight:700;font-size:28px;margin-top:-14px">{e(s.get("date", ""))}</span></div>')


def week_cover(s, t):
    nums = ''.join(f'<span style="width:130px;height:130px;border-radius:50%;border:5px solid {t["bg"]};color:{t["bg"]};display:flex;'
                   f'align-items:center;justify-content:center;font-family:U;font-weight:800;font-size:64px">{i}</span>' for i in (1, 2, 3))
    return light(t, f'{_mast(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:44px">{U(104, s["title"], "letter-spacing:-3px")}'
                    f'<div style="display:flex;gap:28px">{nums}</div><div style="font-size:36px;font-weight:500">{e(s["body"])}</div></div>'
                    f'{foot("Source: " + s["source"], s.get("cta", "Swipe"), t["ink"], "rgba(0,0,0,.15)")}')


def week_list(s, t):
    rows = ''.join(f'<div style="{vis(i, s)}display:flex;gap:34px;align-items:center;padding:34px 0;border-bottom:2px solid rgba(0,0,0,.12)">'
                   f'<span style="flex:none;width:130px;height:130px;border-radius:24px;background:{t["bg"]};color:#fff;display:flex;'
                   f'align-items:center;justify-content:center;font-family:U;font-weight:800;font-size:72px">{i}</span>'
                   f'<div>{U(54, r[0])}<div style="font-size:32px;font-weight:600;margin-top:10px;opacity:.8">{e(r[1])}</div></div></div>'
                   for i, r in enumerate(s['rows'], 1))
    return light(t, f'{_mast(t, s)}<div style="margin:auto 0">{rows}</div>'
                    f'{foot("Source: " + s["source"], s.get("right", "Swipe"), t["ink"], "rgba(0,0,0,.15)")}')


def week_vote(s, t):
    btn = ''.join(f'<div style="display:flex;align-items:center;gap:28px;background:#fff;color:{t["deep"]};border-radius:999px;padding:20px 40px 20px 20px">'
                  f'<span style="width:96px;height:96px;border-radius:50%;background:{t["bg"]};color:#fff;display:flex;align-items:center;'
                  f'justify-content:center;font-family:U;font-weight:800;font-size:50px">{i}</span>'
                  f'<span style="font-family:U;font-weight:800;font-size:46px">{e(x)}</span></div>' for i, x in enumerate(s['options'], 1))
    return (t['bg'], f'{top(t, s)}<div style="margin:auto 0;display:flex;flex-direction:column;gap:34px">{chip(s.get("kicker", "YOUR VOTE"), "#fff", t["deep"])}'
            f'{U(84, s["question"])}{btn}<div style="font-size:34px;font-weight:600">{e(s.get("sub", ""))}</div></div>'
            f'{foot("Source: " + s["source"], s["path"])}')


KINDS.update({k: v for k, v in dict(dyk_cover=dyk_cover, dyk_fact=dyk_fact, guess_cover=guess_cover, guess_clues=guess_clues,
              guess_reveal=guess_reveal, tot_cover=tot_cover, tot_round=tot_round, order_cover=order_cover, order_tiles=order_tiles,
              order_timeline=order_timeline, week_cover=week_cover, week_list=week_list, week_vote=week_vote).items()})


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
        r = KINDS[s['kind']](s, t)
        bg, inner = r if isinstance(r, tuple) else (t['bg'], r)
        jobs.append((page(1080, 1350, bg, inner), 1080, 1350, f'instagram_slide{i:02d}.jpg'))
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
