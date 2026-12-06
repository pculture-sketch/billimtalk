# -*- coding: utf-8 -*-
"""배포판 index.html에 가짜 google.script.run(서버 흉내)을 끼워 넣은 시험 페이지(_deploy_test.html)를 만든다. 산출물 아님.
- 가짜 서버 장부·계정·로그인은 브라우저 localStorage(__mockdb_v2)에 남아 새로고침해도 유지됨
- 인증 코드는 항상 123456, 미리 만든 계정: tester@uos.ac.kr / test1234, 위원 비밀번호 1234
(build_fb.py가 build_deploy·patch_fb5 다음에 부름)"""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = r"C:\Users\박문화\report_work\billimtalk"
VAULT = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트"
html = open(os.path.join(HERE, "deploy", "index.html"), encoding="utf-8").read()
gs = open(os.path.join(HERE, "deploy", "Code.gs"), encoding="utf-8").read()
SEC = gs[gs.index("/* @@SEC_START"):gs.index("/* @@SEC_END */")]   # 서버와 같은 가리기·합치기 코드
AI = gs[gs.index("/* @@AI_START"):gs.index("/* @@AI_END */")]   # 서버와 같은 AI 지시문(키는 파일에 없음: 브라우저 localStorage __gkey에 시험할 때만 넣음)
MOCK = r"""<script>
/* ---- 서버 흉내(시험용) ---- */
(function(){
  const K = "__mockdb_v2", DOM = "uos.ac.kr";
  let DB; try { DB = JSON.parse(localStorage.getItem(K)); } catch (e) {}
  if (!DB) DB = { state: null, ver: 0, sess: {}, users: { "tester@uos.ac.kr": { pw: "test1234", name: "테스터", org: "도시공학과 학생회", phone: "010-0000-1234" } }, codes: {}, tickets: {}, fails: {} };
  const keep = () => { try { localStorage.setItem(K, JSON.stringify(DB)); } catch (e) {} };
  const cfg = role => ({ mailDomain: DOM, loginDays: 30, sheetUrl: role === "staff" ? "https://docs.google.com/spreadsheets/d/MOCK" : undefined });
  const prof = e => { const u = DB.users[e]; return u ? { name: u.name, org: u.org, phone: u.phone } : null; };
  __SEC__
  __AI__
  const gem = async (prompt, schema) => { const key = localStorage.getItem("__gkey"); if (!key) throw new Error("no key"); let r; for (const w of [0, 2000, 4000]) { if (w) await new Promise(z => setTimeout(z, w)); r = await fetch("https://generativelanguage.googleapis.com/v1beta/models/" + AI_MODEL + ":generateContent", { method: "POST", headers: { "Content-Type": "application/json", "x-goog-api-key": key }, body: aiBody_(prompt, schema) }); if (r.status !== 429 && r.status < 500) break; } if (!r.ok) throw new Error("AI " + r.status); const j = await r.json(); return JSON.parse(j.candidates[0].content.parts[0].text); };
  const names = () => { try { return (JSON.parse(DB.state).items || []).map(i => i.name); } catch (e) { return []; } };
  const login = (email, days) => { const tok = "tok-" + Math.random().toString(36).slice(2); DB.sess[tok] = { email, role: "student", exp: Date.now() + (days || 30) * 864e5 }; keep(); return { ok: true, token: tok, email, role: "student", profile: prof(email), state: viewFor_(DB.state, { email, role: "student" }), ver: DB.ver, cfg: cfg("student") }; };
  const sess = t => { const s = DB.sess[t]; if (s && s.exp < Date.now()) { delete DB.sess[t]; keep(); return null; } return s || null; };
  const api = {
    getBoot(tok){ const s = sess(tok); const me = s ? {email:s.email, role:s.role} : null; const r = {cfg: cfg(me && me.role), me}; if (me) { r.state = viewFor_(DB.state, s); r.ver = DB.ver; r.profile = prof(s.email); } return r; },
    requestCode(email, purpose){ email = String(email).toLowerCase(); if (!email.endsWith("@" + DOM)) return {ok:false, error:"@" + DOM + " 학교 메일만 쓸 수 있어요."};
      if (purpose === "signup" && DB.users[email]) return {ok:false, exists:true, error:"이미 가입한 메일이에요. 로그인하거나 [비밀번호 찾기]를 눌러 주세요."};
      if (purpose === "reset" && !DB.users[email]) return {ok:false, error:"가입하지 않은 메일이에요. 먼저 회원가입해 주세요."};
      DB.codes[email] = {code:"123456", purpose, tries:0}; keep(); console.log("[MOCK] 코드 발송", email, purpose, "123456"); return {ok:true}; },
    verifyCode(email, code, purpose){ const c = DB.codes[email]; if (!c) return {ok:false, error:"코드가 만료됐거나 없어요. [코드 다시 받기]를 눌러 주세요."};
      if (c.purpose !== purpose) return {ok:false, error:"다른 용도로 받은 코드예요. 코드를 다시 받아 주세요."};
      if (c.code !== code) { c.tries++; if (c.tries >= 5) { delete DB.codes[email]; keep(); return {ok:false, error:"5번 틀려서 코드를 지웠어요. [코드 다시 받기]를 눌러 주세요."}; } keep(); return {ok:false, error:"코드가 맞지 않아요. 남은 기회 " + (5 - c.tries) + "번."}; }
      delete DB.codes[email]; const t = "tk-" + Math.random().toString(36).slice(2); DB.tickets[email] = {t, purpose}; keep(); return {ok:true, ticket:t}; },
    register(email, ticket, pw, p){ const k = DB.tickets[email]; if (!k || k.t !== ticket || k.purpose !== "signup") return {ok:false, error:"인증이 만료됐어요(15분). 처음부터 다시 가입해 주세요."};
      if (!pw || pw.length < 8) return {ok:false, error:"비밀번호는 8자 이상으로 정해 주세요."}; if (!p || !p.name || !p.phone) return {ok:false, error:"이름과 연락처를 적어 주세요."}; if (p.agree !== true) return {ok:false, error:"개인정보 수집·이용에 동의해 주세요."};
      if (DB.users[email]) return {ok:false, error:"이미 가입한 메일이에요. 로그인해 주세요."};
      DB.users[email] = {pw, name:p.name.trim(), org:(p.org||"").trim(), phone:p.phone.trim()}; delete DB.tickets[email]; return login(email); },
    resetPassword(email, ticket, pw){ const k = DB.tickets[email]; if (!k || k.t !== ticket || k.purpose !== "reset") return {ok:false, error:"인증이 만료됐어요(15분). 처음부터 다시 해 주세요."};
      if (!pw || pw.length < 8) return {ok:false, error:"비밀번호는 8자 이상으로 정해 주세요."};
      DB.users[email].pw = pw; Object.keys(DB.sess).forEach(t => { if (DB.sess[t].email === email) delete DB.sess[t]; }); delete DB.tickets[email]; delete DB.fails[email]; return login(email); },
    loginPw(email, pw, keepLogin){ email = String(email).toLowerCase(); const n = DB.fails[email] || 0;
      if (n >= 5) return {ok:false, error:"비밀번호를 5번 틀려 10분 동안 잠겼어요. [비밀번호 찾기]로 바꿀 수 있어요."};
      const u = DB.users[email]; if (!u || u.pw !== pw) { DB.fails[email] = n + 1; keep(); return {ok:false, error:(u ? "비밀번호가 맞지 않아요." : "가입하지 않은 메일이거나 비밀번호가 맞지 않아요.") + " 남은 기회 " + (4 - n) + "번."}; }
      delete DB.fails[email]; return login(email, keepLogin ? 30 : 1); },
    staffLogin(tok, pw){ const s = sess(tok); if (!s) return {ok:false, relogin:true}; if (pw !== "1234") return {ok:false, error:"위원 비밀번호가 맞지 않아요."}; s.role = "staff"; keep(); return {ok:true, role:"staff", cfg:cfg("staff"), state:DB.state, ver:DB.ver}; },
    getState(tok, ver){ if (!sess(tok)) return {ok:false, relogin:true}; return ver === DB.ver ? {ok:true, ver:DB.ver} : {ok:true, ver:DB.ver, state:viewFor_(DB.state, sess(tok))}; },
    saveState(tok, json, ver){ const s = sess(tok); if (!s) return {ok:false, relogin:true}; if (DB.state && ver !== DB.ver) return {ok:false, conflict:true, state:viewFor_(DB.state, s), ver:DB.ver}; let dropped = 0; if (s.role !== "staff" && DB.state) { const mg = mergeStudent_(DB.state, json, s.email); json = mg.json; dropped = mg.dropped; } DB.state = json; DB.ver++; keep(); return dropped ? {ok:true, ver:DB.ver, fixed:true, state:viewFor_(json, s)} : {ok:true, ver:DB.ver}; },
    uploadPhoto(tok, dataUrl, name){ const s = sess(tok); if (!s) return {ok:false, relogin:true}; if (s.role !== "staff") return {ok:false, error:"위원만 사진을 올릴 수 있어요."}; return {ok:true, url:dataUrl}; },
    async aiChat(tok, q, nowMs){ const s = sess(tok); if (!s) return {ok:false, relogin:true}; try { const n = names(); return {ok:true, data: aiCleanChat_(await gem(aiChatPrompt_(q, aiCtx_(nowMs, n)), AI_CHAT_SCHEMA), n)}; } catch (e) { return {ok:false, error:e.message}; } },
    async aiParseDM(tok, text, nowMs){ const s = sess(tok); if (!s) return {ok:false, relogin:true}; if (s.role !== "staff") return {ok:false, error:"위원만"}; try { const n = names(); return {ok:true, data: aiCleanDM_(await gem(aiDMPrompt_(text, aiCtx_(nowMs, n)), AI_DM_SCHEMA), n)}; } catch (e) { return {ok:false, error:e.message}; } },
    logout(tok){ delete DB.sess[tok]; keep(); return {ok:true}; }
  };
  function runner(){ let ok = ()=>{}, fail = e => console.error("[MOCK fail]", e); const r = {}; r.withSuccessHandler = f => { ok = f; return r; }; r.withFailureHandler = f => { fail = f; return r; };
    Object.keys(api).forEach(k => { r[k] = (...a) => { setTimeout(async () => { try { ok(await api[k](...a)); } catch (e) { fail(e); } }, 30); }; }); return r; }
  window.google = { script: { get run(){ return runner(); } } };
  window.__DB = DB; window.__mockReset = () => { localStorage.removeItem(K); location.reload(); };
})();
</script>"""
html = html.replace("<body>", "<body>" + MOCK.replace("__SEC__", SEC).replace("__AI__", AI), 1)
open(os.path.join(VAULT, "_deploy_test.html"), "w", encoding="utf-8").write(html)
print("ok")
