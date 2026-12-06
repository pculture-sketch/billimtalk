# -*- coding: utf-8 -*-
"""12/07 3차: 현황판 개편 — '진행 중인 대여' 카드를 메인으로, 그 안에 4개 구분(확정할 신청·수령할 건·반납할 건·연체)만.
'위원 확인 필요(문의)' 구분 삭제(오른쪽 카드에 있음), '오늘' 삭제 → 수령할 건 = 확정 전체, 반납할 건 = 대여 중(연체 아님) 전체.
대기 신청·최근 취소·거절 카드는 [전체 보기]일 때만. patch_fb6 다음."""
import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
html = open(SRC, encoding="utf-8").read()
assert "function cancelCard()" in html and "const kbar" not in html, "fb6 결과에서 시작해야 함"

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:90]!r}"
    html = html.replace(old, new)

rep('pick: L.filter(l => l.status === "확정" && d0(l.pickup) === today),', 'pick: L.filter(l => l.status === "확정"),')
rep('ret: L.filter(l => l.status === "대여 중" && d0(l.due) === today && !isOverdue(l)),', 'ret: L.filter(l => l.status === "대여 중" && !isOverdue(l)),')
rep('const list = (U.filter === "q" ? s.all : s[U.filter]).slice()', 'const list = (s[U.filter] || s.all).slice()')
rep('const title = { all: "진행 중인 대여", wait: "확정을 기다리는 신청", pick: "오늘 수령하러 올 건", ret: "오늘 반납할 건", over: "연체", q: "진행 중인 대여" }[U.filter];',
    'const title = "진행 중인 대여" + ({ wait: " · 확정할 신청", pick: " · 수령할 건", ret: " · 반납할 건", over: " · 연체" }[U.filter] || "");')
rep('''const kpi = (k, n, l, cls) => '<button class="kpi ' + (cls || "") + (U.filter === k ? " on" : "") + '" data-act="filter" data-f="' + k + '">''',
    '''const kpi = (k, n, l, cls) => '<button class="kpi ' + (cls || "") + (U.filter === k ? " on" : "") + '" data-act="filter" data-f="' + (U.filter === k ? "all" : k) + '">''')
rep('''  const orgOk = l =>''', '''  const kbar = '<div class="kpis">' + kpi("wait", s.wait.length, "확정할 신청" + (lateC ? " (기한 지남 " + lateC + ")" : ""), lateC ? "warn" : "amber") + kpi("pick", s.pick.length, "수령할 건") + kpi("ret", s.ret.length, "반납할 건") + kpi("over", s.over.length, "연체", s.over.length ? "warn" : "") + "</div>";
  const orgOk = l =>''')
rep('''    '<div class="kpis">' + kpi("wait", s.wait.length, "확정할 신청" + (lateC ? " (기한 지남 " + lateC + ")" : ""), lateC ? "warn" : "amber") + kpi("pick", s.pick.length, "오늘 수령하러 올 건") + kpi("ret", s.ret.length, "오늘 반납할 건") +
    kpi("over", s.over.length, "연체", s.over.length ? "warn" : "") + kpi("q", openQ.length, "위원 확인 필요(문의)", openQ.length ? "amber" : "") + "</div>" +
''', '')
rep('''<span class="right"><button class="btn sm line" data-act="filter" data-f="all">전체 보기</button></span></h3><div class="scroll">' +''',
    '''<span class="right"><button class="btn sm line" data-act="filter" data-f="all">전체 보기</button></span></h3>' + kbar + '<div class="scroll">' +''')
rep('+ "</div></div>" + waitCard() + cancelCard() + "</div>" +', '+ "</div></div>" + (s[U.filter] && U.filter !== "all" ? "" : waitCard() + cancelCard()) + "</div>" +')
rep('숫자 칸을 누르면 아래 목록이 걸러집니다.', "<b>진행 중인 대여</b> 안의 숫자 칸을 누르면 그 건만 보이고, 한 번 더 누르거나 [전체 보기]를 누르면 대기 신청 · 최근 취소 · 거절까지 모두 보입니다.")
rep('''const condNote = l =>''', '''(function () { const s = document.createElement("style"); s.textContent = ".card .kpis{grid-template-columns:repeat(4,1fr)!important;border:0!important;border-top:1px solid #e6eaf3!important;border-bottom:1px solid #e6eaf3!important;border-radius:0!important;margin:0!important;box-shadow:none!important}.card .kpis .kpi:last-child{border-right:0}@media(max-width:980px){.card .kpis{grid-template-columns:repeat(2,1fr)!important}}"; document.head.appendChild(s); })();
const condNote = l =>''')
assert "오늘 수령" not in html and "오늘 반납할" not in html
open(SRC, "w", encoding="utf-8").write(html)
print("patched fb8: 현황판 개편")
