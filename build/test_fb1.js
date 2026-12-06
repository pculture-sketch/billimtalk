(async () => {
  const out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = q(s); if (!b) throw new Error("없음: " + s); b.click(); await sl(250); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  try {
    if (!me || !me()) {
      U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300);
    }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    ok("위원 로그인", isStaff());
    await click('[data-act="reset"]'); await click('[data-act="reset"]'); await sl(300); U.chat = []; U.wcart = {}; U.cart = {}; U.form = {}; U.wform = {};
    ok("시드 장부", S.loans.length >= 7, S.loans.length + "건");
    ok("메뉴에 현장 대여", !!q('[data-act="tab"][data-tab="walkin"]'));
    await click('[data-act="tab"][data-tab="walkin"]');
    ok("현장 대여 화면", !!q("#witems") && q("h2").textContent.includes("현장 대여"));
    // a. 빈 기록
    await click('[data-act="w-submit"]');
    ok("빈 칸 막음", U.wviol.length >= 2, U.wviol.join(" / "));
    // b. 우산 2개 개인
    const before = avail("우산", S.now, wDue());
    U.wcart = { "우산": 2 }; render();
    q("#w-name").value = "현가상"; q("#w-phone").value = "010-1111-2222";
    await click('[data-act="w-submit"]');
    const w1 = S.loans.find(l => l.name === "현가상");
    ok("현장 대여 기록", w1 && w1.status === "대여 중" && w1.source === "현장" && w1.org === "개인" && w1.outAt === w1.pickup, w1 && (w1.id + " " + w1.status + " " + w1.org + " 반납 " + mdhm(w1.due)));
    ok("남은 개수 감소", avail("우산", S.now, w1.due) === before - 2, before + " → " + avail("우산", S.now, w1.due));
    ok("폼 비움", !Object.keys(U.wcart).length && !U.wform.name);
    ok("목록 카드에 보임", q("main").textContent.includes(w1.id));
    // c. 같은 '개인'·같은 번호 두 번째 → 중복 아님
    U.wcart = { "보조배터리": 1 }; render(); q("#w-name").value = "현가상"; q("#w-phone").value = "010-1111-2222"; await click('[data-act="w-submit"]');
    const w2 = S.loans.filter(l => l.source === "현장").slice(-1)[0];
    ok("두 번째 기록", w2 !== w1 && w2.items[0].name === "보조배터리");
    ok("현장 대여끼리 중복 의심 없음", !dupOf(w1).length && !dupOf(w2).length);
    ok("웹 신청과 같은 번호여도 중복 아님", !findDups({ phone: "010-1111-2222", org: "개인", email: "", pickup: S.now, due: w1.due }).length);
    // d. 재고 초과
    const bp = avail("빔프로젝터", S.now, wDue());
    U.wcart = { "빔프로젝터": (bp || 0) + 1 }; render(); q("#w-name").value = "초가상"; q("#w-phone").value = "010-3"; await click('[data-act="w-submit"]');
    ok("남은 개수 넘으면 막음", U.wviol.some(v => v.includes("빔프로젝터")), U.wviol.join(" / "));
    // e. 메일 형식
    U.wcart = { "우산": 1 }; U.wviol = []; render(); q("#w-name").value = "메가상"; q("#w-phone").value = "010-4"; q("#w-email").value = "x@gmail.com"; await click('[data-act="w-submit"]');
    ok("학교 메일 아니면 막음", U.wviol.some(v => v.includes("학교 메일")));
    q("#w-email").value = "tester@uos.ac.kr"; await click('[data-act="w-submit"]');
    const w3 = S.loans.find(l => l.name === "메가상");
    ok("학교 메일 넣은 기록", w3 && w3.email === "tester@uos.ac.kr");
    // f. 주말 반납 막음
    let sat = S.now; while (new Date(sat).getDay() !== 6) sat = addDays(sat, 1);
    U.wcart = { "우산": 1 }; U.wform.rd = ymd(sat); render(); q("#w-name").value = "주가상"; q("#w-phone").value = "010-5"; await click('[data-act="w-submit"]');
    ok("주말 반납 기한 막음", U.wviol.some(v => v.includes("상주 시간")));
    U.wcart = {}; U.wform = {}; U.wviol = []; render();
    // g. 현황판
    await click('[data-act="tab"][data-tab="board"]');
    const row = [...document.querySelectorAll("tr")].find(t => t.textContent.includes(w1.id));
    ok("현황판에 현장 대여 표시", row && row.textContent.includes("현장 대여"));
    ok("반납 확인·기록 취소 버튼", row && row.querySelector('[data-act="m-return"]') && row.querySelector('[data-act="m-cancel"]'));
    // h. 기록 취소
    row.querySelector('[data-act="m-cancel"]').click(); await sl(250);
    ok("취소 이유에 잘못 입력", q("#m-creason") && q("#m-creason").options[0].text === "잘못 입력");
    await click('[data-act="m-ok"]');
    ok("기록 취소 → 개수 되돌림", w2.status === "대여 중" && S.loans.find(l => l.id === w1.id).status === "취소" && avail("우산", S.now, w1.due) === before - 1, "우산 남은 " + avail("우산", S.now, w1.due));
    // i. 연체 후 반납
    await click('[data-act="t"][data-h="24"]'); await click('[data-act="t"][data-h="24"]'); await click('[data-act="t"][data-h="24"]');
    const w2b = S.loans.find(l => l.id === w2.id);
    ok("연체 표시", isOverdue(w2b), "연체 " + lateInfo(w2b, S.now).days + "일");
    await click('[data-act="tab"][data-tab="walkin"]');
    const r2 = [...document.querySelectorAll("tr")].find(t => t.textContent.includes(w2.id));
    r2.querySelector('[data-act="m-return"]').click(); await sl(250); await click('[data-act="m-ok"]');
    const w2c = S.loans.find(l => l.id === w2.id);
    ok("반납 확인·연체료", w2c.status === "반납 완료" && w2c.lateFee > 0, w2c.lateDays + "일 " + w2c.lateFee + "원");
    // j. 장부·내 대여
    await click('[data-act="tab"][data-tab="ledger"]');
    ok("장부 들어온 곳 '현장'", [...document.querySelectorAll("tr")].some(t => t.textContent.includes(w3.id) && t.textContent.includes("현장")));
    ok("서버 저장에 반영", window.__DB && window.__DB.state && window.__DB.state.includes(w3.id));
    await click('[data-act="t0"]').catch(() => {});
    await click('[data-act="tab"][data-tab="walkin"]');
  } catch (e) { out.push("ERROR " + e.message); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
