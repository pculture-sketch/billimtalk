# -*- coding: utf-8 -*-
"""회원가입·로그인(12/07 사용자 요청): 학교 메일 인증은 가입·비밀번호 찾기 때 한 번만, 평소에는 메일+비밀번호.
가입 때 이름·단체·연락처를 받아 신청서에 자동으로 채움.
입력: build_deploy.py가 만든 deploy/index.html, patch_fb4가 만든 deploy/Code.gs → 고친 뒤 볼트 '빌림톡_배포판/'으로 복사.
(build_fb.py가 build_deploy 다음에 부름. 두 파일 모두 매번 새로 만들어지므로 다시 실행해도 같은 결과)"""
import io, os, re, sys, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트\빌림톡_배포판"
HTML = os.path.join(HERE, "deploy", "index.html")
GS = os.path.join(HERE, "deploy", "Code.gs")

def patcher(text):
    box = {"t": text}
    def rep(old, new, count=1):
        n = box["t"].count(old)
        assert n == count, f"anchor {n}회(기대 {count}): {old[:80]!r}"
        box["t"] = box["t"].replace(old, new)
    return box, rep

# ================= 서버 =================
box, rep = patcher(open(GS, encoding="utf-8").read())
assert "notify_" in box["t"] and "loginPw" not in box["t"], "fb4 결과에서 시작해야 함"
rep('''function newSession_(email, role) {
  const token = Utilities.getUuid() + "-" + Utilities.getUuid();
  const days = rules_().loginDays;''', '''function newSession_(email, role, d) {
  const token = Utilities.getUuid() + "-" + Utilities.getUuid();
  const days = d || rules_().loginDays;''')
ACCOUNT = r'''/* ---------- 계정: 회원가입(학교 메일 인증 1회) · 로그인(메일+비밀번호) · 비밀번호 찾기 ---------- */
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
  return { ok: true, token, email, role, profile: profile_(u), state: st.json, ver: st.ver, cfg: cfg_({ email, role }) };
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
function staffLogin('''
box["t"], n = re.subn(r"function requestCode\(email\) \{.*?\nfunction staffLogin\(", lambda m: ACCOUNT, box["t"], count=1, flags=re.S)
assert n == 1, "requestCode~staffLogin 구간 못 찾음"
rep('''  if (me) { const st = readState_(); r.state = st.json; r.ver = st.ver; }
  return r;''', '''  if (me) { const st = readState_(); r.state = st.json; r.ver = st.ver; r.profile = profile_(findUser_(s.email)); }
  return r;''')
rep(''' * - 학교 메일 인증 코드 발송·확인, 세션''', ''' * - 계정: 회원가입(학교 메일 인증 코드 1회) · 메일+비밀번호 로그인 · 비밀번호 찾기, 세션
 *   계정은 숨긴 시트 _users(비밀번호는 솔트+SHA-256 반복 값만), 로그인은 숨긴 시트 _sessions''')
rep('''function resetAll() {            // 장부·세션을 전부 비움(되돌릴 수 없음)''',
    '''function resetAll() {            // 장부·세션을 전부 비움(되돌릴 수 없음). 가입한 계정(_users)은 남김''')
open(GS, "w", encoding="utf-8").write(box["t"])

# ================= 화면 =================
box, rep = patcher(open(HTML, encoding="utf-8").read())
assert "data-act=\"ac-login\"" not in box["t"], "build_deploy 결과에서 시작해야 함"
rep("</style>", """
.actabs{display:flex;border-bottom:1px solid #e3e9f2;margin:-4px 0 14px}.actabs button{flex:1;background:none;border:0;border-bottom:2px solid transparent;padding:10px 0;font-size:15px;font-weight:700;color:var(--sub);cursor:pointer}.actabs button.on{color:var(--blue);border-bottom-color:var(--blue)}
.acsteps{display:flex;gap:6px;margin:4px 0 14px;flex-wrap:wrap}.acsteps span{font-size:12px;padding:3px 10px;border-radius:12px;background:#eef1f7;color:var(--sub);font-weight:600}.acsteps span.now{background:var(--blue);color:#fff}.acsteps span.did{background:#e4edf8;color:var(--head)}
.login label.f input{width:100%;box-sizing:border-box}
.keep{display:block;font-size:13px;margin:2px 0 12px}
.login{max-width:1180px!important;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr)!important}
.login button,.login .acsteps span,.login h2,.login h3,.actabs button{white-space:nowrap}
.login ul.rules li.sub{list-style:none;margin-top:-2px}
.consent{border:1px solid #e3e9f2;border-radius:6px;padding:10px 12px;margin:4px 0 12px;font-size:12.5px;background:#fafcff;word-break:keep-all}.consent table{width:100%;margin:6px 0;border-collapse:collapse}.consent th{width:64px;text-align:left;color:var(--sub);font-weight:600;padding:2px 8px 2px 0;vertical-align:top;white-space:nowrap;border:0;background:none;font-size:12.5px}.consent td{padding:2px 0;border:0;font-size:12.5px}.consent label{display:block;font-weight:700;margin-top:4px}
.login ul.rules li,.login .desc{word-break:keep-all}
.aclinks{display:flex;justify-content:space-between;margin-top:12px;font-size:13px}.aclinks .lnk{color:var(--blue)}
</style>""")
LOGIN = r'''function renderLogin() {
  if (U.booting) return '<div class="login"><div><div class="card"><div class="body"><h2>빌림톡</h2><p class="desc" style="margin:0">저장된 로그인을 확인하는 중이에요…</p></div></div></div><div></div></div>';   // 확인이 끝나기 전 로그인 창을 보여 주지 않음(입력 중 갑자기 들어가지는 것 방지)
  const D = CFG.mailDomain || S.rules.mailDomain, A = U.auth, m = U.lmode || "login", f = U.acf || (U.acf = {}), dis = U.busy ? " disabled" : "";
  const inp = (id, label, type, ph, val, extra) => '<label class="f">' + label + '<input id="' + id + '" type="' + type + '" placeholder="' + esc(ph) + '" value="' + esc(val || "") + '"' + (extra || "") + "></label>";
  let h = '<div class="login"><div><div class="card"><div class="body"><div class="actabs"><button class="' + (m === "login" ? "on" : "") + '" data-act="ac-mode" data-m="login">로그인</button><button class="' + (m !== "login" ? "on" : "") + '" data-act="ac-mode" data-m="signup">회원가입</button></div>' + (U.authErr ? '<div class="err">' + esc(U.authErr) + "</div>" : "");
  if (m === "login") {
    h += '<h2>빌림톡 로그인</h2><p class="desc" style="margin:0 0 14px">회원가입한 학교 메일과 비밀번호로 들어와요.</p>' + inp("ac-email", "학교 메일", "email", "아이디@" + D, f.email, ' autocomplete="username" data-enter="ac-login"') + inp("ac-pw", "비밀번호", "password", "8자 이상", "", ' autocomplete="current-password" data-enter="ac-login"') +
      '<p class="note" style="margin:2px 0 12px">창을 닫으면 로그아웃돼요. 공용 PC에서도 안심하고 쓰세요.</p>' +
      '<button class="btn big" style="width:100%" data-act="ac-login"' + dis + ">" + (U.busy ? "확인 중…" : "로그인") + '</button><div class="aclinks"><button class="lnk" data-act="ac-mode" data-m="signup">처음이에요 · 회원가입</button><button class="lnk" data-act="ac-mode" data-m="reset">비밀번호 찾기</button></div>';
  } else {
    const su = m === "signup", step = !A ? "mail" : A.step, si = ["mail", "code", "set"].indexOf(step);
    h += "<h2>" + (su ? "회원가입" : "비밀번호 찾기") + '</h2><div class="acsteps">' + ["학교 메일", "인증 코드", su ? "정보 · 비밀번호" : "새 비밀번호"].map((s, i) => '<span class="' + (i < si ? "did" : i === si ? "now" : "") + '">' + (i + 1) + ". " + s + "</span>").join("") + "</div>";
    if (step === "mail") h += '<p class="desc" style="margin:0 0 12px">' + (su ? "서울시립대학교 메일(<b>@" + esc(D) + "</b>)로 인증한 사람만 가입할 수 있어요.<br>메일 인증은 가입할 때 한 번만 해요." : "가입한 학교 메일로 인증 코드를 보내 드려요.") + '</p><div class="inline"><input id="ac-email" type="email" placeholder="아이디@' + esc(D) + '" value="' + esc(f.email || "") + '" autocomplete="email" data-enter="ac-send"><button class="btn big" data-act="ac-send"' + dis + ">" + (U.busy ? "보내는 중…" : "인증 코드 받기") + "</button></div>";
    if (step === "code") h += '<p style="margin:0 0 10px"><b>' + esc(A.email) + "</b>로 6자리 코드를 보냈어요.<br>" + CODE_MIN + '분 안에 넣어 주세요.<br>메일이 안 보이면 스팸함도 확인해 주세요.</p><div class="inline"><input id="ac-code" inputmode="numeric" maxlength="6" placeholder="6자리 코드" autocomplete="one-time-code" data-enter="ac-verify"><button class="btn big" data-act="ac-verify"' + dis + ">" + (U.busy ? "확인 중…" : "확인") + '</button></div><div class="acts" style="margin-top:12px"><button class="btn sm gray" data-act="ac-resend"' + dis + '>코드 다시 받기</button><button class="btn sm gray" data-act="ac-back">메일 다시 입력</button></div>';
    if (step === "set") h += '<p class="desc" style="margin:0 0 12px"><b>' + esc(A.email) + "</b> 인증을 마쳤어요.</p>" +
      (su ? '<div class="row2">' + inp("ac-name", "이름", "text", "예: 홍가상", f.name, ' autocomplete="name"') + inp("ac-phone", "연락처", "tel", "010-0000-0000", f.phone, ' autocomplete="tel"') + "</div>" + inp("ac-org", "단체명(선택)", "text", "예: 도시공학과 학생회", f.org, ' list="acorgs"') + '<datalist id="acorgs">' + S.rules.orgs.map(o => '<option value="' + esc(o) + '">').join("") + '</datalist><p class="note" style="margin:-4px 0 10px">이름 · 단체 · 연락처는 신청서에 자동으로 채워져요.</p>' + consentBox(f) : "") +
      '<div class="row2">' + inp("ac-pw", su ? "비밀번호" : "새 비밀번호", "password", "8자 이상", "", ' autocomplete="new-password"') + inp("ac-pw2", "비밀번호 확인", "password", "한 번 더", "", ' autocomplete="new-password" data-enter="ac-done"') + "</div>" +
      '<button class="btn big" style="width:100%" data-act="ac-done"' + dis + ">" + (U.busy ? "처리 중…" : su ? "가입하고 시작하기" : "비밀번호 바꾸고 로그인") + "</button>";
    h += '<div class="aclinks"><button class="lnk" data-act="ac-mode" data-m="login">로그인 화면으로</button>' + (su ? "" : '<button class="lnk" data-act="ac-mode" data-m="signup">회원가입</button>') + "</div>";
  }
  h += '</div></div></div><div><div class="card"><h3>들어온 뒤 보이는 화면</h3><div class="body"><ul class="rules"><li><b>빌리는 사람</b>: 물품 고르기·신청, 내 대여(내 신청만)</li><li><b>위원</b>: 로그인 후 오른쪽 위 [위원 모드] → 위원 비밀번호</li><li class="sub">현황판·현장 대여·물품 관리·장부·규칙 설정이 열림</li><li>창을 닫으면 로그아웃 · 다시 열면 메일·비밀번호로 로그인</li></ul></div></div>' +
    '<div class="card"><h3>보안 점검</h3><div class="body"><ul class="rules"><li>학교 메일 인증은 가입·비밀번호 찾기 때만(@' + esc(D) + '만 가입)</li><li>비밀번호는 변환값(솔트 + SHA-256)만 서버에 저장</li><li>비밀번호 5번 틀리면 10분 잠김</li><li>인증 코드는 ' + CODE_MIN + "분 뒤 만료, " + MAX_TRY + "번 틀리면 다시 받기</li><li>빌리는 사람은 자기 신청만 저장, 남의 연락처는 받지 않음</li><li>위원 비밀번호는 서버에서만 확인, 5번 틀리면 10분 잠김</li><li>장부와 계정은 운영자 Google 계정에 저장됨</li></ul></div></div></div></div>";
  return h;
}
const consentBox = f => '<div class="consent"><b>개인정보 수집 · 이용 동의 (필수)</b><table><tr><th>항목</th><td>학교 메일, 이름, 연락처, 단체명(선택)</td></tr><tr><th>목적</th><td>물품 대여 신청 · 확정 · 반납 안내와 본인 확인</td></tr><tr><th>보는 사람</th><td>학생복지위원회 위원</td></tr><tr><th>보관</th><td>마지막 이용 후 1년(학복위 확정 전 임시 기준) · 지우고 싶으면 위원에게 요청</td></tr></table><label><input type="checkbox" id="ac-agree"' + (f.agree ? " checked" : "") + '> 위 내용을 읽고 동의합니다</label><p class="note" style="margin:4px 0 0">동의하지 않으면 가입할 수 없어요. 복실에 직접 오면(현장 대여) 가입 없이 빌릴 수 있어요.</p></div>';
function keepAc() { if ($("ac-agree")) U.acf.agree = $("ac-agree").checked; const g = id => $(id) && $(id).value; ["email", "name", "org", "phone"].forEach(k => { const v = g("ac-" + k); if (v != null && v !== false) U.acf[k] = v; }); if ($("ac-keep")) U.acf.keep = $("ac-keep").checked; }
function acCall(fn, args, ok) {
  if (U.busy) return; U.busy = true; U.authErr = ""; render();
  srv().withSuccessHandler(r => { U.busy = false; if (r && r.ok) ok(r); else { U.authErr = (r && r.error) || "처리하지 못했어요."; if (r && r.exists) { U.lmode = "login"; U.auth = null; } } render(); })
    .withFailureHandler(e => { U.busy = false; U.authErr = "연결 실패: " + e.message; render(); })[fn](...args);
}
function acLogged(r, keep) {
  setTok(r.token);
  U.me = { token: r.token, email: r.email, role: r.role, profile: r.profile || null }; U.auth = null; U.lmode = "login"; U.acf = { email: r.email };
  afterLogin(r); toast(r.email + " 로그인 · " + (isStaff() ? "위원" : "빌리는 사람") + " 화면");
}
function accountAct(a, b) {   // 회원가입 · 로그인 · 비밀번호 찾기 버튼
  keepAc(); const f = U.acf, D = CFG.mailDomain || S.rules.mailDomain, email = String(f.email || "").trim().toLowerCase();
  if (a === "ac-mode") { U.lmode = b.dataset.m; U.auth = null; U.authErr = ""; render(); return; }
  if (a === "ac-back") { U.auth = null; U.authErr = ""; render(); return; }
  if (a === "ac-login") { const pw = ($("ac-pw") || {}).value || "";
    if (!emailOk(email)) U.authErr = "@" + D + " 학교 메일을 넣어 주세요."; else if (!pw) U.authErr = "비밀번호를 넣어 주세요.";
    else { acCall("loginPw", [email, pw, false], r => acLogged(r)); return; } render(); return; }
  if (a === "ac-send" || a === "ac-resend") { const to = a === "ac-resend" ? U.auth.email : email, purpose = U.lmode === "reset" ? "reset" : "signup";
    if (a === "ac-resend") { const w = Math.ceil((U.auth.sentAt + RESEND_SEC * 1e3 - Date.now()) / 1e3); if (w > 0) { U.authErr = w + "초 뒤에 다시 받을 수 있어요."; render(); return; } }
    if (!emailOk(to)) { U.authErr = "@" + D + " 학교 메일만 쓸 수 있어요."; render(); return; }
    acCall("requestCode", [to, purpose], () => { U.auth = { email: to, purpose, sentAt: Date.now(), step: "code" }; toast(to + "로 인증 코드를 보냈어요. 메일함(스팸함 포함)을 확인해 주세요."); }); return; }
  if (a === "ac-verify") { const c = (($("ac-code") || {}).value || "").trim();
    if (!/^\d{6}$/.test(c)) { U.authErr = "6자리 숫자 코드를 넣어 주세요."; render(); return; }
    acCall("verifyCode", [U.auth.email, c, U.auth.purpose], r => { U.auth.ticket = r.ticket; U.auth.step = "set"; }); return; }
  if (a === "ac-done") { const pw = ($("ac-pw") || {}).value || "", pw2 = ($("ac-pw2") || {}).value || "", su = U.auth.purpose === "signup";
    if (su && (!String(f.name || "").trim() || !String(f.phone || "").trim())) U.authErr = "이름과 연락처를 적어 주세요.";
    else if (pw.length < 8) U.authErr = "비밀번호는 8자 이상으로 정해 주세요.";
    else if (pw !== pw2) U.authErr = "두 비밀번호가 서로 달라요.";
    else if (su && !f.agree) U.authErr = "개인정보 수집·이용에 동의해 주세요.";
    else { if (su) acCall("register", [U.auth.email, U.auth.ticket, pw, { name: f.name, org: f.org || "", phone: f.phone, agree: true }], r => acLogged(r, true));
      else acCall("resetPassword", [U.auth.email, U.auth.ticket, pw], r => { acLogged(r, true); toast("비밀번호를 바꿨어요. 다른 기기의 로그인은 끊겼어요."); }); return; }
    render(); return; }
}
'''
t = box["t"]
mm = re.search(r"function renderLogin\(\) \{.*?\n  return h;\n\}\n", t, flags=re.S)
assert mm, "renderLogin 못 찾음"
box["t"] = t[:mm.start()] + LOGIN + t[mm.end():]
rep('학교 메일 인증 후 이용할 수 있어요', '로그인 후 이용할 수 있어요')
rep('  if (a === "lg-fill")', '  if (a.startsWith("ac-")) { accountAct(a, b); return; }\n  if (a === "lg-fill")')
rep('document.addEventListener("keydown", e => {', '''document.addEventListener("keydown", e => {
  if (e.key === "Enter" && e.target.dataset && e.target.dataset.enter) { e.preventDefault(); const k = document.querySelector('[data-act="' + e.target.dataset.enter + '"]'); if (k) k.click(); return; }''')
rep('const i = $("lg-code") || $("lg-email");', 'const i = $("ac-code") || $("ac-name") || ($("ac-email") && !$("ac-email").value ? $("ac-email") : $("ac-pw"));')
rep('const getTok = () => { try { return localStorage.getItem(AKEY) || MEMTOK; } catch (e) { return MEMTOK; } };',
    'const getTok = () => { try { return sessionStorage.getItem(AKEY) || MEMTOK; } catch (e) { return MEMTOK; } };   // 그 탭에서만(닫으면 로그아웃)')
rep('const setTok = t => { MEMTOK = t || ""; try { t ? localStorage.setItem(AKEY, t) : localStorage.removeItem(AKEY); } catch (e) {} };',
    'const setTok = t => { MEMTOK = t || ""; try { t ? sessionStorage.setItem(AKEY, t) : sessionStorage.removeItem(AKEY); localStorage.removeItem(AKEY); } catch (e) {} };')
rep('function boot() {\n', 'function boot() {\n  try { localStorage.removeItem(AKEY); } catch (e) {}   // 예전 판의 30일 자동 로그인 표 지움\n')
rep('''<label class="f">로그인 유지(일)<input type="number" min="1" max="180" id="r-days" value="' + R.loginDays + '"></label>''',
    '''<input type="hidden" id="r-days" value="' + R.loginDays + '">''')   # 자동 로그인을 없애 '로그인 유지(일)' 칸은 숨김(저장 코드는 그대로 동작)
rep('U.me = { token: tok, email: r.me.email, role: r.me.role };', 'U.me = { token: tok, email: r.me.email, role: r.me.role, profile: r.profile || null };')
# 저장된 로그인 확인 중에는 '확인 중' 화면(12/07: 아이디 입력 중 갑자기 들어가지는 현상)
rep('defNow(); render();\n  if (!srv()) { U.authErr = "이 파일은', 'defNow(); U.booting = !!getTok(); render();\n  if (!srv()) { U.booting = false; U.authErr = "이 파일은')
rep('srv().withSuccessHandler(r => { CFG = r.cfg || {}; if (r.me && tok)', 'srv().withSuccessHandler(r => { U.booting = false; CFG = r.cfg || {}; if (r.me && tok)')
rep('.withFailureHandler(e => { U.authErr = "서버 연결 실패: " + e.message; render(); }).getBoot(tok);', '.withFailureHandler(e => { U.booting = false; U.authErr = "서버 연결 실패: " + e.message; render(); }).getBoot(tok);')
rep('pwOpen: false, pwErr: "" });', 'pwOpen: false, pwErr: "", lmode: "login", acf: {} });')   # 로그아웃하면 메일 칸도 비움(공용 PC)
rep('''function formDefaults() {
  const f = U.form;''', '''function formDefaults() {
  const f = U.form;
  if (!f._pf && U.me && U.me.profile) { f._pf = 1; ["name", "org", "phone"].forEach(k => { if (!f[k]) f[k] = U.me.profile[k] || ""; }); }   // 가입 때 적은 정보로 신청서 채움''')
open(HTML, "w", encoding="utf-8").write(box["t"])

for fn in ["index.html", "Code.gs"]:
    shutil.copy(os.path.join(HERE, "deploy", fn), os.path.join(VAULT_DIR, fn))
print("patched fb5: 회원가입·로그인 (index.html, Code.gs → 볼트 복사)")
