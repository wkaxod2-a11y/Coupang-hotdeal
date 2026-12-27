#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""work/archive/recommended_targets.json → events/index.html (경품·공모전 모아보기)

사용: python3 events/build-events.py
"""
import json, os, datetime, html

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ROOT = os.path.dirname(REPO)  # /workspace/work
SRC = os.path.join(ROOT, "archive", "recommended_targets.json")
OUT = os.path.join(HERE, "index.html")

WEEK = ["월", "화", "수", "목", "금", "토", "일"]

# 카드에 넣을 한 줄 팁 (원장 note를 짧게 요약)
TIPS = {
    "R02": "문서 없이 홈페이지 6개 항목만 입력. 12/14 18:00 마감, 1인 1건.",
    "R18": "폼을 열면 구글 로그인 팝업이 떠요. 로그인 없이는 제출 불가, 약 10분.",
    "R19": "네이버 로그인 필수. 전화번호만 넣으면 끝나는 3분짜리.",
    "R26": "사극·액션·코미디 중 1개 이상 + AI 활용 50% 이상 영상.",
    "R15": "AI로 만든 음악·영상·웹툰 10컷이면 OK. 사용한 AI 도구만 적으면 돼요.",
    "R22": "AI 보컬 3~5분 음원 1곡 + 정보 3줄 업로드. 저작권은 참가자에게.",
    "R20": "강원도민 전용 — 2페이지 '거주 지역'이 18개 시군 필수 선택이라 타지역은 참여 불가. 3만원권 22명.",
    "R16": "1분 안팎 세로(9:16) AI 영상. AI 활용 문구 3초 이상 넣어야 해요.",
    "R21": "만 19세 이상. 팬아트 게시판에 [응모] 말머리로 올리면 끝, 서류 없음.",
    "R05": "1분 숏폼을 직접 찍고 편집해야 해요. 생성형 AI 제작물은 제출 불가.",
    "R17": "AI 숏폼 광고 15~60초(9:16). 마감이 1/5 09:59라 미리 준비.",
    "R10": "A4 2장 제안서 하나로 응모, 편수 제한 없음. AI 금지 문구 없음.",
    "R27": "1~2분 9:16 영상, 직접 촬영 없이 AI로 제작. 소재 기업 동의 확인서가 필수예요.",
    "R28": "AI 디저트 이미지 5장이나 20~40초 영상. 인스타 공개 게시가 전제라 계정부터.",
    "R29": "공지 본문에 설문 폼이 붙어 있어 로그인 없이 바로 제출. 보유 고객 인증 필요 없는 이벤트2예요.",
    "R30": "구글폼 4페이지, 주관식 3문항 포함 약 5분. 로그인 없이 제출되고 30명 추첨.",
    "R31": "13문항 객관식 위주, 회원가입 없이 구글폼 제출. 12/24(목) 발표, 300명 추첨.",
    "R32": "네이버폼에서 관광 퀴즈 6문항 정답 + 설문. 로그인·본인인증 없이 3~4분, 타지역도 응모 가능해요.",
    "R33": "다음 공익캠페인 페이지에서 뉴스 최대 3개 고르고 이름·연락처만 입력. 로그인·본인인증 없이 2~3분이면 끝나요.",
    "R34": "네이버폼 5페이지, 약 5분. 로그인·본인인증 없이 제출. 12/22(화) 발표, 메가커피 아메리카노 100명+네이버페이 1만원 15명 등 총 165명.",
    "R35": "구글폼 7페이지·13문항, 약 3분. 로그인·본인인증 없이 제출. 12/21(월) 발표, 네이버페이 1만원권 206명 추첨.",
    "R36": "OX 1문제·1~2분, 로그인 없이 이름·휴대전화만. 정답자 중 204명 추첨, 12/23(수) 발표. 정답 힌트는 통계시각화 대시보드.",
    "R37": "구글폼 약 3분, 로그인 없이 공공시설 불편 한 줄 적기. 150명 추첨+우수 10명, 12/24(목) 개별 안내.",
    "R38": "3분 이내 설문, 로그인 없이 성명·연락처만. 120명 추첨.",
    "R39": "네이버폼 약 6분, 관심 있는 국민 누구나. 50명 추첨, 개별 연락.",
    "R40": "정책 3개 고르고 성함·연락처 입력. 로그인 없이 약 5분, 100명 추첨.",
    "R41": "구글폼 약 5분, 로그인 없이 제출. CU 5천원권 100명 추첨, 12/29 발표.",
    "R42": "네이버폼 약 4분, 로그인 없이. 127명 추첨, 12/28 개별 연락.",
    "R43": "구글폼 37문항·약 10분, 로그인 없이 휴대폰 번호만. 100명 추첨, 12/29(화) 코리안메모리 플랫폼 공지.",
    "R44": "네이버폼 3페이지, 로그인 없이 퀴즈 3문제·정책투표 1문항·약 3분. 커피 기프티콘 100명 추첨, 당첨자는 개별 연락.",
    "R45": "구글폼 6페이지, 로그인 없이 약 5분. 거주지에 '동래구 외 거주' 선택지 있어 타 지역도 참여 가능. 커피쿠폰 300명 추첨.",
    "R46": "네이버폼 2페이지, 로그인 없이 10개 서비스 중 3개 고르고 이름·연락처만. 아메리카노 500명 추첨, 12/31(목) 14:00 마감.",
}

CAT_LABEL = {"event": "이벤트", "contest": "공모전"}


def short(s, n=90):
    s = (s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)
    targets = data.get("targets", [])
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    today = now.date().isoformat()

    items = []
    for t in targets:
        dl = str(t.get("deadline", ""))[:10]
        if not dl or dl < today:  # 마감 지난 건 제외
            continue
        y, m, d = (int(x) for x in dl.split("-"))
        dt = datetime.date(y, m, d)
        full = t.get("full_pay")
        items.append({
            "id": t.get("id", ""),
            "title": t.get("title", ""),
            "host": t.get("host", ""),
            "cat": t.get("cat", "event"),
            "catLabel": CAT_LABEL.get(t.get("cat", "event"), "이벤트"),
            "deadline": dl,
            "deadlineLabel": "%d/%d(%s)" % (m, d, WEEK[dt.weekday()]),
            "prize": t.get("prize", ""),
            "auth": t.get("auth_type", ""),
            "noAuth": t.get("auth_type", "") == "무인증",
            "bigContest": t.get("cat") == "contest" and int(t.get("top_prize_won") or 0) >= 1000000,
            "tip": TIPS.get(t.get("id")) or short(t.get("note", "")),
            "url": t.get("url", ""),
            "src": t.get("src", ""),
            "ev": float(t.get("ev_score") or 0),
        })
    items.sort(key=lambda x: (x["deadline"], -x["ev"]))

    stamp = now.strftime("%Y-%m-%d %H:%M")
    payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))

    doc = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f1f3f7">
<title>🎁 경품·공모전 모아보기 · 마감임박</title>
<meta name="description" content="이번 주에 닫히는 경품·공모전만 마감 임박순으로 모았어요. 무인증으로 바로 응모 가능한 것부터 상금 큰 공모전까지.">
<style>
  :root{
    --bg:#f1f3f7; --card:#ffffff; --ink:#0f1b2d; --ink2:#39465a; --muted:#7d8b9d;
    --line:#e4e9f0; --panel:#f4f6fa; --navy:#12293f; --red:#ef3b34; --redsoft:#fdecea;
    --orange:#f08a2b; --orangesoft:#fdf1e3; --green:#1f9e63; --greensoft:#e8f7ef;
    --chip:#ffffff; --shadow:0 1px 2px rgba(16,29,48,.05), 0 8px 22px rgba(16,29,48,.05);
  }
  @media (prefers-color-scheme: dark){
    :root{
      --bg:#0d1117; --card:#161d26; --ink:#eef3f9; --ink2:#c3cdda; --muted:#8e9cae;
      --line:#232d39; --panel:#1b242f; --navy:#dfe8f3; --chip:#161d26;
      --shadow:0 1px 2px rgba(0,0,0,.4);
      --red:#ff6b5f; --redsoft:#3a1e1c; --orange:#f0b26b; --orangesoft:#3a2a1a;
      --green:#5ed6a0; --greensoft:#13301f;
    }
  }
  *{box-sizing:border-box; -webkit-tap-highlight-color:transparent;}
  html,body{margin:0; padding:0;}
  body{
    background:var(--bg); color:var(--ink);
    font-family:Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;
    font-size:15px; line-height:1.45; -webkit-font-smoothing:antialiased;
    padding:16px 16px calc(30px + env(safe-area-inset-bottom));
  }
  .wrap{max-width:560px; margin:0 auto;}
  @media (min-width:820px){ .wrap{max-width:1080px;} .list{display:grid; grid-template-columns:1fr 1fr; gap:14px;} }

  .banner{
    display:flex; align-items:center; justify-content:center; gap:7px;
    text-decoration:none; border-radius:14px; padding:13px 14px; margin:0 0 16px;
    background:linear-gradient(180deg,#ff5b4d,#f02f3c); color:#fff;
    font-size:14.5px; font-weight:800; letter-spacing:-.3px;
    box-shadow:0 6px 16px rgba(240,47,60,.25);
  }
  .banner.bottom{margin:20px 0 0;}
  .banner:active{transform:translateY(1px);}
  /* pickle invite */
  .invite{
    display:block; text-decoration:none; margin:18px 0 0; padding:16px 16px 15px; border-radius:16px;
    background:linear-gradient(135deg,#eef4ff,#e3edff); border:1.5px solid #c6d8ff; color:#16346b;
    box-shadow:0 4px 14px rgba(37,99,235,.14); transition:transform .15s ease;
  }
  .invite:active{transform:translateY(1px);}
  .invite .i-top{display:flex; align-items:center; gap:8px;}
  .invite .i-ico{font-size:20px; line-height:1;}
  .invite .i-t{font-size:15px; font-weight:900; letter-spacing:-.45px;}
  .invite .i-s{display:block; margin-top:5px; font-size:12.5px; font-weight:700; color:#4166a8; letter-spacing:-.3px; line-height:1.5;}
  .invite .i-btn{display:inline-block; margin-top:11px; padding:10px 16px; border-radius:11px; background:#2563eb; color:#fff; font-size:13.5px; font-weight:800; letter-spacing:-.3px;}
  @media (prefers-color-scheme: dark){
    .invite{background:linear-gradient(135deg,#16233c,#1b2c4a); border-color:#2e4670; color:#dbe7ff; box-shadow:none;}
    .invite .i-s{color:#9fb8e6;}
  }

  .head h1{margin:2px 0 0; font-size:22px; font-weight:900; letter-spacing:-.8px;}
  .head .sub{margin:8px 0 0; color:var(--ink2); font-size:13.5px; font-weight:600; letter-spacing:-.2px;}
  .head .note{margin:6px 0 0; color:var(--muted); font-size:12.5px; letter-spacing:-.1px;}

  .chips{display:flex; gap:8px; margin:16px -16px 2px; padding:0 16px 4px; overflow-x:auto; scrollbar-width:none; -webkit-overflow-scrolling:touch;}
  .chips::-webkit-scrollbar{display:none;}
  .chip{
    flex:0 0 auto; appearance:none; cursor:pointer; font-family:inherit;
    padding:9px 15px; border-radius:999px; font-size:13.5px; font-weight:700; letter-spacing:-.2px;
    border:1.5px solid var(--line); background:var(--chip); color:var(--ink2);
    transition:background .15s, color .15s, border-color .15s;
  }
  .chip b{font-weight:800; opacity:.7; margin-left:4px; font-size:12.5px;}
  .chip.on{background:var(--navy); border-color:var(--navy); color:#fff;}
  @media (prefers-color-scheme: dark){ .chip.on{color:#0d1117;} }

  .list{display:flex; flex-direction:column; gap:12px; margin-top:14px;}
  .card{
    background:var(--card); border-radius:18px; padding:15px 15px 14px;
    border:1px solid var(--line); box-shadow:var(--shadow); position:relative; overflow:hidden;
  }
  .card::before{content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--line);}
  .card.d1::before{background:var(--red);}
  .card.d2::before{background:var(--orange);}
  .card.d3::before{background:var(--green);}

  .ctop{display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:9px;}
  .dday{
    display:inline-block; padding:3px 9px; border-radius:8px; font-size:12px; font-weight:900; letter-spacing:-.2px;
    background:var(--panel); color:var(--ink2);
  }
  .card.d1 .dday{background:var(--redsoft); color:var(--red);}
  .card.d2 .dday{background:var(--orangesoft); color:var(--orange);}
  .card.d3 .dday{background:var(--greensoft); color:var(--green);}
  .tag{
    display:inline-block; padding:3px 8px; border-radius:8px; font-size:11.5px; font-weight:800; letter-spacing:-.2px;
    background:var(--panel); color:var(--muted);
  }
  .tag.auth{background:var(--greensoft); color:var(--green);}
  .tag.auth.no{background:var(--orangesoft); color:var(--orange);}

  .host{margin:0 0 4px; color:var(--muted); font-size:12.5px; font-weight:700; letter-spacing:-.2px;}
  .title{margin:0 0 9px; font-size:16px; font-weight:800; line-height:1.36; letter-spacing:-.5px;}
  .prize{
    margin:0 0 9px; padding:10px 12px; border-radius:12px; background:var(--panel);
    font-size:13px; font-weight:700; color:var(--ink2); line-height:1.45; letter-spacing:-.2px;
  }
  .tip{margin:0 0 13px; font-size:13px; color:var(--ink2); line-height:1.5; letter-spacing:-.2px;}
  .src{display:inline-block; margin:-5px 0 12px; font-size:12px; font-weight:700; color:var(--muted); text-decoration:underline; text-underline-offset:2px; letter-spacing:-.2px;}
  .crow{display:flex; align-items:center; gap:9px;}
  .deadline{flex:1; min-width:0; font-size:12.5px; font-weight:700; color:var(--muted); letter-spacing:-.2px;}
  .go{
    flex:0 0 auto; display:inline-flex; align-items:center; justify-content:center; gap:5px;
    min-height:44px; padding:0 18px; border-radius:12px; text-decoration:none;
    background:var(--navy); color:#fff; font-size:14.5px; font-weight:800; letter-spacing:-.3px;
  }
  @media (prefers-color-scheme: dark){ .go{color:#0d1117;} }
  .go:active{transform:translateY(1px);}

  .empty{padding:44px 0; text-align:center; color:var(--muted); font-size:14px; line-height:1.7;}
  .foot{margin:20px 0 0; color:var(--muted); font-size:11.5px; line-height:1.65; letter-spacing:-.2px;}
  .foot strong{color:var(--ink2);}
</style>
</head>
<body>
<div class="wrap">
  <a class="banner" href="../">🔥 오늘의 쿠팡특가 20선 보기</a>

  <div class="head">
    <h1>🎁 경품·공모전 모아보기</h1>
    <p class="sub" id="sub">마감 임박순</p>
    <p class="note" id="stamp">__STAMP__ 기준 · 마감일·인증 방식은 공고에서 한 번 더 확인</p>
  </div>

  <div class="chips" id="chips"></div>
  <div class="list" id="list"></div>

  <a class="banner bottom" href="../">🔥 오늘의 쿠팡특가 20선 보기</a>

  <a class="invite" href="https://pickle.com/i/JNW3FB3MDTJT" target="_blank" rel="noopener" id="pickle-invite">
    <span class="i-top"><span class="i-ico">🤖</span><span class="i-t">나만의 AI 비서, 피클(Pickle)에 초대해요</span></span>
    <span class="i-s">서로의 피클끼리 이야기하고 매일 루틴을 맡겨 보세요</span>
    <span class="i-btn">피클 무료로 시작하기 →</span>
  </a>

  <p class="foot">
    <strong>응모 전 확인</strong> · 마감일·경품·인증 방식은 각 기관 공고 기준이고 바뀔 수 있어요.
    마감이 지난 항목은 자동으로 빠집니다. 문의는 각 공고 페이지로.
  </p>
</div>

<script>
const ITEMS = __DATA__;

const FILTERS = [
  ["all", "전체", i => true],
  ["noauth", "무인증 바로응모", i => i.noAuth],
  ["big", "공모전·고상금", i => i.bigContest]
];

function todayKST(){
  try{
    return new Intl.DateTimeFormat('en-CA', {timeZone:'Asia/Seoul', year:'numeric', month:'2-digit', day:'2-digit'}).format(new Date());
  }catch(e){
    const d = new Date(Date.now() + 9*3600*1000);
    return d.toISOString().slice(0,10);
  }
}
function dday(deadline){
  const t = todayKST().split('-').map(Number);
  const d = deadline.split('-').map(Number);
  return Math.round((Date.UTC(d[0], d[1]-1, d[2]) - Date.UTC(t[0], t[1]-1, t[2])) / 86400000);
}
function live(){
  const today = todayKST();
  return ITEMS.filter(i => i.deadline >= today).map(i => Object.assign({}, i, {dd: dday(i.deadline)}));
}
let active = "all";

function renderChips(items){
  const box = document.getElementById('chips');
  box.innerHTML = FILTERS.map(([k,label,fn]) => {
    const n = items.filter(fn).length;
    return `<button class="chip${active===k?' on':''}" data-k="${k}">${label}<b>${n}</b></button>`;
  }).join('');
  box.querySelectorAll('.chip').forEach(b => {
    b.onclick = () => { active = b.dataset.k; render(); };
  });
}

function card(i){
  const cls = i.dd <= 1 ? 'd1' : (i.dd <= 3 ? 'd2' : 'd3');
  const dd = i.dd === 0 ? 'D-DAY' : 'D-' + i.dd;
  const auth = i.noAuth ? '무인증' : (i.auth || '인증 필요');
  return `
  <article class="card ${cls}">
    <div class="ctop">
      <span class="dday">${dd}</span>
      <span class="tag">${i.catLabel}</span>
      <span class="tag auth${i.noAuth ? '' : ' no'}">${auth}</span>
    </div>
    <p class="host">${i.host}</p>
    <h2 class="title">${i.title}</h2>
    <p class="prize">🎁 ${i.prize}</p>
    <p class="tip">${i.tip}</p>
    ${i.src ? `<a class="src" href="${i.src}" target="_blank" rel="noopener">공고 원문 보기 →</a>` : ''}
    <div class="crow">
      <span class="deadline">~${i.deadlineLabel} 마감</span>
      <a class="go" href="${i.url}" target="_blank" rel="noopener">바로 참여하기 →</a>
    </div>
  </article>`;
}

function render(){
  const items = live();
  renderChips(items);
  const fn = (FILTERS.find(f => f[0] === active) || FILTERS[0])[2];
  const list = items.filter(fn);
  const box = document.getElementById('list');
  box.innerHTML = list.length
    ? list.map(card).join('')
    : `<p class="empty">지금 이 조건에 맞는 게 없어요.<br>다른 탭을 눌러 보세요.</p>`;
  document.getElementById('sub').textContent =
    `${active === 'all' ? '전체' : (FILTERS.find(f => f[0] === active)[1])} ${list.length}건 · 마감 임박순`;
}

render();
</script>
</body>
</html>
"""
    doc = doc.replace("__STAMP__", stamp).replace("__DATA__", payload)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote", OUT, "items:", len(items), "stamp:", stamp)


if __name__ == "__main__":
    main()
