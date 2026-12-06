# -*- coding: utf-8 -*-
"""피드백 ① 현장 방문 일반 대여: 위원 탭 '현장 대여' 추가.
원본 빌림톡_프로토타입.html을 고친다. 백업은 한 번만(before_fb1). 이미 적용됐으면 멈춘다."""
import io, os, sys, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = r"C:\Users\박문화\report_work\billimtalk"
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
BAK = os.path.join(HERE, "빌림톡_프로토타입_before_fb1.html")
if not os.path.exists(BAK):
    shutil.copy(SRC, BAK)
html = open(BAK, encoding="utf-8").read()   # 늘 패치 전 원본에서 시작(다시 실행해도 같은 결과)
assert "function renderWalkin()" not in html

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:80]!r}"
    html = html.replace(old, new)

# 1) 화면 상태
rep('editId: null, dups: [], wantWait: false };',
    'editId: null, dups: [], wantWait: false, wcart: {}, wform: {}, wcat: "전체", wsearch: "", wviol: [] };')

# 2) 중복 확인에서 현장 대여 제외(개인 '개인' 단체끼리 서로 중복으로 잡히지 않게)
rep('return S.loans.filter(l => l.id !== ex && OPEN.includes(l.status) && (',
    'return S.loans.filter(l => l.id !== ex && l.source !== "현장" && OPEN.includes(l.status) && (')
rep('const dupOf = l => OPEN.includes(l.status) ? findDups(l, l.id) : [];',
    'const dupOf = l => l.source !== "현장" && OPEN.includes(l.status) ? findDups(l, l.id) : [];')

# 3) 위원 탭
rep('const STAFF_TABS = ["board", "items", "ledger", "rules"];',
    'const STAFF_TABS = ["board", "walkin", "items", "ledger", "rules"];')
rep('[["g", "위원"], ["board", "현황판"], ["items", "물품 관리"]',
    '[["g", "위원"], ["board", "현황판"], ["walkin", "현장 대여"], ["items", "물품 관리"]')
rep('{ board: renderBoard, apply: renderApply,',
    '{ board: renderBoard, walkin: renderWalkin, apply: renderApply,')

# 4) 현황판 표시
rep('''(l.source === "DM" ? '<br><span class="note">DM 옮김</span>' : "")''',
    '''(l.source === "DM" ? '<br><span class="note">DM 옮김</span>' : l.source === "현장" ? '<br><span class="note">현장 대여</span>' : "")''')
rep('''if (l.status === "대여 중") return '<span class="note">내어 줌 ' + mdhm(l.outAt)''',
    '''if (l.status === "대여 중") return '<span class="note">' + (l.source === "현장" ? "현장 대여 · " : "") + "내어 줌 " + mdhm(l.outAt)''')
rep('''if (l.status === "대여 중") b = '<button class="btn sm" data-act="m-return" data-id="' + l.id + '">반납 확인</button>';''',
    '''if (l.status === "대여 중") b = '<button class="btn sm" data-act="m-return" data-id="' + l.id + '">반납 확인</button>' + (l.source === "현장" ? '<button class="btn sm red" data-act="m-cancel" data-id="' + l.id + '">기록 취소</button>' : "");''')
rep('''<select id="m-creason"><option>받을 시간에 오지 않음</option>''',
    '''<select id="m-creason">' + (l.source === "현장" ? "<option>잘못 입력</option>" : "") + '<option>받을 시간에 오지 않음</option>''')

# 5) 현장 대여 화면·계산
WALKIN = r'''/* --- 현장 대여(위원): 예약 없이 찾아온 사람에게 바로 내어 줌 --- */
function wDefaults() { const f = U.wform; if (!f.rd) { f.rd = ymd(officeShift(S.now, 1)); f.rh = timeOpts()[0]; } return f; }
const wDue = () => { const f = wDefaults(); return fromYmd(f.rd, +f.rh); };
function wItemsHtml() {
  const to = Math.max(S.now, wDue()), kw = U.wsearch.trim();
  const rows = ITEMS.filter(i => (U.wcat === "전체" || i.cat === U.wcat) && (!kw || i.name.includes(kw)));
  if (!rows.length) return '<div class="empty">찾는 물품이 없습니다.</div>';
  return rows.map(i => { const n = avail(i.name, S.now, to), c = U.wcart[i.name] || 0;
    return '<div class="item' + (n === 0 ? " zero" : "") + '"><div class="nm"><span class="cat">' + i.cat + "</span>" + esc(i.name) + (i.repair ? '<span class="fix">수리 중 ' + i.repair + "</span>" : "") + '</div><div class="left">' + (n == null ? "다수" : "남은 <b>" + n + "</b> / " + usable(i)) +
      '</div><div class="step"><button data-act="w-cart" data-n="' + esc(i.name) + '" data-d="-1"' + (c ? "" : " disabled") + '>−</button><span>' + c + '</span><button data-act="w-cart" data-n="' + esc(i.name) + '" data-d="1"' + (n != null && c >= n ? " disabled" : "") + ">+</button></div></div>"; }).join("");
}
function checkWalkin(a) {
  const v = [];
  if (!a.name || !a.phone) v.push("이름과 연락처를 적어 주세요.");
  if (a.email && !emailOk(a.email)) v.push("학교 메일은 @" + S.rules.mailDomain + " 형식으로 적거나 비워 주세요.");
  if (!a.items.length) v.push("내어 줄 물품을 한 개 이상 담아 주세요.");
  if (!(a.due > S.now)) v.push("반납 기한은 지금보다 뒤여야 해요.");
  else {
    if (!inHours(a.due)) v.push("반납 기한이 상주 시간(" + hoursText() + ") 밖이에요.");
    a.items.forEach(i => { if (!ITEM[i.name]) { v.push("'" + i.name + "' 물품은 목록에 없어요."); return; } const n = avail(i.name, S.now, a.due); if (n != null && i.qty > n) v.push(i.name + ": 지금부터 " + md(a.due) + "까지 남은 개수는 " + n + "개예요(예약된 개수를 빼고 계산)."); });
  }
  return v;
}
function createWalkin(a, photo) {   // 현장 대여 = 신청·확정 없이 바로 '대여 중'
  const id = "R-" + p2(new Date(S.now).getMonth() + 1) + p2(new Date(S.now).getDate()) + "-" + p2(S.seq++);
  const l = { id, email: a.email, org: a.org, name: a.name, phone: a.phone, items: a.items, pickup: S.now, due: a.due, status: "대여 중", created: S.now, source: "현장", deadline: 0, outAt: S.now, returnedAt: 0, cond: "", memo: "현장 대여", photoOut: !!photo, photoIn: false, reason: "", lateDays: 0, lateFee: 0 };
  S.loans.push(l); save(); return l;
}
function keepWForm() { ["name", "org", "phone", "email"].forEach(k => { const e = $("w-" + k); if (e) U.wform[k] = e.value; }); const p = $("w-photo"); if (p) U.wform.photo = p.checked; }
function renderWalkin() {
  const f = wDefaults(), cart = Object.entries(U.wcart), due = wDue(), opts = h => timeOpts().map(x => '<option value="' + x + '"' + (x == h ? " selected" : "") + ">" + x + ":00</option>").join("");
  const list = S.loans.filter(l => l.source === "현장" && (l.status === "대여 중" || d0(l.outAt) === d0(S.now))).sort((a, b) => (a.status === "대여 중" ? 0 : 1) - (b.status === "대여 중" ? 0 : 1) || a.due - b.due);
  return '<h2><span>현장 대여</span> · 위원 화면</h2><p class="desc">예약 없이 복실에 찾아온 사람에게 바로 내어 줄 때 기록합니다. 기록하면 \'대여 중\'으로 장부에 들어가고, 남은 개수와 예약할 수 있는 개수에서 바로 빠집니다.</p><div class="cols"><div>' +
    '<div class="card"><h3>1. 물품 담기<span class="right">지금 ~ ' + md(due) + ' 기준 남은 개수</span></h3><div class="body" style="padding-bottom:10px"><div class="chips" style="margin-bottom:10px">' +
    CATS.map(c => '<button class="chip' + (U.wcat === c ? " on" : "") + '" data-act="w-cat" data-c="' + c + '">' + c + "</button>").join("") + '</div><input id="wsearch" placeholder="물품 이름 찾기" value="' + esc(U.wsearch) + '" style="width:100%;border:1px solid #c8c8c8;border-radius:3px;padding:8px 10px"></div><div class="items" id="witems">' + wItemsHtml() + "</div></div></div>" +
    '<div><div class="card"><h3>2. 빌리는 사람 · 반납 기한</h3><div class="body">' +
    (U.wviol.length ? '<div class="viol"><b>기록할 수 없어요.</b><ul>' + U.wviol.map(v => "<li>" + esc(v) + "</li>").join("") + "</ul></div>" : "") +
    '<div style="margin-bottom:12px"><b>담은 물품</b>' + (cart.length ? '<ul class="rules">' + cart.map(([n, q]) => "<li>" + esc(n) + " " + q + "개</li>").join("") + "</ul>" : '<div class="note">왼쪽에서 물품을 담아 주세요.</div>') + "</div>" +
    '<div class="row2"><label class="f">이름<input id="w-name" value="' + esc(f.name || "") + '" placeholder="예: 홍가상"></label><label class="f">연락처<input id="w-phone" value="' + esc(f.phone || "") + '" placeholder="010-0000-0000"></label></div>' +
    '<label class="f">단체명(개인이면 비워 둠)<input id="w-org" value="' + esc(f.org || "") + '" list="worgs" placeholder="비우면 \'개인\'으로 적힘"></label><datalist id="worgs">' + S.rules.orgs.map(o => '<option value="' + esc(o) + '">').join("") + "</datalist>" +
    '<label class="f">학교 메일(선택 · 적으면 그 사람의 내 대여에 보임)<input id="w-email" value="' + esc(f.email || "") + '" placeholder="아이디@' + esc(S.rules.mailDomain) + '"></label>' +
    '<div class="row2"><label class="f">반납할 날<input type="date" id="wd" value="' + f.rd + '"></label><label class="f">반납 시간<select id="wh">' + opts(f.rh) + "</select></label></div>" +
    '<label style="display:block;font-size:13px;margin-bottom:12px"><input type="checkbox" id="w-photo"' + (f.photo ? " checked" : "") + "> 사진을 찍어 이 건에 붙임(비싼 물품 · 시연용 표시)</label>" +
    '<button class="btn big" style="width:100%" data-act="w-submit">내어 줌 기록</button><div class="note" style="margin-top:8px">누른 시각이 내어 준 시간으로 적힙니다. 반납은 아래 목록이나 현황판의 [반납 확인]으로 받습니다.</div></div></div></div></div>' +
    '<div class="card"><h3>현장 대여 중 · 오늘 기록 <span class="cnt">' + list.length + '</span></h3><div class="scroll">' +
    (list.length ? "<table><tr><th>신청 번호</th><th>상태</th><th>단체 · 이름</th><th>물품</th><th>내어 준 시간</th><th>반납 기한</th><th>처리</th></tr>" +
      list.map(l => '<tr class="' + (isOverdue(l) ? "hot" : "") + '"><td><b>' + l.id + "</b></td><td>" + badge(l.status) + "</td><td>" + esc(l.org) + "<br>" + esc(l.name) + "</td><td>" + esc(itemsText(l)) + "</td><td>" + mdhm(l.outAt) + "</td><td>" + mdhm(l.due) + (isOverdue(l) ? '<br><span class="flag">연체</span>' : "") + "</td><td>" + (l.status === "대여 중" ? rowActs(l) : esc(l.status === "취소" ? "취소: " + l.reason : l.cond)) + "</td></tr>").join("") + "</table>"
      : '<div class="empty">현장 대여 기록이 없습니다.</div>') + "</div></div>";
}

/* --- ① 물품 고르기·신청 --- */'''
rep("/* --- ① 물품 고르기·신청 --- */", WALKIN)

# 6) 이벤트
rep('  keepForm();\n  if (a === "lg-fill")', '  keepForm(); keepWForm();\n  if (a === "lg-fill")')
rep('  else if (a === "tab") { U.tab = b.dataset.tab; U.viol = []; U.dups = []; }',
    '  else if (a === "tab") { U.tab = b.dataset.tab; U.viol = []; U.dups = []; U.wviol = []; }')
rep('''  else if (a === "cart") {''',
    '''  else if (a === "w-cat") U.wcat = b.dataset.c;
  else if (a === "w-cart") { const n = b.dataset.n, v = (U.wcart[n] || 0) + +b.dataset.d; if (v <= 0) delete U.wcart[n]; else U.wcart[n] = v; U.wviol = []; }
  else if (a === "w-submit") { const f = U.wform, req = { name: (f.name || "").trim(), org: (f.org || "").trim() || "개인", phone: (f.phone || "").trim(), email: (f.email || "").trim().toLowerCase(), items: Object.entries(U.wcart).map(([name, qty]) => ({ name, qty })), due: wDue() };
    U.wviol = checkWalkin(req); if (!U.wviol.length) { const n = createWalkin(req, f.photo); U.wcart = {}; U.wform = {}; toast(n.id + " 현장 대여 기록 · " + itemsText(n) + " · 반납 기한 " + mdhm(n.due)); } }
  else if (a === "cart") {''')
rep('''  if (t.id === "sel") { U.sel = t.value; render(); }''',
    '''  if (t.id === "sel") { U.sel = t.value; render(); }
  if (t.id === "wd" || t.id === "wh") { keepWForm(); if (t.id === "wd") U.wform.rd = t.value; else U.wform.rh = +t.value; U.wviol = []; render(); }''')
rep('''document.addEventListener("input", e => { if (e.target.id === "search") { U.search = e.target.value; $("items").innerHTML = itemListHtml(); }''',
    '''document.addEventListener("input", e => { if (e.target.id === "search") { U.search = e.target.value; $("items").innerHTML = itemListHtml(); } if (e.target.id === "wsearch") { U.wsearch = e.target.value; $("witems").innerHTML = wItemsHtml(); }''')

# 7) 규칙 설정 '아직 정해지지 않은 것'
rep("<li>개인 대여, 생활용품 당일 대여 여부</li>", "<li>현장 대여의 기본 반납 기한·대상(지금은 다음 상주일 첫 시간, 개인도 가능)</li>")

open(SRC, "w", encoding="utf-8").write(html)
print("patched:", SRC, len(html))
