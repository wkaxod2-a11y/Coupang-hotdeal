# -*- coding: utf-8 -*-
"""12/24 저녁 회차 이미지: 유지 16종은 직전(점심) 슬롯 이미지 재사용, 신규 4종만 rankingbox.kr og:image 수집"""
import json, os, re, subprocess, time, html, shutil
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
ev = json.load(open(os.path.join(BASE, 'chosen-1224-evening.json'), encoding='utf-8'))['items']
prevmap = json.load(open(os.path.join(BASE, '_tmp', 'prev-img-map-1224e.json'), encoding='utf-8'))
os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)

# 1) snapshot old images by pid before overwriting slots
snap = os.path.join(BASE, '_tmp', 'prev-img-1224e')
os.makedirs(snap, exist_ok=True)
for pid, img in prevmap.items():
    src = os.path.join(BASE, img)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(snap, pid + '.jpg'))


def curl(url, out=None):
    cmd = ['curl', '-sL', '-m', '30', '-A', UA, '-w', '%{http_code}']
    if out:
        cmd += ['-o', out]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if out:
        return p.stdout.strip()[-3:], b''
    return p.stdout.strip()[-3:], p.stdout.encode('utf-8', 'ignore')


ok, fail, meta, reused = [], [], [], []
for it in ev:
    out = os.path.join(BASE, it['img'])
    if it['pid'] in prevmap and os.path.exists(os.path.join(snap, it['pid'] + '.jpg')):
        shutil.copy2(os.path.join(snap, it['pid'] + '.jpg'), out)
        reused.append((it['id'], it['pid'], prevmap[it['pid']], os.path.getsize(out)))
        continue
    url = 'https://rankingbox.kr/products/%s' % it['pid']
    code, body = curl(url)
    h = body.decode('utf-8', 'ignore')
    m = re.search(r'og:image"\s+content="([^"]+)"', h) or re.search(r'property="og:image"\s+content="([^"]+)"', h)
    pick = html.unescape(m.group(1)) if m else ''
    t = re.search(r'<title>([^<]*)', h)
    title = html.unescape(t.group(1)) if t else ''
    meta.append(dict(id=it['id'], pid=it['pid'], name=it['name'], title=title, code=code, og=pick))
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
        im.save(out, 'JPEG', quality=84, optimize=True)
        ok.append((it['id'], it['pid'], '%dx%d' % (w, h2), os.path.getsize(out), title[:70]))
    except Exception as e:
        fail.append((it['id'], it['pid'], 'bad:%s' % e, code, title[:50], pick[:70]))
    time.sleep(0.8)

json.dump(meta, open(os.path.join(BASE, '_tmp', 'img-meta-1224e.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('REUSED', len(reused))
for r in reused:
    print('  =', r)
print('OK(new)', len(ok))
for r in ok:
    print('  +', r)
print('FAIL', len(fail))
for r in fail:
    print(' X', r)
print('--- final image set')
for i in ev:
    p = os.path.join(BASE, i['img'])
    print(i['id'], i['pid'], os.path.getsize(p) if os.path.exists(p) else 'MISSING')
