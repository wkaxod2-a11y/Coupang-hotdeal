# -*- coding: utf-8 -*-
"""12/18 저녁 회차 이미지: 20종 재확인 — rankingbox.kr og:image(쿠팡 CDN) 수집
직전 회차와 같은 상품은 기존 이미지를 백업해 두고, 새로 받은 이미지가 실패하면 기존 것을 유지."""
import json, os, re, shutil, subprocess, time, html
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
ev = json.load(open(os.path.join(BASE, 'chosen-1218-evening.json'), encoding='utf-8'))['items']

# 직전 회차 pid -> 이미지 경로 (같은 상품이면 기존 이미지가 정답)
prev = json.load(open(os.path.join(BASE, 'chosen-1218-lunch.json'), encoding='utf-8'))['items']
prev_img = {i['pid']: i['img'] for i in prev}

snap = os.path.join(BASE, '_tmp', 'prev-img-1218l')
os.makedirs(snap, exist_ok=True)
for it in ev:
    if it['pid'] in prev_img:
        src = os.path.join(BASE, prev_img[it['pid']])
        dst = os.path.join(snap, it['id'] + '.jpg')
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)


def curl(url, out=None):
    cmd = ['curl', '-sL', '-m', '30', '-A', UA, '-w', '%{http_code}']
    if out:
        cmd += ['-o', out]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if out:
        return p.stdout.strip()[-3:], b''
    return p.stdout.strip()[-3:], p.stdout.encode('utf-8', 'ignore')


ok, fail, kept, meta = [], [], [], []
for it in ev:
    url = 'https://rankingbox.kr/products/%s' % it['pid']
    code, body = curl(url)
    h = body.decode('utf-8', 'ignore')
    m = re.search(r'og:image"\s+content="([^"]+)"', h) or re.search(r'property="og:image"\s+content="([^"]+)"', h)
    pick = html.unescape(m.group(1)) if m else ''
    t = re.search(r'<title>([^<]*)', h)
    title = html.unescape(t.group(1)) if t else ''
    meta.append(dict(id=it['id'], pid=it['pid'], name=it['name'], title=title, code=code, og=pick))
    snapimg = os.path.join(snap, it['id'] + '.jpg')
    if not pick or 'coupangcdn.com' not in pick:
        fail.append((it['id'], it['pid'], 'no-img', code, title[:60], pick[:70]))
        if os.path.exists(snapimg):
            shutil.copy2(snapimg, os.path.join(BASE, it['img']))
            kept.append(it['id'])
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
        ok.append((it['id'], it['pid'], '%dx%d' % (w, h2), os.path.getsize(out), title[:60]))
    except Exception as e:
        fail.append((it['id'], it['pid'], 'bad:%s' % e, code, title[:50], pick[:70]))
        if os.path.exists(snapimg):
            shutil.copy2(snapimg, os.path.join(BASE, it['img']))
            kept.append(it['id'])
    time.sleep(0.8)

json.dump(meta, open(os.path.join(BASE, '_tmp', 'img-meta-1218e.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('OK', len(ok))
for r in ok:
    print(' ', r)
print('FAIL', len(fail))
for r in fail:
    print(' X', r)
print('kept previous image for', kept)
print('--- final image set')
for i in ev:
    p = os.path.join(BASE, i['img'])
    print(i['id'], i['pid'], os.path.getsize(p) if os.path.exists(p) else 'MISSING')
