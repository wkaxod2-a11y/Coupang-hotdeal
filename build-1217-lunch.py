# -*- coding: utf-8 -*-
"""12/17 점심 회차: 비서 3이 수집한 0-items.json -> chosen-1217-lunch.json"""
import json, os, re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, '..', '..',
                   'memory/clones/c990a64f-biseo378/pickle/2026-12-17-1206/received/0-items.json')

CAT = {'생활용품': 'life', '홈/키친': 'life', '가전디지털': 'tech',
       '푸드': 'food', '신선식품': 'food', '패션/뷰티': 'beauty', '완구/문구/도서': 'kids'}

raw = json.load(open(SRC, encoding='utf-8'))
assert len(raw) == 20, len(raw)

items = []
for n, r in enumerate(raw, 1):
    m = re.match(r'https://www\.coupang\.com/vp/products/(\d+)\?itemId=(\d+)&vendorItemId=(\d+)', r['url'])
    assert m, r['url']
    pid, iid, vid = m.group(1), m.group(2), m.group(3)
    assert 'lptag=AF2757752' in r['url'], r['url']
    assert r['cat'] in CAT, r['cat']
    assert '냄비' not in r['name'], r['name']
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

doc = dict(stamp='2026-12-17 12:00', items=items)
json.dump(doc, open(os.path.join(BASE, 'chosen-1217-lunch.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('items', len(items))
print(Counter(i['badge'] for i in items))
print('cat:', Counter(i['cat'] for i in items))
print('냄비 키워드:', [i['name'] for i in items if '냄비' in i['name']])
print('lptag all ok:', all('lptag=AF2757752' in i['url'] for i in items))
print('pct range', min(i['pct'] for i in items), max(i['pct'] for i in items))
print('wow_pct range', min(i['wow_pct'] for i in items), max(i['wow_pct'] for i in items))

prev = json.load(open(os.path.join(BASE, 'chosen-1216-evening.json'), encoding='utf-8'))['items']
pp = {i['pid']: i for i in prev}
same = [i['pid'] for i in items if i['pid'] in pp]
new = [i['pid'] for i in items if i['pid'] not in pp]
gone = [p for p in pp if p not in {i['pid'] for i in items}]
print('prev overlap', len(same), 'new', len(new), 'gone', len(gone))
json.dump({'same': same, 'new': new, 'gone': gone},
          open(os.path.join(BASE, '_tmp', 'overlap-1217l.json'), 'w'), ensure_ascii=False)
