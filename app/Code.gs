/* 빌림톡 서버 (Google Apps Script)
 * - 화면(index.html) 서비스
 * - 계정: 회원가입(학교 메일 인증 코드 1회) · 메일+비밀번호 로그인 · 비밀번호 찾기, 세션
 *   계정은 숨긴 시트 _users(비밀번호는 솔트+SHA-256 반복 값만), 로그인은 숨긴 시트 _sessions
 * - 장부 상태(JSON) 저장: Drive 파일 1개 + 사람이 읽는 스프레드시트(대여장부·물품·문의) 동기화
 * 위원 비밀번호: 프로젝트 설정 > 스크립트 속성 STAFF_PW (없으면 1234)
 * AI(Gemini) 키: 프로젝트 설정 > 스크립트 속성 GEMINI_KEY (없으면 챗봇·DM 정리가 키워드 방식으로 동작)
 */
const PROPS = PropertiesService.getScriptProperties();
const TZ = "Asia/Seoul";
const CODE_MIN = 10, MAX_TRY = 5, RESEND_SEC = 30;
const DEFAULT_DOMAIN = "uos.ac.kr", DEFAULT_PW = "1234", DEFAULT_LOGIN_DAYS = 30;
const DEFAULT_ALERT = ["pculture0321@gmail.com"];   // 규칙 설정의 '알림 받을 메일'이 없을 때

/* ---------- 화면 ---------- */
function doGet() {
  return HtmlService.createHtmlOutputFromFile("index").setTitle("빌림톡")
    .addMetaTag("viewport", "width=device-width, initial-scale=1");
}

/* ---------- 저장소 ---------- */
function ss_() {
  let id = PROPS.getProperty("SS_ID"), ss = null;
  if (id) { try { ss = SpreadsheetApp.openById(id); } catch (e) { ss = null; } }
  if (!ss) { ss = SpreadsheetApp.create("빌림톡 장부"); ss.setSpreadsheetTimeZone(TZ); PROPS.setProperty("SS_ID", ss.getId()); }
  return ss;
}
function sheet_(ss, name, headers) {
  let sh = ss.getSheetByName(name);
  if (!sh) { sh = ss.insertSheet(name); if (headers) { sh.appendRow(headers); sh.setFrozenRows(1); sh.getRange(1, 1, 1, headers.length).setFontWeight("bold"); } }
  return sh;
}
function stateFile_() {
  let id = PROPS.getProperty("STATE_FILE_ID"), f = null;
  if (id) { try { f = DriveApp.getFileById(id); if (f.isTrashed()) f = null; } catch (e) { f = null; } }
  if (!f) { f = DriveApp.createFile("빌림톡_state.json", "", MimeType.PLAIN_TEXT); PROPS.setProperty("STATE_FILE_ID", f.getId()); }
  return f;
}
function readState_() {          // {json: string|null, ver: number}
  const txt = stateFile_().getBlob().getDataAsString("UTF-8");
  const ver = +(PROPS.getProperty("STATE_VER") || 0);
  return { json: txt && txt.length > 2 ? txt : null, ver };
}
function writeState_(json) {
  stateFile_().setContent(json);
  const ver = +(PROPS.getProperty("STATE_VER") || 0) + 1;
  PROPS.setProperty("STATE_VER", String(ver));
  return ver;
}
function rules_() {
  try { const s = readState_(); if (s.json) { const r = JSON.parse(s.json).rules || {}; return { mailDomain: (r.mailDomain || DEFAULT_DOMAIN).toLowerCase(), staff: (r.staff || []).map(x => String(x).toLowerCase()), loginDays: +r.loginDays || DEFAULT_LOGIN_DAYS }; } } catch (e) {}
  return { mailDomain: DEFAULT_DOMAIN, staff: [], loginDays: DEFAULT_LOGIN_DAYS };
}

/* ---------- 세션 ---------- */
const SESS_HEAD = ["token", "email", "role", "created", "expires"];
function sessions_() { return sheet_(ss_(), "_sessions", SESS_HEAD); }
function findSession_(token) {
  if (!token) return null;
  const sh = sessions_(), v = sh.getDataRange().getValues();
  for (let i = 1; i < v.length; i++) if (v[i][0] === token) {
    if (+v[i][4] < Date.now()) { sh.deleteRow(i + 1); return null; }
    return { row: i + 1, token, email: v[i][1], role: v[i][2] };
  }
  return null;
}
function newSession_(email, role, d) {
  const token = Utilities.getUuid() + "-" + Utilities.getUuid();
  const days = d || rules_().loginDays;
  sessions_().appendRow([token, email, role, Date.now(), Date.now() + days * 864e5]);
  return token;
}
function logout(token) { const s = findSession_(token); if (s) sessions_().deleteRow(s.row); return { ok: true }; }

/* ---------- 공개 설정 ---------- */
function cfg_(me) {
  const r = rules_();
  const c = { mailDomain: r.mailDomain, loginDays: r.loginDays };
  if (me && me.role === "staff") c.sheetUrl = ss_().getUrl();
  return c;
}

/* ---------- 로그인 ---------- */
function emailOk_(e, dom) { return /^[a-z0-9._%+-]+@[a-z0-9.-]+$/.test(e) && e.endsWith("@" + dom); }
/* ---------- 계정: 회원가입(학교 메일 인증 1회) · 로그인(메일+비밀번호) · 비밀번호 찾기 ---------- */
const USER_HEAD = ["email", "salt", "hash", "name", "org", "phone", "created", "updated", "consentAt"];
function users_() { const ss = ss_(); let sh = ss.getSheetByName("_users"); if (!sh) { sh = sheet_(ss, "_users", USER_HEAD); try { sh.hideSheet(); } catch (e) {} } return sh; }
function findUser_(email) {
  const v = users_().getDataRange().getValues();
  for (let i = 1; i < v.length; i++) if (String(v[i][0]).toLowerCase() === email) return { row: i + 1, email, salt: String(v[i][1]), hash: String(v[i][2]), name: v[i][3], org: v[i][4], phone: v[i][5] };
  return null;
}
function hash_(pw, salt) {   // 비밀번호는 저장하지 않고 솔트를 붙여 여러 번 돌린 SHA-256 값만 저장
  let h = salt + ":" + pw;
  for (let i = 0; i < 300; i++) h = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, h + ":" + salt, Utilities.Charset.UTF_8));
  return h;
}
const profile_ = u => u ? { name: String(u.name || ""), org: String(u.org || ""), phone: String(u.phone || "") } : null;
const roleOf_ = email => rules_().staff.includes(email) ? "staff" : "student";
const pwOk_ = pw => typeof pw === "string" && pw.length >= 8 && pw.length <= 64;
const clean_ = (s, n) => String(s || "").trim().slice(0, n);
function loggedIn_(email, days) {
  const u = findUser_(email), role = roleOf_(email), token = newSession_(email, role, days || 1), st = readState_();   // 자동 로그인 없음: 서버 세션도 1일
  return { ok: true, token, email, role, profile: profile_(u), state: viewFor_(st.json, { email, role }), ver: st.ver, cfg: cfg_({ email, role }) };
}
function requestCode(email, purpose) {
  try {
    email = String(email || "").trim().toLowerCase(); purpose = purpose === "reset" ? "reset" : "signup";
    const dom = rules_().mailDomain;
    if (!emailOk_(email, dom)) return { ok: false, error: "@" + dom + " 학교 메일만 쓸 수 있어요." };
    const u = findUser_(email);
    if (purpose === "signup" && u) return { ok: false, exists: true, error: "이미 가입한 메일이에요. 로그인하거나 [비밀번호 찾기]를 눌러 주세요." };
    if (purpose === "reset" && !u) return { ok: false, error: "가입하지 않은 메일이에요. 먼저 회원가입해 주세요." };
    const cache = CacheService.getScriptCache();
    if (cache.get("rl:" + email)) return { ok: false, error: "조금 전에 보냈어요. " + RESEND_SEC + "초 뒤에 다시 받을 수 있어요." };
    const code = String(100000 + Math.floor(Math.random() * 900000)), what = purpose === "signup" ? "회원가입" : "비밀번호 재설정";
    cache.put("code:" + email, JSON.stringify({ code, tries: 0, at: Date.now(), purpose }), CODE_MIN * 60);
    cache.put("rl:" + email, "1", RESEND_SEC);
    MailApp.sendEmail({
      to: email, name: "빌림톡", subject: "[빌림톡] " + what + " 인증 코드 " + code,
      body: "빌림톡 " + what + " 인증 코드입니다.\n\n" + code + "\n\n" + CODE_MIN + "분 안에 입력해 주세요. 요청하지 않았다면 이 메일을 무시하세요.",
      htmlBody: '<div style="font-family:sans-serif;font-size:15px;color:#222"><p>빌림톡 ' + what + ' 인증 코드입니다.</p><p style="font-size:30px;font-weight:bold;letter-spacing:6px;color:#084d9a">' + code + "</p><p>" + CODE_MIN + "분 안에 입력해 주세요. 요청하지 않았다면 이 메일을 무시하세요.</p></div>"
    });
    return { ok: true };
  } catch (e) { return { ok: false, error: "메일을 보내지 못했어요: " + e.message }; }
}
function verifyCode(email, code, purpose) {   // 맞으면 15분짜리 확인표(ticket)를 줌 → register / resetPassword에서 씀
  try {
    email = String(email || "").trim().toLowerCase(); code = String(code || "").trim(); purpose = purpose === "reset" ? "reset" : "signup";
    const cache = CacheService.getScriptCache(), raw = cache.get("code:" + email);
    if (!raw) return { ok: false, error: "코드가 만료됐거나 없어요. [코드 다시 받기]를 눌러 주세요." };
    const c = JSON.parse(raw);
    if (c.purpose !== purpose) return { ok: false, error: "다른 용도로 받은 코드예요. 코드를 다시 받아 주세요." };
    if (c.code !== code) {
      c.tries++;
      if (c.tries >= MAX_TRY) { cache.remove("code:" + email); return { ok: false, error: MAX_TRY + "번 틀려서 코드를 지웠어요. [코드 다시 받기]를 눌러 주세요." }; }
      cache.put("code:" + email, JSON.stringify(c), Math.max(1, CODE_MIN * 60 - Math.floor((Date.now() - c.at) / 1000)));
      return { ok: false, error: "코드가 맞지 않아요. 남은 기회 " + (MAX_TRY - c.tries) + "번." };
    }
    cache.remove("code:" + email);
    const ticket = Utilities.getUuid();
    cache.put("tk:" + email, JSON.stringify({ ticket, purpose }), 15 * 60);
    return { ok: true, ticket };
  } catch (e) { return { ok: false, error: "확인 중 오류: " + e.message }; }
}
function ticketOk_(email, ticket, purpose) {
  const raw = CacheService.getScriptCache().get("tk:" + email); if (!raw) return false;
  const t = JSON.parse(raw); return t.ticket === ticket && t.purpose === purpose;
}
function register(email, ticket, pw, profile) {
  email = String(email || "").trim().toLowerCase(); profile = profile || {};
  if (!ticketOk_(email, ticket, "signup")) return { ok: false, error: "인증이 만료됐어요(15분). 처음부터 다시 가입해 주세요." };
  if (!pwOk_(pw)) return { ok: false, error: "비밀번호는 8자 이상으로 정해 주세요." };
  const name = clean_(profile.name, 30), org = clean_(profile.org, 40), phone = clean_(profile.phone, 20);
  if (!name || !phone) return { ok: false, error: "이름과 연락처를 적어 주세요." };
  if (profile.agree !== true) return { ok: false, error: "개인정보 수집·이용에 동의해 주세요." };
  const lock = LockService.getScriptLock(); try { lock.waitLock(10000); } catch (e) { return { ok: false, error: "잠시 뒤 다시 시도해 주세요." }; }
  try {
    if (findUser_(email)) return { ok: false, error: "이미 가입한 메일이에요. 로그인해 주세요." };
    const salt = Utilities.getUuid();
    users_().appendRow([email, salt, hash_(pw, salt), name, org, phone, new Date(), new Date(), new Date()]);   // 마지막 칸 = 동의 시각
  } finally { lock.releaseLock(); }
  CacheService.getScriptCache().remove("tk:" + email);
  return loggedIn_(email);
}
function resetPassword(email, ticket, pw) {
  email = String(email || "").trim().toLowerCase();
  if (!ticketOk_(email, ticket, "reset")) return { ok: false, error: "인증이 만료됐어요(15분). 처음부터 다시 해 주세요." };
  if (!pwOk_(pw)) return { ok: false, error: "비밀번호는 8자 이상으로 정해 주세요." };
  const u = findUser_(email); if (!u) return { ok: false, error: "가입하지 않은 메일이에요." };
  const salt = Utilities.getUuid(), sh = users_();
  sh.getRange(u.row, 2, 1, 2).setValues([[salt, hash_(pw, salt)]]); sh.getRange(u.row, 8).setValue(new Date());
  const ss = sessions_(), v = ss.getDataRange().getValues();   // 예전 비밀번호로 열린 로그인은 모두 끊음
  for (let i = v.length - 1; i >= 1; i--) if (String(v[i][1]).toLowerCase() === email) ss.deleteRow(i + 1);
  const cache = CacheService.getScriptCache(); cache.remove("tk:" + email); cache.remove("lf:" + email);
  return loggedIn_(email);
}
function loginPw(email, pw, keep) {
  try {
    email = String(email || "").trim().toLowerCase();
    const cache = CacheService.getScriptCache(), k = "lf:" + email, n = +(cache.get(k) || 0);
    if (n >= 5) return { ok: false, error: "비밀번호를 5번 틀려 10분 동안 잠겼어요. [비밀번호 찾기]로 바꿀 수 있어요." };
    const u = findUser_(email);
    if (!u || hash_(String(pw || ""), u.salt) !== u.hash) {
      cache.put(k, String(n + 1), 600);
      return { ok: false, error: (u ? "비밀번호가 맞지 않아요." : "가입하지 않은 메일이거나 비밀번호가 맞지 않아요.") + " 남은 기회 " + (4 - n) + "번." };
    }
    cache.remove(k);
    return loggedIn_(email, keep ? 0 : 1);   // 유지 안 함 = 서버 세션 1일 + 화면은 새로고침하면 다시 로그인
  } catch (e) { return { ok: false, error: "로그인 중 오류: " + e.message }; }
}
function staffLogin(token, pw) {
  const s = findSession_(token); if (!s) return { ok: false, error: "로그인이 풀렸어요. 다시 로그인해 주세요.", relogin: true };
  const want = PROPS.getProperty("STAFF_PW") || DEFAULT_PW;
  const cache = CacheService.getScriptCache(), k = "pwfail:" + s.email, n = +(cache.get(k) || 0);
  if (n >= 5) return { ok: false, error: "비밀번호를 5번 틀렸어요. 10분 뒤에 다시 해 주세요." };
  if (String(pw || "") !== want) { cache.put(k, String(n + 1), 600); return { ok: false, error: "위원 비밀번호가 맞지 않아요. 남은 기회 " + (4 - n) + "번." }; }
  sessions_().getRange(s.row, 3).setValue("staff");
  const st = readState_();
  return { ok: true, role: "staff", cfg: cfg_({ role: "staff" }), state: st.json, ver: st.ver };   // 위원 모드가 되면 가리지 않은 전체 장부
}

/* @@SEC_START — 학생에게 보내는 장부 / 학생이 보낸 장부 합치기 */
const STAFF_ONLY_ = ["outAt", "returnedAt", "cond", "photos", "photoOut", "photoIn", "lateDays", "lateFee", "rejectedAt"];
function viewFor_(json, sess) {   // 학생: 남의 개인정보를 가린 장부
  if (!json || !sess || sess.role === "staff") return json;
  const S = JSON.parse(json), me = sess.email;
  S.loans = (S.loans || []).map(l => l.email === me ? l : { id: l.id, hidden: true, email: "", org: "", name: "", phone: "", items: l.items, pickup: l.pickup, due: l.due, status: l.status, created: l.created, deadline: l.deadline, source: l.source, outAt: l.outAt, returnedAt: 0, promotedAt: l.promotedAt, memo: "", msg: "", reason: "", cond: "", photos: [], extras: [], conds: [], lateDays: 0, lateFee: 0 });
  S.inquiries = (S.inquiries || []).filter(q => q.email === me);
  S.rules = Object.assign({}, S.rules, { staff: [], alertMails: [] });
  return JSON.stringify(S);
}
function mergeStudent_(curJson, incJson, me) {   // 학생 저장: 자기 신청(추가·고치기·취소)·자기 문의만 반영. {json, dropped}
  const C = JSON.parse(curJson), I = JSON.parse(incJson), byId = {}, ids = {};
  let dropped = 0;
  (C.loans || []).forEach(l => byId[l.id] = l);
  const R = C.rules || {}, autoOk = n => R.autoOn && (n.items || []).every(i => { const it = (C.items || []).find(x => x.name === i.name); return it && (R.autoCats || []).includes(it.cat); });
  const loans = (C.loans || []).map(o => {
    const n = (I.loans || []).find(x => x.id === o.id);
    if (!n) { dropped++; return o; }   // 학생 화면에는 모든 건(가린 건 포함)이 있으므로 빠졌다면 지우려 한 것
    if (n.hidden || JSON.stringify(n) === JSON.stringify(o)) return o;
    if (o.email !== me || !["대기", "신청됨", "확정"].includes(o.status)) { dropped++; return o; }   // 남의 건, 이미 전달·반납된 건
    const ok = n.status === o.status || n.status === "신청됨" || (n.status === "취소" && /^신청자가 취소/.test(n.reason || ""));   // 그대로 고치기 · 다시 확인 받기(확정→신청됨) · 대기에서 올라감 · 직접 취소
    if (!ok) { dropped++; return o; }
    const m = Object.assign({}, n, { id: o.id, email: me, source: o.source, created: o.created });
    STAFF_ONLY_.forEach(k => { m[k] = o[k]; });
    return m;
  });
  (I.loans || []).forEach(n => {
    if (n.hidden || byId[n.id] || ids[n.id]) return; ids[n.id] = 1;
    if (n.email !== me || n.source !== "웹" || !(["신청됨", "대기"].includes(n.status) || n.status === "확정" && autoOk(n))) { dropped++; return; }
    const m = Object.assign({}, n); STAFF_ONLY_.forEach(k => { delete m[k]; }); m.photos = []; loans.push(m);
  });
  const qIds = {}; (C.inquiries || []).forEach(q => qIds[q.id] = 1);
  const inq = (C.inquiries || []).concat((I.inquiries || []).filter(q => !qIds[q.id] && q.email === me && !q.answer));
  const out = Object.assign({}, C, { loans, inquiries: inq, seq: Math.max(+C.seq || 1, +I.seq || 1), qseq: Math.max(+C.qseq || 1, +I.qseq || 1) });
  return { json: JSON.stringify(out), dropped };
}
/* @@SEC_END */
/* ---------- 상태 ---------- */
function getBoot(token) {
  const s = findSession_(token), me = s ? { email: s.email, role: s.role } : null;
  const r = { cfg: cfg_(me), me };
  if (me) { const st = readState_(); r.state = viewFor_(st.json, s); r.ver = st.ver; r.profile = profile_(findUser_(s.email)); }
  return r;
}
function getState(token, ver) {
  const s = findSession_(token); if (!s) return { ok: false, relogin: true };
  const st = readState_();
  if (st.ver === +ver) return { ok: true, ver: st.ver };
  return { ok: true, ver: st.ver, state: viewFor_(st.json, s) };
}
function saveState(token, json, ver) {
  const s = findSession_(token); if (!s) return { ok: false, relogin: true, error: "로그인이 풀렸어요." };
  const lock = LockService.getScriptLock();
  try { lock.waitLock(10000); } catch (e) { return { ok: false, error: "다른 저장이 진행 중이에요. 잠시 뒤 다시 시도합니다." }; }
  try {
    const cur = readState_();
    if (cur.json && cur.ver !== +ver) return { ok: false, conflict: true, state: viewFor_(cur.json, s), ver: cur.ver };
    let obj, dropped = 0; try { obj = JSON.parse(json); } catch (e) { return { ok: false, error: "저장 형식 오류" }; }
    if (s.role !== "staff" && cur.json) { const mg = mergeStudent_(cur.json, json, s.email); json = mg.json; dropped = mg.dropped; obj = JSON.parse(json); }   // 학생은 자기 신청만
    const newVer = writeState_(json);
    try { syncSheets_(obj); } catch (e) { /* 읽기용 시트 실패는 저장을 막지 않음 */ }
    try { notify_(cur.json ? JSON.parse(cur.json) : null, obj, s); } catch (e) { console.error("알림 실패: " + e.message); }
    return dropped ? { ok: true, ver: newVer, fixed: true, state: viewFor_(json, s) } : { ok: true, ver: newVer };
  } finally { lock.releaseLock(); }
}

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
     "수령 시간 ~ 반납 기한: " + t(e.l.pickup) + " ~ " + t(e.l.due)].concat(condList_(e.l).length ? ["조건 · 추가 구매: " + condList_(e.l).join(" / ")] : [], e.l.msg ? ["남긴 말: " + e.l.msg] : [], e.kind === "신청자가 취소" && e.l.reason ? ["취소 이유: " + e.l.reason] : [], e.l.status === "신청됨" && e.l.deadline ? ["확정 처리 기한: " + t(e.l.deadline)] : []);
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

/* ---------- 사진(고가 물품 전달·반납) ---------- */
function photoFolder_() {
  let id = PROPS.getProperty("PHOTO_DIR"), f = null;
  if (id) { try { f = DriveApp.getFolderById(id); if (f.isTrashed()) f = null; } catch (e) { f = null; } }
  if (!f) { f = DriveApp.createFolder("빌림톡_사진"); PROPS.setProperty("PHOTO_DIR", f.getId()); }
  return f;
}
function uploadPhoto(token, dataUrl, name) {   // 위원만. 1280px로 줄인 JPEG를 받아 Drive 폴더에 저장, 링크가 있는 사람 보기 → 썸네일 주소를 돌려줌
  try {
    const s = findSession_(token); if (!s) return { ok: false, relogin: true, error: "로그인이 풀렸어요." };
    if (s.role !== "staff") return { ok: false, error: "위원만 사진을 올릴 수 있어요." };
    const m = /^data:(image\/(?:jpeg|png|webp));base64,(.+)$/.exec(String(dataUrl || "")); if (!m) return { ok: false, error: "사진 형식이 아니에요." };
    const bytes = Utilities.base64Decode(m[2]); if (bytes.length > 4e6) return { ok: false, error: "사진이 너무 커요(4MB 넘음)." };
    const file = photoFolder_().createFile(Utilities.newBlob(bytes, m[1], String(name || "photo.jpg").replace(/[\\/:*?"<>|]/g, "_").slice(0, 80)));
    file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
    return { ok: true, id: file.getId(), url: "https://drive.google.com/thumbnail?id=" + file.getId() + "&sz=w1280" };
  } catch (e) { return { ok: false, error: e.message }; }
}

/* @@AI_START — Gemini에 보낼 지시문·응답 형식(AI는 '이해'만, 숫자는 장부가 계산) */
const AI_MODEL = "gemini-3.5-flash-lite";   // 12/07: 2.5 계열은 새 키에서 404
function aiCtx_(nowMs, names) {   // nowMs = 한국 시각만큼 더한 값(화면이 S.now + 9시간을 보냄) → UTC 값으로 읽어 서버 시간대와 상관없이 한국 날짜
  const k = new Date(+nowMs || Date.now() + 9 * 36e5), p = n => String(n).padStart(2, "0"), W = "일월화수목금토";
  const f = t => { const x = new Date(t); return x.getUTCFullYear() + "-" + p(x.getUTCMonth() + 1) + "-" + p(x.getUTCDate()) + "(" + W[x.getUTCDay()] + ")"; };
  const mon = k.getTime() - ((k.getUTCDay() + 6) % 7) * 864e5, cal = [];   // 이번 주 월요일부터 3주 달력
  for (let i = 0; i < 21; i++) cal.push((i % 7 === 0 ? (i === 0 ? "이번 주: " : i === 7 ? " / 다음 주: " : " / 다다음 주: ") : " ") + f(mon + i * 864e5).slice(5));
  return { today: f(k.getTime()), cal: cal.join(""), names: names || [] };
}
const AI_CHAT_SCHEMA = { type: "OBJECT", properties: {
  intent: { type: "STRING", enum: ["availability", "item_info", "rule", "broken", "other"] },
  items: { type: "ARRAY", items: { type: "STRING" } }, date: { type: "STRING" },
  rule: { type: "STRING", enum: ["연장", "연체료", "당일", "시간", "자격", "신청기간", "위치", "없음"] } }, required: ["intent", "items", "date", "rule"] };
const AI_DM_SCHEMA = { type: "OBJECT", properties: {
  name: { type: "STRING" }, org: { type: "STRING" }, phone: { type: "STRING" },
  items: { type: "ARRAY", items: { type: "OBJECT", properties: { catalog: { type: "STRING" }, asked: { type: "STRING" }, qty: { type: "INTEGER" } }, required: ["catalog", "asked", "qty"] } },
  pickupDate: { type: "STRING" }, pickupTime: { type: "STRING" }, returnDate: { type: "STRING" }, returnTime: { type: "STRING" },
  check: { type: "ARRAY", items: { type: "STRING" } } }, required: ["name", "org", "phone", "items", "pickupDate", "pickupTime", "returnDate", "returnTime", "check"] };
function aiChatPrompt_(q, c) {
  return "너는 서울시립대학교 물품 대여 서비스 '빌림톡' 챗봇의 '질문 이해' 단계다. 답을 쓰지 말고, 학생의 질문을 정해진 JSON으로 분류만 한다.\n" +
    "오늘: " + c.today + "\n달력(주는 월~일): " + c.cal + "\n날짜 규칙: \'X요일\'만 있으면 오늘 이후 가장 가까운 X요일, \'이번 주 X요일\'은 이번 주 줄, \'다음 주 X요일\'은 다음 주 줄의 X요일, \'내일\'·\'모레\'는 오늘 기준\n물품 목록(이 이름 그대로만 씀): " + c.names.join(", ") + "\n\n" +
    "- intent: availability(어떤 날 빌릴 수 있는지, 남은 개수, 몇 개 있는지) / item_info(사용법, 규격·크기·모델, 유의사항, 연결 조건, 필름 가격) / rule(대여 규칙 질문) / broken(고장·파손·분실 알림) / other(그 밖, 물품·규칙으로 답할 수 없는 것)\n" +
    "- items: 질문이 가리키는 물품을 목록의 정확한 이름으로. '마이크'처럼 여러 물품에 해당하면 해당하는 것을 모두(최대 4개). 목록에 없으면 빈 배열. 지어내지 말 것\n" +
    "- date: 날짜가 나오면 YYYY-MM-DD('내일', '이번 주 금요일', '12/9', '다음 주 화요일'을 오늘 기준으로 해석). 없으면 빈 문자열\n" +
    "- rule: intent가 rule일 때 하나(연장=대여 기간 늘리기, 연체료=늦은 반납, 당일=오늘 신청해서 오늘 받기, 시간=받기·반납 가능한 시간·요일, 자격=누가 빌릴 수 있나, 신청기간=며칠 전에 신청하나, 위치=어디서 받나). 아니면 '없음'\n- rule은 질문이 위 7가지 중 하나와 정확히 같은 것을 물을 때만 고른다. 비슷해 보여도 다른 질문(친구에게 다시 빌려주기, 학교 밖으로 가져가기, 환불, 예약 변경 방법 등)은 intent를 other로 한다. 애매하면 other\n\n" +
    "질문: " + String(q).slice(0, 300);
}
function aiDMPrompt_(text, c) {
  return "너는 '빌림톡' 위원 화면의 'DM 신청서 정리' 단계다. 인스타그램 DM 글에서 대여 신청서 칸을 뽑아 정해진 JSON으로만 답한다.\n" +
    "오늘: " + c.today + "\n달력(주는 월~일): " + c.cal + "\n날짜 규칙: \'X요일\'만 있으면 오늘 이후 가장 가까운 X요일, \'이번 주 X요일\'은 이번 주 줄, \'다음 주 X요일\'은 다음 주 줄의 X요일, \'내일\'·\'모레\'는 오늘 기준\n물품 목록: " + c.names.join(", ") + "\n\n" +
    "- 글에 없는 값은 지어내지 말고 빈 문자열로 두고, check에 빠진 것(예: '연락처', '반납 시각')을 적는다\n" +
    "- name: 신청자 이름, org: 단체명, phone: 연락처(글에 쓴 그대로)\n" +
    "- items: 물품마다 catalog(목록의 정확한 이름, 맞는 것이 없으면 빈 문자열), asked(DM에 쓴 말), qty(개수, 없으면 1이고 check에 '물품 개수')\n" +
    "- 날짜는 오늘 이후 가장 가까운 날로 해석해 YYYY-MM-DD, 시각은 24시간 HH:MM('오후 2시'=14:00, '2시 반'=14:30, '점심'처럼 모호하면 빈 문자열과 check)\n" +
    "- pickup = 받는(대여) 날짜·시각, return = 반납 날짜·시각. '하루'·'다음 날' 같은 표현은 받는 날 기준으로 계산\n\nDM 글:\n" + String(text).slice(0, 2000);
}
function aiCleanChat_(o, names) { o = o || {}; return { intent: o.intent || "other", items: (o.items || []).filter(n => names.includes(n)).slice(0, 4), date: /^\d{4}-\d{2}-\d{2}$/.test(o.date || "") ? o.date : "", rule: o.rule || "없음" }; }
function aiCleanDM_(o, names) { o = o || {}; const s = v => String(v || "").slice(0, 80);
  return { name: s(o.name), org: s(o.org), phone: s(o.phone), items: (o.items || []).slice(0, 15).map(i => ({ catalog: names.includes(i.catalog) ? i.catalog : "", asked: s(i.asked || i.catalog), qty: Math.max(1, Math.min(99, +i.qty || 1)) })),
    pickupDate: /^\d{4}-\d{2}-\d{2}$/.test(o.pickupDate || "") ? o.pickupDate : "", pickupTime: /^\d{1,2}:\d{2}$/.test(o.pickupTime || "") ? o.pickupTime : "",
    returnDate: /^\d{4}-\d{2}-\d{2}$/.test(o.returnDate || "") ? o.returnDate : "", returnTime: /^\d{1,2}:\d{2}$/.test(o.returnTime || "") ? o.returnTime : "", check: (o.check || []).map(s).slice(0, 10) }; }
const aiBody_ = (prompt, schema) => JSON.stringify({ contents: [{ role: "user", parts: [{ text: prompt }] }], generationConfig: { responseMimeType: "application/json", responseSchema: schema, temperature: 0, thinkingConfig: { thinkingLevel: "minimal" } } });
/* @@AI_END */
/* ---------- AI(Gemini): 챗봇 질문 이해 · DM 정리 ---------- */
function gemini_(prompt, schema) {
  const key = PROPS.getProperty("GEMINI_KEY"); if (!key) throw new Error("AI 키가 없어요(스크립트 속성 GEMINI_KEY)");
  let r;
  for (const wait of [0, 2000, 4000]) {   // 무료 사용량 한도(429)·일시 오류(5xx)면 2초, 4초 뒤 다시
    if (wait) Utilities.sleep(wait);
    r = UrlFetchApp.fetch("https://generativelanguage.googleapis.com/v1beta/models/" + AI_MODEL + ":generateContent",
      { method: "post", contentType: "application/json", headers: { "x-goog-api-key": key }, muteHttpExceptions: true, payload: aiBody_(prompt, schema) });
    const c = r.getResponseCode(); if (c !== 429 && c < 500) break;
  }
  if (r.getResponseCode() !== 200) throw new Error("AI 응답 " + r.getResponseCode());
  return JSON.parse(JSON.parse(r.getContentText()).candidates[0].content.parts[0].text);
}
function aiLimit_(email, n) { const c = CacheService.getScriptCache(), k = "ai:" + email, v = +(c.get(k) || 0); if (v >= n) return false; c.put(k, String(v + 1), 600); return true; }
function itemNames_() { try { const j = readState_().json; return j ? (JSON.parse(j).items || []).map(i => i.name) : []; } catch (e) { return []; } }
function aiChat(token, q, nowMs) {   // 로그인한 누구나. 10분에 30번까지
  try { const s = findSession_(token); if (!s) return { ok: false, relogin: true };
    if (!aiLimit_(s.email, 30)) return { ok: false, error: "잠시 뒤에 다시 물어봐 주세요." };
    const names = itemNames_(); return { ok: true, data: aiCleanChat_(gemini_(aiChatPrompt_(q, aiCtx_(nowMs, names)), AI_CHAT_SCHEMA), names) };
  } catch (e) { return { ok: false, error: e.message }; }
}
function aiParseDM(token, text, nowMs) {   // 위원만
  try { const s = findSession_(token); if (!s) return { ok: false, relogin: true }; if (s.role !== "staff") return { ok: false, error: "위원만 쓸 수 있어요." };
    if (!aiLimit_(s.email, 60)) return { ok: false, error: "잠시 뒤에 다시 해 주세요." };
    const names = itemNames_(); return { ok: true, data: aiCleanDM_(gemini_(aiDMPrompt_(text, aiCtx_(nowMs, names)), AI_DM_SCHEMA), names) };
  } catch (e) { return { ok: false, error: e.message }; }
}
function testAI() {   // 편집기에서 실행: AI 키·연결 확인
  Logger.log(JSON.stringify(gemini_(aiChatPrompt_("금요일에 빔프로젝터 빌릴 수 있어?", aiCtx_(Date.now() + 9 * 36e5, itemNames_())), AI_CHAT_SCHEMA)));
}

/* ---------- 사람이 읽는 시트 ---------- */
const fmt_ = t => t ? Utilities.formatDate(new Date(+t), TZ, "yyyy-MM-dd HH:mm") : "";
function fill_(sh, headers, rows) {
  sh.clearContents();
  const data = [headers].concat(rows.length ? rows : []);
  sh.getRange(1, 1, data.length, headers.length).setValues(data);
  sh.setFrozenRows(1); sh.getRange(1, 1, 1, headers.length).setFontWeight("bold");
}
function syncSheets_(S) {
  const ss = ss_();
  const H1 = ["신청 번호", "상태", "단체", "이름", "연락처", "학교 메일", "물품", "조건·추가 구매", "남긴 말", "수령 시간", "반납 기한", "신청 시각", "확정 처리 기한", "전달 시각", "반납 시각", "물품 상태", "연체 일수", "연체료", "메모·사유", "경로"];
  fill_(sheet_(ss, "대여장부"), H1, (S.loans || []).slice().sort((a, b) => b.created - a.created).map(l => [
    l.id, l.status, l.org, l.name, l.phone, l.email || "", (l.items || []).map(i => i.name + " " + i.qty).join(", "), condList_(l).join(" / "), l.msg || "",
    fmt_(l.pickup), fmt_(l.due), fmt_(l.created), fmt_(l.deadline), fmt_(l.outAt), fmt_(l.returnedAt), l.cond || "",
    l.lateDays || "", l.lateFee || "", (l.status === "거절" || l.status === "취소") && l.reason ? l.status + ": " + l.reason : (l.memo || ""), l.source || ""]));
  const H2 = ["분류", "이름", "전체 개수", "수리 중", "수리 메모"];
  fill_(sheet_(ss, "물품"), H2, (S.items || []).map(i => [i.cat, i.name, i.qty == null ? "다수" : i.qty, i.repair || "", i.repairMemo || ""]));
  const H3 = ["번호", "학교 메일", "질문", "질문 시각", "답 기한", "위원 답", "답한 시각"];
  fill_(sheet_(ss, "문의"), H3, (S.inquiries || []).map(q => [q.id, q.email || "", q.q, fmt_(q.askedAt), fmt_(q.deadline), q.answer || "", fmt_(q.answeredAt)]));
  const first = ss.getSheets()[0]; if (first.getName() === "시트1" || first.getName() === "Sheet1") ss.deleteSheet(first);
}

/* ---------- 관리용(편집기에서 직접 실행) ---------- */
function adminInfo() {           // 실행하면 로그에 스프레드시트 주소·상태 파일·남은 메일 한도가 나옴
  Logger.log("스프레드시트: " + ss_().getUrl());
  Logger.log("상태 파일: " + stateFile_().getUrl());
  Logger.log("오늘 남은 메일: " + MailApp.getRemainingDailyQuota());
  Logger.log("알림 받을 메일: " + alertTo_(null, readState_().json ? JSON.parse(readState_().json) : null, { role: "staff" }).join(", "));
  Logger.log("위원 비밀번호: " + (PROPS.getProperty("STAFF_PW") ? "(스크립트 속성 STAFF_PW)" : DEFAULT_PW + " (기본값)"));
}
function testAlert() {           // 편집기에서 실행하면 알림 받을 메일로 시험 메일 1통을 보냄
  const st = readState_().json ? JSON.parse(readState_().json) : null, to = alertTo_(null, st, { role: "staff" });
  MailApp.sendEmail({ to: to.join(","), name: "빌림톡", subject: "[빌림톡] 알림 시험", body: "이 메일이 보이면 위원 알림이 동작합니다." });
  Logger.log("보냄: " + to.join(", "));
}
function resetAll() {            // 장부·세션을 전부 비움(되돌릴 수 없음). 가입한 계정(_users)은 남김
  stateFile_().setContent(""); PROPS.deleteProperty("STATE_VER");
  const sh = ss_().getSheetByName("_sessions"); if (sh) sh.clearContents();
  Logger.log("초기화했습니다.");
}
