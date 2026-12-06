(async () => {
  const out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(250); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const pick = async (id, v) => { const e = q("#" + id); e.value = String(v); e.dispatchEvent(new Event("change", { bubbles: true })); await sl(200); };
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    await click('[data-act="reset"]'); await click('[data-act="reset"]'); await sl(300); U.chat = []; U.wcart = {}; U.cart = {}; U.form = {}; U.wform = {};
    ok("규칙 기본 30분", S.rules.slot === 30);
    await click('[data-act="tab"][data-tab="apply"]');
    const opts = [...q("#ph").options].map(o => o.text);
    ok("받을 시간 30분 단위", opts.join(",") === "11:00,11:30,12:00,12:30,13:00,13:30,14:00,14:30,15:00,17:00,17:30,18:00", opts.join(","));
    await pick("ph", 11.5); await pick("rh", 14.5);
    ok("고른 값 유지", U.form.ph === 11.5 && q("#ph").selectedOptions[0].text === "11:30" && q("#rh").selectedOptions[0].text === "14:30");
    U.cart = { "블루투스 스피커": 1 }; render();
    q("#f-name").value = "시가상"; q("#f-org").value = "사진동아리 셔터"; q("#f-phone").value = "010-8888-0001";
    const long = "야외 행사라 스피커를 밖에서 써요. 받을 때 블루투스 연결 방법을 알려 주세요. ".repeat(3);
    q("#f-msg").value = long;
    await click('[data-act="submit"]'); await sl(200);
    const L = S.loans.filter(l => l.name === "시가상").slice(-1)[0];
    ok("신청 저장 11:30~14:30", L && hm(L.pickup) === "11:30" && hm(L.due) === "14:30", L ? mdhm(L.pickup) + " ~ " + mdhm(L.due) : JSON.stringify([U.viol, U.dups]));
    ok("남긴 말 저장", L && L.msg === long.trim());
    ok("내 대여에 남긴 말", q("main").textContent.includes("남긴 말") && q("main").textContent.includes("블루투스 연결 방법"));
    await click('[data-act="mine-edit"][data-id="' + L.id + '"]');
    ok("고치기: 시간·남긴 말 유지", U.form.ph === 11.5 && U.form.rh === 14.5 && q("#f-msg").value === L.msg && q("#ph").selectedOptions[0].text === "11:30");
    q("#f-msg").value = "시간을 12:30으로 바꿨어요."; await pick("ph", 12.5); await click('[data-act="submit"]'); await sl(200);
    const L2 = S.loans.find(l => l.id === L.id);
    ok("고친 내용 저장", hm(L2.pickup) === "12:30" && L2.msg === "시간을 12:30으로 바꿨어요.", mdhm(L2.pickup) + " · " + L2.msg);
    // 현황판·장부
    L2.msg = long.trim(); await click('[data-act="tab"][data-tab="board"]');
    const row = [...document.querySelectorAll("tr")].find(t => t.textContent.includes(L.id));
    ok("현황판에 남긴 말(80자 줄임)", row && row.querySelector(".note.msg") && row.querySelector(".note.msg").textContent.endsWith("…") && row.querySelector(".note.msg").title === L2.msg);
    await click('[data-act="tab"][data-tab="ledger"]');
    ok("장부 남긴 말 칸", [...document.querySelectorAll("th")].some(t => t.textContent === "남긴 말") && [...document.querySelectorAll("tr")].some(t => t.textContent.includes(L.id) && t.textContent.includes("블루투스 연결 방법")));
    U.ledger = "rules"; render();
    ok("장부 규칙에 시간 단위", q("main").textContent.includes("받기·반납 시간 단위30분"));
    U.ledger = "loans"; render();
    // 규칙: 1시간으로 바꾸면
    await click('[data-act="tab"][data-tab="rules"]');
    q("#r-slot").value = "60"; await click('[data-act="save-rules"]');
    await click('[data-act="tab"][data-tab="apply"]');
    ok("1시간 단위로 바꿈", S.rules.slot === 60 && [...q("#ph").options].map(o => o.text).join(",") === "11:00,12:00,13:00,14:00,15:00,17:00,18:00");
    await click('[data-act="tab"][data-tab="rules"]'); q("#r-slot").value = "30"; await click('[data-act="save-rules"]');
    ok("30분으로 되돌림", S.rules.slot === 30);
    // DM 정리
    const p = officeShift(S.now, 2), r = officeShift(p, 1), f = t => (new Date(t).getMonth() + 1) + "/" + new Date(t).getDate();
    const d1 = parseDM("대여자: 디가상\n단체명: 풍물패 얼쑤\n전화번호: 010-1\n물품: 우산 2개\n대여 시간: " + f(p) + " 11시 30분\n반납 시간: " + f(r) + " 14:30");
    const d2 = parseDM("대여자: 디가상\n단체명: 풍물패 얼쑤\n전화번호: 010-1\n물품: 우산 2개\n대여 시간: " + f(p) + " 11시 반\n반납 시간: " + f(r) + " 17시");
    ok("DM 시각 읽기(11시 30분·14:30·11시 반·17시)", d1.ph === 11.5 && d1.rh === 14.5 && d2.ph === 11.5 && d2.rh === 17, [d1.ph, d1.rh, d2.ph, d2.rh].join(","));
    await click('[data-act="tab"][data-tab="board"]');
    q("#dm").value = "대여자: 디가상\n단체명: 풍물패 얼쑤\n전화번호: 010-1\n물품: 우산 2개\n대여 시간: " + f(p) + " 11시 30분\n반납 시간: " + f(r) + " 14:30";
    await click('[data-act="dm-parse"]'); for (let _i = 0; _i < 100 && !U.modal; _i++) await sl(200);
    ok("DM 창 시간 칸 11:30", q("#d-ph").selectedOptions[0].text === "11:30" && q("#d-rh").selectedOptions[0].text === "14:30");
    await click('[data-act="m-ok"]'); await sl(200);
    const D = S.loans.filter(l => l.name === "디가상").slice(-1)[0];
    ok("DM 저장 11:30", D && hm(D.pickup) === "11:30" && hm(D.due) === "14:30", D ? mdhm(D.pickup) : "");
    // 현장 대여 반납 시간
    await click('[data-act="tab"][data-tab="walkin"]');
    ok("현장 대여 반납 시간 30분 단위", [...q("#wh").options].some(o => o.text === "12:30"));
    await pick("wh", 12.5);
    U.wcart = { "우산": 1 }; render(); q("#w-name").value = "현가상"; q("#w-phone").value = "010-2"; await click('[data-act="w-submit"]');
    const W = S.loans.filter(l => l.name === "현가상").slice(-1)[0];
    ok("현장 대여 반납 12:30", W && hm(W.due) === "12:30");
    await click('[data-act="tab"][data-tab="board"]');
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
