# -*- coding: utf-8 -*-
"""빌림톡 프로토타입: 중복 신청 확인(+기존 건 합쳐 고치기) / 취소(안 옴·신청자) / 대기 신청 패치."""
import io, sys
P = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트\빌림톡_프로토타입.html"
s = io.open(P, encoding="utf-8").read()
n0 = len(s)

def rep(old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        print("MISMATCH (%d found, want %d):" % (c, count), old[:100]); sys.exit(1)
    s = s.replace(old, new)

# --- CSS
rep(".flag{color:var(--red);font-weight:700;font-size:12px}",
    ".flag{color:var(--red);font-weight:700;font-size:12px}\n.b-wait{color:#6B4FA0;border-color:#CDBDE6;background:#F6F2FC}.wait-t{color:#6B4FA0;font-size:11px;font-weight:500}\n.btn.purple{background:#6B4FA0;border-color:#6B4FA0}.btn.purple:hover{background:#523A80}\n.dupbox{border:1px solid #F3C891;background:#FFF8EE;color:#7A4A00;border-radius:3px;padding:10px 12px;margin-bottom:12px;font-size:13px}.dupbox ul{margin:4px 0 0;padding-left:18px}.dupbox li{margin-bottom:4px}")

# --- U 상태
rep('modal: null, icat: "전체", isearch: "", iform: {} };',
    'modal: null, icat: "전체", isearch: "", iform: {}, editId: null, dups: [], wantWait: false };')

# --- 시드: 대기 신청 1건
rep("S = { now, seq: 7, qseq: 2,", "S = { now, seq: 8, qseq: 2,")
rep("""{ outAt: at(o(-2), 12, 8), returnedAt: at(o(-1), 11, 40), cond: "정상" })
  ], inquiries""",
    """{ outAt: at(o(-2), 12, 8), returnedAt: at(o(-1), 11, 40), cond: "정상" }),
    L(7, "경영학부 학생회", "박가상", "010-0000-0003", [{ name: "빔프로젝터", qty: 1 }], at(o(4), 13), at(o(5), 13), "대기", at(base, 10, 5), { memo: "대기 신청" })
  ], inquiries""")

# --- 규칙 검사: 고치는 건 제외, 남은 개수 부족만 있는지 표시
rep("function checkRules(a) {   // A4. 규칙 검사\n  const v = [], R = S.rules;",
    "function checkRules(a, ex) {   // A4. 규칙 검사 (ex: 고치는 중인 건은 남은 개수 계산에서 뺌)\n  const v = [], R = S.rules; let stock = 0;")
rep("""    const n = avail(i.name, a.pickup, a.due);
    if (n != null && i.qty > n) v.push(i.name + ": " + md(a.pickup) + "~" + md(a.due) + "에 남은 개수는 " + n + "개인데 " + i.qty + "개를 신청했어요.");
  });
  return v;""",
    """    const n = avail(i.name, a.pickup, a.due, ex), cap = usable(ITEM[i.name]);
    if (cap != null && i.qty > cap) v.push(i.name + ": 빌려 줄 수 있는 개수는 모두 " + cap + "개예요" + (ITEM[i.name].repair ? "(수리 중 " + ITEM[i.name].repair + "개 제외)" : "") + ".");
    else if (n != null && i.qty > n) { v.push(i.name + ": " + md(a.pickup) + "~" + md(a.due) + "에 남은 개수는 " + n + "개인데 " + i.qty + "개를 신청했어요."); stock++; }
  });
  v.stockOnly = stock > 0 && stock === v.length;   // 남은 개수만 모자람 → 대기 신청 가능
  return v;""")

# --- createLoan: 대기
rep("function createLoan(a, source) {", "function createLoan(a, source, wait) {")
rep("""{ l.status = "확정"; l.memo = "바로 확정 물품"; }
  S.loans.push(l);""",
    """{ l.status = "확정"; l.memo = "바로 확정 물품"; }
  if (wait) { l.status = "대기"; l.deadline = 0; l.memo = "대기 신청"; }
  S.loans.push(l);""")

# --- 도우미: 중복·노쇼·대기
rep("""const itemsText = l => l.items.map(i => i.name + " " + i.qty).join(", ");""",
    """const itemsText = l => l.items.map(i => i.name + " " + i.qty).join(", ");
const isNoShow = l => l.status === "확정" && S.now > l.pickup;   // 받을 시간이 지났는데 안 옴
const OPEN = ["대기", "신청됨", "확정", "대여 중"];
const normPhone = p => String(p || "").replace(/\\D/g, "");
function findDups(a, ex) {   // 같은 연락처나 같은 단체가 기간이 겹치는 진행 중 건
  const ph = normPhone(a.phone), org = (a.org || "").replace(/\\s/g, "");
  return S.loans.filter(l => l.id !== ex && OPEN.includes(l.status) && ((ph && normPhone(l.phone) === ph) || (org && l.org.replace(/\\s/g, "") === org)) && d0(l.pickup) <= d0(a.due) && d0(a.pickup) <= d0(l.due));
}
const dupOf = l => OPEN.includes(l.status) ? findDups(l, l.id) : [];
const waitList = () => S.loans.filter(x => x.status === "대기").sort((a, b) => a.created - b.created);
const waitNo = l => waitList().indexOf(l) + 1;
function shortOf(l) { return l.items.filter(i => { const n = avail(i.name, l.pickup, l.due, l.id); return n != null && i.qty > n; }).map(i => i.name + " " + (i.qty - avail(i.name, l.pickup, l.due, l.id)) + "개"); }
function promoteWaitlist() {   // 거절·취소·반납·수리 끝으로 자리가 나면 먼저 신청한 대기부터 '신청됨'으로 올림
  const up = [], gone = [];
  waitList().forEach(l => {
    if (S.now >= l.pickup) { l.status = "취소"; l.reason = "대기 중 받을 시간이 지남"; gone.push(l.id); return; }
    if (!shortOf(l).length) { l.status = "신청됨"; l.deadline = deadlineFor(S.now, l.pickup); l.memo = "대기에서 올라옴 " + mdhm(S.now); l.promotedAt = S.now; up.push(l.id); }
  });
  return (up.length ? " · 대기 → 신청됨: " + up.join(", ") : "") + (gone.length ? " · 대기 만료(취소): " + gone.join(", ") : "");
}""")

# --- 배지
rep('"반납 완료": "b-done", "거절": "b-no" }[st])', '"반납 완료": "b-done", "거절": "b-no", "대기": "b-wait", "취소": "b-done" }[st])')

# --- 현황판: 중복 의심·노쇼·취소 버튼·대기 카드
rep("function rowNote(l) {", """function rowNote(l) {
  const dp = dupOf(l);
  return (dp.length ? '<span class="flag">중복 의심: ' + dp.map(x => x.id).join(", ") + "</span><br>" : "") + rowNote0(l);
}
function rowNote0(l) {""")
rep("""  if (l.status === "확정") return '<span class="note">' + (l.memo || "받으러 오면 [내어 줌]") + "</span>";""",
    """  if (isNoShow(l)) return '<span class="flag">받을 시간 지남 · ' + mdhm(l.pickup) + '</span><br><span class="note">오지 않으면 [취소]로 개수를 되돌림</span>';
  if (l.status === "확정") return '<span class="note">' + (l.memo || "받으러 오면 [내어 줌]") + "</span>";""")
rep("""  if (l.status === "확정") b = '<button class="btn sm" data-act="m-out" data-id="' + l.id + '">내어 줌</button>';""",
    """  if (l.status === "확정") b = '<button class="btn sm" data-act="m-out" data-id="' + l.id + '">내어 줌</button><button class="btn sm red" data-act="m-cancel" data-id="' + l.id + '">취소</button>';""")
rep("""const rank = l => isLateConfirm(l) ? 0 : isOverdue(l) ? 1 :""", """const rank = l => isLateConfirm(l) ? 0 : isOverdue(l) || isNoShow(l) ? 1 :""")
rep("""(isLateConfirm(l) || isOverdue(l) ? "hot" : "")""", """(isLateConfirm(l) || isOverdue(l) || isNoShow(l) ? "hot" : "")""")
rep('"확정 대기" + (lateC ?', '"확정할 신청" + (lateC ?')
rep(""": '<div class="empty">해당하는 건이 없습니다.</div>') + "</div></div></div>" +""",
    """: '<div class="empty">해당하는 건이 없습니다.</div>') + "</div></div>" + waitCard() + "</div>" +""")
rep("function renderBoard() {", """function waitCard() {
  const w = waitList();
  return '<div class="card"><h3>대기 신청 <span class="cnt">' + w.length + '</span><span class="right">자리가 나면 먼저 신청한 순서로 \\'신청됨\\'에 올라감</span></h3><div class="scroll">' +
    (w.length ? "<table><tr><th>순서</th><th>신청 번호</th><th>단체 · 이름</th><th>물품</th><th>받을 시간</th><th>반납 기한</th><th>모자란 것</th><th>처리</th></tr>" + w.map((l, k) => { const dp = dupOf(l);
      return "<tr><td><b>" + (k + 1) + "</b></td><td><b>" + l.id + "</b></td><td>" + esc(l.org) + "<br>" + esc(l.name) + "</td><td>" + esc(itemsText(l)) + "</td><td>" + mdhm(l.pickup) + "</td><td>" + mdhm(l.due) + '</td><td><span class="wait-t">' + esc(shortOf(l).join(", ")) + "</span>" + (dp.length ? '<br><span class="flag">중복 의심: ' + dp.map(x => x.id).join(", ") + "</span>" : "") +
        '</td><td><div class="acts"><button class="btn sm red" data-act="m-cancel" data-id="' + l.id + '">취소</button><button class="btn sm gray" data-act="copy" data-id="' + l.id + '">안내 문구 복사</button></div></td></tr>'; }).join("") + "</table>" : '<div class="empty">대기 중인 신청이 없습니다.</div>') + "</div></div>";
}
function renderBoard() {""")

# --- 물품 고르기·신청: 고치기 모드, 대기 담기, 중복 안내
rep("""  return rows.map(i => { const n = avail(i.name, from, to), c = U.cart[i.name] || 0, zero = n === 0;""",
    """  return rows.map(i => { const n = avail(i.name, from, to, U.editId || undefined), c = U.cart[i.name] || 0, zero = n === 0;""")
rep("""(n == null ? "다수" : "남은 <b>" + n + "</b> / " + usable(i)) +""",
    """(n == null ? "다수" : "남은 <b>" + n + "</b> / " + usable(i)) + (n != null && c > n ? '<br><span class="wait-t">' + (c - n) + "개 대기</span>" : "") +""")
rep("""(zero || (n != null && c >= n) ? " disabled" : "")""", """(n != null && c >= usable(i) ? " disabled" : "")""")
rep("""function renderApply() {""", """function applyNotes() {
  const ed = U.editId && S.loans.find(x => x.id === U.editId); let h = "";
  if (ed) h += '<div class="info"><b>' + ed.id + "(" + ed.status + ") 고치는 중</b>입니다. 저장하면 새 건이 아니라 이 건이 바뀝니다." + (ed.status === "확정" ? " 확정된 건이라 저장하면 위원이 다시 확인합니다." : "") + '<div class="acts" style="margin-top:8px"><button class="btn sm gray" data-act="edit-cancel">고치기 그만</button></div></div>';
  if (U.viol.length) h += '<div class="viol"><b>신청할 수 없어요.</b><ul>' + U.viol.map(v => "<li>" + esc(v) + "</li>").join("") + "</ul>" + (U.viol.stockOnly && (!ed || ed.status === "대기") ? '<div style="margin-top:8px;color:#333">남은 개수만 모자라요. <b>대기 신청</b>을 하면 앞 건이 거절·취소되거나 자리가 날 때 먼저 신청한 순서로 올라가요. 받을 시간까지 자리가 나지 않으면 자동으로 취소됩니다.</div><button class="btn sm purple" style="margin-top:8px" data-act="submit-wait">대기 신청으로 넣기</button>' : "") + "</div>";
  if (U.dups.length) h += '<div class="dupbox"><b>이미 신청한 건이 있어요.</b> 같은 단체 또는 연락처로 기간이 겹칩니다. 한 단체는 같은 기간에 한 건으로 받는 것이 원칙이에요.<ul>' + U.dups.map(id => { const x = S.loans.find(y => y.id === id); return "<li><b>" + x.id + "</b> " + badge(x.status) + " " + esc(itemsText(x)) + " · " + mdhm(x.pickup) + " ~ " + mdhm(x.due) + (["대기", "신청됨", "확정"].includes(x.status) ? ' <button class="btn sm" data-act="dup-merge" data-id="' + x.id + '">이 건에 합쳐 고치기</button>' : ""); }).join("") + '</ul><button class="btn sm gray" style="margin-top:6px" data-act="submit-new">다른 행사라 새로 신청</button></div>';
  return h;
}
function renderApply() {""")
rep("""'<div><div class="card"><h3>3. 신청서</h3><div class="body">' + (U.viol.length ? '<div class="viol"><b>신청할 수 없어요.</b><ul>' + U.viol.map(v => "<li>" + esc(v) + "</li>").join("") + "</ul></div>" : "") +""",
    """'<div><div class="card"><h3>3. 신청서' + (U.editId ? ' <span class="right" style="color:var(--orange);font-weight:700">' + U.editId + " 고치는 중</span>" : "") + '</h3><div class="body">' + applyNotes() +""")
rep("""cart.map(([n, q]) => "<li>" + esc(n) + " " + q + "개</li>").join("")""",
    """cart.map(([n, q]) => { const a = avail(n, fromYmd(f.pd), Math.max(fromYmd(f.pd), fromYmd(f.rd)), U.editId || undefined); return "<li>" + esc(n) + " " + q + "개" + (a != null && q > a ? ' <span class="wait-t">남은 ' + a + "개 · 대기</span>" : "") + "</li>"; }).join("")""")
rep("""'<button class="btn big" style="width:100%" data-act="submit">신청</button>""",
    """'<button class="btn big" style="width:100%" data-act="submit">' + (U.editId ? "고친 내용 저장" : "신청") + '</button>""")
rep("""날짜를 고르면 그 기간에 남은 개수가 바로 보입니다. 규칙에 맞지 않는 신청은 그 자리에서 막습니다.</p>""",
    """날짜를 고르면 그 기간에 남은 개수가 바로 보입니다. 규칙에 맞지 않는 신청은 그 자리에서 막습니다. 남은 개수가 모자라면 대기 신청을 할 수 있습니다.</p>""")

# --- 신청 처리 함수
rep("function lateInfo(l, t) {", """function doSubmit(wait, dupOk) {   // A4 규칙 검사 → 중복 확인 → A5 장부 기록(새 건 · 고친 건 · 대기)
  const f = U.form, ed = U.editId && S.loans.find(x => x.id === U.editId), ex = ed ? ed.id : undefined;
  const req = { name: (f.name || "").trim(), org: (f.org || "").trim(), phone: (f.phone || "").trim(), items: Object.entries(U.cart).map(([name, qty]) => ({ name, qty })), pickup: fromYmd(f.pd, +f.ph), due: fromYmd(f.rd, +f.rh) };
  const v = checkRules(req, ex), toWait = wait && v.stockOnly && (!ed || ed.status === "대기");
  U.wantWait = wait; U.dups = []; U.viol = toWait ? [] : v;
  if (U.viol.length) return;
  if (!dupOk) { const d = findDups(req, ex); if (d.length) { U.dups = d.map(x => x.id); return; } }
  const done = id => { U.cart = {}; U.form = {}; U.sel = id; U.editId = null; U.tab = "mine"; U.wantWait = false; };
  if (ed) {
    const was = ed.status;
    Object.assign(ed, { name: req.name, org: req.org, phone: req.phone, items: req.items, pickup: req.pickup, due: req.due, memo: "신청자가 고침 " + mdhm(S.now) });
    if (was === "확정") ed.status = "신청됨";
    if (ed.status === "신청됨") ed.deadline = deadlineFor(S.now, ed.pickup);
    const pm = promoteWaitlist(); save(); done(ed.id);
    toast(ed.id + " 고친 내용을 저장했습니다." + (was === "확정" ? " 확정됐던 건이라 위원이 다시 확인합니다." : "") + pm); return;
  }
  const n = createLoan(req, "웹", toWait); done(n.id);
  toast(n.id + (toWait ? " 대기 신청이 들어갔습니다(대기 " + waitNo(n) + "번째)." : " 신청이 장부에 들어갔습니다." + (n.status === "확정" ? " 바로 확정 물품이라 확정됐습니다." : "")));
}
function lateInfo(l, t) {""")

# --- 내 대여
rep("""  const steps = l.status === "거절" ? '<div class="steps"><div class="did">신청됨</div><div class="rej">거절</div></div>' :""",
    """  const steps = l.status === "거절" || l.status === "취소" ? '<div class="steps"><div class="did">신청됨</div><div class="rej">' + l.status + "</div></div>" :
    l.status === "대기" ? '<div class="steps"><div class="now" style="background:#6B4FA0">대기 ' + waitNo(l) + "번째</div>" + order.map(x => "<div>" + x + "</div>").join("") + "</div>" :""")
rep("""  if (l.status === "거절") msg = "신청이 거절됐어요. 이유: " + esc(l.reason);""",
    """  if (l.status === "거절") msg = "신청이 거절됐어요. 이유: " + esc(l.reason);
  if (l.status === "대기") msg = "남은 개수가 모자라 <b>대기 " + waitNo(l) + "번째</b>예요. 모자란 것: " + esc(shortOf(l).join(", ")) + "<br>앞 건이 거절·취소되거나 자리가 나면 먼저 신청한 순서로 '신청됨'에 올라가고, 위원이 확정합니다. <b>" + mdhm(l.pickup) + "</b>까지 자리가 나지 않으면 자동으로 취소돼요.";
  if (l.status === "취소") msg = "취소됐어요. 이유: " + esc(l.reason);
  if (l.status === "신청됨" && l.promotedAt) msg = "자리가 나서 대기에서 올라왔어요. " + msg;""")
rep("""(l.returnedAt ? "<dt>반납 시간</dt><dd>" + mdhm(l.returnedAt) + " · 상태 " + esc(l.cond) + "</dd>" : "") + "</dl></div></div></div>";""",
    """(l.returnedAt ? "<dt>반납 시간</dt><dd>" + mdhm(l.returnedAt) + " · 상태 " + esc(l.cond) + "</dd>" : "") + "</dl>" +
    (["대기", "신청됨", "확정"].includes(l.status) ? '<div class="acts" style="margin-top:12px"><button class="btn sm line" data-act="mine-edit" data-id="' + l.id + '">고치기(물품 · 날짜)</button><button class="btn sm red" data-act="mine-cancel" data-id="' + l.id + '">신청 취소</button></div>' : "") + "</div></div></div>";""")

# --- 장부 메모
rep("""esc(l.status === "거절" ? "거절: " + l.reason : l.memo)""", """esc(l.status === "거절" || l.status === "취소" ? l.status + ": " + l.reason : l.memo)""")

# --- 규칙 미정 항목
rep("<li>상주 시간 · 공휴일 처리(지금은 주말만 뺌)</li></ul>",
    "<li>상주 시간 · 공휴일 처리(지금은 주말만 뺌)</li><li>중복 신청 기준(지금은 같은 단체·연락처 + 기간 겹침)</li><li>대기 순서(지금은 먼저 신청한 순, 자리에 맞는 건부터 올림)</li><li>받을 시간에 안 온 건을 몇 시간 뒤 취소할지</li></ul>")

# --- 챗봇
rep("""md(date) + "에 예약이 차서 어려워요. " + md(x) + "부터 빌릴 수 있어요."; });""",
    """md(date) + "에 예약이 차서 어려워요. " + md(x) + "부터 빌릴 수 있어요. 그날이 꼭 필요하면 대기 신청을 할 수 있어요."; });""")

# --- 모달: 취소, DM 중복
rep("""  if (m.type === "item-edit") { const it = ITEM[m.name], many""",
    """  if (m.type === "cancel") { t = (m.by === "me" ? "신청 취소 · " : "취소 · ") + l.id; ok = "취소 처리"; b = "<p><b>" + esc(l.org) + " · " + esc(l.name) + "</b> " + badge(l.status) + "<br>" + esc(itemsText(l)) + "<br>" + mdhm(l.pickup) + " ~ " + mdhm(l.due) + "</p>" +
    (m.by === "me" ? "<p>이 신청을 취소합니다.</p>" : '<label class="f">취소 이유<select id="m-creason"><option>받을 시간에 오지 않음</option><option>신청자가 취소 요청</option><option>기타(위원에게 문의)</option></select></label>') +
    '<p class="note">' + (l.status === "대기" ? "대기 순서에서 빠집니다." : "빼 두었던 개수가 되돌아가고, 대기 중인 다음 신청이 있으면 순서대로 올라갑니다.") + (m.by === "me" ? "" : " 이유는 신청한 사람의 내 대여 화면에 보입니다.") + "</p>"; }
  if (m.type === "item-edit") { const it = ITEM[m.name], many""")
rep("""    b = (m.viol && m.viol.length ? '<div class="viol"><b>저장할 수 없어요.</b>""",
    """    b = (m.dups && m.dups.length ? '<div class="dupbox"><b>장부에 겹치는 건이 있어요.</b> 같은 단체 또는 연락처로 기간이 겹칩니다.<ul>' + m.dups.map(id => { const x = S.loans.find(y => y.id === id); return "<li><b>" + x.id + "</b> " + x.status + " · " + esc(itemsText(x)) + " · " + mdhm(x.pickup) + "</li>"; }).join("") + "</ul>같은 신청이면 [닫기], 다른 행사면 아래 버튼을 한 번 더 누르세요.</div>" : "") + (m.viol && m.viol.length ? '<div class="viol"><b>저장할 수 없어요.</b>""")
rep("""    const v = checkRules(a); if (v.length) { m.viol = v; renderModal(); return; }""",
    """    const v = checkRules(a); if (v.length) { m.viol = v; renderModal(); return; }
    m.viol = []; if (!m.dupOk) { const dd = findDups(a); if (dd.length) { m.dups = dd.map(x => x.id); m.dupOk = true; renderModal(); return; } }""")
rep("""  if (m.type === "item-del") { const it = ITEM[m.name]; S.items.splice""",
    """  if (m.type === "cancel") { l.status = "취소"; l.reason = m.by === "me" ? "신청자가 취소" : $("m-creason").value; l.cancelledAt = S.now; if (U.editId === l.id) { U.editId = null; U.cart = {}; U.form = {}; } toast(l.id + " 취소 처리." + (m.by === "me" ? "" : " 빼 둔 개수를 되돌렸습니다.")); }
  if (m.type === "item-del") { const it = ITEM[m.name]; S.items.splice""")
rep("""  U.modal = null; save(); render();
}""",
    """  const pm = promoteWaitlist(); if (pm) toast($("toast").textContent + pm);
  U.modal = null; save(); render();
}""")

# --- 이벤트
rep("""  if (a === "tab") { U.tab = b.dataset.tab; U.viol = []; }""", """  if (a === "tab") { U.tab = b.dataset.tab; U.viol = []; U.dups = []; }""")
rep("""  else if (a === "t") { S.now += +b.dataset.h * 36e5; save(); }""",
    """  else if (a === "t") { S.now += +b.dataset.h * 36e5; const pm = promoteWaitlist(); save(); if (pm) toast("시연 시각을 옮겼습니다" + pm); }""")
rep("""Object.assign(U, { filter: "all", cart: {}, form: {}, viol: [], sel: null, chat: [], modal: null });""",
    """Object.assign(U, { filter: "all", cart: {}, form: {}, viol: [], sel: null, chat: [], modal: null, editId: null, dups: [], wantWait: false });""")
rep("""  else if (a === "m-reject") U.modal = { type: "reject", id };""",
    """  else if (a === "m-reject") U.modal = { type: "reject", id };
  else if (a === "m-cancel") U.modal = { type: "cancel", id, by: "staff" };
  else if (a === "mine-cancel") U.modal = { type: "cancel", id, by: "me" };
  else if (a === "mine-edit" || a === "dup-merge") {   // 기존 건을 신청 화면에 불러와 고침(합치기면 지금 담은 물품을 더함)
    const cart = {}; l.items.forEach(i => cart[i.name] = (cart[i.name] || 0) + i.qty);
    if (a === "dup-merge") Object.entries(U.cart).forEach(([n, q]) => cart[n] = (cart[n] || 0) + q);
    const k = a === "dup-merge" ? U.form : {};
    U.editId = l.id; U.cart = cart; U.viol = []; U.dups = [];
    U.form = { name: k.name || l.name, org: k.org || l.org, phone: k.phone || l.phone, pd: ymd(l.pickup), ph: new Date(l.pickup).getHours(), rd: ymd(l.due), rh: new Date(l.due).getHours() };
    U.tab = "apply"; toast(l.id + (a === "dup-merge" ? "에 지금 담은 물품을 합쳤습니다. 날짜·개수를 확인하고 저장하세요." : "을 고치는 중입니다. 물품·날짜를 바꾸고 저장하세요."));
  }
  else if (a === "edit-cancel") { U.editId = null; U.cart = {}; U.form = {}; U.viol = []; U.dups = []; }""")
# submit 처리 교체
i0 = s.index('  else if (a === "submit") {')
i1 = s.index('  else if (a === "ledger")', i0)
s = s[:i0] + '  else if (a === "submit" || a === "submit-wait" || a === "submit-new") doSubmit(a === "submit-wait" || (a === "submit-new" && U.wantWait), a === "submit-new");\n' + s[i1:]
rep("""const t = l.status === "신청됨" ? "[빌림톡] " """,
    """const t = l.status === "대기" ? "[빌림톡] " + l.org + " " + l.name + "님, 신청(" + l.id + ")은 남은 개수가 모자라 대기 " + waitNo(l) + "번째입니다. 자리가 나면 순서대로 올려 드리고, " + mdhm(l.pickup) + "까지 자리가 나지 않으면 자동으로 취소됩니다." :
      l.status === "신청됨" ? "[빌림톡] " """)
# 물품 삭제·수리: 대기 건도 보호, 수리 끝나면 대기 올림
rep("""S.loans.filter(l2 => ACTIVE.includes(l2.status) && l2.items.some(x => x.name === it.name))""",
    """S.loans.filter(l2 => OPEN.includes(l2.status) && l2.items.some(x => x.name === it.name))""")
rep("""save(); toast(it.name + (d > 0 ? " 1개를""", """const pm = promoteWaitlist(); save(); toast(it.name + (d > 0 ? " 1개를""")
rep("""" · 수리 중 " + it.repair + "개, 빌려 줄 수 있는 " + usable(it) + "개"); }""",
    """" · 수리 중 " + it.repair + "개, 빌려 줄 수 있는 " + usable(it) + "개" + pm); }""")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("OK", n0, "->", len(s))
