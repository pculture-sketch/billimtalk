# -*- coding: utf-8 -*-
"""레드팀 ② 대응(12/07 사용자 승인): 실제 AI(Gemini) 연결 — 화면 쪽(원본 html). patch_fb8 다음.
AI는 '이해'만: 챗봇 질문 → {의도, 물품, 날짜, 규칙 주제}, DM 글 → 신청서 칸. 답의 숫자·규칙 검사는 지금처럼 장부·코드가 계산.
원본(시연판)은 서버가 없어 aiCall이 바로 null → 키워드 방식으로 동작. 배포판은 patch_fb10_ai_deploy.py가 서버 호출로 바꿈."""
import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입.html")
html = open(SRC, encoding="utf-8").read()
assert "const kbar" in html and "function canonQ" not in html, "fb8 결과에서 시작해야 함"

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:90]!r}"
    html = html.replace(old, new)

rep('''function botAnswer(q) {
  const R = S.rules, items = findItems(q), date = findDate(q);''', '''function aiCall(fn, arg, cb) { cb(null); }   // 배포판: 서버(Gemini)에 물음. 실패하면 null → 키워드 방식
function canonQ(it) {   // AI가 이해한 질문 → 규칙 엔진이 아는 짧은 질문으로("" = 위원 확인)
  const names = (it.items || []).filter(n => ITEM[n]).slice(0, 4).join(" "), d = /^\\d{4}-\\d{2}-\\d{2}$/.test(it.date || "") ? +it.date.slice(5, 7) + "/" + +it.date.slice(8, 10) : "";
  if (it.intent === "broken") return "고장";
  if (it.intent === "item_info" && names) return names + " 사용법";
  if (it.intent === "availability" && names) return names + (d ? " " + d : "") + " 남은 개수";
  if (it.intent === "rule") return { 연장: "연장", 연체료: "연체료", 당일: "당일 신청", 시간: "반납 언제 시간", 자격: "누가 빌려", 신청기간: "언제부터 신청", 위치: "복실 어디" }[it.rule] || "";
  return "";
}
function dmFromAI(r) {   // AI가 나눈 DM 칸 → 신청서 창 값(물품 이름은 목록에 있는 것만 인정)
  const check = (r.check || []).slice(), hh = s => { const m = /^(\\d{1,2}):(\\d{2})$/.exec(s || ""); return m ? +m[1] + +m[2] / 60 : null; };
  const items = (r.items || []).map(i => { const ok = i.catalog && ITEM[i.catalog]; if (!ok) check.push("물품 '" + (i.asked || i.catalog) + "'"); return { name: ok ? i.catalog : (i.asked || i.catalog), qty: Math.max(1, +i.qty || 1) }; });
  const ph = hh(r.pickupTime), rh = hh(r.returnTime), slots = timeOpts();
  if (ph != null && !slots.includes(ph)) check.push("수령 시각 " + r.pickupTime + "(상주 시간 밖이거나 30분 단위 아님)");
  if (rh != null && !slots.includes(rh)) check.push("반납 시각 " + r.returnTime + "(상주 시간 밖이거나 30분 단위 아님)");
  return { name: r.name || "", org: r.org || "", phone: r.phone || "", items, pd: r.pickupDate || "", ph: ph != null ? ph : 11, rd: r.returnDate || "", rh: rh != null ? rh : 11, check: check.filter((x, k, a) => x && a.indexOf(x) === k) };
}
function botAnswer(q, cq) {   // cq: AI가 바꿔 준 짧은 질문(없으면 원래 질문으로 키워드 방식)
  const oq = q; if (cq != null) q = cq;
  const R = S.rules, items = findItems(q), date = findDate(q);''')
rep('S.inquiries.push({ id, email: (me() || {}).email || "", q, askedAt: S.now,', 'S.inquiries.push({ id, email: (me() || {}).email || "", q: oq, askedAt: S.now,')
rep('''  if (/고장|파손|망가|부러|부서|분실|잃어|깨졌/.test(q)) return human();''', '''  if (cq === "") return human();
  if (/고장|파손|망가|부러|부서|분실|잃어|깨졌/.test(q)) return human();''')
rep('''function ask(q) { q = q.trim(); if (!q) return; U.chat.push({ w: "u", t: q }); const a = botAnswer(q); U.chat.push({ w: "b", t: a.t, src: a.src, h: a.h }); render(); }''',
    '''function ask(q) {
  q = q.trim(); if (!q || U.chatBusy) return; U.chat.push({ w: "u", t: q }); const ph = { w: "b", t: "질문을 이해하는 중…", src: "" }; U.chat.push(ph); U.chatBusy = true; render();
  aiCall("aiChat", q, it => { U.chatBusy = false; const a = it ? botAnswer(q, canonQ(it)) : botAnswer(q); Object.assign(ph, { t: a.t, src: (it ? "AI가 질문을 이해함 · " : "") + a.src, h: a.h }); render(); const i = $("chatin"); if (i) i.focus(); });
}''')
rep('''  else if (a === "dm-parse") { const t = $("dm").value.trim(); if (!t) { toast("DM 글을 붙여 넣어 주세요."); return; } U.modal = { type: "dm", data: parseDM(t) }; }''',
    '''  else if (a === "dm-parse") { const t = $("dm").value.trim(); if (!t) { toast("DM 글을 붙여 넣어 주세요."); return; } if (U.dmBusy) return; U.dmBusy = true; toast("DM을 정리하는 중…");
    aiCall("aiParseDM", t, r => { U.dmBusy = false; U.modal = { type: "dm", data: r ? dmFromAI(r) : parseDM(t), ai: !!r }; render(); }); return; }''')
rep('t = "DM 신청 정리 결과"; ok = "저장";', 't = "DM 신청 정리 결과 · " + (m.ai ? "AI 정리" : "간이 정리(AI 연결 안 됨)"); ok = "저장";')
rep('(시연용 간이 정리 · 실제로는 AI가 맡는 단계)', '(AI가 칸을 나누고, 날짜·개수 검사는 장부 규칙으로 함 · AI 연결이 안 되면 간이 정리)')
rep('<small>시연용 응답</small>', '<small>AI가 질문을 이해 · 숫자는 장부에서 계산</small>')
open(SRC, "w", encoding="utf-8").write(html)
print("patched fb10 html")
