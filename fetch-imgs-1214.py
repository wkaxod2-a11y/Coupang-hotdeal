# -*- coding: utf-8 -*-
"""12/14 점심 회차 상품 이미지 수집 (4uprice.com 상품ID 페이지 → 쿠팡 파트너스 이미지 프록시 → static.coupangcdn.com)"""
import json, os, re, subprocess, time
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
items = json.load(open(os.path.join(BASE, 'deals-2026-12-14-lunch.json'), encoding='utf-8'))['items']
os.makedirs(os.path.join(BASE, 'images'), exist_ok=True)

def get(url, out=None):
    cmd = ['curl', '-sL', '-m', '30', '-A', UA, '-w', '%{http_code}']
    if out:
        cmd += ['-o', out]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if out:
        return p.stdout.strip()[-3:], (open(out, 'rb').read() if os.path.exists(out) else b'')
    return p.stdout.strip()[-3:], p.stdout.encode('utf-8', 'ignore')

ok, fail = [], []
for it in items:
    pid = it['pid']
    code, body = get('https://4uprice.com/products/p-%s' % pid)
    html = body.decode('utf-8', 'ignore') if body else ''
    title = re.search(r'<title>([^<]*)', html)
    title = title.group(1) if title else ''
    m = re.search(r'https://ads-partners\.coupang\.com/image1/[^\s"\'\\]+', html)
    if not m:
        fail.append((it['id'], pid, 'no-image-url', title[:60]))
        time.sleep(1.2)
        continue
    tmp = os.path.join(BASE, '_tmp', it['id'] + '.raw')
    code2, raw = get(m.group(0).replace('&amp;', '&'), tmp)
    try:
        im = Image.open(tmp).convert('RGB')
        im.thumbnail((400, 400), Image.LANCZOS)
        im.save(os.path.join(BASE, 'images', it['id'] + '.jpg'), 'JPEG', quality=84, optimize=True)
        it['img'] = 'images/%s.jpg' % it['id']
        ok.append((it['id'], pid, title[:50], os.path.getsize(os.path.join(BASE, 'images', it['id'] + '.jpg'))))
    except Exception as e:
        fail.append((it['id'], pid, 'bad-image:%s' % e, title[:60]))
    time.sleep(1.2)

json.dump(dict(stamp='2026-12-14 12:00', items=items),
          open(os.path.join(BASE, 'chosen-1214-lunch.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('OK', len(ok))
for r in ok:
    print(' ', r[0], r[1], r[3], '|', r[2])
print('FAIL', len(fail))
for r in fail:
    print(' ', r)
