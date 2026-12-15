# -*- coding: utf-8 -*-
"""12/15 점심 회차: 비서 3이 수집한 0-items.json -> chosen-1215-lunch.json"""
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, '..', '..',
                   'memory/clones/c990a64f-biseo378/pickle/2026-12-15-1214/received/0-items.json')

CAT = {'생활용품': 'life', '홈/키친': 'life', '가전디지털': 'tech',
       '푸드': 'food', '패션/뷰티': 'beauty', '완구/문구/도서': 'kids'}

raw = json.load(open(SRC, encoding='utf-8'))
items = []
for n, r in enumerate(raw, 1):
    m = re.match(r'https://www\.coupang\.com/vp/products/(\d+)\?itemId=(\d+)&vendorItemId=(\d+)', r['url'])
    pid, iid, vid = m.group(1), m.group(2), m.group(3)
    items.append(dict(
        id='p%02d' % n,
        cat=CAT[r['cat']],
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
        pid=pid, iid=iid, vid=vid,
        img='images/%s.jpg' % ('p%02d' % n),
    ))

doc = dict(stamp='2026-12-15 12:00', items=items)
json.dump(doc, open(os.path.join(BASE, 'chosen-1215-lunch.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('items', len(items))
from collections import Counter
print(Counter(i['cat'] for i in items))
print(Counter(i['badge'] for i in items))
print('냄비/세트 키워드:', [i['name'] for i in items if '냄비' in i['name'] or '세트' in i['name']])
print('max pct', max(i['pct'] for i in items), 'min', min(i['pct'] for i in items))
