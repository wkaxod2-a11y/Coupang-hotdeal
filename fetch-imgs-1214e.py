# -*- coding: utf-8 -*-
"""12/14 저녁 회차 신규 4종 이미지 수집 (badakga.com/p/{pid}-{iid}/ 메인 이미지)"""
import json, os, re, subprocess, time, html
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
doc = json.load(open(os.path.join(BASE, 'chosen-1214-evening.json'), encoding='utf-8'))
items = [i for i in doc['items'] if not i.get('reuse')]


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


os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)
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
        fail.append((it['id'], it['pid'], 'no-img', code, title[:60], len(imgs)))
        time.sleep(1.2)
        continue
    raw = os.path.join(BASE, '_tmp', it['id'] + '.raw')
    c2, _ = curl(html.unescape(pick), raw)
    try:
        im = Image.open(raw).convert('RGB')
        im.thumbnail((400, 400), Image.LANCZOS)
        out = os.path.join(BASE, 'images-evening', it['id'] + '.jpg')
        im.save(out, 'JPEG', quality=84, optimize=True)
        ok.append((it['id'], os.path.getsize(out), title[:50]))
    except Exception as e:
        fail.append((it['id'], it['pid'], 'bad:%s' % e, code, title[:40]))
    time.sleep(1.2)

print('OK', len(ok))
for r in ok:
    print(' ', r)
print('FAIL', len(fail))
for r in fail:
    print(' ', r)
