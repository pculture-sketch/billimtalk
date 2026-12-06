# -*- coding: utf-8 -*-
"""피드백 ④ 받기·반납 시간 30분 단위 + ⑤ 신청서 '위원에게 남길 말' 칸. patch_fb2 다음(build_fb.py가 부름)."""
import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
html = open(SRC, encoding="utf-8").read()
assert "function condBox(" in html, "fb2 먼저"
assert "const hmOf" not in html, "이미 적용됨 — build_fb.py로 처음부터"

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:80]!r}"
    html = html.replace(old, new)

# ④ 시간: 값은 '시'(11.5 = 11:30). 규칙에 시간 단위(slot, 분) 추가, 기본 30분
rep(r'''const fromYmd = (s, h = 0) => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d, h, 0).getTime(); };''',
    r'''const fromYmd = (s, h = 0) => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d, 0, Math.round(h * 60)).getTime(); };
const hmOf = x => Math.floor(x) + ":" + p2(Math.round((x % 1) * 60));   // 11.5 → "11:30"
const hrOf = t => { const d = new Date(t); return d.getHours() + d.getMinutes() / 60; };''')
rep(r'''const timeOpts = () => { const r = []; S.rules.hours.forEach(([a, b]) => { for (let h = a; h <= b; h++) r.push(h); }); return r; };''',
    r'''const timeOpts = () => { const r = [], st = (S.rules.slot || 30) / 60; S.rules.hours.forEach(([a, b]) => { for (let h = a; h <= b + 1e-9; h += st) r.push(Math.round(h * 60) / 60); }); return r; };''')
rep('''">" + x + ":00</option>").join("")''', '''">" + hmOf(x) + "</option>").join("")''', 3)
rep('''mailDomain: "uos.ac.kr", staff: ["bokji.staff@uos.ac.kr"], loginDays: 30 };''',
    '''mailDomain: "uos.ac.kr", staff: ["bokji.staff@uos.ac.kr"], loginDays: 30, slot: 30 };''')
rep('''ph: new Date(l.pickup).getHours(), rd: ymd(l.due), rh: new Date(l.due).getHours(),''',
    '''ph: hrOf(l.pickup), rd: ymd(l.due), rh: hrOf(l.due),''')
# DM: "11시 30분", "11시 반", "11:30"
rep(r'''h = s.match(/(\d{1,2})\s*(?:시|:)/); if (!d) return null;''',
    r'''h = s.match(/(\d{1,2})\s*(?:시\s*(?:(\d{1,2})\s*분|(반))?|:(\d{2}))/); if (!d) return null;''')
rep('''h: h ? +h[1] : null };''', '''h: h ? +h[1] + (h[3] ? 0.5 : (+(h[2] || h[4] || 0)) / 60) : null };''')
# 규칙 설정·장부
rep('''    '<div class="row2"><label class="f">확정 처리 기한: 다음 상주일 몇 시''',
    '''    '<label class="f">받기·반납 시간 단위<select id="r-slot"><option value="30"' + ((R.slot || 30) === 30 ? " selected" : "") + '>30분</option><option value="60"' + (R.slot === 60 ? " selected" : "") + ">1시간</option></select></label>" +
    '<div class="row2"><label class="f">확정 처리 기한: 다음 상주일 몇 시''')
rep('''R.fee = Math.max(0, +$("r-fee").value || 0);''', '''R.fee = Math.max(0, +$("r-fee").value || 0); R.slot = +$("r-slot").value === 60 ? 60 : 30;''')
rep('''<tr><td>상주 시간</td><td>" + hoursText() + "</td></tr>''',
    '''<tr><td>상주 시간</td><td>" + hoursText() + "</td></tr><tr><td>받기·반납 시간 단위</td><td>" + (S.rules.slot || 30) + "분</td></tr>''')

# ⑤ 남길 말
rep('''<label class="f">연락처<input id="f-phone" value="' + esc(f.phone || "") + '" placeholder="010-0000-0000 (시연에는 가상 번호)"></label>' +''',
    '''<label class="f">연락처<input id="f-phone" value="' + esc(f.phone || "") + '" placeholder="010-0000-0000 (시연에는 가상 번호)"></label>' +
    '<label class="f">위원에게 남길 말 (선택)<textarea id="f-msg" rows="3" maxlength="500" placeholder="예: 야외 행사라 앰프를 밖에서 써요. 받을 때 연결 방법을 알려 주세요.">' + esc(f.msg || "") + "</textarea></label>" +''')
rep('''["name", "org", "phone"].forEach(k => { const e = $("f-" + k);''', '''["name", "org", "phone", "msg"].forEach(k => { const e = $("f-" + k);''')
rep('''phone: (f.phone || "").trim(), items: Object.entries(U.cart)''', '''phone: (f.phone || "").trim(), msg: (f.msg || "").trim().slice(0, 500), items: Object.entries(U.cart)''')
rep('''pairSkip: a.pairSkip || "" };''', '''pairSkip: a.pairSkip || "", msg: a.msg || "" };''')
rep('''extras: req.extras, conds: req.conds, pairSkip: req.pairSkip, memo:''', '''extras: req.extras, conds: req.conds, pairSkip: req.pairSkip, msg: req.msg, memo:''')
rep('''U.form = { name: k.name || l.name, org: k.org || l.org, phone: k.phone || l.phone,''',
    '''U.form = { name: k.name || l.name, org: k.org || l.org, phone: k.phone || l.phone, msg: k.msg || l.msg || "",''')
rep('''const condNote = l =>''',
    '''const msgNote = l => l.msg ? '<br><span class="note msg" title="' + esc(l.msg) + '">남긴 말: ' + esc(l.msg.length > 80 ? l.msg.slice(0, 80) + "…" : l.msg) + "</span>" : "";
const condNote = l =>''')
rep('''rowNote0(l) + condNote(l);''', '''rowNote0(l) + condNote(l) + msgNote(l);''')
rep('''(cautionsOf(l).length ? "<dt>유의사항</dt><dd>" + cautionsOf(l).map(esc).join("<br>") + "</dd>" : "")''',
    '''(cautionsOf(l).length ? "<dt>유의사항</dt><dd>" + cautionsOf(l).map(esc).join("<br>") + "</dd>" : "") + (l.msg ? "<dt>남긴 말</dt><dd>" + esc(l.msg) + "</dd>" : "")''')
rep('<th>조건·추가 구매</th>', '<th>조건·추가 구매</th><th>남긴 말</th>')
rep('''condList(l).map(esc).join("<br>") + "</td><td>" + mdhm(l.pickup)''', '''condList(l).map(esc).join("<br>") + "</td><td>" + esc(l.msg || "") + "</td><td>" + mdhm(l.pickup)''')
rep('.note.cond{color:#7A4A00}', '.note.cond{color:#7A4A00}.note.msg{color:#25396f}#f-msg{word-break:keep-all}')

open(SRC, "w", encoding="utf-8").write(html)
print("patched fb3:", len(html))
