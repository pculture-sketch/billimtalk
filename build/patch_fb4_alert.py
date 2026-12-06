# -*- coding: utf-8 -*-
"""피드백 ⑥ 관리자 알림(Gmail) + 장부 시트에 '조건·추가 구매'·'남긴 말' 칸.
- 화면(원본 html): 규칙 설정에 '알림 받을 메일', 기본값 pculture0321@gmail.com(사용자 지정 12/06)
- 서버(deploy/Code.gs): 저장할 때 바뀐 장부를 이전 장부와 비교해 새 신청·신청자 고침·신청자 취소·위원 확인 문의를 메일로 알림
Code.gs는 늘 백업(Code_before_fb4.gs)에서 시작(다시 실행해도 같은 결과)."""
import io, os, sys, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
GS = os.path.join(HERE, "deploy", "Code.gs")
GS_BAK = os.path.join(HERE, "Code_before_fb4.gs")
ALERT = "pculture0321@gmail.com"

def patcher(text):
    box = {"t": text}
    def rep(old, new, count=1):
        n = box["t"].count(old)
        assert n == count, f"anchor {n}회(기대 {count}): {old[:80]!r}"
        box["t"] = box["t"].replace(old, new)
    return box, rep

# ---------- 화면 ----------
box, rep = patcher(open(SRC, encoding="utf-8").read())
assert "const hmOf" in box["t"], "fb3 먼저"
assert "alertMails" not in box["t"], "이미 적용됨 — build_fb.py로 처음부터"
rep('loginDays: 30, slot: 30 };', 'loginDays: 30, slot: 30, alertMails: ["' + ALERT + '"] };')
rep('''<label class="f">위원 메일 명단(한 줄에 하나 · 이 메일만 위원 화면)<textarea id="r-staff" rows="3">' + esc(R.staff.join("\\n")) + '</textarea></label>''',
    '''<label class="f">위원 메일 명단(한 줄에 하나 · 이 메일만 위원 화면)<textarea id="r-staff" rows="3">' + esc(R.staff.join("\\n")) + '</textarea></label>' +
    '<label class="f">알림 받을 메일(한 줄에 하나 · 개인 Gmail 등, 최대 10개)<textarea id="r-alert" rows="2">' + esc((R.alertMails || []).join("\\n")) + '</textarea></label><p class="note" style="margin-top:-6px">새 신청 · 신청자가 고침 · 신청자가 취소 · 챗봇이 위원 확인으로 넘긴 문의가 생기면 이 주소로 메일이 갑니다(배포판). 휴대폰 Gmail 앱 알림을 켜 두면 바로 보입니다.</p>''')
rep('''R.slot = +$("r-slot").value === 60 ? 60 : 30;''',
    '''R.slot = +$("r-slot").value === 60 ? 60 : 30; R.alertMails = $("r-alert").value.split(/[\\s,]+/).map(s => s.trim().toLowerCase()).filter(s => /^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(s)).slice(0, 10);''')
rep('''<tr><td>받기·반납 시간 단위</td><td>" + (S.rules.slot || 30) + "분</td></tr>''',
    '''<tr><td>받기·반납 시간 단위</td><td>" + (S.rules.slot || 30) + "분</td></tr><tr><td>알림 받을 메일</td><td>" + esc((S.rules.alertMails || []).join(", ") || "없음") + "</td></tr>''')
open(SRC, "w", encoding="utf-8").write(box["t"])

# ---------- 서버 ----------
if not os.path.exists(GS_BAK):
    shutil.copy(GS, GS_BAK)
box, rep = patcher(open(GS_BAK, encoding="utf-8").read())
rep('''const DEFAULT_DOMAIN = "uos.ac.kr", DEFAULT_PW = "1234", DEFAULT_LOGIN_DAYS = 30;''',
    '''const DEFAULT_DOMAIN = "uos.ac.kr", DEFAULT_PW = "1234", DEFAULT_LOGIN_DAYS = 30;
const DEFAULT_ALERT = ["''' + ALERT + '''"];   // 규칙 설정의 '알림 받을 메일'이 없을 때''')
rep('''    try { syncSheets_(obj); } catch (e) { /* 읽기용 시트 실패는 저장을 막지 않음 */ }''',
    '''    try { syncSheets_(obj); } catch (e) { /* 읽기용 시트 실패는 저장을 막지 않음 */ }
    try { notify_(cur.json ? JSON.parse(cur.json) : null, obj, s); } catch (e) { console.error("알림 실패: " + e.message); }''')
NOTIFY = r'''
/* ---------- 위원 알림(Gmail) ---------- */
/* @@NOTIFY_START */
const condList_ = l => (l.extras || []).map(x => x.name + " " + (x.qty ? "추가 " + x.qty + x.unit + " · " + (+x.fee || 0).toLocaleString() + "원" : "추가 없음") + "(무료 " + x.free + x.unit + ")").concat(l.conds || []);
function alertTo_(oldS, newS, sess) {   // 학생이 보낸 장부의 알림 주소는 믿지 않고, 위원이 저장해 둔 주소를 씀
  const src = sess.role === "staff" ? newS : (oldS || newS), r = (src && src.rules) || {};
  const a = Array.isArray(r.alertMails) ? r.alertMails : DEFAULT_ALERT;
  return a.map(x => String(x).trim().toLowerCase()).filter(x => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(x)).slice(0, 10);
}
function alertEvents_(oldS, newS, nowMs) {   // 이번 저장에서 생긴 일. 새 건은 10분 안에 만들어진 것만(초기화·시드 제외)
  const off = +newS.offset || 0, fresh = t => Math.abs((+t || 0) - off - nowMs) < 10 * 60e3;
  const old = {}, oq = {}, ev = [];
  ((oldS && oldS.loans) || []).forEach(l => old[l.id] = l);
  ((oldS && oldS.inquiries) || []).forEach(q => oq[q.id] = q);
  (newS.loans || []).forEach(l => {
    const o = old[l.id];
    if (!o) { if (l.source === "웹" && fresh(l.created)) ev.push({ kind: l.status === "대기" ? "새 대기 신청" : "새 신청", l }); return; }
    if (l.status === "취소" && o.status !== "취소" && (l.cancelBy === "me" || /^신청자가 취소/.test(l.reason || ""))) ev.push({ kind: "신청자가 취소", l });
    else if (l.memo !== o.memo && /^신청자가 고침/.test(l.memo || "")) ev.push({ kind: "신청자가 고침", l });
  });
  (newS.inquiries || []).forEach(q => { if (!oq[q.id] && !q.answer && fresh(q.askedAt)) ev.push({ kind: "위원 확인이 필요한 문의", q }); });
  const isNew = e => /^새/.test(e.kind) || !!e.q;
  return ev.filter(isNew).length > 3 ? ev.filter(e => !isNew(e)) : ev;   // 한 번에 4건 넘게 새로 생김 = 초기화·가져오기로 보고 알리지 않음
}
function alertMail_(ev, url) {   // {subject, body, html}
  const t = v => v ? fmt_(v) : "";
  const one = e => e.q ? [e.kind + " · " + e.q.id, "질문: " + e.q.q, "질문한 메일: " + (e.q.email || ""), "답 기한: " + t(e.q.deadline)] :
    [e.kind + " · " + e.l.id + " (" + e.l.status + ")", "단체 · 이름: " + e.l.org + " · " + e.l.name, "물품: " + (e.l.items || []).map(i => i.name + " " + i.qty).join(", "),
     "받을 시간 ~ 반납 기한: " + t(e.l.pickup) + " ~ " + t(e.l.due)].concat(condList_(e.l).length ? ["조건 · 추가 구매: " + condList_(e.l).join(" / ")] : [], e.l.msg ? ["남긴 말: " + e.l.msg] : [], e.kind === "신청자가 취소" && e.l.reason ? ["취소 이유: " + e.l.reason] : [], e.l.status === "신청됨" && e.l.deadline ? ["확정 처리 기한: " + t(e.l.deadline)] : []);
  const blocks = ev.map(one), f = ev[0];
  const subject = "[빌림톡] " + (ev.length === 1 ? f.kind + " " + (f.l ? f.l.id + " · " + f.l.org : f.q.id) : "알림 " + ev.length + "건 · " + ev.map(e => e.kind).filter((k, i, a) => a.indexOf(k) === i).join(", "));
  const body = blocks.map(b => b.join("\n")).join("\n\n") + (url ? "\n\n현황판 열기: " + url : "");
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const html = '<div style="font-family:sans-serif;font-size:14px;color:#222">' + blocks.map(b => '<div style="border:1px solid #dfe5ee;border-radius:6px;padding:10px 12px;margin-bottom:10px"><b style="color:#084d9a">' + esc(b[0]) + "</b><br>" + b.slice(1).map(esc).join("<br>") + "</div>").join("") +
    (url ? '<p><a href="' + esc(url) + '" style="background:#084d9a;color:#fff;padding:8px 14px;border-radius:4px;text-decoration:none">빌림톡 현황판 열기</a></p>' : "") + "</div>";
  return { subject, body, html };
}
/* @@NOTIFY_END */
function notify_(oldS, newS, sess) {
  if (!newS) return;
  const ev = alertEvents_(oldS, newS, Date.now()); if (!ev.length) return;
  const to = alertTo_(oldS, newS, sess); if (!to.length) return;
  let url = ""; try { url = ScriptApp.getService().getUrl(); } catch (e) {}
  const m = alertMail_(ev, url);
  MailApp.sendEmail({ to: to.join(","), name: "빌림톡", subject: m.subject, body: m.body, htmlBody: m.html });
}

/* ---------- 사람이 읽는 시트 ---------- */'''
rep('''
/* ---------- 사람이 읽는 시트 ---------- */''', NOTIFY)
rep('''"학교 메일", "물품", "받을 시간",''', '''"학교 메일", "물품", "조건·추가 구매", "남긴 말", "받을 시간",''')
rep('''(l.items || []).map(i => i.name + " " + i.qty).join(", "),
    fmt_(l.pickup),''', '''(l.items || []).map(i => i.name + " " + i.qty).join(", "), condList_(l).join(" / "), l.msg || "",
    fmt_(l.pickup),''')
rep('''  Logger.log("오늘 남은 메일: " + MailApp.getRemainingDailyQuota());''',
    '''  Logger.log("오늘 남은 메일: " + MailApp.getRemainingDailyQuota());
  Logger.log("알림 받을 메일: " + alertTo_(null, readState_().json ? JSON.parse(readState_().json) : null, { role: "staff" }).join(", "));''')
rep('''function resetAll() {''', '''function testAlert() {           // 편집기에서 실행하면 알림 받을 메일로 시험 메일 1통을 보냄
  const st = readState_().json ? JSON.parse(readState_().json) : null, to = alertTo_(null, st, { role: "staff" });
  MailApp.sendEmail({ to: to.join(","), name: "빌림톡", subject: "[빌림톡] 알림 시험", body: "이 메일이 보이면 위원 알림이 동작합니다." });
  Logger.log("보냄: " + to.join(", "));
}
function resetAll() {''')
open(GS, "w", encoding="utf-8").write(box["t"])
print("patched fb4: html + Code.gs")
