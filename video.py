"""Vertical video (1080x1920, 9:16) for Reels, TikTok, Facebook Reels and YouTube Shorts.
Usage: python3 video.py spec.json outdir   ->  outdir/video_9x16.mp4 (no audio: add music in each app)
spec["video"] = [{"ig": 2, "dur": 2.5, "set": {...}, "fx": "countdown"|"timer"|null} | {"slide": {...}, "dur": 3}, ...]
"ig" reuses the Instagram slide n (same colour), "set" overrides its fields (ex: {"show": 1} for clues).
Safe zones: nothing under the top 170 px, the bottom 440 px or the right 150 px (app buttons and captions)."""
import sys, os, json, io, datetime, subprocess, tempfile
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

W, H, FPS, FADE = 1080, 1920, 30, 0.3
PAD = (170, 150, 440, 72)


def main(spec_path, out):
    spec = json.load(open(spec_path))
    day = datetime.date.fromisoformat(spec['id'][:10])
    first = 'pink' if (day - datetime.date(2026, 12, 22)).days % 2 == 0 else 'violet'
    other = 'violet' if first == 'pink' else 'pink'
    stills, scenes = [], []  # stills: (html, path); scenes: [(path, dur)], fx
    tmp = tempfile.mkdtemp()
    for k, sc in enumerate(spec['video']):
        if 'ig' in sc:
            n = sc['ig']; s = dict(spec['instagram'][n - 1], **sc.get('set', {}))
        else:
            n = k + 1; s = sc['slide']
        t = R.THEMES[s.get('theme', first if n % 2 else other)]
        for key in ('cta', 'right', 'path'):  # no "Swipe" in a video
            if s.get(key, 'Swipe').startswith('Swipe'):
                s[key] = 'kpopquiz.org'
        r = R.KINDS[s['kind']](s, t)
        bg, inner = r if isinstance(r, tuple) else (t['bg'], r)
        parts = []
        if sc.get('fx') == 'countdown':
            for i, num in enumerate((3, 2, 1)):
                r2 = R.KINDS[s['kind']](dict(s, badge=num), t); inner2 = r2[1] if isinstance(r2, tuple) else r2
                p = f'{tmp}/s{k}_{i}.jpg'; stills.append((R.page(W, H, bg, inner2, PAD), p)); parts.append((p, sc['dur'] / 3))
        else:
            p = f'{tmp}/s{k}.jpg'; stills.append((R.page(W, H, bg, inner, PAD), p)); parts.append((p, sc['dur']))
        scenes.append((parts, sc.get('fx')))
    exe = next((c for c in ['/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(c)), None)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        pg = b.new_page(viewport={'width': W, 'height': H})
        for h, p in stills:
            f = os.path.join(R.HERE, '_render.html'); open(f, 'w').write(h)
            pg.goto('file://' + f); pg.wait_for_timeout(400)
            Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save(p, quality=92)
        b.close()
    os.remove(os.path.join(R.HERE, '_render.html'))
    v = spec['video']
    same = lambda a, b: 'ig' in v[a] and v[a].get('ig') == v[b].get('ig')
    fade = [(0.04 if same(k, k + 1) else FADE) if k + 1 < len(v) else 0 for k in range(len(v))]  # cut inside a reveal
    clips = []
    for k, (parts, fx) in enumerate(scenes):
        reused = any(same(k, x) for x in range(len(v)) if x != k)
        segs = []
        for j, (p, d) in enumerate(parts):
            seg = f'{tmp}/c{k}_{j}.mp4'
            d2 = d + (fade[k] if j == len(parts) - 1 else 0)
            if fx == 'timer':  # white bar that empties over the scene
                vf = (f'[0:v]split[a][b];[b]crop=210:210:{(W - 210) // 2}:{(H - 210) // 2}[c];'
                      f'[a][1:v]overlay=x=\'-W*t/{d}\':y={H // 2 - 9}:eval=frame[d];[d][c]overlay={(W - 210) // 2}:{(H - 210) // 2},format=yuv420p')
                cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-t', str(d2), '-i', p, '-f', 'lavfi', '-t', str(d2),
                       '-i', f'color=c=white:s={W}x18:r={FPS}', '-filter_complex', vf]
            elif fx is None and len(parts) == 1 and not reused:  # slow push-in
                fr = int(d2 * FPS)
                vf = f'scale=2160:-1,zoompan=z=\'1+0.03*on/{fr}\':x=\'iw/2-iw/zoom/2\':y=\'ih/2-ih/zoom/2\':d={fr}:s={W}x{H}:fps={FPS},format=yuv420p'
                cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-vf', vf, '-frames:v', str(fr)]
            else:
                cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-t', str(d2), '-i', p, '-vf', 'format=yuv420p']
            subprocess.run(cmd + ['-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', seg], check=True)
            segs.append(seg)
        if len(segs) == 1:
            clips.append((segs[0], parts[0][1]))
        else:
            lst = f'{tmp}/l{k}.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in segs))
            c = f'{tmp}/c{k}.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', c], check=True)
            clips.append((c, sum(d for _, d in parts)))
    inputs, fc, last, off = [], [], '0:v', 0.0
    for c, _ in clips:
        inputs += ['-i', c]
    for i in range(1, len(clips)):
        off += clips[i - 1][1]
        fc.append(f'[{last}][{i}:v]xfade=transition=fade:duration={fade[i - 1]}:offset={off:.3f}[v{i}]'); last = f'v{i}'
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, 'video_9x16.mp4')
    m = ['-filter_complex', ';'.join(fc), '-map', f'[{last}]'] if fc else []
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + m + ['-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
    for k, (parts, _) in enumerate(scenes):  # first still of each scene, for review
        Image.open(parts[0][0]).save(os.path.join(out, f'video_frame{k + 1:02d}.jpg'), quality=85)
    print(dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
