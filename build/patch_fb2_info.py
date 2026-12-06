# -*- coding: utf-8 -*-
"""피드백 ② 물품 상세정보 + ③ 물품별 세부 대여 조건(연결 제한·소모품 추가 구매).
patch_fb1_walkin.py 다음에 실행(build_fb.py가 순서대로 부름)."""
import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
html = open(SRC, encoding="utf-8").read()
assert "function renderWalkin()" in html, "fb1 먼저"
assert "function condBox(" not in html, "이미 적용됨 — build_fb.py로 처음부터 다시 만들 것"

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:80]!r}"
    html = html.replace(old, new)

# 1) 물품 데이터: 정보 3칸 + 조건(pair: 연결 제한, extra: 소모품 추가 구매). 피드백에 나온 2가지는 기본값으로 넣음
rep('let ITEMS = [], ITEM = {};',
    '''const ITEM_SEED = {   // 학복위 피드백(12/06). 앰프·유선마이크 정보 출처: Cort CM15G 한국어 매뉴얼 v25.12, 브리츠 공식 제품 페이지(p_no=344)
  "앰프": { pair: { with: ["유선마이크", "무선마이크"], max: 1 },
    spec: "Cort(콜트) CM15G · 출력 15W · 6.5인치 스피커 · 31.3×32.0×19.5cm · 5.2kg",
    howto: "INPUT 잭(1개)에 마이크 케이블의 6.25mm 플러그를 꽂고 POWER를 켭니다. CH SEL 버튼은 누르지 않은 상태(클린)로 두고, CLEAN VOLUME을 0에서 천천히 올립니다.\\n제조사 사용자 매뉴얼(한국어): https://www.cortguitars.com/wp-content/uploads/2025/12/KORCM15G_Manual_V25.12.pdf",
    caution: "습기가 있거나 비가 오는 곳에 두지 마세요(감전·화재 위험). 쓰지 않을 때는 전원 플러그를 뽑아 주세요." },
  "유선마이크": { spec: "브리츠(Britz) MC-1500B2K · 다이나믹 · 단일지향성 · 케이블 약 4.8m(XLR → 6.25mm 플러그)",
    howto: "케이블의 XLR 쪽을 마이크에, 6.25mm 플러그를 앰프 INPUT 잭에 꽂고 마이크의 ON/OFF 스위치를 ON으로 둡니다.\\n제조사 제품 정보: https://www.britz.co.kr/product/view.html?p_no=344",
    caution: "케이블은 선을 당기지 말고 플러그를 잡고 빼 주세요. 반납할 때 케이블도 함께 돌려주세요." },
  "폴라로이드 카메라": { extra: { name: "필름", free: 3, price: 1000, unit: "장" } } };
let ITEMS = [], ITEM = {};''')
rep('function syncItems() { S.items.forEach(i => { if (i.repair == null) i.repair = 0; if (i.repairMemo == null) i.repairMemo = ""; });',
    'function syncItems() { S.items.forEach(i => { if (i.repair == null) i.repair = 0; if (i.repairMemo == null) i.repairMemo = ""; const sd = ITEM_SEED[i.name] || {}; ["spec", "howto", "caution"].forEach(k => { if (i[k] == null) i[k] = sd[k] || ""; }); if (i.pair === undefined) i.pair = sd.pair ? JSON.parse(JSON.stringify(sd.pair)) : null; if (i.extra === undefined) i.extra = sd.extra ? Object.assign({}, sd.extra) : null; });')

HELP = r'''const CATS = ["전체", "피크닉", "행사", "스포츠", "생활"];

/* ===== 물품 정보·조건 (피드백 ②③) ===== */
(function () { const s = document.createElement("style"); s.textContent = ".lnk{background:none;border:0;padding:0;font:inherit;color:inherit;cursor:pointer;text-align:left}.lnk:hover{color:var(--blue);text-decoration:underline}.itag{display:inline-block;margin-left:6px;font-size:11px;border:1px solid #A9CBEA;color:var(--blue);background:#EEF5FC;border-radius:3px;padding:0 5px;white-space:nowrap;vertical-align:1px;font-weight:600}.itag.g{border-color:#ccc;color:#666;background:#f5f5f5}.condbox{border:1px solid #A9CBEA;background:#F4F8FD;border-radius:4px;padding:10px 12px;margin:0 0 12px;font-size:13px}.condbox .ci{margin-top:8px;line-height:1.7}.condbox .okt{color:#1E8E5A;font-weight:700}.condbox input.ex-in{width:56px;padding:2px 4px;border:1px solid #c8c8c8;border-radius:3px}.esec{margin:14px 0 6px;font-weight:700;border-top:1px solid #eee;padding-top:10px}.note.cond{color:#7A4A00}#e-err{color:#D6323A;font-size:13px}"; document.head.appendChild(s); })();
const jo = (w, a, b) => { const c = w.charCodeAt(w.length - 1); return c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 ? a : b; };
const linkify = s => s.replace(/https?:\/\/[^\s<]+/g, u => '<a href="' + u + '" target="_blank" rel="noopener">' + u.replace(/^https?:\/\/(www\.)?/, "").split("/")[0] + " 열기 ↗</a>");
const won = n => (+n || 0).toLocaleString() + "원";
const pairOf = name => ITEMS.filter(b => b.pair && b.pair.with.includes(name));   // 이 물품을 연결하는 본체(예: 마이크 → 앰프)
const pairText = it => it && it.pair ? it.name + " 1개에 " + it.pair.with.join("·") + jo(it.pair.with.slice(-1)[0], "을", "를") + " " + it.pair.max + "개까지 연결할 수 있어요." : "";
const extraText = it => it && it.extra ? it.extra.name + jo(it.extra.name, "은", "는") + " " + it.name + " 1개당 " + it.extra.free + it.extra.unit + "까지 무료이고, 더 쓰면 " + it.extra.unit + "당 " + won(it.extra.price) + "이에요." : "";
const infoTag = i => (i.pair || i.extra || pairOf(i.name).length ? '<span class="itag">조건</span>' : "") + (i.spec || i.howto || i.caution ? '<span class="itag g">정보</span>' : "");
function pairChecks(cart) {   // 본체 1개당 연결 개수를 넘으면 본체를 더 빌릴지 물음(본체를 담았을 때만)
  const r = [];
  ITEMS.forEach(b => { if (!b.pair || !cart[b.name]) return; const subs = b.pair.with.filter(w => cart[w]), n = subs.reduce((s, w) => s + cart[w], 0), need = Math.ceil(n / b.pair.max);
    if (need > cart[b.name]) r.push({ base: b.name, have: cart[b.name], need, add: need - cart[b.name], subs: subs.map(w => w + " " + cart[w] + "개").join(", "), sig: b.name + ":" + cart[b.name] + "/" + n }); });
  return r;
}
const pairSig = cart => pairChecks(cart).map(p => p.sig).join("|");
function extrasFor(cart, ex) { return Object.keys(cart).filter(n => ITEM[n] && ITEM[n].extra).map(n => { const x = ITEM[n].extra, q = Math.max(0, Math.round(+((ex || {})[n]) || 0)); return { item: n, name: x.name, unit: x.unit, free: x.free * cart[n], qty: q, fee: q * x.price }; }); }
const condList = l => (l.extras || []).map(x => x.name + " " + (x.qty ? "추가 " + x.qty + x.unit + " · " + won(x.fee) : "추가 없음") + "(무료 " + x.free + x.unit + ")").concat(l.conds || []);
const cautionsOf = l => l.items.map(i => ITEM[i.name]).filter(it => it && it.caution).map(it => it.name + ": " + it.caution);
const condNote = l => { const c = condList(l); return c.length ? '<br><span class="note cond">' + c.map(esc).join("<br>") + "</span>" : ""; };
function condBox(cart, f, walk) {   // 신청서(walk=false)·현장 대여(walk=true)의 '물품 조건 확인' 상자
  const pc = pairChecks(cart), ex = extrasFor(cart, f.ex), sig = pairSig(cart); if (!pc.length && !ex.length) return "";
  let h = '<div class="condbox"><b>물품 조건 확인</b>';
  pc.forEach(p => { h += '<div class="ci">' + esc(pairText(ITEM[p.base])) + "<br>지금 " + esc(p.base) + " " + p.have + "개와 " + esc(p.subs) + "를 담아 " + esc(p.base) + jo(p.base, "이", "가") + " " + p.need + "개 필요해요." +
    (walk ? "<br><b>" + esc(p.base) + " " + p.add + "개를 더 빌릴지 물어보세요.</b>" :
      "<br>" + (f.pairOk === sig ? '<span class="okt">' + esc(p.base) + " 추가 없이 신청합니다.</span> " : "") + '<button class="btn sm" data-act="pair-add" data-n="' + esc(p.base) + '" data-k="' + p.add + '">' + esc(p.base) + " " + p.add + "개 더 담기</button> " + (f.pairOk === sig ? "" : '<button class="btn sm gray" data-act="pair-skip">' + esc(p.base) + " 추가 없이 신청</button>")) + "</div>"; });
  ex.forEach(x => { const it = ITEM[x.item]; h += '<div class="ci">' + esc(extraText(it)) +
    (walk ? "<br><b>" + esc(x.name) + " 추가 구매 여부를 물어보세요.</b>" : "<br>" + esc(x.item) + " " + cart[x.item] + "개 → 무료 " + x.free + esc(x.unit) + ' <span style="white-space:nowrap">+ 추가 <input type="number" min="0" max="99" class="ex-in" data-n="' + esc(x.item) + '" value="' + x.qty + '"> ' + esc(x.unit) + " × " + won(it.extra.price) + " = <b>" + won(x.fee) + "</b></span>") + "</div>"; });
  return h + "</div>";
}'''
rep('const CATS = ["전체", "피크닉", "행사", "스포츠", "생활"];', HELP)

# 2) 물품 이름 → 정보 창(신청 목록·현장 대여 목록)
rep('''<div class="nm"><span class="cat">' + i.cat + "</span>" + esc(i.name) + (i.repair ?''',
    '''<div class="nm"><span class="cat">' + i.cat + '</span><button class="lnk" data-act="i-info" data-n="' + esc(i.name) + '">' + esc(i.name) + "</button>" + infoTag(i) + (i.repair ?''', 2)
rep('''"</td><td>" + esc(i.name) + (i.repairMemo ?''', '''"</td><td>" + esc(i.name) + infoTag(i) + (i.repairMemo ?''')

# 3) 신청서: 조건 상자, 저장
rep('''"</li>"; }).join("") + "</ul>" : '<div class="note">왼쪽에서 물품을 담아 주세요.</div>') + "</div>" +''',
    '''"</li>"; }).join("") + "</ul>" : '<div class="note">왼쪽에서 물품을 담아 주세요.</div>') + "</div>" + condBox(U.cart, f, false) +''')
rep('''"개</li>").join("") + "</ul>" : '<div class="note">왼쪽에서 물품을 담아 주세요.</div>') + "</div>" +''',
    '''"개</li>").join("") + "</ul>" : '<div class="note">왼쪽에서 물품을 담아 주세요.</div>') + "</div>" + condBox(U.wcart, f, true) +''')
rep('''function keepForm() { ["name", "org", "phone"].forEach(k => { const e = $("f-" + k); if (e) U.form[k] = e.value; }); }''',
    '''function keepForm() { ["name", "org", "phone"].forEach(k => { const e = $("f-" + k); if (e) U.form[k] = e.value; }); document.querySelectorAll(".ex-in").forEach(e => { U.form.ex = U.form.ex || {}; U.form.ex[e.dataset.n] = Math.max(0, +e.value || 0); }); }''')
rep('''pickup: fromYmd(f.pd, +f.ph), due: fromYmd(f.rd, +f.rh) };
  const v = checkRules(req, ex)''',
    '''pickup: fromYmd(f.pd, +f.ph), due: fromYmd(f.rd, +f.rh) };
  const pc = pairChecks(U.cart), sig = pairSig(U.cart);
  if (pc.length && f.pairOk !== sig) { U.dups = []; U.viol = pc.map(p => p.base + " 추가 여부를 위 '물품 조건 확인'에서 골라 주세요."); return; }
  req.extras = extrasFor(U.cart, f.ex); req.conds = pc.map(p => p.base + " " + p.have + "개 · " + p.subs + "(" + p.base + " 추가 없이 신청)"); req.pairSkip = pc.length ? sig : "";
  const v = checkRules(req, ex)''')
rep('items: req.items, pickup: req.pickup, due: req.due, memo: "신청자가 고침 "',
    'items: req.items, pickup: req.pickup, due: req.due, extras: req.extras, conds: req.conds, pairSkip: req.pairSkip, memo: "신청자가 고침 "')
rep('lateDays: 0, lateFee: 0 };\n  if (S.rules.autoOn',
    'lateDays: 0, lateFee: 0, extras: a.extras || [], conds: a.conds || [], pairSkip: a.pairSkip || "" };\n  if (S.rules.autoOn')
rep('rd: ymd(l.due), rh: new Date(l.due).getHours() };',
    'rd: ymd(l.due), rh: new Date(l.due).getHours(), ex: Object.assign(Object.fromEntries((l.extras || []).map(x => [x.item, x.qty])), k.ex || {}), pairOk: a === "dup-merge" ? k.pairOk : l.pairSkip };')

# 4) 보이는 곳: 현황판 '확인할 것', 내 대여, 장부, 확정 안내 문구
rep('''"</span><br>" : "") + rowNote0(l);''', '''"</span><br>" : "") + rowNote0(l) + condNote(l);''')
rep('''"</dd><dt>반납 가능 시간</dt><dd>" + hoursText() + "</dd>"''',
    '''"</dd><dt>반납 가능 시간</dt><dd>" + hoursText() + "</dd>" + (condList(l).length ? "<dt>조건·추가 구매</dt><dd>" + condList(l).map(esc).join("<br>") + "</dd>" : "") + (cautionsOf(l).length ? "<dt>유의사항</dt><dd>" + cautionsOf(l).map(esc).join("<br>") + "</dd>" : "")''')
rep('<th>물품·개수</th>', '<th>물품·개수</th><th>조건·추가 구매</th>')
rep('''esc(l.email || "") + "</td><td>" + esc(itemsText(l)) + "</td><td>" + mdhm(l.pickup)''',
    '''esc(l.email || "") + "</td><td>" + esc(itemsText(l)) + "</td><td>" + condList(l).map(esc).join("<br>") + "</td><td>" + mdhm(l.pickup)''')
rep('''"에 복실(학생회관 지하 1층 B117)로 와 주세요. 물품: " + itemsText(l) :''',
    '''"에 복실(학생회관 지하 1층 B117)로 와 주세요. 물품: " + itemsText(l) + (condList(l).length ? " · " + condList(l).join(" · ") : "") + (cautionsOf(l).length ? " · 유의사항: " + cautionsOf(l).join(" / ") : "") :''')

# 5) 물품 정보 창, 버튼 없는 모달
rep('''  if (m.type === "item-del") { const it = ITEM[m.name]; t = "물품 삭제";''',
    '''  if (m.type === "item-info") { const it = ITEM[m.name]; t = "물품 정보 · " + esc(it.name); ok = "";
    const f = U.tab === "apply" ? formDefaults() : null, from = f ? fromYmd(f.pd) : d0(S.now), to = f ? Math.max(from, fromYmd(f.rd)) : from, n = avail(it.name, from, to), bases = pairOf(it.name);
    const row = (k, v) => "<dt>" + k + "</dt><dd>" + (v ? linkify(esc(v)).replace(/\\n/g, "<br>") : '<span class="note">아직 적힌 정보가 없어요</span>') + "</dd>";
    const cond = [pairText(it), extraText(it)].concat(bases.map(pairText)).filter(Boolean);
    b = '<dl class="kv"><dt>분류</dt><dd>' + it.cat + "</dd><dt>" + (f ? md(from) + "~" + md(to) : "오늘") + " 남은 개수</dt><dd>" + (n == null ? "다수" : n + " / " + usable(it) + "개" + (it.repair ? " (수리 중 " + it.repair + "개 제외)" : "")) + "</dd>" +
      row("제품명·규격", it.spec) + row("사용법", it.howto) + row("대여 시 유의사항", it.caution) + (cond.length ? "<dt>대여 조건</dt><dd>" + cond.map(esc).join("<br>") + "</dd>" : "") + "</dl>" +
      (it.spec || it.howto || it.caution ? "" : '<p class="note">' + (isStaff() ? "물품 관리 → [수정]에서 제품명·규격·사용법·유의사항을 적으면 여기에 보입니다." : "더 궁금한 점은 챗봇에 물어보세요. 답을 못 찾으면 위원에게 넘겨 드려요.") + "</p>"); }
  if (m.type === "item-del") { const it = ITEM[m.name]; t = "물품 삭제";''')
rep('''<button class="btn gray" data-act="m-close">닫기</button><button class="btn" data-act="m-ok">' + ok + "</button></div></div></div>";''',
    '''<button class="btn gray" data-act="m-close">닫기</button>' + (ok ? '<button class="btn" data-act="m-ok">' + ok + "</button>" : "") + "</div></div></div>";''')

# 6) 물품 수정 창: 정보·조건 입력
rep('''<label class="f">수리 메모(고장 내용·수리 예정)<input id="e-memo" value="' + esc(it.repairMemo) + '"></label>' + (m.err ?''',
    '''<label class="f">수리 메모(고장 내용·수리 예정)<input id="e-memo" value="' + esc(it.repairMemo) + '"></label>' +
      '<div class="esec">물품 정보 (빌리는 사람이 물품 이름을 누르면 보임)</div><label class="f">정확한 제품명·규격·크기<input id="e-spec" value="' + esc(it.spec) + '" placeholder="예: 제조사·모델명, 가로×세로"></label><label class="f">사용법<textarea id="e-howto" rows="3">' + esc(it.howto) + '</textarea></label><label class="f">대여 시 유의사항 (확정 안내 문구에도 붙음)<textarea id="e-caution" rows="2">' + esc(it.caution) + "</textarea></label>" +
      '<div class="esec">대여 조건</div><div class="row2"><label class="f">이 물품 1개에 연결할 수 있는 물품(쉼표로 구분)<input id="e-pw" value="' + esc(it.pair ? it.pair.with.join(", ") : "") + '" placeholder="예: 유선마이크, 무선마이크"></label><label class="f">1개당 최대 개수<input type="number" min="1" id="e-pm" value="' + (it.pair ? it.pair.max : 1) + '"></label></div>' +
      '<div class="row2"><label class="f">함께 쓰는 소모품 이름<input id="e-xn" value="' + esc(it.extra ? it.extra.name : "") + '" placeholder="예: 필름"></label><label class="f">단위<input id="e-xu" value="' + esc(it.extra ? it.extra.unit : "장") + '"></label></div><div class="row2"><label class="f">물품 1개당 무료 개수<input type="number" min="0" id="e-xf" value="' + (it.extra ? it.extra.free : 0) + '"></label><label class="f">추가 단가(원)<input type="number" min="0" step="100" id="e-xp" value="' + (it.extra ? it.extra.price : 0) + '"></label></div>' +
      '<p class="note">연결 물품을 비우면 연결 제한을 두지 않고, 소모품 이름을 비우면 추가 구매를 묻지 않습니다.</p><div id="e-err"></div>' + (m.err ?''')
rep('''    if (name !== it.name) S.loans.forEach(l2 => l2.items.forEach(x => { if (x.name === it.name) x.name = name; }));''',
    '''    const pw = $("e-pw").value.split(/[,，]/).map(s => s.trim()).filter(Boolean), badPw = pw.filter(x => !ITEM[x] || x === it.name);
    if (badPw.length) { $("e-err").textContent = "연결 물품 '" + badPw.join("', '") + "'" + jo(badPw.slice(-1)[0], "은", "는") + " 목록에 없거나 자기 자신이에요. 물품 관리의 이름과 똑같이 적어 주세요."; return; }
    if (name !== it.name) { S.loans.forEach(l2 => l2.items.forEach(x => { if (x.name === it.name) x.name = name; })); S.items.forEach(o => { if (o.pair) o.pair.with = o.pair.with.map(x => x === it.name ? name : x); }); }
    const xn = $("e-xn").value.trim();
    Object.assign(it, { spec: $("e-spec").value.trim(), howto: $("e-howto").value.trim(), caution: $("e-caution").value.trim(), pair: pw.length ? { with: pw, max: Math.max(1, +$("e-pm").value || 1) } : null,
      extra: xn ? { name: xn, unit: $("e-xu").value.trim() || "개", free: Math.max(0, +$("e-xf").value || 0), price: Math.max(0, +$("e-xp").value || 0) } : null });''')
rep('''S.items.splice(S.items.indexOf(it), 1); syncItems();''',
    '''S.items.splice(S.items.indexOf(it), 1); S.items.forEach(o => { if (o.pair) { o.pair.with = o.pair.with.filter(x => x !== it.name); if (!o.pair.with.length) o.pair = null; } }); syncItems();''')

# 7) 이벤트
rep('''  else if (a === "i-edit") U.modal = { type: "item-edit", name: b.dataset.n };''',
    '''  else if (a === "i-edit") U.modal = { type: "item-edit", name: b.dataset.n };
  else if (a === "i-info") U.modal = { type: "item-info", name: b.dataset.n };
  else if (a === "pair-add") { const n = b.dataset.n; U.cart[n] = (U.cart[n] || 0) + +b.dataset.k; U.viol = []; }
  else if (a === "pair-skip") { U.form.pairOk = pairSig(U.cart); U.viol = []; }''')
rep('''  if (t.id === "sel") { U.sel = t.value; render(); }''',
    '''  if (t.id === "sel") { U.sel = t.value; render(); }
  if (t.classList && t.classList.contains("ex-in")) { keepForm(); render(); }''')

# 8) 챗봇: 사용법·규격·조건 질문은 물품 정보에서 답함
rep('''  if (/고장|파손|망가|부러|부서|분실|잃어|깨졌/.test(q)) return human();''',
    '''  if (/고장|파손|망가|부러|부서|분실|잃어|깨졌/.test(q)) return human();
  if (items.length && /사용법|쓰는\\s*법|사용\\s*방법|규격|사이즈|크기|모델|제품명|유의|주의|조건|필름|연결|얼마/.test(q)) {
    const lines = items.slice(0, 3).map(i => { const p = [i.spec && "제품명·규격: " + i.spec, i.howto && "사용법: " + i.howto, i.caution && "유의사항: " + i.caution, pairText(i), extraText(i)].concat(pairOf(i.name).map(pairText)).filter(Boolean); return p.length ? "[" + i.name + "] " + p.join(" / ") : ""; }).filter(Boolean);
    if (lines.length) return { t: lines.join("\\n") + "\\n물품 고르기 화면에서 물품 이름을 누르면 물품 정보 창에서도 볼 수 있어요.", src: "본 곳: 물품 정보" };
    return human();
  }''')
rep('for (const k of ["마이크",', 'for (const k of ["폴라로이드", "마이크",')
rep('''  return [];
}
function findDate(q) {''', '''  hit = ITEMS.filter(i => i.extra && z.includes(i.extra.name)); if (hit.length) return hit;
  return [];
}
function findDate(q) {''')

# 9) 규칙 설정 '아직 정해지지 않은 것'
rep("<li>물품별 연체료(지금은 모두 같은 값)</li>",
    "<li>물품별 연체료(지금은 모두 같은 값)</li><li>무선마이크도 앰프 1개당 1개 제한인지(지금은 포함)</li>")

open(SRC, "w", encoding="utf-8").write(html)
print("patched fb2:", len(html))
