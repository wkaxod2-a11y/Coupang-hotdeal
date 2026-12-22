# -*- coding: utf-8 -*-
"""12/22 점심 회차 index.html 갱신 (20종)"""
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
STAMP = '2026-12-22 12:00'
ENDS = '12/23 07:00경'
items = json.load(open(os.path.join(BASE, 'chosen-1222-lunch.json'), encoding='utf-8'))['items']


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def stock_label(extra):
    if not extra:
        return ''
    t = extra.replace('(', ' · ').replace(')', '')
    return re.sub(r'\s+', ' ', t).strip(' ·')


def js_line(i):
    stock = stock_label(i.get('extra', ''))
    return ('  {id:"%s", cat:"%s", badge:"%s", name:"%s", was:%d, now:%d, pct:%d, wow:%d, wowLabel:"%s", '
            'wowPct:%d, reviews:"%s", sold:"%s", stock:"%s", ship:"%s", note:"%s", img:"%s", url:"%s"}'
            % (i['id'], i['cat'], esc(i['badge']), esc(i['name']), i['was'], i['now'], i['pct'],
               i['wow'], esc(i['wow_label']), i['wow_pct'], i['reviews'], i['sold'], esc(stock),
               esc(i['ship']), esc(i['point']), i['img'], i['url']))


arr = 'const ITEMS = [\n' + ',\n'.join(js_line(i) for i in items) + '\n];'

p = open(os.path.join(BASE, 'index.html'), encoding='utf-8').read()

p = re.sub(r'const ITEMS = \[.*?\n\];', lambda m: arr, p, flags=re.S)
p = re.sub(r'const STAMP = "[^"]*";', 'const STAMP = "%s";' % STAMP, p)
p = re.sub(r'const ENDS = "[^"]*";', 'const ENDS = "%s";' % ENDS, p)
p = re.sub(r'<p class="stamp" id="stamp">[^<]*</p>',
           '<p class="stamp" id="stamp">%s 기준 · 골드박스 %s 종료 예정 · 가격·재고는 실시간으로 바뀝니다</p>' % (STAMP, ENDS), p)
p = re.sub(r'표시된 가격은 \d{4}-\d{2}-\d{2} \d{2}:\d{2}에', '표시된 가격은 %s에' % STAMP, p)
p = re.sub(r'<p class="sub" id="sub">[^<]*</p>',
           '<p class="sub" id="sub">골드박스 실시간 특가 %d개 · 할인 폭 순</p>' % len(items), p)

open(os.path.join(BASE, 'index.html'), 'w', encoding='utf-8').write(p)

print('items', len(items))
print('stamp ok:', STAMP in p, '| ends ok:', ENDS in p)
print('old stamps left 1221 18:00:', p.count('2026-12-21 18:00'), '| 1221 12:00:', p.count('2026-12-21 12:00'))
print('foot:', re.search(r'표시된 가격은[^<]*', p).group(0)[:140])
print('gift banner:', p.count('Coupang-hotdeal/events/'))
print('pickle word:', p.count('피클') + p.count('까투리') + p.lower().count('pickle'))
print('img lines:', len(re.findall(r'img:"images/p\d\d\.jpg"', p)))
