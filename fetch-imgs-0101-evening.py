# -*- coding: utf-8 -*-
"""1/1 저녁 회차 이미지: 유지 18종은 12:00 이미지 재사용(pid 매칭), 신규 2종은 rankingbox.kr og:image 신규 수집"""
import json, os, re, shutil, subprocess, time, html
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
ev = json.load(open(os.path.join(BASE, 'chosen-0101-evening.json'), encoding='utf-8'))['items']
prev = json.load(open(os.path.join(BASE, 'chosen-0101-lunch.json'), encoding='utf-8'))['items']
pp = {i['pid']: i for i in prev}
os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)
bak = os.path.join(BASE, '_tmp', 'imgs-0101l-backup')
os.makedirs(bak, exist_ok=True)
# 백업: 직전(p01..p20 위치 기준) 이미지
for i in prev:
    src = os.path.join(BASE, i['img'])
    dst = os.path.join(bak, i['id'] + '.jpg')
    if os.path.exists(src) and not os.path.exists(dst):
        shutil.copyfile(src, dst)


def curl(url, out=None):
    cmd = ['curl', '-sL', '-m', '30', '-A', UA, '-w', '%{http_code}']
    if out:
        cmd += ['-o', out]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if out:
        return p.stdout.strip()[-3:], b''
    return p.stdout.strip()[-3:], p.stdout.encode('utf-8', 'ignore')


ok, fail, meta = [], [], []
for it in ev:
    dst = os.path.join(BASE, it['img'])
    if it['pid'] in pp:  # 유지 상품: 직전 위치(id)의 백업 이미지 재사용
        src = os.path.join(bak, pp[it['pid']]['id'] + '.jpg')
        shutil.copyfile(src, dst)
        meta.append(dict(id=it['id'], pid=it['pid'], name=it['name'], source='reuse', size=os.path.getsize(dst)))
        ok.append((it['id'], it['pid'], 'reuse', os.path.getsize(dst), it['name'][:40]))
        continue
    url = 'https://rankingbox.kr/products/%s' % it['pid']
    code, body = curl(url)
    h = body.decode('utf-8', 'ignore')
    m = re.search(r'og:image"\s+content="([^"]+)"', h) or re.search(r'property="og:image"\s+content="([^"]+)"', h)
    pick = html.unescape(m.group(1)) if m else ''
    t = re.search(r'<title>([^<]*)', h)
    title = html.unescape(t.group(1)) if t else ''
    row = dict(id=it['id'], pid=it['pid'], name=it['name'], title=title, code=code, og=pick)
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
        im.save(dst, 'JPEG', quality=84, optimize=True)
        row['source'] = 'fetch'
        meta.append(row)
        ok.append((it['id'], it['pid'], 'fetch', '%dx%d' % (w, h2), os.path.getsize(dst), title[:60]))
    except Exception as e:
        fail.append((it['id'], it['pid'], 'bad:%s' % e, code, title[:50], pick[:70]))
    time.sleep(0.8)

json.dump(meta, open(os.path.join(BASE, '_tmp', 'img-meta-0101e.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('OK', len(ok))
for r in ok:
    print(' ', r)
print('FAIL', len(fail))
for r in fail:
    print(' X', r)
try:
    ims = [Image.open(os.path.join(BASE, i['img'])).convert('RGB') for i in ev]
    sheet = Image.new('RGB', (5 * 210, 4 * 230), 'white')
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for k, im in enumerate(ims):
        x = (k % 5) * 210; y = (k // 5) * 230
        im2 = im.copy(); im2.thumbnail((200, 200))
        sheet.paste(im2, (x + 5, y + 22))
        d.text((x + 5, y + 4), '%s %s' % (ev[k]['id'], ev[k]['wow']), fill='black')
    sheet.save(os.path.join(BASE, '_tmp', 'sheet-0101e.jpg'), quality=82)
    print('sheet saved')
except Exception as e:
    print('sheet fail', e)
print('--- final image set')
for i in ev:
    p = os.path.join(BASE, i['img'])
    print(i['id'], i['pid'], os.path.getsize(p) if os.path.exists(p) else 'MISSING')
