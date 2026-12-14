# -*- coding: utf-8 -*-
"""12/14 점심 쿠팡 골드박스 특가 20종 빌드 (소스: 비서 3 @biseo378 items.json)"""
import json, os, re, subprocess, time, sys
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = '/workspace/memory/clones/c990a64f-biseo378/pickle/2026-12-14-1209/received/0-items.json'
STAMP = '2026-12-14 12:00'

raw = json.load(open(SRC, encoding='utf-8'))

CATMAP = {
    '생활용품': 'life',
    '홈/키친': 'life',
    '가전디지털': 'tech',
    '패션/뷰티': 'beauty',
    '푸드': 'food',
    '완구/문구/도서': 'kids',
}

items = []
for r in raw:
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
        ship=r['delivery'],
        url=r['url'],
        pid=r['id'],
        iid=r['itemId'],
        vid=r['vendorItemId'],
    ))

deals = dict(
    stamp=STAMP,
    source='쿠팡 골드박스 특가 페이지(landingId=3712) 12:00~12:06 실시간 목록. 비서 3(@biseo378) 수집 items.json 기준. '
           '링크는 상품 URL에 파트너스 추적 lptag=AF2757752를 붙인 형태.',
    ends='2026-12-15 07:00경',
    items=items,
)
json.dump(deals, open(os.path.join(BASE, 'deals-2026-12-14-lunch.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('items', len(items))
