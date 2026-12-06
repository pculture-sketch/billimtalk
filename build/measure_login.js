(async () => {
  const sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s);
  if (me()) { doLogout(false); await sl(200); }
  const states = [["login", null], ["signup", null], ["signup", "code"], ["signup", "set"], ["reset", null], ["reset", "set"]];
  const out = ["viewport " + innerWidth];
  for (const [m, step] of states) {
    U.lmode = m; U.authErr = ""; U.auth = step ? { email: "hong.gasang@uos.ac.kr", purpose: m, step, ticket: "x", sentAt: Date.now() } : null; render(); await sl(80);
    const els = [...document.querySelectorAll(".login p, .login li, .login label, .login h2, .login h3, .login .note, .login button, .login .acsteps span, .consent td, .consent th")];
    const wraps = els.filter(e => { const cs = getComputedStyle(e); if (cs.display === "none" || !e.textContent.trim()) return false; const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.5; const r = e.getClientRects(); const lines = Math.round(e.getBoundingClientRect().height / lh); return [...e.children].every(c => c.tagName !== "INPUT" && c.tagName !== "TEXTAREA") && lines >= 2; })
      .map(e => "  [" + Math.round(e.getBoundingClientRect().height / (parseFloat(getComputedStyle(e).lineHeight) || 20)) + "줄, 폭 " + Math.round(e.getBoundingClientRect().width) + "] " + e.textContent.trim().replace(/\s+/g, " ").slice(0, 70));
    out.push(m + "/" + (step || "-") + ": " + wraps.length + "개"); out.push(...wraps);
  }
  U.lmode = "login"; U.auth = null; render();
  return out.join("\n");
})()
