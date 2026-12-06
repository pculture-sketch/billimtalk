# -*- coding: utf-8 -*-
"""빌림톡 배포판(Apps Script용 index.html) 생성.
입력: A안(디자인 적용본) → 로그인·저장을 서버(google.script.run)로 바꾼다.
출력: report_work/billimtalk/deploy/index.html + 볼트 '빌림톡_배포판/' 폴더(index.html, Code.gs, 배포 안내)
"""
import re, sys, io, subprocess, shutil, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = r"C:\Users\박문화\report_work\billimtalk"
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
SRC = os.path.join(VAULT, "빌림톡_프로토타입_A안_Mazer.html")
OUT_DIR = os.path.join(HERE, "deploy")
VAULT_DIR = os.path.join(VAULT, "빌림톡_배포판")

# 0) A안을 최신 원본으로 다시 생성
subprocess.run([sys.executable, "-I", os.path.join(HERE, "build_a_mazer.py")], check=True)
html = open(SRC, encoding="utf-8").read()

def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, f"anchor {n}회(기대 {count}): {old[:70]!r}"
    html = html.replace(old, new)

# 1) CSS: 로그인 화면·오류·위원 모드 입력
rep("</style>", """
.login{max-width:1000px;margin:12px auto;display:grid;grid-template-columns:minmax(0,1.2fr) minmax(280px,1fr);gap:16px;align-items:start}
.login h2{margin:0 0 4px}
.err{color:#8b1e27;background:#fde2e4;border-radius:.5rem;padding:10px 12px;font-size:13px;margin-bottom:12px}
.inline{display:flex;gap:8px;align-items:center}.inline input{flex:1;border:1px solid #cfdcec;border-radius:.4rem;padding:10px 12px;font-size:15px}
.clock .me{background:#e4edf8;color:var(--head);border-radius:12px;padding:2px 10px;margin-left:4px;font-weight:600}
.clock input{width:120px;border:1px solid #cfdcec;border-radius:.4rem;padding:4px 8px;font-size:13px}
.clock .err-s{color:var(--red);font-size:12px;font-weight:600}
.sheetlink{display:inline-block;margin-left:8px;color:var(--blue);font-weight:700;text-decoration:none}.sheetlink:hover{text-decoration:underline}
button:disabled{opacity:.55;cursor:default}
@media(max-width:980px){.login{grid-template-columns:1fr}}
</style>""")

# 2) 저장·불러오기 → 서버
rep('function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }',
'''/* ===== 서버 연동(Apps Script) ===== */
let VER = 0, CFG = {}, POLL = null, saveT = null, saving = false, dirty = false, MEMTOK = "";
const getTok = () => { try { return localStorage.getItem(AKEY) || MEMTOK; } catch (e) { return MEMTOK; } };
const setTok = t => { MEMTOK = t || ""; try { t ? localStorage.setItem(AKEY, t) : localStorage.removeItem(AKEY); } catch (e) {} };
const srv = () => (window.google && google.script && google.script.run) ? google.script.run : null;
function defNow() {   // S.now = 실제 시각 + 시연용 이동분(offset). JSON에는 offset만 저장됨
  Object.defineProperty(S, "now", { get() { return Date.now() + (S.offset || 0); }, set(v) { S.offset = v - Date.now(); }, enumerable: false, configurable: true });
}
function applyState(s, ver) { S = s; S.rules = Object.assign(defaultRules(), S.rules); if (!S.items) S.items = defaultItems(); syncItems(); defNow(); VER = ver || 0; }
function save() { dirty = true; clearTimeout(saveT); saveT = setTimeout(flush, 250); }
function flush() {
  if (!dirty || saving || !U.me || !srv()) return;
  dirty = false; saving = true; const body = JSON.stringify(S);
  srv().withSuccessHandler(r => { saving = false;
    if (r.ok) { VER = r.ver; if (dirty) flush(); }
    else if (r.conflict) { applyState(JSON.parse(r.state), r.ver); toast("다른 기기에서 먼저 바뀌어 최신 장부로 새로 고쳤어요. 방금 한 작업을 다시 해 주세요."); render(); }
    else if (r.relogin) { doLogout(true); }
    else { dirty = true; toast("저장 실패: " + (r.error || "") + " · 다시 시도합니다"); setTimeout(flush, 3000); }
  }).withFailureHandler(e => { saving = false; dirty = true; toast("저장 실패(연결): " + e.message + " · 다시 시도합니다"); setTimeout(flush, 4000); }).saveState(U.me.token, body, VER);
}
function startPoll() {   // 다른 기기의 변경을 20초마다 받아옴(입력 중이거나 창이 떠 있으면 건너뜀)
  clearInterval(POLL);
  POLL = setInterval(() => {
    if (!U.me || dirty || saving || document.hidden || U.modal || !srv()) return;
    const ae = document.activeElement; if (ae && /INPUT|TEXTAREA|SELECT/.test(ae.tagName)) return;
    srv().withSuccessHandler(r => { if (r.relogin) { doLogout(true); return; } if (r.ok && r.state && r.ver !== VER) { applyState(JSON.parse(r.state), r.ver); const pm = promoteWaitlist(); render(); } }).getState(U.me.token, VER);
  }, 20000);
}
function doLogout(expired) {
  const t = getTok(); setTok(""); if (t && srv()) srv().logout(t);
  U.me = null; clearInterval(POLL); dirty = false;
  Object.assign(U, { auth: null, authErr: expired ? "로그인이 만료됐어요. 다시 로그인해 주세요." : "", authEmail: "", cart: {}, form: {}, viol: [], dups: [], editId: null, sel: null, chat: [], chatOpen: false, modal: null, pwOpen: false, pwErr: "" });
  S = { rules: defaultRules(), loans: [], items: defaultItems(), inquiries: [], seq: 1, qseq: 1 }; defNow(); render();
}''')
rep('function load() { try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.loans && s.rules) { S = s; S.rules = Object.assign(defaultRules(), S.rules); if (!S.items) S.items = defaultItems(); syncItems(); return; } } catch (e) {} seed(); }',
'''function afterLogin(r) {   // 로그인·부팅 공통: 상태 적용 → 첫 화면
  if (r.cfg) CFG = r.cfg;
  if (r.state) applyState(JSON.parse(r.state), r.ver); else { seed(); }
  promoteWaitlist(); U.tab = isStaff() ? "board" : "apply"; U.sel = null; startPoll();
}
function boot() {
  S = { rules: defaultRules(), loans: [], items: defaultItems(), inquiries: [], seq: 1, qseq: 1 }; defNow(); render();
  if (!srv()) { U.authErr = "이 파일은 Google Apps Script 웹앱 주소로 열어야 동작해요(파일을 직접 열면 서버가 없음)."; render(); return; }
  const tok = getTok();
  srv().withSuccessHandler(r => { CFG = r.cfg || {}; if (r.me && tok) { U.me = { token: tok, email: r.me.email, role: r.me.role }; afterLogin(r); } render(); })
    .withFailureHandler(e => { U.authErr = "서버 연결 실패: " + e.message; render(); }).getBoot(tok);
}''')
# seed: 시연 시각 고정(11:30) 대신 실제 시각으로
rep('  S.loans.forEach((l, k) => { l.deadline = deadlineFor(l.created, l.pickup); l.email = EM[k] + "@uos.ac.kr"; });\n  save();\n}',
    '  S.loans.forEach((l, k) => { l.deadline = deadlineFor(l.created, l.pickup); l.email = EM[k] + "@uos.ac.kr"; });\n  defNow(); S.offset = 0; save();\n}')

# 3) 로그인 상태 = 서버 세션
rep('function me() { try { const a = JSON.parse(localStorage.getItem(AKEY)); if (a && a.email && Date.now() - a.at < S.rules.loginDays * 864e5 && a.email.endsWith("@" + S.rules.mailDomain)) return a; } catch (e) {} return null; }',
    'function me() { return U.me || null; }')
rep('const isStaff = () => { const a = me(); return !!a && S.rules.staff.includes(a.email); };',
    'const isStaff = () => !!U.me && U.me.role === "staff";')
rep('''function sendCode(email) {   // ← 실제 발송으로 바꿀 자리
  U.auth = { email, code: newCode(), sentAt: Date.now(), tries: 0 }; U.authErr = "";
}''', '''function sendCode(email) {   // 서버가 코드를 만들어 학교 메일로 보냄(코드는 화면에 오지 않음)
  if (U.busy) return; U.busy = true; U.authErr = ""; render();
  srv().withSuccessHandler(r => { U.busy = false; if (r.ok) { U.auth = { email, sentAt: Date.now() }; toast(email + "로 인증 코드를 보냈어요. 메일함(스팸함 포함)을 확인해 주세요."); } else U.authErr = r.error || "보내지 못했어요."; render(); })
    .withFailureHandler(e => { U.busy = false; U.authErr = "발송 실패(연결): " + e.message; render(); }).requestCode(email);
}''')
rep('function emailOk(e) { return /^[a-z0-9._%+-]+@[a-z0-9.-]+$/.test(e) && e.endsWith("@" + S.rules.mailDomain); }',
    'function emailOk(e) { return /^[a-z0-9._%+-]+@[a-z0-9.-]+$/.test(e) && e.endsWith("@" + (CFG.mailDomain || S.rules.mailDomain)); }')

# 4) 로그인 화면 전체 교체(시연용 메일함·빠른 입력 제거, 위원 모드 안내)
m = re.search(r"function renderLogin\(\) \{.*?\n  return h;\n\}\n", html, flags=re.S)
assert m, "renderLogin 못 찾음"
html = html[:m.start()] + '''function renderLogin() {
  const A = U.auth, D = CFG.mailDomain || S.rules.mailDomain, dis = U.busy ? " disabled" : "";
  let h = '<div class="login"><div><div class="card"><div class="body"><h2>빌림톡 로그인</h2><p class="desc" style="margin:0 0 14px">서울시립대학교 메일(<b>@' + esc(D) + '</b>)로 인증한 사람만 들어올 수 있어요. 비밀번호는 받지 않고, 메일로 받은 6자리 코드로 확인합니다.</p>' + (U.authErr ? '<div class="err">' + esc(U.authErr) + "</div>" : "");
  if (!A) h += '<label class="f">학교 메일</label><div class="inline"><input id="lg-email" type="email" placeholder="아이디@' + esc(D) + '" value="' + esc(U.authEmail || "") + '" autocomplete="email"><button class="btn big" data-act="lg-send"' + dis + '>' + (U.busy ? "보내는 중…" : "인증 코드 받기") + '</button></div>';
  else h += '<p style="margin:0 0 10px"><b>' + esc(A.email) + "</b>로 6자리 코드를 보냈어요. " + CODE_MIN + '분 안에 넣어 주세요. 메일이 안 보이면 스팸함도 확인해 주세요.</p>' +
    '<div class="inline"><input id="lg-code" inputmode="numeric" maxlength="6" placeholder="6자리 코드" autocomplete="one-time-code"><button class="btn big" data-act="lg-verify"' + dis + '>' + (U.busy ? "확인 중…" : "확인") + '</button></div>' +
    '<div class="acts" style="margin-top:12px"><button class="btn sm gray" data-act="lg-resend"' + dis + '>코드 다시 받기</button><button class="btn sm gray" data-act="lg-back">메일 다시 입력</button></div>';
  h += '</div></div></div><div><div class="card"><h3>들어온 뒤 보이는 화면</h3><div class="body"><ul class="rules"><li><b>빌리는 사람</b>: 물품 고르기·신청 · 내 대여(내 메일로 신청한 건만)</li><li><b>위원</b>: 로그인한 뒤 오른쪽 위 [위원 모드]에 위원 비밀번호를 넣으면 현황판 · 물품 관리 · 장부 · 규칙 설정이 열립니다.</li><li>로그인은 이 브라우저에서 ' + (CFG.loginDays || S.rules.loginDays) + '일 동안 유지됩니다.</li></ul></div></div>' +
    '<div class="card"><h3>보안 점검</h3><div class="body"><ul class="rules"><li>저장하는 것: 학교 메일 주소, 인증 시각. 비밀번호는 받지 않음</li><li>인증 코드는 서버에서 만들어 메일로만 보냄. ' + CODE_MIN + "분 뒤 만료, " + MAX_TRY + "번 틀리면 다시 받아야 함, 다시 받기는 " + RESEND_SEC + '초 뒤부터</li><li>학교 메일 도메인이 아니면 코드를 보내지 않음</li><li>위원 비밀번호는 서버에서만 확인하며 5번 틀리면 10분 잠김</li><li>장부는 운영자 Google 계정의 스프레드시트에 저장됨</li></ul></div></div></div></div>';
  return h;
}
''' + html[m.end():]

# 5) 상단 바: 시연 시각 버튼은 위원만, 위원 모드 입력, 로그아웃
rep('''  $("clock").innerHTML = "<b>시연 시각 " + md(S.now) + " " + hm(S.now) + "</b>" +
    '<button data-act="t" data-h="1">+1시간</button><button data-act="t" data-h="24">+1일</button><button data-act="reset">처음으로</button>' +
    (me() ? '<span class="me">' + esc(me().email) + (isStaff() ? " · 위원" : " · 빌리는 사람") + '</span><button data-act="logout">로그아웃</button>' : "");''',
'''  const staffBtns = isStaff() ? '<button data-act="t" data-h="1">+1시간</button><button data-act="t" data-h="24">+1일</button>' + (S.offset ? '<button data-act="t0">지금으로</button>' : "") + '<button data-act="reset" title="장부 전체를 가상 데이터로 되돌림(모든 기기)">' + (U.confirmReset ? "한 번 더 누르면 초기화" : "가상 데이터로 초기화") + "</button>" : "";
  const pw = !me() || isStaff() ? "" : (U.pwOpen ? '<input id="st-pw" type="password" placeholder="위원 비밀번호" autocomplete="current-password"><button data-act="staff-login"' + (U.busy ? " disabled" : "") + ">확인</button>" + (U.pwErr ? '<span class="err-s">' + esc(U.pwErr) + "</span>" : "") : '<button data-act="pw-open">위원 모드</button>');
  $("clock").innerHTML = "<b>" + (S.offset ? "시연 시각 " : "") + md(S.now) + " " + hm(S.now) + "</b>" + staffBtns + pw +
    (me() ? '<span class="me">' + esc(me().email) + (isStaff() ? " · 위원" : " · 빌리는 사람") + '</span><button data-act="logout">로그아웃</button>' : "");''')

# 6) 동작(클릭) 교체
rep('''  else if (a === "lg-send") { const e = ($("lg-email").value || "").trim().toLowerCase(); U.authEmail = e;
    if (!emailOk(e)) U.authErr = "@" + S.rules.mailDomain + " 학교 메일만 인증할 수 있어요."; else { sendCode(e); toast(e + "로 인증 코드를 보냈습니다(시연: 오른쪽 메일함)."); } }''',
'''  else if (a === "lg-send") { const e = ($("lg-email").value || "").trim().toLowerCase(); U.authEmail = e;
    if (!emailOk(e)) U.authErr = "@" + (CFG.mailDomain || S.rules.mailDomain) + " 학교 메일만 인증할 수 있어요."; else { sendCode(e); return; } }''')
rep('''  else if (a === "lg-resend") { const w = Math.ceil((U.auth.sentAt + RESEND_SEC * 1e3 - Date.now()) / 1e3); if (w > 0) { U.authErr = w + "초 뒤에 다시 받을 수 있어요."; } else { sendCode(U.auth.email); toast("새 코드를 보냈습니다. 앞의 코드는 더 이상 쓸 수 없어요."); } }''',
'''  else if (a === "lg-resend") { const w = Math.ceil((U.auth.sentAt + RESEND_SEC * 1e3 - Date.now()) / 1e3); if (w > 0) { U.authErr = w + "초 뒤에 다시 받을 수 있어요."; } else { sendCode(U.auth.email); return; } }''')
rep('''  else if (a === "lg-usecode") { const i = $("lg-code"); if (i) i.value = U.auth.code; return; }
''', '')
m = re.search(r'  else if \(a === "lg-verify"\) \{ const A = U\.auth, c = .*?\n    else \{ localStorage\.setItem\(AKEY.*?\} \}\n', html, flags=re.S)
assert m, "lg-verify 못 찾음"
html = html[:m.start()] + '''  else if (a === "lg-verify") { const c = ($("lg-code").value || "").trim();
    if (!/^\\d{6}$/.test(c)) U.authErr = "6자리 숫자 코드를 넣어 주세요.";
    else if (!U.busy) { U.busy = true; U.authErr = ""; render();
      srv().withSuccessHandler(r => { U.busy = false;
        if (r.ok) { setTok(r.token); U.me = { token: r.token, email: r.email, role: r.role }; U.auth = null; afterLogin(r); toast(r.email + " 로그인 · " + (isStaff() ? "위원" : "빌리는 사람") + " 화면"); }
        else U.authErr = r.error || "확인하지 못했어요."; render(); })
      .withFailureHandler(e => { U.busy = false; U.authErr = "확인 실패(연결): " + e.message; render(); }).verifyCode(U.auth.email, c); return; } }
  else if (a === "pw-open") { U.pwOpen = true; U.pwErr = ""; render(); const i = $("st-pw"); if (i) i.focus(); return; }
  else if (a === "staff-login") { const p = ($("st-pw") || {}).value || ""; if (!p) { U.pwErr = "비밀번호를 넣어 주세요."; }
    else if (!U.busy) { U.busy = true; render();
      srv().withSuccessHandler(r => { U.busy = false; if (r.ok) { U.me.role = "staff"; if (r.cfg) CFG = r.cfg; U.pwOpen = false; U.pwErr = ""; U.tab = "board"; toast("위원 모드로 바꿨어요."); } else if (r.relogin) { doLogout(true); return; } else U.pwErr = r.error || "실패"; render(); })
      .withFailureHandler(e => { U.busy = false; U.pwErr = "연결 실패: " + e.message; render(); }).staffLogin(U.me.token, p); return; } }
''' + html[m.end():]
rep('''  else if (a === "logout") { localStorage.removeItem(AKEY); Object.assign(U, { auth: null, authErr: "", authEmail: "", cart: {}, form: {}, viol: [], dups: [], editId: null, sel: null, chat: [], chatOpen: false, modal: null }); toast("로그아웃했습니다."); }''',
'''  else if (a === "logout") { doLogout(false); toast("로그아웃했습니다."); return; }''')
rep('''  else if (a === "t") { S.now += +b.dataset.h * 36e5; const pm = promoteWaitlist(); save(); if (pm) toast("시연 시각을 옮겼습니다" + pm); }
  else if (a === "reset") { localStorage.removeItem(KEY); seed(); Object.assign(U, { filter: "all", cart: {}, form: {}, viol: [], sel: null, chat: [], modal: null, editId: null, dups: [], wantWait: false }); toast("가상 데이터를 처음 상태로 되돌렸습니다."); }''',
'''  else if (a === "t") { if (!isStaff()) return; S.now += +b.dataset.h * 36e5; const pm = promoteWaitlist(); save(); toast("시연 시각을 옮겼어요(모든 기기에 적용)" + (pm || "")); }
  else if (a === "t0") { if (!isStaff()) return; S.offset = 0; const pm = promoteWaitlist(); save(); toast("실제 시각으로 돌아왔어요" + (pm || "")); }
  else if (a === "reset") { if (!isStaff()) return;
    if (!U.confirmReset) { U.confirmReset = true; clearTimeout(U.crT); U.crT = setTimeout(() => { U.confirmReset = false; render(); }, 6000); toast("한 번 더 누르면 장부 전체가 가상 데이터로 바뀝니다(되돌릴 수 없음)."); }
    else { clearTimeout(U.crT); U.confirmReset = false; seed(); Object.assign(U, { filter: "all", cart: {}, form: {}, viol: [], sel: null, chat: [], modal: null, editId: null, dups: [], wantWait: false }); toast("장부를 가상 데이터로 초기화했어요."); } }''')
# Enter 키: 위원 비밀번호 입력
rep('''  if (e.key === "Enter" && (e.target.id === "lg-email" || e.target.id === "lg-code")) {''',
    '''  if (e.key === "Enter" && e.target.id === "st-pw") { e.preventDefault(); const k = document.querySelector('[data-act="staff-login"]'); if (k) k.click(); return; }
  if (e.key === "Enter" && (e.target.id === "lg-email" || e.target.id === "lg-code")) {''')

# 7) 장부 탭: 스프레드시트 링크
rep("'<h2><span>장부</span> · 구글 스프레드시트 역할</h2><p class=\"desc\">모든 화면이 이 장부 한 곳을 읽고 씁니다.",
    "'<h2><span>장부</span> · 구글 스프레드시트' + (CFG.sheetUrl ? '<a class=\"sheetlink\" href=\"' + CFG.sheetUrl + '\" target=\"_blank\" rel=\"noopener\">시트 열기 ↗</a>' : '') + '</h2><p class=\"desc\">모든 화면이 이 장부 한 곳을 읽고 씁니다. 같은 내용이 운영자 구글 스프레드시트(대여장부·물품·문의 시트)에도 저장됩니다.")

# 8) 시작
rep("\nload(); render();\n", "\nboot();\n")

rep("<title>빌림톡 프로토타입 (가상 데이터)</title>", "<title>빌림톡 · 서울시립대학교 물품 대여 서비스</title>")
# 9) 사이드바 '가상 데이터 시연' 배지 → 안내
rep('<span class="fake">가상 데이터 시연</span>', '<span class="fake">시범 운영</span>')

os.makedirs(OUT_DIR, exist_ok=True); os.makedirs(VAULT_DIR, exist_ok=True)
open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(html)
for f in ["index.html", "Code.gs"]:
    shutil.copy(os.path.join(OUT_DIR, f), os.path.join(VAULT_DIR, f))
print("written:", os.path.join(VAULT_DIR, "index.html"), len(html), "bytes")
left = [k for k in ["localStorage.getItem(KEY)", "lg-usecode", "시연용 메일함", "A.code"] if k in html]
print("남은 시연 흔적:", left or "없음")
