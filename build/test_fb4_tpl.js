(async () => {
  const out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(300); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const G = new Function("const DEFAULT_ALERT = ['pculture0321@gmail.com']; const fmt_ = t => { const d = new Date(+t); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate() + ' ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); };\n" + __BLOCK__ + "\nreturn { alertEvents_, alertTo_, alertMail_, condList_ };")();
  const DBs = () => JSON.parse(window.__DB.state);
  const evs = (o, n) => G.alertEvents_(o, n, Date.now()).map(e => e.kind + ":" + (e.l ? e.l.id : e.q.id));
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    const before = window.__DB.state ? DBs() : null;
    await click('[data-act="reset"]'); await click('[data-act="reset"]'); await sl(400); U.cart = {}; U.form = {}; U.chat = [];
    let s0 = DBs();
    ok("기본 알림 주소", JSON.stringify(s0.rules.alertMails) === '["pculture0321@gmail.com"]');
    ok("초기화는 알리지 않음", evs(before, s0).length === 0, evs(before, s0).join(","));
    ok("처음 장부(이전 없음)도 알리지 않음", evs(null, s0).length === 0);
    // 새 신청(조건·남긴 말 포함)
    await click('[data-act="tab"][data-tab="apply"]');
    U.cart = { "앰프": 1, "유선마이크": 2 }; render(); await click('[data-act="pair-skip"]');
    q("#f-name").value = "알가상"; q("#f-org").value = "도시공학과 학생회"; q("#f-phone").value = "010-5555-0001"; q("#f-msg").value = "야외에서 써요.";
    await click('[data-act="submit"]'); await sl(300);
    let s1 = DBs(); const L = S.loans.find(l => l.name === "알가상");
    ok("새 신청 → 알림 1건", JSON.stringify(evs(s0, s1)) === JSON.stringify(["새 신청:" + L.id]), evs(s0, s1).join(","));
    const m = G.alertMail_(G.alertEvents_(s0, s1, Date.now()), "https://example/exec");
    ok("알림 메일에 연락처 없음", !m.body.includes("010-5555-0001") && !m.html.includes("010-5555-0001"));
    ok("메일 제목", m.subject === "[빌림톡] 새 신청 " + L.id + " · 도시공학과 학생회", m.subject);
    ok("메일 본문: 물품·조건·남긴 말·기한·링크", ["앰프 1, 유선마이크 2", "앰프 추가 없이 신청", "남긴 말: 야외에서 써요.", "확정 처리 기한", "현황판 열기: https://example/exec"].every(x => m.body.includes(x)), m.body.replace(/\n/g, " | "));
    // 고침
    await click('[data-act="mine-edit"][data-id="' + L.id + '"]'); U.cart["유선마이크"] = 1; render(); await click('[data-act="submit"]'); await sl(300);
    let s2 = DBs();
    ok("신청자 고침 → 알림", JSON.stringify(evs(s1, s2)) === JSON.stringify(["신청자가 고침:" + L.id]), evs(s1, s2).join(","));
    // 위원 확정 → 알림 없음
    await click('[data-act="tab"][data-tab="board"]');
    await click([...document.querySelectorAll("tr")].find(t => t.textContent.includes(L.id)).querySelector('[data-act="confirm"]')); await sl(300);
    let s3 = DBs();
    ok("위원 확정은 알리지 않음", evs(s2, s3).length === 0, evs(s2, s3).join(","));
    // 신청자 취소
    await click('[data-act="tab"][data-tab="mine"]'); U.sel = L.id; render();
    await click('[data-act="mine-cancel"][data-id="' + L.id + '"]'); await click('[data-act="m-ok"]'); await sl(300);
    let s4 = DBs();
    ok("신청자 취소 → 알림", JSON.stringify(evs(s3, s4)) === JSON.stringify(["신청자가 취소:" + L.id]), evs(s3, s4).join(","));
    // 챗봇 위원 확인
    ask("학교 밖 행사에 가져가도 돼?"); await sl(100); for (let _i = 0; _i < 100 && U.chatBusy; _i++) await sl(200); await sl(700);
    let s5 = DBs();
    ok("위원 확인 문의 → 알림", evs(s4, s5).length === 1 && evs(s4, s5)[0].startsWith("위원 확인이 필요한 문의"), evs(s4, s5).join(","));
    // 현장 대여·DM → 알림 없음
    await click('[data-act="tab"][data-tab="walkin"]');
    U.wcart = { "우산": 1 }; render(); q("#w-name").value = "현가상"; q("#w-phone").value = "010-2"; await click('[data-act="w-submit"]'); await sl(300);
    let s6 = DBs();
    ok("현장 대여는 알리지 않음", evs(s5, s6).length === 0, evs(s5, s6).join(","));
    // 시연 시각 +1일 뒤 신청도 알림(offset 반영)
    await click('[data-act="t"][data-h="24"]'); await sl(300); let s7 = DBs();
    await click('[data-act="tab"][data-tab="apply"]'); U.cart = { "우산": 1 }; U.form = {}; render();
    q("#f-name").value = "내가상"; q("#f-org").value = "경영학부 학생회"; q("#f-phone").value = "010-5555-0002"; await click('[data-act="submit"]'); await sl(300);
    let s8 = DBs();
    ok("시연 시각을 옮겨도 새 신청 알림", evs(s7, s8).length === 1, evs(s7, s8).join(",") + " offset=" + s8.offset);
    await click('[data-act="t0"]').catch(() => {});
    // 받는 사람
    const tamper = JSON.parse(JSON.stringify(s8)); tamper.rules.alertMails = ["spam@evil.com"];
    ok("학생 장부의 알림 주소는 무시", G.alertTo_(s7, tamper, { role: "student" }).join() === "pculture0321@gmail.com");
    ok("위원이 바꾼 주소는 반영", G.alertTo_(s7, tamper, { role: "staff" }).join() === "spam@evil.com");
    const none = JSON.parse(JSON.stringify(s8)); delete none.rules.alertMails;
    ok("주소 칸이 없으면 기본 주소", G.alertTo_(null, none, { role: "staff" }).join() === "pculture0321@gmail.com");
    none.rules.alertMails = [];
    ok("위원이 비우면 보내지 않음", G.alertTo_(null, none, { role: "staff" }).length === 0);
    // 규칙 설정 화면
    await click('[data-act="tab"][data-tab="rules"]');
    ok("규칙 설정에 알림 메일 칸", q("#r-alert") && q("#r-alert").value === "pculture0321@gmail.com");
    q("#r-alert").value = "pculture0321@gmail.com\n잘못된주소\nsecond@gmail.com"; await click('[data-act="save-rules"]');
    ok("알림 메일 저장(형식 틀린 줄 제외)", JSON.stringify(S.rules.alertMails) === '["pculture0321@gmail.com","second@gmail.com"]', JSON.stringify(S.rules.alertMails));
    q("#r-alert").value = "pculture0321@gmail.com"; await click('[data-act="save-rules"]');
    await click('[data-act="tab"][data-tab="board"]');
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
