# -*- coding: utf-8 -*-
"""12/14 점심 회차 index.html 갱신 (20종 + WOW가·특징·리뷰/판매 표기)"""
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
STAMP = '2026-12-14 12:00'
ENDS = '12/15 07:00경'
items = json.load(open(os.path.join(BASE, 'chosen-1214-lunch.json'), encoding='utf-8'))['items']

def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')

def js_line(i):
    return ('  {id:"%s", cat:"%s", badge:"%s", name:"%s", was:%d, now:%d, pct:%d, wow:%d, wowLabel:"%s", '
            'wowPct:%d, reviews:"%s", sold:"%s", ship:"%s", note:"%s", img:"%s", url:"%s"}'
            % (i['id'], i['cat'], esc(i['badge']), esc(i['name']), i['was'], i['now'], i['pct'],
               i['wow'], esc(i['wow_label']), i['wow_pct'], i['reviews'], i['sold'],
               esc(i['ship']), esc(i['point']), i['img'], i['url']))

arr = 'const ITEMS = [\n' + ',\n'.join(js_line(i) for i in items) + '\n];'

CARD = '''function card(it){
  const pos = Math.max(8, Math.min(96, it.pct));
  const bar = it.pct > 0 ? `
    <div class="bar-box">
      <div class="bar-head"><span>정가 대비 할인</span><span class="down">${it.pct}% ↓</span></div>
      <div class="bar"><span class="knob" style="left:${pos}%"></span></div>
      <div class="bar-ends"><span>정가 ${won(it.was)}</span><span>지금 ${won(it.now)}</span></div>
    </div>` : '';
  return `
  <article class="card">
    <div class="top">
      <div class="thumb"><img src="${it.img}" alt="${it.name.replace(/"/g,'')}" loading="lazy"></div>
      <div class="meta">
        <span class="badge">${it.badge}</span>
        <p class="name">${it.name}</p>
        <div class="price">
          ${it.pct > 0 ? `<span class="pct">${it.pct}%</span>` : ''}
          <span class="now">${won(it.now)}</span>
          <span class="was">${won(it.was)}</span>
        </div>
        <p class="wow"><b>${it.wowLabel}</b> ${won(it.wow)} <span>정가 대비 ${it.wowPct}%</span></p>
      </div>
    </div>
${bar}
    <p class="note">${it.note}</p>

    <p class="ship">${it.ship}<span class="dot">·</span>리뷰 ${it.reviews}<span class="dot">·</span>판매 ${it.sold}</p>

    <div class="acts">
      <a class="buy" href="${it.url}" target="_blank" rel="noopener">🛒 쿠팡 특가 보러가기</a>
      <button class="copy" data-url="${it.url}">🔗 복사</button>
    </div>
    <div class="linkrow" hidden>
      <input readonly value="${it.url}" aria-label="쿠팡 링크">
      <span class="hint">주소를 길게 눌러 복사할 수 있어요</span>
    </div>
  </article>`;
}'''

p = open(os.path.join(BASE, 'index.html'), encoding='utf-8').read()

p = re.sub(r'const ITEMS = \[.*?\n\];', arr, p, flags=re.S)
p = re.sub(r'function card\(it\)\{.*?\n\}', CARD, p, flags=re.S)
p = re.sub(r'const STAMP = "[^"]*";', 'const STAMP = "%s";' % STAMP, p)
p = p.replace('const CAT = {life:"생활·주방", food:"식품", tech:"가전·IT", beauty:"뷰티"};',
              'const CAT = {life:"생활·주방", food:"식품", tech:"가전·IT", beauty:"뷰티", kids:"완구·도서"};')
p = p.replace('[["all","전체"],["life","생활·주방"],["food","식품"],["tech","가전·IT"],["beauty","뷰티"]]',
              '[["all","전체"],["life","생활·주방"],["food","식품"],["tech","가전·IT"],["beauty","뷰티"],["kids","완구·도서"]]')
p = p.replace('`생필품·주방·식품·가전·뷰티 ${list.length}개 · 할인 폭 순`',
              '`골드박스 실시간 특가 ${list.length}개 · 할인 폭 순`')
p = p.replace('생필품·주방·식품·가전·뷰티 20개 · 할인 폭 순',
              '골드박스 실시간 특가 20개 · 할인 폭 순')
p = re.sub(r'<p class="stamp" id="stamp">[^<]*</p>',
           '<p class="stamp" id="stamp">%s 기준 · 골드박스 %s 종료 예정 · 가격·재고는 실시간으로 바뀝니다</p>' % (STAMP, ENDS), p)
p = re.sub(r'표시된 가격은 [^<]*?쿠팡 파트너스[^<]*?달라질 수 있어요\.',
           '표시된 가격은 %s에 쿠팡 골드박스 특가 페이지에서 확인한 정가·판매가이고, WOW 회원가는 로그인·쿠폰 조건에 따라 달라질 수 있어요.' % STAMP, p, flags=re.S)

# WOW 배지·특징 줄 CSS
p = p.replace('''  .ship{margin:10px 0 0;''', '''  .wow{
    display:inline-flex; align-items:center; gap:5px; margin:7px 0 0;
    padding:3px 9px; border-radius:8px; font-size:12.5px; font-weight:800; letter-spacing:-.3px;
    background:#e8f0ff; color:#1d4ed8;
  }
  .wow b{font-weight:900;}
  .wow span{font-weight:700; opacity:.8;}
  @media (prefers-color-scheme: dark){ .wow{background:#1b2b47; color:#93b8ff;} }
  .note{margin:11px 0 0; font-size:13px; font-weight:600; color:var(--ink2); line-height:1.42; letter-spacing:-.3px;}

  .ship{margin:10px 0 0;''')

open(os.path.join(BASE, 'index.html'), 'w', encoding='utf-8').write(p)

print('items', len(items))
print('leftover 12-13:', p.count('2026-12-13'))
print('kids chip:', 'kids' in p)
print('wow css:', '.wow{' in p)
print('gift banner:', './events/' in p)
print('card fn ok:', p.count('wowLabel'))
