(async () => {
  const out = window.__out = [], sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s);
  const ok = (n, c, i) => out.push((c ? "OK  " : "FAIL") + " " + n + (i ? " · " + i : ""));
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; q('[data-act="ac-login"]').click(); await sl(500); }
    ok("로그인됨(표는 이 탭 sessionStorage에만)", !!me() && !!sessionStorage.getItem(AKEY) && !localStorage.getItem(AKEY));
    // 서버 응답을 1.5초 늦추는 흉내(실제 Apps Script 지연)
    var real; real = Object.getOwnPropertyDescriptor(window.google.script, "run").get;
    Object.defineProperty(window.google.script, "run", { configurable: true, get() { const r = real(); const w = {}; let okf = () => {}, ff = () => {};
      const px = new Proxy(w, { get(t, k) { if (k in t) return t[k]; return (...a) => setTimeout(() => r.withSuccessHandler(okf).withFailureHandler(ff)[k](...a), 1500); } });
      w.withSuccessHandler = f => { okf = f; return px; }; w.withFailureHandler = f => { ff = f; return px; };
      return px; } });
    // 1) 같은 탭에서 새로고침
    U.me = null; boot(); await sl(200);
    ok("확인 중에는 로그인 창이 없음", !q("#ac-email") && q("main").textContent.includes("저장된 로그인을 확인하는 중"));
    await sl(2000);
    ok("확인이 끝나면 저장된 계정으로 들어감", !!me() && me().email === "tester@uos.ac.kr" && !q("#ac-email"));
    // 2) 새로 열기(탭을 닫았다 다시 연 것) + 예전 판이 남긴 30일 로그인 표가 있는 경우
    const old = sessionStorage.getItem(AKEY); sessionStorage.removeItem(AKEY); localStorage.setItem(AKEY, old); MEMTOK = ""; U.me = null; boot(); await sl(200);
    ok("예전 판 자동 로그인 표는 지움", !localStorage.getItem(AKEY));
    ok("저장된 로그인이 없으면 바로 로그인 창", !!q("#ac-email") && !q("main").textContent.includes("확인하는 중"));
    await sl(2000);
    ok("기다려도 저절로 들어가지 않음", !me() && !!q("#ac-email"));
  } catch (e) { out.push("ERROR " + e.message); }
  try { Object.defineProperty(window.google.script, "run", { configurable: true, get: real }); } catch (e) {}
  return out.join("\n");
})()
