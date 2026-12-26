# -*- coding: utf-8 -*-
"""12/26 저녁 회차: downloads/coupang_hotdeal_20261226_1800/items.json -> chosen-1226-evening.json"""
import json, os, re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, '..', '..',
                   'downloads/coupang_hotdeal_20261226_1800/items.json')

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

doc = dict(stamp='2026-12-26 18:00', items=items)
json.dump(doc, open(os.path.join(BASE, 'chosen-1226-evening.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('items', len(items))
print(Counter(i['badge'] for i in items))
print('cat:', Counter(i['cat'] for i in items))
print('냄비 키워드:', [i['name'] for i in items if '냄비' in i['name'] or '프라이팬' in i['name']])
print('lptag all ok:', all('lptag=AF2757752' in i['url'] for i in items))
print('pct range', min(i['pct'] for i in items), max(i['pct'] for i in items))
print('wow_pct range', min(i['wow_pct'] for i in items), max(i['wow_pct'] for i in items))
print('extra 표시:', [(i['id'], i['extra']) for i in items if i['extra']])

prevp = os.path.join(BASE, 'chosen-1226-lunch.json')
prev = json.load(open(prevp, encoding='utf-8'))['items']
pp = {i['pid']: i for i in prev}
cur = {i['pid'] for i in items}
same = [i['pid'] for i in items if i['pid'] in pp]
new = [(i['id'], i['pid'], i['name']) for i in items if i['pid'] not in pp]
gone = [(p, pp[p]['name']) for p in pp if p not in cur]
print('prev(12:00) overlap', len(same), 'new', len(new), 'gone', len(gone))
print('--- new')
for r in new:
    print('  ', r)
print('--- gone')
for r in gone:
    print('  ', r)
print('--- kept: id old->new, changes')
for i in items:
    if i['pid'] in pp:
        o = pp[i['pid']]
        ch = []
        if o['name'] != i['name']: ch.append('name')
        if o['now'] != i['now']: ch.append('now %d->%d' % (o['now'], i['now']))
        if o['wow'] != i['wow']: ch.append('wow %d->%d' % (o['wow'], i['wow']))
        if o['pct'] != i['pct']: ch.append('pct %d->%d' % (o['pct'], i['pct']))
        if o['wow_pct'] != i['wow_pct']: ch.append('wow_pct %d->%d' % (o['wow_pct'], i['wow_pct']))
        if o['sold'] != i['sold']: ch.append('sold %s->%s' % (o['sold'], i['sold']))
        if o['extra'] != i['extra']: ch.append('extra %r->%r' % (o['extra'], i['extra']))
        print('  ', i['id'], '<-', o['id'], i['pid'], ch)
os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)
json.dump({'same': same, 'new': new, 'gone': gone},
          open(os.path.join(BASE, '_tmp', 'overlap-1226e.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
