# -*- coding: utf-8 -*-
"""12/16 점심 회차 이미지: 20종 전면 교체 — rankingbox.kr og:image(쿠팡 CDN) 수집"""
import json, os, re, shutil, subprocess, time, html
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
ev = json.load(open(os.path.join(BASE, 'chosen-1216-lunch.json'), encoding='utf-8'))['items']

snap = os.path.join(BASE, '_tmp', 'prev-img-1215e')
os.makedirs(snap, exist_ok=True)
for i in ev:
    src = os.path.join(BASE, i['img'])
    dst = os.path.join(snap, i['id'] + '.jpg')
    if os.path.exists(src) and not os.path.exists(dst):
        shutil.copy2(src, dst)

todo = ev


def curl(url, out=None):
    cmd = ['curl', '-sL', '-m', '30', '-A', UA, '-w', '%{http_code}']
    if out:
        cmd += ['-o', out]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if out:
        return p.stdout.strip()[-3:], b''
    return p.stdout.strip()[-3:], p.stdout.encode('utf-8', 'ignore')


ok, fail = [], []
for it in todo:
    url = 'https://rankingbox.kr/products/%s' % it['pid']
    code, body = curl(url)
    h = body.decode('utf-8', 'ignore')
    m = re.search(r'og:image"\s+content="([^"]+)"', h) or re.search(r'property="og:image"\s+content="([^"]+)"', h)
    pick = html.unescape(m.group(1)) if m else ''
    title = re.search(r'<title>([^<]*)', h)
    title = title.group(1) if title else ''
    if not pick or 'coupangcdn.com' not in pick:
        fail.append((it['id'], it['pid'], 'no-img', code, title[:60], pick[:70]))
        time.sleep(0.8)
        continue
    raw = os.path.join(BASE, '_tmp', it['id'] + '.raw')
    c2, _ = curl(pick, raw)
    try:
        im = Image.open(raw).convert('RGB')
        w, h2 = im.size
        im.thumbnail((400, 400), Image.LANCZOS)
        out = os.path.join(BASE, it['img'])
        im.save(out, 'JPEG', quality=84, optimize=True)
        ok.append((it['id'], '%dx%d' % (w, h2), os.path.getsize(out), title[:50]))
    except Exception as e:
        fail.append((it['id'], it['pid'], 'bad:%s' % e, code, title[:50], pick[:70]))
    time.sleep(0.8)

print('OK', len(ok))
for r in ok:
    print(' ', r)
print('FAIL', len(fail))
for r in fail:
    print('  X', r)

print('--- final image set')
for i in ev:
    p = os.path.join(BASE, i['img'])
    print(i['id'], i['pid'], os.path.getsize(p) if os.path.exists(p) else 'MISSING')
