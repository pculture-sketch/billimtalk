# -*- coding: utf-8 -*-
"""12/07 2차 수정(사용자 목록 2~14) — 원본 html. patch_fb4 다음(build_fb.py가 부름).
2 '내어 줌'→'전달 완료' / 3 연체료 안내 문구 / 7 받을 시간→수령 시간 / 8 고가 물품 사진(전달·반납 때 필수, 실제 사진 첨부)
9 모자란 물품의 반납 예정 시각 / 10 현황판 신청 시각 / 11 대기 건의 승인·자동 취소 시각 / 12 취소·거절 이유 직접 입력·보기
13 연장 불가 안내 / 14 챗봇 버튼 확대.  (6 좌측 상단 문구는 build_a_mazer.py에서)"""
import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
html = open(SRC, encoding="utf-8").read()
assert "alertMails" in html, "fb4 먼저"
assert "function photoPick" not in html, "이미 적용됨 — build_fb.py로 처음부터"
SAMPLE = open(os.path.join(HERE, "sample_photos", "amp_seed.b64"), encoding="ascii").read().strip()

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:90]!r}"
    html = html.replace(old, new)

# ---------- 도구(사진·반납 예정·문구) ----------
TOOLS = r'''const condNote = l =>'''
rep(TOOLS, r'''/* ===== 12/07 2차 수정 도구 ===== */
(function () { const s = document.createElement("style"); s.textContent = ".fab{font-size:17px!important;padding:16px 28px!important;border-radius:34px!important;right:28px!important;bottom:28px!important;box-shadow:0 6px 18px rgba(0,0,0,.28)!important;letter-spacing:.2px}.fab::before{content:'';display:inline-block;width:20px;height:20px;margin-right:8px;vertical-align:-4px;background:center/contain no-repeat url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='white'%3E%3Cpath d='M8 1C3.6 1 0 3.9 0 7.5c0 1.6.7 3.1 1.9 4.2L1.2 15l3.6-1.8c1 .4 2.1.6 3.2.6 4.4 0 8-2.9 8-6.5S12.4 1 8 1z'/%3E%3C/svg%3E\")}.photo-pick{margin:10px 0;padding:10px 12px;border:1px dashed #c8d3e3;border-radius:6px;background:#fafcff}.photo-pick .ph-prev{display:block;max-width:220px;max-height:160px;margin-top:8px;border-radius:4px;border:1px solid #e3e9f2}.ph-big{max-width:100%;border-radius:6px;border:1px solid #e3e9f2}.ph-thumbs img{height:64px;margin:4px 6px 0 0;border-radius:4px;border:1px solid #e3e9f2;cursor:pointer}.item .left{width:auto!important;min-width:92px}.itag.r{border-color:#EDB0B3;color:#D6323A;background:#FFF2F2}.cx-note{font-size:12px;color:#8a96ad}"; document.head.appendChild(s); })();
const PRICEY = ["폴라로이드 카메라", "빔프로젝터", "빔프로젝터 스크린", "블루투스 스피커", "앰프"];   // 고가 물품(사용자 지정 12/07): 전달·반납 때 사진 필수
const SAMPLE_PHOTO = "data:image/jpeg;base64,__SAMPLE__";   // 시드 '대여 중' 앰프 건의 예시 사진(위키미디어 공용, 출처는 sample_photos/출처.md)
const pricyOf = names => names.filter(n => ITEM[n] && ITEM[n].pricey);
const needPhoto = l => pricyOf(l.items.map(i => i.name)).length > 0;
const needPhotoCart = cart => pricyOf(Object.keys(cart)).length > 0;
function addPhoto(l, kind, url) { if (!url) return; l.photos = (l.photos || []).concat({ kind, url, at: S.now }); if (kind === "전달") l.photoOut = true; else l.photoIn = true; }
function readPhoto(file, done) {   // 사진을 1280px 이하 JPEG로 줄여 data URL로
  const fr = new FileReader(); fr.onerror = () => done(null);
  fr.onload = () => { const img = new Image(); img.onerror = () => done(null); img.onload = () => { const k = Math.min(1, 1280 / Math.max(img.width, img.height)), c = document.createElement("canvas"); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); done(c.toDataURL("image/jpeg", 0.8)); }; img.src = fr.result; };
  fr.readAsDataURL(file);
}
function putPhoto(dataUrl, name, ok, fail) { ok(dataUrl); }   // 배포판에서는 서버(Google Drive)에 올리고 주소를 받음
function photoPick(p, names, cur) {   // p: "m"(전달·반납 창) | "w"(현장 대여)
  const pr = pricyOf(names);
  return '<div class="photo-pick"><b>사진</b> ' + (pr.length ? '<span class="flag">필수 · 고가 물품(' + esc(pr.join(", ")) + ")</span>" : '<span class="note">(선택)</span>') +
    '<div class="acts" style="margin-top:6px"><label class="btn sm line" style="cursor:pointer">사진 찍기 · 고르기<input type="file" accept="image/*" id="' + p + '-photo-in" style="display:none"></label><span id="' + p + '-photo-st" class="note">' + (cur ? "사진을 붙였어요." : pr.length ? "물품 상태가 보이게 찍어 주세요." : "") + "</span></div>" +
    '<img id="' + p + '-photo-prev" class="ph-prev" alt="첨부한 사진"' + (cur ? ' src="' + cur + '"' : ' style="display:none"') + "></div>";
}
function onPhotoPicked(inp) {
  const p = inp.id.split("-")[0], st = $(p + "-photo-st"), pv = $(p + "-photo-prev"), file = inp.files && inp.files[0]; if (!file) return;
  st.textContent = "사진을 올리는 중…"; st.className = "note";
  const name = (p === "m" && U.modal ? U.modal.id + "_" + (U.modal.type === "out" ? "전달" : "반납") : "현장_" + Date.now()) + ".jpg";
  readPhoto(file, d => { if (!d) { st.textContent = "사진을 읽지 못했어요. 다른 사진을 골라 주세요."; return; }
    putPhoto(d, name, url => { if (p === "m" && U.modal) U.modal.photoUrl = url; else U.wform.photoUrl = url; pv.src = url; pv.style.display = "block"; st.textContent = "사진을 붙였어요."; },
      e => { st.textContent = "사진을 올리지 못했어요: " + e; st.className = "flag"; }); });
}
function photoNeedMsg() { const st = $("m-photo-st"); if (st) { st.textContent = "고가 물품이 있어 사진을 붙여야 해요."; st.className = "flag"; } }
const photoLink = l => l.photos && l.photos.length ? '<button class="lnk" data-act="ph-view" data-id="' + l.id + '">사진 ' + l.photos.length + "장</button>" : "";
function nextFree(name, from, to, ex) {   // 그 기간을 막고 있는 건 중 가장 이른 반납 기한(대여 중·확정·신청됨)
  const L = S.loans.filter(l => l.id !== ex && ACTIVE.includes(l.status) && l.items.some(i => i.name === name) && d0(l.pickup) <= d0(to) && d0(l.due) >= d0(from)).sort((a, b) => a.due - b.due);
  return L.length ? L[0] : null;
}
const freeText = x => x ? (x.status === "대여 중" && S.now > x.due ? "반납 기한 지남(" + mdhm(x.due) + ")" : "반납 예정 " + mdhm(x.due)) : "";
const retNote = l => { const r = l.items.filter(i => { const n = avail(i.name, l.pickup, l.due, l.id); return n != null && i.qty > n; }).map(i => { const x = nextFree(i.name, l.pickup, l.due, l.id); return x ? i.name + " " + freeText(x) : ""; }).filter(Boolean); return r.length ? '<br><span class="note">' + r.map(esc).join("<br>") + "</span>" : ""; };
const feeRule = () => "물품별 하루 " + S.rules.fee.toLocaleString() + "원, 주말 제외";
function lateCopy(l) {
  const i = lateInfo(l, S.now);
  return "[빌림톡] " + l.org + " " + l.name + "님, 대여(" + l.id + ")의 반납 기한(" + mdhm(l.due) + ")이 지났습니다. " +
    (i.days ? "지금까지 연체 " + i.days + "일, 연체료 " + i.fee.toLocaleString() + "원입니다(물품 " + l.items.length + "종 × 하루 " + S.rules.fee.toLocaleString() + "원, 주말 제외). 반납하는 날까지 하루씩 늘어납니다. " : "다음 상주일부터 연체료(" + feeRule() + ")가 붙습니다. ") +
    "상주 시간(" + hoursText() + ")에 반납해 주세요. 대여 연장은 안 됩니다.";
}
function cancelCard() {   // 최근 3일 취소·거절(이유 보기)
  const L = S.loans.filter(l => (l.status === "취소" || l.status === "거절") && S.now - (l.cancelledAt || l.rejectedAt || l.created) < 3 * 864e5).sort((a, b) => (b.cancelledAt || b.rejectedAt || b.created) - (a.cancelledAt || a.rejectedAt || a.created));
  return '<div class="card"><h3>최근 취소 · 거절 <span class="cnt">' + L.length + '</span><span class="right">최근 3일 · 이유는 신청한 사람에게도 보임</span></h3><div class="scroll">' +
    (L.length ? "<table><tr><th>신청 번호</th><th>상태</th><th>단체 · 이름</th><th>물품</th><th>처리 시각</th><th>이유</th></tr>" + L.map(l => "<tr><td><b>" + l.id + "</b></td><td>" + badge(l.status) + "</td><td>" + esc(l.org) + "<br>" + esc(l.name) + "</td><td>" + esc(itemsText(l)) + "</td><td>" + mdhm(l.cancelledAt || l.rejectedAt) + "</td><td>" + esc(l.reason) + (l.cancelBy === "me" ? '<br><span class="cx-note">신청자가 직접 취소</span>' : "") + "</td></tr>").join("") + "</table>" : '<div class="empty">최근 취소·거절이 없습니다.</div>') + "</div></div>";
}
const condNote = l =>''', 1)
html = html.replace("__SAMPLE__", SAMPLE, 1)

# 물품: 고가 표시(기본값 = PRICEY 목록), 수정 창 체크
rep('if (i.extra === undefined) i.extra = sd.extra ? Object.assign({}, sd.extra) : null; });',
    'if (i.extra === undefined) i.extra = sd.extra ? Object.assign({}, sd.extra) : null; if (i.pricey === undefined) i.pricey = PRICEY.includes(i.name); });')
rep('''const infoTag = i => (''', '''const infoTag = i => (i.pricey ? '<span class="itag r">고가</span>' : "") + (''')
rep('''<p class="note">연결 물품을 비우면''', '''<label style="display:block;font-size:13px;margin:6px 0 10px"><input type="checkbox" id="e-pricey"' + (it.pricey ? " checked" : "") + '> 고가 물품(전달 · 반납 때 사진 필수)</label><p class="note">연결 물품을 비우면''')
rep('extra: xn ? {', 'pricey: $("e-pricey").checked, extra: xn ? {')

# ---------- 8 사진 ----------
rep('''if (m.type === "out") { t = "내어 줌 · " + l.id; ok = "내어 줌"; b = "<p><b>" + esc(l.org) + " · " + esc(l.name) + "</b><br>" + esc(itemsText(l)) + '</p><label><input type="checkbox" id="m-photo"> 사진을 찍어 이 건에 붙임(비싼 물품 · 시연용 표시)</label><p class="note">누른 시각이 내어 준 시간으로 적힙니다.</p>'; }''',
    '''if (m.type === "out") { t = "내어 줌 · " + l.id; ok = "내어 줌"; b = "<p><b>" + esc(l.org) + " · " + esc(l.name) + "</b><br>" + esc(itemsText(l)) + "</p>" + photoPick("m", l.items.map(i => i.name), m.photoUrl) + '<p class="note">누른 시각이 내어 준 시간으로 적힙니다. 반납 기한은 ' + mdhm(l.due) + "이고 연장은 안 돼요.</p>"; }''')
rep("""'</div><label><input type="checkbox" id="m-photo"> 사진을 붙임(시연용 표시)</label>' +""",
    """'</div>' + photoPick("m", l.items.map(i => i.name), m.photoUrl) +""")
rep('''if (m.type === "out") { l.status = "대여 중"; l.outAt = S.now; l.photoOut = $("m-photo").checked; toast(l.id + " 내어 줌 " + hm(S.now) + " 기록"); }''',
    '''if (m.type === "out") { if (needPhoto(l) && !m.photoUrl) { photoNeedMsg(); return; } l.status = "대여 중"; l.outAt = S.now; addPhoto(l, "전달", m.photoUrl); toast(l.id + " 내어 줌 " + hm(S.now) + " 기록" + (m.photoUrl ? " · 사진 1장" : "")); }''')
rep('if (m.type === "return") { const i = lateInfo(l, S.now); l.status = "반납 완료";',
    'if (m.type === "return") { if (needPhoto(l) && !m.photoUrl) { photoNeedMsg(); return; } const i = lateInfo(l, S.now); l.status = "반납 완료";')
rep('l.photoIn = $("m-photo").checked;', 'addPhoto(l, "반납", m.photoUrl);')
rep("""'<label style="display:block;font-size:13px;margin-bottom:12px"><input type="checkbox" id="w-photo"' + (f.photo ? " checked" : "") + "> 사진을 찍어 이 건에 붙임(비싼 물품 · 시연용 표시)</label>" +""",
    """photoPick("w", Object.keys(U.wcart), f.photoUrl) +""")
rep('U.wviol = checkWalkin(req); if (!U.wviol.length) { const n = createWalkin(req, f.photo);',
    'U.wviol = checkWalkin(req); if (!U.wviol.length && needPhotoCart(U.wcart) && !f.photoUrl) U.wviol = ["고가 물품(" + pricyOf(Object.keys(U.wcart)).join(", ") + ")이 있어 전달할 때 사진을 붙여야 해요."]; if (!U.wviol.length) { const n = createWalkin(req, f.photoUrl);')
rep('photoOut: !!photo,', 'photoOut: !!photo, photos: photo ? [{ kind: "전달", url: photo, at: S.now }] : [],')
rep('(l.photoOut ? " · 사진 있음" : "")', '(photoLink(l) ? " · " + photoLink(l) : l.photoOut ? " · 사진 있음" : "")')
rep('[l.photoOut ? "내어 줄 때" : "", l.photoIn ? "반납 때" : ""].filter(Boolean).join(", ")',
    '(photoLink(l) || [l.photoOut ? "내어 줄 때" : "", l.photoIn ? "반납 때" : ""].filter(Boolean).join(", "))')
rep('''  if (m.type === "item-info") {''', '''  if (m.type === "photos") { t = "사진 · " + l.id; ok = ""; b = (l.photos || []).map(p => '<figure style="margin:0 0 14px"><img class="ph-big" src="' + p.url + '" alt="' + esc(p.kind) + ' 사진"><figcaption class="note">' + esc(p.kind) + " 때 · " + mdhm(p.at) + "</figcaption></figure>").join("") || '<p class="note">사진이 없어요.</p>'; }
  if (m.type === "item-info") {''')
rep('''  else if (a === "i-info") U.modal''', '''  else if (a === "ph-view") U.modal = { type: "photos", id };
  else if (a === "i-info") U.modal''')
rep('''  if (t.classList && t.classList.contains("ex-in")) { keepForm(); render(); }''',
    '''  if (t.classList && t.classList.contains("ex-in")) { keepForm(); render(); }
  if (t.id === "m-photo-in" || t.id === "w-photo-in") onPhotoPicked(t);''')
# 시드: 대여 중인 앰프 건(R-…-02)에 예시 사진
rep('[{ name: "앰프", qty: 1 }, { name: "유선마이크", qty: 2 }, { name: "마이크 연결선", qty: 2 }], at(o(-1), 11), at(base, 12), "대여 중", at(o(-3), 17, 5), { outAt: at(o(-1), 11, 12), photoOut: true }),',
    '[{ name: "앰프", qty: 1 }, { name: "유선마이크", qty: 2 }, { name: "마이크 연결선", qty: 2 }], at(o(-1), 11), at(base, 12), "대여 중", at(o(-3), 17, 5), { outAt: at(o(-1), 11, 12), photoOut: true, photos: [{ kind: "전달", url: SAMPLE_PHOTO, at: at(o(-1), 11, 12) }] }),')
# 내 대여: 사진 보기
rep('''(l.msg ? "<dt>남긴 말</dt><dd>" + esc(l.msg) + "</dd>" : "")''',
    '''(l.msg ? "<dt>남긴 말</dt><dd>" + esc(l.msg) + "</dd>" : "") + (l.photos && l.photos.length ? '<dt>사진</dt><dd class="ph-thumbs">' + l.photos.map(p => '<img src="' + p.url + '" alt="' + esc(p.kind) + '" title="' + esc(p.kind) + " · " + mdhm(p.at) + '" data-act="ph-view" data-id="' + l.id + '">').join("") + "</dd>" : "")''')

# ---------- 3 연체료 안내 · 13 연장 불가 ----------
rep('''isOverdue(l) ? "[빌림톡] " + l.org + " " + l.name + "님, 대여(" + l.id + ")의 반납 기한(" + mdhm(l.due) + ")이 지났습니다. 상주 시간(" + hoursText() + ")에 반납해 주세요." :''',
    '''isOverdue(l) ? lateCopy(l) :''')
rep('''"[빌림톡] " + l.org + " " + l.name + "님, 대여(" + l.id + ") 반납 기한은 " + mdhm(l.due) + "입니다. 상주 시간(" + hoursText() + ")에 반납해 주세요.";''',
    '''"[빌림톡] " + l.org + " " + l.name + "님, 대여(" + l.id + ") 반납 기한은 " + mdhm(l.due) + "입니다. 상주 시간(" + hoursText() + ")에 반납해 주세요. 기한을 넘기면 연체료(" + feeRule() + ")가 붙고, 대여 연장은 안 됩니다.";''')
rep('''"에 복실(학생회관 지하 1층 B117)로 와 주세요. 물품: " + itemsText(l) +''',
    '''"에 복실(학생회관 지하 1층 B117)로 와 주세요. 물품: " + itemsText(l) + " · 반납 기한 " + mdhm(l.due) + "(연장 불가, 늦으면 연체료 " + feeRule() + ")" +''')
rep('''isOverdue(l) ? "반납 기한이 지났어요. 상주 시간(" + hoursText() + ")에 반납해 주세요."''',
    '''isOverdue(l) ? "반납 기한이 지났어요. " + (lateInfo(l, S.now).days ? "지금까지 <b>연체 " + lateInfo(l, S.now).days + "일, 연체료 " + lateInfo(l, S.now).fee.toLocaleString() + "원</b>이에요(" + feeRule() + "). " : "다음 상주일부터 연체료(" + feeRule() + ")가 붙어요. ") + "상주 시간(" + hoursText() + ")에 반납해 주세요."''')
rep('''"대여 중이에요. <b>" + mdhm(l.due) + "</b>까지 반납해 주세요.''',
    '''"대여 중이에요. <b>" + mdhm(l.due) + "</b>까지 반납해 주세요. 연장은 안 되고, 늦으면 연체료(" + feeRule() + ")가 붙어요.''')
rep('''<li>연체료: 물품별 하루 " + S.rules.fee.toLocaleString() + "원(주말 제외, 가상 값)</li>''',
    '''<li>연체료: 물품별 하루 " + S.rules.fee.toLocaleString() + "원(주말 제외, 가상 값)</li><li><b>대여 연장 불가</b>: 반납 기한은 늘릴 수 없어요. 더 필요하면 반납한 뒤 새로 신청해 주세요.</li>''')
rep('''<tr><td>연체료</td><td>물품별 하루 " + S.rules.fee.toLocaleString() + "원, 주말 제외</td></tr>''',
    '''<tr><td>연체료</td><td>물품별 하루 " + S.rules.fee.toLocaleString() + "원, 주말 제외</td></tr><tr><td>대여 연장</td><td>불가</td></tr>''')
rep('''  if (/연체|늦게|늦으면|연체료/.test(q))''',
    '''  if (/연장|늘릴|늘려|더\\s*빌|더\\s*쓰|더\\s*써/.test(q)) return { t: "대여 연장은 안 돼요. 반납 기한까지 반납하고, 더 필요하면 새로 신청해 주세요. 늦게 반납하면 연체료(" + feeRule() + ")가 붙어요.", src: "본 곳: 규칙(연장 불가)" };
  if (/연체|늦게|늦으면|연체료/.test(q))''')

# ---------- 9 반납 예정 ----------
rep('''(n != null && c > n ? '<br><span class="wait-t">' + (c - n) + "개 대기</span>" : "")''',
    '''(n != null && c > n ? '<br><span class="wait-t">' + (c - n) + "개 대기</span>" : "") + (n != null && (n === 0 || c > n) && nextFree(i.name, from, to, U.editId || undefined) ? '<br><span class="note nb">' + freeText(nextFree(i.name, from, to, U.editId || undefined)) + "</span>" : "")''')
rep("""' <span class="wait-t">남은 ' + a + "개 · 대기</span>\"""",
    """' <span class="wait-t">남은 ' + a + "개 · 대기</span>" + (nextFree(n, fromYmd(f.pd), Math.max(fromYmd(f.pd), fromYmd(f.rd)), U.editId || undefined) ? ' <span class="note">' + freeText(nextFree(n, fromYmd(f.pd), Math.max(fromYmd(f.pd), fromYmd(f.rd)), U.editId || undefined)) + "</span>" : "\")""")
rep("""'</td><td><span class="wait-t">' + esc(shortOf(l).join(", ")) + "</span>\"""",
    """'</td><td><span class="wait-t">' + esc(shortOf(l).join(", ")) + "</span>" + retNote(l)""")

# ---------- 11 대기: 승인·자동 취소 시각 ----------
rep('''if (l.status === "대기") msg = "남은 개수가 모자라 <b>대기 " + waitNo(l) + "번째</b>예요. 모자란 것: " + esc(shortOf(l).join(", ")) + "<br>앞 건이 거절·취소되거나 자리가 나면 먼저 신청한 순서로 '신청됨'에 올라가고, 위원이 확정합니다. <b>" + mdhm(l.pickup) + "</b>까지 자리가 나지 않으면 자동으로 취소돼요.";''',
    '''if (l.status === "대기") msg = "남은 개수가 모자라 <b>대기 " + waitNo(l) + "번째</b>예요. 모자란 것: " + esc(shortOf(l).join(", ")) + retNote(l) +
    "<br><b>승인(확정) 시각</b>: 앞 건이 반납·거절·취소돼 자리가 나면 먼저 신청한 순서로 '신청됨'에 올라가고, 위원이 <b>올라간 다음 상주일 " + S.rules.deadlineHour + ":00까지</b>(받을 시간이 더 이르면 그 전까지) 확정 여부를 알려 드려요." +
    "<br><b>자동 취소 시각</b>: <b>" + mdhm(l.pickup) + "</b>(받을 시간)까지 자리가 나지 않으면 자동으로 취소돼요.";''')

# ---------- 10 현황판 신청 시각 ----------
rep('<th>신청 번호</th><th>상태</th><th>단체 · 이름</th><th>물품</th><th>받을 시간</th><th>반납 기한</th><th>확인할 것</th>',
    '<th>신청 번호</th><th>상태</th><th>신청 시각</th><th>단체 · 이름</th><th>물품</th><th>받을 시간</th><th>반납 기한</th><th>확인할 것</th>')
rep('badge(l.status) + "</td><td>" + esc(l.org) + "<br>" + esc(l.name) + " · " + (l.status === "신청됨"',
    'badge(l.status) + "</td><td>" + mdhm(l.created) + "</td><td>" + esc(l.org) + "<br>" + esc(l.name) + " · " + (l.status === "신청됨"')
rep('<th>순서</th><th>신청 번호</th><th>단체 · 이름</th>', '<th>순서</th><th>신청 번호</th><th>신청 시각</th><th>단체 · 이름</th>')
rep('"<tr><td><b>" + (k + 1) + "</b></td><td><b>" + l.id + "</b></td><td>"', '"<tr><td><b>" + (k + 1) + "</b></td><td><b>" + l.id + "</b></td><td>" + mdhm(l.created) + "</td><td>"')

# ---------- 12 취소·거절 이유 ----------
rep('''<option>기타(위원에게 문의)</option></select></label>') +''',
    '''<option>기타(위원에게 문의)</option></select></label>') + '<label class="f">' + (m.by === "me" ? "취소 이유(선택 · 위원에게 보여요)" : "자세한 이유(선택 · 신청한 사람에게 보여요)") + '<textarea id="m-cdetail" rows="2" maxlength="200" placeholder="' + (m.by === "me" ? "예: 행사가 취소됐어요" : "예: 수령 시간이 2시간 지나도록 연락이 없었어요") + '"></textarea></label>' +''')
rep('''<option>기타(위원에게 문의)</option></select></label><p class="note">이유는 신청한 사람의''',
    '''<option>기타(위원에게 문의)</option></select></label><label class="f">자세한 이유(선택)<textarea id="m-rdetail" rows="2" maxlength="200" placeholder="예: 같은 날 다른 행사에 이미 나가 있어요"></textarea></label><p class="note">이유는 신청한 사람의''')
rep('l.reason = m.by === "me" ? "신청자가 취소" : $("m-creason").value;',
    'const cdt = (($("m-cdetail") || {}).value || "").trim().slice(0, 200); l.reason = (m.by === "me" ? "신청자가 취소" : $("m-creason").value) + (cdt ? " · " + cdt : ""); l.cancelBy = m.by;')
rep('l.status = "거절"; l.reason = $("m-reason").value;',
    'const rdt = (($("m-rdetail") || {}).value || "").trim().slice(0, 200); l.status = "거절"; l.reason = $("m-reason").value + (rdt ? " · " + rdt : ""); l.rejectedAt = S.now;')
rep('+ "</div></div>" + waitCard() + "</div>" +', '+ "</div></div>" + waitCard() + cancelCard() + "</div>" +')

# ---------- 2·7 낱말 바꾸기(맨 끝에 한꺼번에) ----------
WORDS = [("바로 내어 줄 때", "바로 빌려줄 때"), ("내어 줄 물품", "빌려줄 물품"), ("내어 줄 때", "전달 때"), ("내어 줌 기록", "전달 완료 기록"), ("[내어 줌]", "[전달 완료]"), ("내어 줌", "전달 완료"), ("내어 준 시간", "전달 시간"),
         ("받을 시간", "수령 시간"), ("받을 날", "수령할 날"), ("받으러 올 건", "수령하러 올 건"), ("받으러 오면", "수령하러 오면"), ("받으러 오세요", "수령하러 오세요")]
for a, b in WORDS:
    n = html.count(a); html = html.replace(a, b); print(f"  {a} → {b}: {n}")
left = [w for w in ["내어 줌", "내어 준", "내어 줄", "받을 시간", "받을 날", "받으러 오", "받으러 올"] if w in html]   # 챗봇 질문 인식 정규식의 "받으러"는 그대로 둠
if left:
    import re
    for w in left: print("남음:", w, [html[m.start() - 40:m.end() + 30] for m in re.finditer(re.escape(w), html)][:5])
    sys.exit(1)
open(SRC, "w", encoding="utf-8").write(html)
print("patched fb6:", len(html))
