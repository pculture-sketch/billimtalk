# -*- coding: utf-8 -*-
"""빌림톡 프로토타입: 물품 관리(추가·수정·삭제) + 수리 중 상태란 추가 패치."""
import io, sys
P = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트\빌림톡_프로토타입.html"
s = io.open(P, encoding="utf-8").read()
n0 = len(s)

def rep(old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        print("MISMATCH (%d found, want %d):" % (c, count), old[:90]); sys.exit(1)
    s = s.replace(old, new)

# 1. CSS: 상태 표시
rep(".note{color:var(--sub);font-size:12px}",
    ".note{color:var(--sub);font-size:12px}\n.fix{display:inline-block;margin-left:6px;color:var(--orange);border:1px solid #F3C891;background:#FFF8EE;border-radius:3px;padding:0 6px;font-size:11px;white-space:nowrap}\n.st{display:inline-block;border-radius:3px;padding:1px 8px;font-size:12px;font-weight:500;white-space:nowrap;border:1px solid}\n.st.ok{color:var(--green);border-color:#A5D8BF;background:#EEF9F3}.st.warn{color:var(--orange);border-color:#F3C891;background:#FFF8EE}.st.bad{color:var(--red);border-color:#EDB0B3;background:#FFF2F2}.st.na{color:#666;border-color:#ccc;background:#f5f5f5}\n.row3{display:grid;grid-template-columns:1fr 2fr 1fr;gap:10px}")

# 2. ITEMS → 저장되는 상태(S.items)로
rep("""const ITEMS = [];
for (const cat in RAW) RAW[cat].split(",").forEach(s => { const i = s.lastIndexOf(":"); const q = s.slice(i + 1); ITEMS.push({ cat, name: s.slice(0, i), qty: q === "다수" ? null : +q }); });
const ITEM = Object.fromEntries(ITEMS.map(i => [i.name, i]));
const CATS = ["전체", "피크닉", "행사", "스포츠", "생활"];""",
"""function defaultItems() { const r = []; for (const cat in RAW) RAW[cat].split(",").forEach(s => { const i = s.lastIndexOf(":"); const q = s.slice(i + 1); r.push({ cat, name: s.slice(0, i), qty: q === "다수" ? null : +q, repair: 0, repairMemo: "" }); }); return r; }
let ITEMS = [], ITEM = {};   // S.items를 가리킴(물품 관리 탭에서 추가·수정·삭제)
function syncItems() { S.items.forEach(i => { if (i.repair == null) i.repair = 0; if (i.repairMemo == null) i.repairMemo = ""; }); ITEMS = S.items; ITEM = Object.fromEntries(ITEMS.map(i => [i.name, i])); }
const usable = it => it.qty == null ? null : Math.max(0, it.qty - (it.repair || 0));   // 수리 중을 뺀, 빌려 줄 수 있는 개수
const itemStatus = it => it.qty == null ? '<span class="st na">다수</span>' : !it.repair ? '<span class="st ok">정상</span>' : it.repair >= it.qty ? '<span class="st bad">전체 수리 중</span>' : '<span class="st warn">수리 중 ' + it.repair + '개</span>';
const CATS = ["전체", "피크닉", "행사", "스포츠", "생활"];""")

rep('const U = { tab: "board", filter: "all", cat: "전체", search: "", cart: {}, form: {}, viol: [], sel: null, ledger: "loans", chatOpen: false, chat: [], modal: null };',
    'const U = { tab: "board", filter: "all", cat: "전체", search: "", cart: {}, form: {}, viol: [], sel: null, ledger: "loans", chatOpen: false, chat: [], modal: null, icat: "전체", isearch: "", iform: {} };')

rep("S = { now, seq: 7, qseq: 2, rules: defaultRules(), loans: [",
    "S = { now, seq: 7, qseq: 2, rules: defaultRules(), items: defaultItems(), loans: [")
rep("""  S.loans.forEach(l => { l.deadline = deadlineFor(l.created, l.pickup); });
  save();
}""",
"""  S.items.find(i => i.name === "고데기").repair = 1; S.items.find(i => i.name === "고데기").repairMemo = "전원 불량(가상)";
  syncItems();
  S.loans.forEach(l => { l.deadline = deadlineFor(l.created, l.pickup); });
  save();
}""")
rep("function load() { try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.loans && s.rules) { S = s; return; } } catch (e) {} seed(); }",
    "function load() { try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.loans && s.rules) { S = s; if (!S.items) S.items = defaultItems(); syncItems(); return; } } catch (e) {} seed(); }")

# 3. 남은 개수 계산: 수리 중 제외
rep("""  let m = it.qty;
  for (let d = d0(from); d <= d0(to); d = addDays(d, 1)) m = Math.min(m, it.qty - usedOn(name, d, ex));""",
"""  const cap = usable(it); let m = cap;
  for (let d = d0(from); d <= d0(to); d = addDays(d, 1)) m = Math.min(m, cap - usedOn(name, d, ex));""")

# 4. 물품 고르기 목록: 수리 중 표시
rep("""<div class="nm"><span class="cat">' + i.cat + "</span>" + esc(i.name) + '</div><div class="left">' + (n == null ? "다수" : "남은 <b>" + n + "</b> / " + i.qty) +""",
    """<div class="nm"><span class="cat">' + i.cat + "</span>" + esc(i.name) + (i.repair ? '<span class="fix">수리 중 ' + i.repair + '</span>' : "") + '</div><div class="left">' + (n == null ? "다수" : "남은 <b>" + n + "</b> / " + usable(i)) +""")

# 5. 장부 > 물품 표
rep("""  if (U.ledger === "items") h += "<table><tr><th>분류</th><th>이름</th><th>개수</th><th>오늘 나가 있거나 예약된 개수</th><th>오늘 남은 개수</th><th>하루 연체료(가상)</th></tr>" + ITEMS.map(i => { const u = usedOn(i.name, d0(S.now)); return "<tr><td>" + i.cat + "</td><td>" + esc(i.name) + "</td><td>" + (i.qty == null ? "다수" : i.qty) + "</td><td>" + (u || "") + "</td><td>" + (i.qty == null ? "다수" : i.qty - u) + "</td><td>" + S.rules.fee.toLocaleString() + "원</td></tr>"; }).join("") + "</table>";""",
    """  if (U.ledger === "items") h += "<table><tr><th>분류</th><th>이름</th><th>전체 개수</th><th>수리 중</th><th>상태</th><th>오늘 나가 있거나 예약된 개수</th><th>오늘 남은 개수</th><th>수리 메모</th><th>하루 연체료(가상)</th></tr>" + ITEMS.map(i => { const u = usedOn(i.name, d0(S.now)); return "<tr><td>" + i.cat + "</td><td>" + esc(i.name) + "</td><td>" + (i.qty == null ? "다수" : i.qty) + "</td><td>" + (i.repair || "") + "</td><td>" + itemStatus(i) + "</td><td>" + (u || "") + "</td><td>" + (i.qty == null ? "다수" : Math.max(0, usable(i) - u)) + "</td><td>" + esc(i.repairMemo) + "</td><td>" + S.rules.fee.toLocaleString() + "원</td></tr>"; }).join("") + "</table>";""")

# 6. 챗봇: 수리 중 반영
rep("""      if (n > 0) return i.name + eun(i.name) + " " + md(date) + "에 " + n + "개 남아 있어요(전체 " + i.qty + "개).";
      let x = date;""",
    """      if (n > 0) return i.name + eun(i.name) + " " + md(date) + "에 " + n + "개 남아 있어요(빌려 줄 수 있는 " + usable(i) + "개" + (i.repair ? ", 수리 중 " + i.repair + "개 제외" : "") + ").";
      if (usable(i) === 0) return i.name + eun(i.name) + " 지금 전부 수리 중이라 빌릴 수 없어요. 위원에게 물어보시면 수리 일정을 알려 드릴 수 있어요.";
      let x = date;""")
rep("""      return i.name + "(" + i.qty + "개)는 " + md(date) + "에 예약이 차서 어려워요. " + md(x) + "부터 빌릴 수 있어요."; });""",
    """      return i.name + "(" + usable(i) + "개)는 " + md(date) + "에 예약이 차서 어려워요. " + md(x) + "부터 빌릴 수 있어요."; });""")
rep("""  if (items.length) return { t: items.slice(0, 6).map(i => i.name + " " + (i.qty == null ? "다수" : i.qty + "개")).join(", ") + "가 있어요." +""",
    """  if (items.length) return { t: items.slice(0, 6).map(i => i.name + " " + (i.qty == null ? "다수" : usable(i) + "개" + (i.repair ? "(수리 중 " + i.repair + "개 제외)" : ""))).join(", ") + "가 있어요." +""")

# 7. 탭 추가 + 화면
rep('const tabs = [["g", "위원"], ["board", "현황판"], ["ledger", "장부"], ["rules", "규칙 설정"], ["s"],',
    'const tabs = [["g", "위원"], ["board", "현황판"], ["items", "물품 관리"], ["ledger", "장부"], ["rules", "규칙 설정"], ["s"],')
rep('$("main").innerHTML = { board: renderBoard, apply: renderApply, mine: renderMine, ledger: renderLedger, rules: renderRules }[U.tab]();',
    '$("main").innerHTML = { board: renderBoard, apply: renderApply, mine: renderMine, ledger: renderLedger, rules: renderRules, items: renderItems }[U.tab]();')

rep("""/* --- 규칙 설정 --- */
function renderRules() {""",
"""/* --- 물품 관리(위원): 추가·수정·삭제, 수리 중 빼 두기 --- */
function renderItems() {
  const kw = U.isearch.trim(), today = d0(S.now), f = U.iform;
  const rows = ITEMS.filter(i => (U.icat === "전체" || i.cat === U.icat) && (!kw || i.name.includes(kw)));
  const nFix = ITEMS.filter(i => i.repair).length, nAll = ITEMS.filter(i => i.qty != null && i.repair >= i.qty).length;
  const catOpts = c => CATS.slice(1).map(x => '<option value="' + x + '"' + (x === c ? " selected" : "") + ">" + x + "</option>").join("");
  const row = i => { const u = usedOn(i.name, today), many = i.qty == null, canUp = !many && i.repair < i.qty, canDn = i.repair > 0;
    return '<tr class="' + (!many && i.repair >= i.qty ? "hot" : "") + '"><td>' + i.cat + "</td><td>" + esc(i.name) + (i.repairMemo ? '<br><span class="note">' + esc(i.repairMemo) + "</span>" : "") + "</td><td>" + (many ? "다수" : i.qty) + "</td><td>" + (i.repair || "") + "</td><td>" + (many ? "다수" : usable(i)) + "</td><td>" + (many ? "다수" : Math.max(0, usable(i) - u)) + "</td><td>" + itemStatus(i) +
      '</td><td><div class="acts">' + (many ? '<span class="note">수량 관리 안 함</span>' : '<button class="btn sm' + (canUp ? "" : " gray") + '" data-act="i-rep" data-n="' + esc(i.name) + '" data-d="1"' + (canUp ? "" : " disabled") + '>수리 중 +1</button><button class="btn sm gray" data-act="i-rep" data-n="' + esc(i.name) + '" data-d="-1"' + (canDn ? "" : " disabled") + '>수리 끝 −1</button>') +
      '<button class="btn sm line" data-act="i-edit" data-n="' + esc(i.name) + '">수정</button><button class="btn sm red" data-act="i-del" data-n="' + esc(i.name) + '">삭제</button></div></td></tr>'; };
  return '<h2><span>물품 관리</span> · 위원 화면</h2><p class="desc">물품을 추가·수정·삭제하고, 고장 난 물품은 <b>수리 중</b>으로 빼 둡니다. 수리 중인 개수는 빌리는 사람 화면과 챗봇의 "남은 개수"에서 바로 빠집니다.</p>' +
    '<div class="kpis"><div class="kpi"><div class="n">' + ITEMS.length + '</div><div class="l">물품 종류</div></div><div class="kpi' + (nFix ? " amber" : "") + '"><div class="n">' + nFix + '</div><div class="l">수리 중인 물품(종)</div></div><div class="kpi' + (nAll ? " warn" : "") + '"><div class="n">' + nAll + '</div><div class="l">전체 수리 중(빌릴 수 없음)</div></div></div>' +
    '<div class="cols"><div><div class="card"><h3>물품 목록<span class="cnt">' + rows.length + '</span><span class="right">상태: 정상 · 수리 중 N개 · 전체 수리 중</span></h3><div class="body" style="padding-bottom:10px"><div class="chips" style="margin-bottom:10px">' +
    CATS.map(c => '<button class="chip' + (U.icat === c ? " on" : "") + '" data-act="i-cat" data-c="' + c + '">' + c + "</button>").join("") + '</div><input id="isearch" placeholder="물품 이름 찾기" value="' + esc(U.isearch) + '" style="width:100%;border:1px solid #c8c8c8;border-radius:3px;padding:8px 10px"></div><div class="scroll" id="itable">' +
    (rows.length ? "<table><tr><th>분류</th><th>이름</th><th>전체 개수</th><th>수리 중</th><th>빌려 줄 수 있는 개수</th><th>오늘 남은 개수</th><th>상태</th><th>처리</th></tr>" + rows.map(row).join("") + "</table>" : '<div class="empty">찾는 물품이 없습니다.</div>') + "</div></div></div>" +
    '<div><div class="card"><h3>물품 추가</h3><div class="body"><label class="f">분류<select id="i-cat">' + catOpts(f.cat || "생활") + '</select></label><label class="f">이름<input id="i-name" value="' + esc(f.name || "") + '" placeholder="예: 보드게임 카탄"></label>' +
    '<label class="f">개수<input type="number" min="1" id="i-qty" value="' + esc(f.qty || 1) + '"' + (f.many ? " disabled" : "") + '></label><label style="display:block;font-size:13px;margin-bottom:12px"><input type="checkbox" id="i-many"' + (f.many ? " checked" : "") + '> 다수(수량 관리 안 함)</label><button class="btn" data-act="i-add">물품 추가</button></div></div>' +
    '<div class="card"><h3>수리 중이란</h3><div class="body"><ul class="rules"><li>고장·파손된 물품을 하나씩 빼 두는 상태입니다. 전체 개수는 그대로 두고, 빌려 줄 수 있는 개수에서만 뺍니다.</li><li>반납 확인 때 "이상 있음"이면 그 자리에서 수리 중으로 뺄 수 있습니다.</li><li>수리가 끝나면 [수리 끝 −1]로 되돌립니다.</li><li>진행 중인 대여에 들어 있는 물품은 삭제할 수 없습니다.</li></ul></div></div></div></div>';
}

/* --- 규칙 설정 --- */
function renderRules() {""")

# 8. 모달: 물품 수정·삭제, 반납 때 수리 중 빼기
rep("""  if (m.type === "return") { const i = lateInfo(l, S.now); t = "반납 확인 · " + l.id; ok = "반납 확인"; b = "<p><b>" + esc(l.org) + " · " + esc(l.name) + "</b><br>" + esc(itemsText(l)) + "</p><b>물품 상태</b>" + '<div class="radio"><label><input type="radio" name="cond" value="정상" checked> 정상</label><label><input type="radio" name="cond" value="이상 있음"> 이상 있음</label></div><label class="f">메모(이상이 있을 때)<input id="m-memo"></label><label><input type="checkbox" id="m-photo"> 사진을 붙임(시연용 표시)</label>' +""",
    """  if (m.type === "return") { const i = lateInfo(l, S.now); t = "반납 확인 · " + l.id; ok = "반납 확인"; b = "<p><b>" + esc(l.org) + " · " + esc(l.name) + "</b><br>" + esc(itemsText(l)) + "</p><b>물품 상태</b>" + '<div class="radio"><label><input type="radio" name="cond" value="정상" checked> 정상</label><label><input type="radio" name="cond" value="이상 있음"> 이상 있음</label></div><label class="f">메모(이상이 있을 때)<input id="m-memo"></label>' +
    '<div style="margin:6px 0 10px"><b>이상이 있으면 수리 중으로 빼기</b>(물품마다 1개)<br>' + l.items.map(x => { const it = ITEM[x.name]; return it && it.qty != null ? '<label style="display:block;font-size:13px;margin-top:4px"><input type="checkbox" class="m-fix" value="' + esc(x.name) + '"' + (it.repair >= it.qty ? " disabled" : "") + "> " + esc(x.name) + " 1개를 수리 중으로" + (it.repair ? ' <span class="note">(지금 수리 중 ' + it.repair + "개)</span>" : "") + "</label>" : ""; }).join("") + '</div><label><input type="checkbox" id="m-photo"> 사진을 붙임(시연용 표시)</label>' +""")

rep("""  $("modal").innerHTML = '<div class="ov"><div class="modal"><h3>' + t + '</h3>""",
    """  if (m.type === "item-edit") { const it = ITEM[m.name], many = it.qty == null; t = "물품 수정 · " + esc(it.name); ok = "저장";
    b = '<label class="f">이름<input id="e-name" value="' + esc(it.name) + '"></label><label class="f">분류<select id="e-cat">' + CATS.slice(1).map(x => '<option value="' + x + '"' + (x === it.cat ? " selected" : "") + ">" + x + "</option>").join("") + '</select></label>' +
      '<div class="row2"><label class="f">전체 개수<input type="number" min="1" id="e-qty" value="' + (many ? 1 : it.qty) + '"' + (many ? " disabled" : "") + '></label><label class="f">수리 중 개수<input type="number" min="0" id="e-rep" value="' + (it.repair || 0) + '"' + (many ? " disabled" : "") + '></label></div>' +
      '<label style="display:block;font-size:13px;margin-bottom:10px"><input type="checkbox" id="e-many"' + (many ? " checked" : "") + '> 다수(수량 관리 안 함)</label><label class="f">수리 메모(고장 내용·수리 예정)<input id="e-memo" value="' + esc(it.repairMemo) + '"></label>' + (m.err ? '<div class="viol"><ul><li>' + esc(m.err) + "</li></ul></div>" : ""); }
  if (m.type === "item-del") { const it = ITEM[m.name]; t = "물품 삭제"; ok = "삭제"; b = "<p><b>" + esc(it.name) + "</b>(" + it.cat + ", " + (it.qty == null ? "다수" : it.qty + "개") + ")를 목록에서 지웁니다.</p>" + '<p class="note">지난 대여 기록의 물품 이름은 그대로 남습니다.</p>'; }
  $("modal").innerHTML = '<div class="ov"><div class="modal"><h3>' + t + '</h3>""")

rep("""  if (m.type === "return") { const i = lateInfo(l, S.now); l.status = "반납 완료"; l.returnedAt = S.now; l.cond = document.querySelector("input[name=cond]:checked").value; l.memo = $("m-memo").value; l.photoIn = $("m-photo").checked; l.lateDays = i.days; l.lateFee = i.fee; toast(l.id + " 반납 " + hm(S.now) + " 기록" + (i.days ? " · 연체 " + i.days + "일 " + i.fee.toLocaleString() + "원" : "")); }""",
    """  if (m.type === "return") { const i = lateInfo(l, S.now); l.status = "반납 완료"; l.returnedAt = S.now; l.cond = document.querySelector("input[name=cond]:checked").value; l.memo = $("m-memo").value; l.photoIn = $("m-photo").checked; l.lateDays = i.days; l.lateFee = i.fee;
    const fixed = []; document.querySelectorAll(".m-fix:checked").forEach(c => { const it = ITEM[c.value]; if (it && it.qty != null && it.repair < it.qty) { it.repair++; it.repairMemo = (l.memo ? l.memo + " · " : "") + l.id + " 반납 때 이상"; fixed.push(it.name); } });
    if (fixed.length) l.cond = "이상 있음";
    toast(l.id + " 반납 " + hm(S.now) + " 기록" + (i.days ? " · 연체 " + i.days + "일 " + i.fee.toLocaleString() + "원" : "") + (fixed.length ? " · 수리 중으로 뺌: " + fixed.join(", ") : "")); }
  if (m.type === "item-edit") {
    const it = ITEM[m.name], name = $("e-name").value.trim(), many = $("e-many").checked, qty = many ? null : Math.max(1, +$("e-qty").value || 1), rep = many ? 0 : Math.min(qty, Math.max(0, +$("e-rep").value || 0));
    if (!name) { m.err = "이름을 적어 주세요."; renderModal(); return; }
    if (name !== it.name && ITEM[name]) { m.err = "'" + name + "' 물품이 이미 있어요."; renderModal(); return; }
    if (name !== it.name) S.loans.forEach(l2 => l2.items.forEach(x => { if (x.name === it.name) x.name = name; }));
    Object.assign(it, { name, cat: $("e-cat").value, qty, repair: rep, repairMemo: $("e-memo").value.trim() }); syncItems(); toast(name + " 수정 저장" + (qty != null && usedOn(name, d0(S.now)) > usable(it) ? " · 주의: 오늘 나가 있거나 예약된 개수가 빌려 줄 수 있는 개수보다 많아요." : ""));
  }
  if (m.type === "item-del") { const it = ITEM[m.name]; S.items.splice(S.items.indexOf(it), 1); syncItems(); delete U.cart[it.name]; toast(it.name + " 삭제"); }""")

# 9. 이벤트
rep("""  else if (a === "cat") U.cat = b.dataset.c;""",
    """  else if (a === "cat") U.cat = b.dataset.c;
  else if (a === "i-cat") U.icat = b.dataset.c;
  else if (a === "i-rep") { const it = ITEM[b.dataset.n], d = +b.dataset.d; if (!it || it.qty == null) return; it.repair = Math.min(it.qty, Math.max(0, (it.repair || 0) + d)); if (!it.repair) it.repairMemo = ""; else if (d > 0 && !it.repairMemo) it.repairMemo = md(S.now) + " 위원이 수리 중으로 뺌"; save(); toast(it.name + (d > 0 ? " 1개를 수리 중으로 뺐습니다" : " 1개 수리 끝") + " · 수리 중 " + it.repair + "개, 빌려 줄 수 있는 " + usable(it) + "개"); }
  else if (a === "i-edit") U.modal = { type: "item-edit", name: b.dataset.n };
  else if (a === "i-del") { const it = ITEM[b.dataset.n], used = S.loans.filter(l2 => ACTIVE.includes(l2.status) && l2.items.some(x => x.name === it.name)); if (used.length) { toast("진행 중인 대여(" + used.map(x => x.id).join(", ") + ")에 들어 있어 삭제할 수 없어요. 반납 뒤에 지우거나, 개수를 고치세요."); return; } U.modal = { type: "item-del", name: it.name }; }
  else if (a === "i-add") {
    const name = $("i-name").value.trim(), many = $("i-many").checked, qty = many ? null : Math.max(1, +$("i-qty").value || 1), cat = $("i-cat").value;
    U.iform = { name, many, qty: $("i-qty").value, cat };
    if (!name) { toast("물품 이름을 적어 주세요."); return; }
    if (ITEM[name]) { toast("'" + name + "' 물품이 이미 있어요. 개수를 바꾸려면 [수정]을 누르세요."); return; }
    S.items.push({ cat, name, qty, repair: 0, repairMemo: "" }); syncItems(); U.iform = { cat }; save(); toast(name + " 추가 · " + cat + ", " + (many ? "다수" : qty + "개"));
  }""")
rep("""document.addEventListener("input", e => { if (e.target.id === "search") { U.search = e.target.value; $("items").innerHTML = itemListHtml(); } });""",
    """document.addEventListener("input", e => { if (e.target.id === "search") { U.search = e.target.value; $("items").innerHTML = itemListHtml(); } });
document.addEventListener("change", e => { if (e.target.id === "i-many") { U.iform = { name: $("i-name").value, many: e.target.checked, qty: $("i-qty").value, cat: $("i-cat").value }; render(); } if (e.target.id === "e-many" && U.modal) { const on = e.target.checked; ["e-qty", "e-rep"].forEach(k => $(k).disabled = on); } });
document.addEventListener("keydown", e => { if (e.target.id === "isearch" && e.key === "Enter") e.preventDefault(); });""")
# 물품 관리 검색: 입력마다 표만 갱신
rep("""document.addEventListener("input", e => { if (e.target.id === "search") { U.search = e.target.value; $("items").innerHTML = itemListHtml(); } });
document.addEventListener("change", e => { if (e.target.id === "i-many")""",
    """document.addEventListener("input", e => { if (e.target.id === "search") { U.search = e.target.value; $("items").innerHTML = itemListHtml(); } if (e.target.id === "isearch") { U.isearch = e.target.value; const v = e.target.value; render(); const i = $("isearch"); if (i) { i.focus(); i.setSelectionRange(v.length, v.length); } } });
document.addEventListener("change", e => { if (e.target.id === "i-many")""")

# 안내 문구(현황판 desc 등)에서 물품 설명 보강: 규칙 설정 '아직 정해지지 않은 것'은 그대로.
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("OK", n0, "->", len(s))
