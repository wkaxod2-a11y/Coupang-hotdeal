# -*- coding: utf-8 -*-
"""12/27 저녁 회차: downloads/coupang_hotdeal_20261227_1800/0-items.json -> chosen-1227-evening.json"""
import json, os, re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, '..', '..',
                   'downloads/coupang_hotdeal_20261227_1800/0-items.json')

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

doc = dict(stamp='2026-12-27 18:00', items=items)
json.dump(doc, open(os.path.join(BASE, 'chosen-1227-evening.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('items', len(items))
print(Counter(i['badge'] for i in items))
print('cat:', Counter(i['cat'] for i in items))
print('냄비 키워드:', [i['name'] for i in items if '냄비' in i['name'] or '프라이팬' in i['name']])
print('lptag all ok:', all('lptag=AF2757752' in i['url'] for i in items))
print('pct range', min(i['pct'] for i in items), max(i['pct'] for i in items))
print('wow_pct range', min(i['wow_pct'] for i in items), max(i['wow_pct'] for i in items))
print('extra 표시:', [(i['id'], i['extra']) for i in items if i['extra']])

prevp = os.path.join(BASE, 'chosen-1227-lunch.json')
prev = json.load(open(prevp, encoding='utf-8'))['items']
pp = {i['pid']: i for i in prev}
cur = {i['pid'] for i in items}
same = [i['pid'] for i in items if i['pid'] in pp]
new = [(i['id'], i['pid'], i['name']) for i in items if i['pid'] not in pp]
gone = [(p, pp[p]['name']) for p in pp if p not in cur]
print('prev(12-27 12:00) overlap', len(same), 'new', len(new), 'gone', len(gone))
print('--- new')
for r in new:
    print('  ', r)
print('--- gone')
for r in gone:
    print('  ', r)

# retained items whose fields changed vs lunch
print('--- retained changed fields (lunch -> evening)')
changed = {}
for i in items:
    if i['pid'] not in pp:
        continue
    o = pp[i['pid']]
    diff = {}
    for k in ('name', 'was', 'now', 'pct', 'wow', 'wow_pct', 'reviews', 'sold', 'unit', 'extra', 'ship', 'iid', 'vid', 'point'):
        if o.get(k) != i.get(k):
            diff[k] = [o.get(k), i.get(k)]
    if diff:
        changed[i['pid']] = diff
        print(' ', i['id'], i['name'][:40])
        for k, v in diff.items():
            print('     ', k, ':', v[0], '->', v[1])
print('changed count', len(changed), 'active/id changes:', sum(1 for d in changed.values() if 'iid' in d or 'vid' in d))

# sold% direction among retained
down, up = [], []
for i in items:
    if i['pid'] not in pp:
        continue
    o = pp[i['pid']]
    a = int(o['sold'].rstrip('%')); b = int(i['sold'].rstrip('%'))
    (up if b >= a else down).append((i['id'], i['name'][:30], o['sold'], i['sold']))
print('sold down:', len(down))
for r in down:
    print('  ', r)
print('sold same/up:', len(up))

os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)
json.dump({'same': same, 'new': new, 'gone': gone,
           'changed': {pp_pid: {'id': [i['id'] for i in items if i['pid'] == pp_pid][0],
                                'name': [i['name'] for i in items if i['pid'] == pp_pid][0],
                                'diff': d} for pp_pid, d in changed.items()}},
          open(os.path.join(BASE, '_tmp', 'overlap-1227e.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
