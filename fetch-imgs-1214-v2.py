# -*- coding: utf-8 -*-
"""12/14 점심 회차 상품 이미지 수집 v2 — badakga.com/p/{pid}-{iid}/ 메인 이미지(alt=상품명) 기준"""
import json, os, re, subprocess, time, html
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
items = json.load(open(os.path.join(BASE, 'chosen-1214-lunch.json'), encoding='utf-8'))['items']

def curl(url, out=None):
    cmd = ['curl', '-sL', '-m', '30', '-A', UA, '-w', '%{http_code}']
    if out:
        cmd += ['-o', out]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if out:
        return p.stdout.strip()[-3:], b''
    return p.stdout.strip()[-3:], p.stdout.encode('utf-8', 'ignore')

def norm(s):
    return re.sub(r'[^0-9a-z가-힣]', '', s.lower())

ok, fail = [], []
for it in items:
    url = 'https://badakga.com/p/%s-%s/' % (it['pid'], it['iid'])
    code, body = curl(url)
    h = body.decode('utf-8', 'ignore')
    title = re.search(r'<title>([^<]*)', h)
    title = title.group(1) if title else ''
    imgs = re.findall(r'<img src="([^"]+)" alt="([^"]*)"', h)
    pick = None
    for src, alt in imgs:
        if norm(it['name'])[:12] and norm(it['name'])[:12] in norm(alt):
            pick = src
            break
    if not pick:
        for src, alt in imgs:
            if 'ads-partners.coupang.com/image1' in src:
                pick = src
                break
    if not pick:
        fail.append((it['id'], it['pid'], 'no-img', title[:50]))
        time.sleep(1.0)
        continue
    raw = os.path.join(BASE, '_tmp', it['id'] + '.raw')
    curl(html.unescape(pick), raw)
    try:
        im = Image.open(raw).convert('RGB')
        im.thumbnail((400, 400), Image.LANCZOS)
        im.save(os.path.join(BASE, 'images', it['id'] + '.jpg'), 'JPEG', quality=84, optimize=True)
        it['img'] = 'images/%s.jpg' % it['id']
        ok.append((it['id'], os.path.getsize(os.path.join(BASE, 'images', it['id'] + '.jpg')), title[:45]))
    except Exception as e:
        fail.append((it['id'], it['pid'], 'bad:%s' % e, title[:40]))
    time.sleep(1.0)

json.dump(dict(stamp='2026-12-14 12:00', items=items),
          open(os.path.join(BASE, 'chosen-1214-lunch.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('OK', len(ok), 'FAIL', len(fail))
for r in ok:
    print(' ', r[0], r[1], '|', r[2])
for r in fail:
    print(' FAIL', r)
