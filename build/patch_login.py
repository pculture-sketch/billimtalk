# -*- coding: utf-8 -*-
"""빌림톡 프로토타입: 학교 메일 인증 로그인(시연용 발송) + 위원/빌리는 사람 권한 패치."""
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
rep(".clock button:hover{background:rgba(255,255,255,.28)}",
    """.clock button:hover{background:rgba(255,255,255,.28)}
.clock .me{background:rgba(255,255,255,.14);border-radius:12px;padding:2px 10px;margin-left:8px}
.login{max-width:980px;margin:24px auto;display:grid;grid-template-columns:minmax(0,1.2fr) minmax(280px,1fr);gap:16px;align-items:start}
.login .card .body{padding:18px 20px}
.login h2{margin:0 0 4px}
.err{color:#A3232A;background:#FFF2F2;border:1px solid #EDB0B3;border-radius:3px;padding:8px 10px;font-size:13px;margin-bottom:10px}
.mail{border:1px dashed #A9CBEA;background:#FAFCFF;border-radius:4px;padding:12px 14px;font-size:13px}
.mail .hd{color:var(--sub);font-size:12px;margin-bottom:8px;line-height:1.6}
.mail .code{font-size:26px;letter-spacing:6px;font-weight:700;color:var(--navy);margin:6px 0}
.inline{display:flex;gap:8px;align-items:center}.inline input{flex:1;border:1px solid #c8c8c8;border-radius:3px;padding:9px 10px;font-size:15px}
@media(max-width:980px){.login{grid-template-columns:1fr}}""")

# --- 규칙 기본값: 메일 도메인·위원 명단·로그인 유지
rep("""    orgs: ["한빛 봉사동아리", "총학생회 문화국", "경영학부 학생회", "사진동아리 셔터", "풍물패 얼쑤", "도시공학과 학생회"] };""",
    """    orgs: ["한빛 봉사동아리", "총학생회 문화국", "경영학부 학생회", "사진동아리 셔터", "풍물패 얼쑤", "도시공학과 학생회"],
    mailDomain: "uos.ac.kr", staff: ["bokji.staff@uos.ac.kr"], loginDays: 30 };""")
rep("S = s; if (!S.items) S.items = defaultItems();", "S = s; S.rules = Object.assign(defaultRules(), S.rules); if (!S.items) S.items = defaultItems();")

# --- 시드 대여에 신청자 메일(가상)
rep("""  S.loans.forEach(l => { l.deadline = deadlineFor(l.created, l.pickup); });""",
    """  const EM = ["kim.gasang", "lee.gasang", "park.gasang", "choi.gasang", "jung.gasang", "han.gasang", "park.gasang"];
  S.loans.forEach((l, k) => { l.deadline = deadlineFor(l.created, l.pickup); l.email = EM[k] + "@uos.ac.kr"; });""")

# --- 대여 기록에 메일
rep("""  const l = { id, org: a.org, name: a.name, phone: a.phone, items""", """  const l = { id, email: a.email || "", org: a.org, name: a.name, phone: a.phone, items""")
rep("""((ph && normPhone(l.phone) === ph) || (org && l.org.replace(/\\s/g, "") === org))""",
    """((ph && normPhone(l.phone) === ph) || (org && l.org.replace(/\\s/g, "") === org) || (a.email && l.email === a.email))""")
rep("""  const req = { name: (f.name || "").trim(), org""", """  const req = { email: me().email, name: (f.name || "").trim(), org""")
rep("""    Object.assign(ed, { name: req.name, org""", """    Object.assign(ed, { email: ed.email || req.email, name: req.name, org""")

# --- 로그인(학교 메일 인증) 핵심
rep("/* ===== 화면 ===== */", """/* ===== 로그인: 학교 메일 인증 =====
   실제 서비스: sendCode()가 서버(예: Google Apps Script MailApp)에 메일 발송을 맡기고, 코드 비교도 서버에서 한다.
   시연판: 서버가 없어 코드를 화면의 '시연용 메일함'에 보여 준다. 비밀번호는 받지 않는다. */
const AKEY = "billimtalk-proto-auth", CODE_MIN = 10, MAX_TRY = 5, RESEND_SEC = 30;
function me() { try { const a = JSON.parse(localStorage.getItem(AKEY)); if (a && a.email && Date.now() - a.at < S.rules.loginDays * 864e5 && a.email.endsWith("@" + S.rules.mailDomain)) return a; } catch (e) {} return null; }
const isStaff = () => { const a = me(); return !!a && S.rules.staff.includes(a.email); };
const STAFF_TABS = ["board", "items", "ledger", "rules"];
function newCode() { const b = new Uint32Array(1); crypto.getRandomValues(b); return String(100000 + b[0] % 900000); }
function sendCode(email) {   // ← 실제 발송으로 바꿀 자리
  U.auth = { email, code: newCode(), sentAt: Date.now(), tries: 0 }; U.authErr = "";
}
function emailOk(e) { return /^[a-z0-9._%+-]+@[a-z0-9.-]+$/.test(e) && e.endsWith("@" + S.rules.mailDomain); }
function renderLogin() {
  const A = U.auth, D = S.rules.mailDomain, left = A ? Math.max(0, Math.ceil((A.sentAt + CODE_MIN * 6e4 - Date.now()) / 6e4)) : 0;
  const quick = [["위원", S.rules.staff[0] || "staff@" + D], ["학생 · 박가상", "park.gasang@" + D], ["새 학생", "new.student@" + D], ["학교 밖 메일", "someone@gmail.com"]];
  let h = '<div class="login"><div><div class="card"><div class="body"><h2>빌림톡 로그인</h2><p class="desc" style="margin:0 0 14px">서울시립대학교 메일(<b>@' + esc(D) + '</b>)로 인증한 사람만 들어올 수 있어요. 비밀번호는 받지 않고, 메일로 받은 6자리 코드로 확인합니다.</p>' + (U.authErr ? '<div class="err">' + esc(U.authErr) + "</div>" : "");
  if (!A) h += '<label class="f">학교 메일</label><div class="inline"><input id="lg-email" placeholder="아이디@' + esc(D) + '" value="' + esc(U.authEmail || "") + '" autocomplete="off"><button class="btn big" data-act="lg-send">인증 코드 받기</button></div>' +
    '<div class="note" style="margin-top:12px">시연용 빠른 입력: ' + quick.map(([l, e]) => '<button class="btn sm gray" data-act="lg-fill" data-e="' + esc(e) + '">' + l + "</button>").join(" ") + "</div>";
  else h += '<p style="margin:0 0 10px"><b>' + esc(A.email) + "</b>로 6자리 코드를 보냈어요. " + CODE_MIN + "분 안에 넣어 주세요" + (left ? " (남은 시간 약 " + left + "분)" : "") + ".</p>" +
    '<div class="inline"><input id="lg-code" inputmode="numeric" maxlength="6" placeholder="6자리 코드" autocomplete="one-time-code"><button class="btn big" data-act="lg-verify">확인</button></div>' +
    '<div class="acts" style="margin-top:12px"><button class="btn sm gray" data-act="lg-resend">코드 다시 받기</button><button class="btn sm gray" data-act="lg-back">메일 다시 입력</button></div>';
  h += '</div></div><div class="card"><h3>들어온 뒤 보이는 화면</h3><div class="body"><ul class="rules"><li><b>위원</b>(위원 메일 명단에 있는 메일): 현황판 · 물품 관리 · 장부 · 규칙 설정 + 빌리는 사람 화면</li><li><b>빌리는 사람</b>: 물품 고르기·신청 · 내 대여(내 메일로 신청한 건만)</li><li>로그인은 이 브라우저에서 ' + S.rules.loginDays + "일 동안 유지됩니다.</li></ul></div></div></div>" +
    '<div><div class="card"><h3>시연용 메일함<span class="right">실제로는 이 내용이 메일로 갑니다</span></h3><div class="body">' +
    (A ? '<div class="mail"><div class="hd">보낸 사람: 빌림톡 &lt;no-reply&gt;<br>받는 사람: ' + esc(A.email) + "<br>제목: [빌림톡] 로그인 인증 코드</div>빌림톡 로그인 인증 코드입니다.<div class=\\"code\\">" + A.code + "</div>" + CODE_MIN + '분 안에 입력해 주세요. 요청하지 않았다면 이 메일을 무시하세요.<div style="margin-top:10px"><button class="btn sm" data-act="lg-usecode">코드 넣기(시연)</button></div></div>' : '<div class="note">코드를 받으면 여기에 메일이 보입니다.</div>') +
    '</div></div><div class="card"><h3>보안 점검</h3><div class="body"><ul class="rules"><li>저장하는 것: 학교 메일 주소, 인증 시각. 비밀번호는 받지 않음</li><li>코드는 ' + CODE_MIN + "분 뒤 만료, " + MAX_TRY + "번 틀리면 다시 받아야 함, 다시 받기는 " + RESEND_SEC + "초 뒤부터</li><li>학교 메일 도메인이 아니면 코드를 보내지 않음</li><li>시연판 한계: 서버가 없어 코드가 화면에 보이고, 로그인 기록이 브라우저에만 있음 → 실제 서비스는 서버에서 코드 발송·확인</li></ul></div></div></div></div>";
  return h;
}

/* ===== 화면 ===== */""")

# --- 상단: 로그인 정보·로그아웃, 역할별 탭
rep("""'<button data-act="t" data-h="1">+1시간</button><button data-act="t" data-h="24">+1일</button><button data-act="reset">처음으로</button>';
  const tabs = [""",
    """'<button data-act="t" data-h="1">+1시간</button><button data-act="t" data-h="24">+1일</button><button data-act="reset">처음으로</button>' +
    (me() ? '<span class="me">' + esc(me().email) + (isStaff() ? " · 위원" : " · 빌리는 사람") + '</span><button data-act="logout">로그아웃</button>' : "");
  if (!me()) { $("nav").innerHTML = '<span class="grp">학교 메일 인증 후 이용할 수 있어요</span>'; return; }
  const tabs = !isStaff() ? [["g", "빌리는 사람"], ["apply", "물품 고르기·신청"], ["mine", "내 대여"]] : [""")
rep("""function render() {
  renderTop();""",
    """function render() {
  renderTop();
  if (!me()) { $("main").innerHTML = renderLogin(); $("chatbox").innerHTML = ""; $("modal").innerHTML = ""; const i = $("lg-code") || $("lg-email"); if (i && !U.modal) i.focus(); return; }
  if (!isStaff() && STAFF_TABS.includes(U.tab)) U.tab = "apply";""")

# --- 신청서: 로그인 메일 표시
rep("""'<label class="f">이름<input id="f-name" """,
    """'<div class="note" style="margin-bottom:10px">신청 메일: <b>' + esc(me().email) + '</b> (로그인한 학교 메일 · 내 대여에서 이 메일로 확인)</div><label class="f">이름<input id="f-name" """)

# --- 내 대여: 빌리는 사람은 자기 메일 건만
rep("""  const list = S.loans.slice().sort((a, b) => b.created - a.created);
  const l = S.loans.find(x => x.id === U.sel) || list[0];
  let h = '<h2><span>내 대여</span> · 빌리는 사람 화면</h2><p class="desc">로그인이 없으므로 신청할 때 받은 이 화면의 주소가 확인증입니다. 시연에서는 아래에서 신청 번호를 골라 봅니다.</p>' +
    '<label class="f" style="max-width:420px">신청 번호(시연용 선택)<select id="sel">'""",
    """  const staff = isStaff(), mail = me().email;
  const list = S.loans.filter(x => staff || x.email === mail).sort((a, b) => b.created - a.created);
  const l = list.find(x => x.id === U.sel) || list[0];
  let h = '<h2><span>내 대여</span> · 빌리는 사람 화면</h2><p class="desc">' + (staff ? "위원은 모든 신청을 골라 볼 수 있습니다(빌리는 사람에게는 자기 메일로 신청한 건만 보임)." : "<b>" + esc(mail) + "</b>로 신청한 건만 보입니다.") + '</p>' +
    '<label class="f" style="max-width:420px">' + (staff ? "신청 번호(위원 · 전체)" : "내 신청") + '<select id="sel">'""")
rep("""(S.inquiries.length ? S.inquiries.map(q =>""", """(S.inquiries.filter(q => staff || q.email === mail).length ? S.inquiries.filter(q => staff || q.email === mail).map(q =>""")
rep("""S.inquiries.push({ id, q, askedAt: S.now,""", """S.inquiries.push({ id, email: (me() || {}).email || "", q, askedAt: S.now,""")

# --- 장부: 메일 열
rep("""<th>단체명</th><th>연락처</th><th>물품·개수</th>""", """<th>단체명</th><th>연락처</th><th>학교 메일</th><th>물품·개수</th>""")
rep("""esc(l.org) + "</td><td>" + esc(l.phone) + "</td><td>" + esc(itemsText(l))""", """esc(l.org) + "</td><td>" + esc(l.phone) + "</td><td>" + esc(l.email || "") + "</td><td>" + esc(itemsText(l))""")

# --- 규칙 설정: 로그인 규칙
rep("""'<label class="f">승인 단체 명단(한 줄에 하나)<textarea id="r-orgs" rows="6">' + esc(R.orgs.join("\\n")) + '</textarea></label><button class="btn" data-act="save-rules">""",
    """'<label class="f">승인 단체 명단(한 줄에 하나)<textarea id="r-orgs" rows="6">' + esc(R.orgs.join("\\n")) + '</textarea></label>' +
    '<div class="row2"><label class="f">로그인 허용 메일 도메인(학교 확인 필요)<input id="r-dom" value="' + esc(R.mailDomain) + '"></label><label class="f">로그인 유지(일)<input type="number" min="1" max="180" id="r-days" value="' + R.loginDays + '"></label></div>' +
    '<label class="f">위원 메일 명단(한 줄에 하나 · 이 메일만 위원 화면)<textarea id="r-staff" rows="3">' + esc(R.staff.join("\\n")) + '</textarea></label><button class="btn" data-act="save-rules">""")
rep("""R.orgs = $("r-orgs").value.split("\\n").map(s => s.trim()).filter(Boolean); save();""",
    """R.orgs = $("r-orgs").value.split("\\n").map(s => s.trim()).filter(Boolean);
    const dom = $("r-dom").value.trim().toLowerCase().replace(/^@/, ""), st = $("r-staff").value.split("\\n").map(s => s.trim().toLowerCase()).filter(Boolean);
    if (!dom || !st.length) { toast("메일 도메인과 위원 메일을 한 개 이상 적어 주세요."); return; }
    if (!st.includes(me().email)) { toast("지금 로그인한 메일(" + me().email + ")이 위원 명단에서 빠지면 위원 화면을 잃습니다. 명단에 남겨 주세요."); return; }
    R.mailDomain = dom; R.staff = st; R.loginDays = Math.max(1, +$("r-days").value || 30); save();""")
rep("<li>받을 시간에 안 온 건을 몇 시간 뒤 취소할지</li></ul>",
    "<li>받을 시간에 안 온 건을 몇 시간 뒤 취소할지</li><li>학생 메일 도메인·형식, 학교 메일 발송 방법(서버)</li><li>위원 메일 명단 관리자(인수인계)</li></ul>")

# --- 이벤트: 로그인
rep("""  if (a === "tab") {""",
    """  if (a === "lg-fill") { U.authEmail = b.dataset.e; U.authErr = ""; }
  else if (a === "lg-send") { const e = ($("lg-email").value || "").trim().toLowerCase(); U.authEmail = e;
    if (!emailOk(e)) U.authErr = "@" + S.rules.mailDomain + " 학교 메일만 인증할 수 있어요."; else { sendCode(e); toast(e + "로 인증 코드를 보냈습니다(시연: 오른쪽 메일함)."); } }
  else if (a === "lg-resend") { const w = Math.ceil((U.auth.sentAt + RESEND_SEC * 1e3 - Date.now()) / 1e3); if (w > 0) { U.authErr = w + "초 뒤에 다시 받을 수 있어요."; } else { sendCode(U.auth.email); toast("새 코드를 보냈습니다. 앞의 코드는 더 이상 쓸 수 없어요."); } }
  else if (a === "lg-back") { U.auth = null; U.authErr = ""; }
  else if (a === "lg-usecode") { const i = $("lg-code"); if (i) i.value = U.auth.code; return; }
  else if (a === "lg-verify") { const A = U.auth, c = ($("lg-code").value || "").trim();
    if (!A.code || Date.now() - A.sentAt > CODE_MIN * 6e4) { A.code = ""; U.authErr = "코드가 만료됐어요. [코드 다시 받기]를 눌러 주세요."; }
    else if (c !== A.code) { A.tries++; if (A.tries >= MAX_TRY) { A.code = ""; U.authErr = MAX_TRY + "번 틀려서 코드를 지웠어요. [코드 다시 받기]를 눌러 주세요."; } else U.authErr = "코드가 맞지 않아요. 남은 기회 " + (MAX_TRY - A.tries) + "번."; }
    else { localStorage.setItem(AKEY, JSON.stringify({ email: A.email, at: Date.now() })); U.auth = null; U.authErr = ""; U.tab = isStaff() ? "board" : "apply"; U.sel = null; toast(A.email + " 로그인 · " + (isStaff() ? "위원" : "빌리는 사람") + " 화면"); } }
  else if (a === "logout") { localStorage.removeItem(AKEY); Object.assign(U, { auth: null, authErr: "", authEmail: "", cart: {}, form: {}, viol: [], dups: [], editId: null, sel: null, chat: [], chatOpen: false, modal: null }); toast("로그아웃했습니다."); }
  else if (a === "tab") {""")
rep("""document.addEventListener("keydown", e => { if (e.target.id === "isearch" && e.key === "Enter") e.preventDefault(); });""",
    """document.addEventListener("keydown", e => { if (e.target.id === "isearch" && e.key === "Enter") e.preventDefault();
  if (e.key === "Enter" && (e.target.id === "lg-email" || e.target.id === "lg-code")) { e.preventDefault(); const k = document.querySelector('[data-act="' + (e.target.id === "lg-email" ? "lg-send" : "lg-verify") + '"]'); if (k) k.click(); } });""")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("OK", n0, "->", len(s))
