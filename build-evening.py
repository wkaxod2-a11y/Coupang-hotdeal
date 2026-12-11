import json, re, subprocess, os, urllib.parse

links = {
 '8448636603':'jomS6bzzs4','8428944534':'jomUCukS7w','7825605298':'jomWm1Jr1U',
 '9711973763':'jomXRWeXJc','7992071845':'jomZAS3S44','8189859141':'jom1he5cPY',
 '9593663514':'jom3eul8yy','112882627':'jom5fyLu0G','6813176799':'jom6WliSZg',
 '7619661074':'jom8pDuCD6','8384699607':'jom967RBMi','9039184892':'jonbzxV3RI',
 '8082654809':'jonc8fnkZw','6572373138':'joneDHLdro','324788226':'jongesmMP6',
 '7006899364':'jonh3Y6gQm','9727610179':'jonjMHvvfo','7644011619':'jonljUqwHQ',
 '7151994731':'jonmYIGEi4','128467839':'jonoQLYmfA',
}

rows = [l.rstrip('\n').split('|') for l in open('deals-2026-12-11-evening-src.txt', encoding='utf-8') if l.strip()]
items = []
for r in rows:
    pid, iid, vid, cat, now, was, pct, rating, reviews, badges, img, name = r
    items.append(dict(pid=pid, iid=iid, vid=vid, cat=cat, now=int(now), was=int(was), pct=int(pct),
                      rating=float(rating), reviews=int(reviews), badges=badges, src=img, name=name))

for idx, it in enumerate(items, 1):
    it['id'] = 'p%02d' % idx
    it['short'] = links[it['pid']]
    it['url'] = 'https://link.coupang.com/a/' + it['short']

out = {'stamp': '2026-12-11 18:30',
       'source': 'partners.coupang.com 상품검색 18:05~18:25 (정가·판매가·할인율·평점·리뷰수 파트너스 카탈로그 값, 쿠폰 미적용). 링크는 간편 링크 만들기로 생성 후 302 검증.',
       'items': items}
json.dump(out, open('deals-2026-12-11-evening.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('items', len(items))

# verify redirects
ok = 0
for it in items:
    r = subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code} %{redirect_url}','https://link.coupang.com/a/'+it['short']],
                       capture_output=True, text=True).stdout
    code, _, loc = r.partition(' ')
    good = ('AF2757752' in loc) and (it['pid'] in loc) and (it['iid'] in loc)
    ok += good
    print(it['id'], it['short'], code, 'OK' if good else 'CHECK', loc[:160] if not good else '')
print('verified', ok, '/', len(items))
