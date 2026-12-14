# -*- coding: utf-8 -*-
"""12/14 저녁 쿠팡 골드박스 특가 20종 빌드 (소스: 비서 3 @biseo378 items.json 18:10 수신)"""
import json, os, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = '/workspace/memory/clones/c990a64f-biseo378/pickle/2026-12-14-1810/received/0-items.json'
STAMP = '2026-12-14 18:00'

raw = json.load(open(SRC, encoding='utf-8'))

CATMAP = {
    '생활용품': 'life',
    '홈/키친': 'life',
    '가전디지털': 'tech',
    '패션/뷰티': 'beauty',
    '푸드': 'food',
    '완구/문구/도서': 'kids',
}

# 점심(12:00) 회차 이미지 재사용 매핑: (pid, iid, vid) -> 점심 id
lunch = {i['id']: i for i in json.load(open(os.path.join(BASE, 'deals-2026-12-14-lunch.json'), encoding='utf-8'))['items']}
lunch_by_key = {(i['pid'], i['iid'], i['vid']): i['id'] for i in lunch.values()}

items = []
for r in raw:
    key = (r['id'], r['itemId'], r['vendorItemId'])
    items.append(dict(
        id='p%02d' % r['no'],
        cat=CATMAP[r['cat']],
        badge='%s · 골드박스' % r['cat'],
        name=r['name'],
        was=r['orig'],
        now=r['sale'],
        pct=r['rate'],
        wow=r['wow'],
        wow_label=r['wow_label'],
        wow_pct=r['wow_pct'],
        reviews=r['rating'],
        sold=r['sold'],
        unit=r['unit'],
        point=r['point'],
        extra=r['extra'],
        ship=r['delivery'],
        url=r['url'],
        pid=r['id'],
        iid=r['itemId'],
        vid=r['vendorItemId'],
        reuse=lunch_by_key.get(key),
        img='images/%s.jpg' % ('p%02d' % r['no']),
    ))

os.makedirs(os.path.join(BASE, 'images-evening'), exist_ok=True)
need = []
for it in items:
    if it['reuse']:
        shutil.copyfile(os.path.join(BASE, 'images', it['reuse'] + '.jpg'),
                        os.path.join(BASE, 'images-evening', it['id'] + '.jpg'))
    else:
        need.append(it)

json.dump(dict(stamp=STAMP, items=items), open(os.path.join(BASE, 'chosen-1214-evening.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('items', len(items), 'reused', len(items) - len(need))
for it in need:
    print(' NEED', it['id'], it['pid'], it['iid'], it['name'][:45])
