# -*- coding: utf-8 -*-
"""12/24 저녁 회차: 비서 3이 수집한 0-items.json -> chosen-1224-evening.json"""
import json, os, re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, '..', '..',
                   'memory/clones/c990a64f-biseo378/pickle/2026-12-24-1429/received/0-items.json')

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

doc = dict(stamp='2026-12-24 18:00', items=items)
json.dump(doc, open(os.path.join(BASE, 'chosen-1224-evening.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('items', len(items))
print(Counter(i['badge'] for i in items))
print('cat:', Counter(i['cat'] for i in items))
print('냄비 키워드:', [i['name'] for i in items if '냄비' in i['name'] or '프라이팬' in i['name']])
print('lptag all ok:', all('lptag=AF2757752' in i['url'] for i in items))
print('pct range', min(i['pct'] for i in items), max(i['pct'] for i in items))
print('wow_pct range', min(i['wow_pct'] for i in items), max(i['wow_pct'] for i in items))
print('extra 표시:', [(i['id'], i['extra']) for i in items if i['extra']])

prevp = os.path.join(BASE, 'chosen-1224-lunch.json')
prev = json.load(open(prevp, encoding='utf-8'))['items']
pp = {i['pid']: i for i in prev}
same = [i['pid'] for i in items if i['pid'] in pp]
new = [(i['id'], i['pid'], i['name']) for i in items if i['pid'] not in pp]
gone = [(p, pp[p]['name']) for p in pp if p not in {i['pid'] for i in items}]
print('prev overlap', len(same), 'new', len(new), 'gone', len(gone))
print('NEW:', new)
print('GONE:', gone)
changed = []
for i in items:
    if i['pid'] in pp:
        p = pp[i['pid']]
        diffs = [k for k in ('name', 'was', 'now', 'pct', 'wow', 'wow_pct', 'unit', 'ship', 'reviews', 'sold', 'iid', 'vid', 'extra', 'point')
                 if i.get(k) != p.get(k)]
        if diffs:
            changed.append((i['id'], i['name'][:40], diffs,
                            {k: (p.get(k), i.get(k)) for k in diffs}))
print('CHANGED retained:', len(changed))
for c in changed:
    print('  *', c[0], c[1], c[2], '|', {k: v for k, v in c[3].items() if k != 'name'})
print('slot moves (retained):', [(i['id'], 'was ' + pp[i['pid']]['id']) for i in items if i['pid'] in pp and pp[i['pid']]['id'] != i['id']])
os.makedirs(os.path.join(BASE, '_tmp'), exist_ok=True)
json.dump({'same': same,
           'new': new,
           'gone': gone,
           'changed': [dict(id=c[0], diffs={k: list(v) for k, v in c[3].items()}) for c in changed]},
          open(os.path.join(BASE, '_tmp', 'overlap-1224e.json'), 'w', encoding='utf-8'), ensure_ascii=False)
# old pid -> old img path (for image reuse)
json.dump({i['pid']: i['img'] for i in prev},
          open(os.path.join(BASE, '_tmp', 'prev-img-map-1224e.json'), 'w', encoding='utf-8'), ensure_ascii=False)
