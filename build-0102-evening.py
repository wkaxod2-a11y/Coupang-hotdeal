# -*- coding: utf-8 -*-
"""1/2 저녁 회차: downloads/coupang_hotdeal_20270102_1800/0-items.json -> chosen-0102-evening.json"""
import json, os, re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, '..', '..',
                   'downloads/coupang_hotdeal_20270102_1800/0-items.json')

CAT = {'생활용품': 'life', '홈/키친': 'life', '가전디지털': 'tech',
       '푸드': 'food', '신선식품': 'food', '패션/뷰티': 'beauty', '완구/문구/도서': 'kids'}

raw = json.load(open(SRC, encoding='utf-8'))
assert len(raw) == 20, len(raw)
assert [r['no'] for r in raw] == list(range(1, 21)), [r['no'] for r in raw]

items = []
for n, r in enumerate(raw, 1):
    m = re.match(r'https://www\.coupang\.com/vp/products/(\d+)\?itemId=(\d+)&vendorItemId=(\d+)&lptag=AF2757752$', r['url'])
    assert m, r['url']
    pid, iid, vid = m.group(1), m.group(2), m.group(3)
    assert pid == r['id'] and iid == r['itemId'] and vid == r['vendorItemId'], r['url']
    assert r['cat'] in CAT, r['cat']
    assert '냄비' not in r['name'] and '프라이팬' not in r['name'], r['name']
    assert 0 < r['wow'] <= r['sale'] < r['orig'], (r['no'], r['orig'], r['sale'], r['wow'])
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

assert len(set(i['pid'] for i in items)) == 20

doc = dict(stamp='2027-01-02 18:00', items=items)
json.dump(doc, open(os.path.join(BASE, 'chosen-0102-evening.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('items', len(items))
print(Counter(i['badge'] for i in items))
print('cat:', Counter(i['cat'] for i in items))
print('냄비 키워드:', [i['name'] for i in items if '냄비' in i['name'] or '프라이팬' in i['name']])
print('lptag all ok:', all('lptag=AF2757752' in i['url'] for i in items))
print('wow_pct range', min(i['wow_pct'] for i in items), max(i['wow_pct'] for i in items))
print('wow max', max(i['wow'] for i in items))
print('extra 표시:', [(i['id'], i['extra']) for i in items if i['extra']])
print('ship:', Counter(i['ship'] for i in items))

prevp = os.path.join(BASE, 'chosen-0102-lunch.json')
prev = json.load(open(prevp, encoding='utf-8'))['items']
pp = {i['pid']: i for i in prev}
cur = {i['pid'] for i in items}
same = [i['pid'] for i in items if i['pid'] in pp]
new = [(i['id'], i['pid'], i['name']) for i in items if i['pid'] not in pp]
gone = [(p, pp[p]['name']) for p in pp if p not in cur]
print('prev(1/2 12:00) overlap', len(same), 'new', len(new), 'gone', len(gone))
print('--- new')
for r in new:
    print('  ', r)
print('--- gone')
for r in gone:
    print('  ', r)
print('--- price/option changes among kept')
for i in items:
    if i['pid'] in pp:
        p = pp[i['pid']]
        if (p['was'], p['now'], p['wow'], p['sold'], p['name'], p['iid'], p['vid'], p['extra'], p['ship'], p['unit'], p['wow_pct'], p['pct']) != (i['was'], i['now'], i['wow'], i['sold'], i['name'], i['iid'], i['vid'], i['extra'], i['ship'], i['unit'], i['wow_pct'], i['pct']):
            print('  ', i['id'], i['name'][:24], '| was/now/wow', (p['was'], p['now'], p['wow']), '->', (i['was'], i['now'], i['wow']), '| sold', p['sold'], '->', i['sold'], '| extra', repr(p['extra']), '->', repr(i['extra']))
os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)
json.dump({'same': same, 'new': new, 'gone': gone},
          open(os.path.join(BASE, '_tmp', 'overlap-0102e.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
