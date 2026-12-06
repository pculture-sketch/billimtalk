(async () => {
  const out = window.__out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(150); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const cards = () => [...document.querySelectorAll("main .card > h3")].map(h => h.textContent.replace(/\s*\d+.*$/, "").trim());
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    await click('[data-act="reset"]'); await click('[data-act="reset"]'); await sl(300); Object.assign(U, { tab: "board", filter: "all", chat: [] }); render();
    ok("브라우저 제목", document.title === "빌림톡 · 서울시립대학교 물품 대여 서비스", document.title);
    const kp = [...document.querySelectorAll(".kpi")];
    ok("구분 4개(문의 없음)", kp.length === 4 && !kp.some(k => k.textContent.includes("문의")), kp.map(k => k.textContent).join(" | "));
    ok("'오늘' 없음", !kp.some(k => k.textContent.includes("오늘")) && kp[1].textContent.includes("수령할 건") && kp[2].textContent.includes("반납할 건"));
    ok("구분이 진행 중인 대여 카드 안에", !!q(".card .kpis") && q(".card .kpis").closest(".card").querySelector("h3").textContent.startsWith("진행 중인 대여"));
    ok("전체 보기: 대기·최근 취소 카드 보임", cards().includes("대기 신청") && cards().includes("최근 취소 · 거절"), cards().join(","));
    const s = boardSets();
    ok("수령할 건 = 확정 전체", s.pick.length === S.loans.filter(l => l.status === "확정").length);
    ok("반납할 건 = 대여 중(연체 제외) 전체", s.ret.length === S.loans.filter(l => l.status === "대여 중" && !isOverdue(l)).length);
    for (const [k, lab] of [["wait", "확정할 신청"], ["pick", "수령할 건"], ["ret", "반납할 건"], ["over", "연체"]]) {
      await click('.kpi[data-f="' + k + '"]');
      const rows = [...document.querySelectorAll(".card .scroll table tr")].length - 1;
      ok(lab + ": 그 건만, 대기·취소 카드 숨김", U.filter === k && !cards().includes("대기 신청") && !cards().includes("최근 취소 · 거절") && q("main h3").textContent.includes(lab) && (rows === s[k].length || (s[k].length === 0 && rows === -1)), "행 " + rows + " / " + s[k].length);
      await click('.kpi.on'); ok(lab + " 다시 누르면 전체", U.filter === "all" && cards().includes("대기 신청"));
    }
    ok("오른쪽 위원 확인 필요 카드 유지", cards().includes("위원 확인 필요"));
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
