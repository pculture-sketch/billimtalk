(async () => {
  const out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(250); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const fill = () => { q("#f-name").value = "조가상"; q("#f-org").value = "도시공학과 학생회"; q("#f-phone").value = "010-7777-0001"; };
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    await click('[data-act="reset"]'); await click('[data-act="reset"]'); await sl(300); U.chat = []; U.wcart = {}; U.cart = {}; U.form = {}; U.wform = {};
    ok("기본 조건 들어감", ITEM["앰프"].pair && ITEM["앰프"].pair.max === 1 && ITEM["폴라로이드 카메라"].extra.free === 3);
    await click('[data-act="tab"][data-tab="apply"]');
    const nmBtn = q('[data-act="i-info"][data-n="앰프"]');
    ok("물품 이름이 눌리는 버튼", !!nmBtn);
    ok("조건 표시(앰프·유선마이크·폴라로이드)", ["앰프", "유선마이크", "폴라로이드 카메라"].every(n => q('[data-act="i-info"][data-n="' + n + '"]').parentElement.querySelector(".itag")));
    await click(nmBtn);
    const mt = q("#modal").textContent;
    ok("정보 창 열림·조건 문장", mt.includes("앰프 1개에 유선마이크·무선마이크를 1개까지"), mt.slice(0, 120));
    ok("정보 창에 확인 버튼 없음", !q('#modal [data-act="m-ok"]'));
    await click('[data-act="m-close"]');
    await click('[data-act="i-info"][data-n="유선마이크"]');
    ok("마이크 정보 창에 앰프 조건", q("#modal").textContent.includes("앰프 1개에"));
    await click('[data-act="m-close"]');
    // 앰프 1 + 유선마이크 3
    U.cart = { "앰프": 1, "유선마이크": 3 }; U.form.pairOk = undefined; render();
    ok("조건 상자", q(".condbox") && q(".condbox").textContent.includes("앰프가 3개 필요"), q(".condbox") && q(".condbox").textContent.slice(0, 140));
    fill(); await click('[data-act="submit"]');
    ok("고르기 전 신청 막음", U.viol.some(v => v.includes("앰프 추가 여부")));
    await click('[data-act="pair-add"]');
    ok("앰프 2개 더 담기", U.cart["앰프"] === 3 && !q(".condbox"));
    U.cart = { "앰프": 1, "유선마이크": 3 }; render();
    await click('[data-act="pair-skip"]');
    ok("추가 없이 신청 선택", q(".condbox .okt") && !q('[data-act="pair-skip"]'));
    U.cart["유선마이크"] = 4; render();
    ok("개수 바꾸면 다시 물음", !!q('[data-act="pair-skip"]'));
    U.cart["유선마이크"] = 3; render();
    // 폴라로이드
    U.cart["폴라로이드 카메라"] = 1; render();
    const ei = q('.ex-in[data-n="폴라로이드 카메라"]');
    ok("필름 추가 입력칸", !!ei && q(".condbox").textContent.includes("무료 3장"));
    ei.value = 2; ei.dispatchEvent(new Event("change", { bubbles: true })); await sl(200);
    ok("추가 금액 계산", q(".condbox").textContent.includes("2,000원"));
    fill(); await click('[data-act="submit"]'); await sl(200);
    const L = S.loans.filter(l => l.name === "조가상").slice(-1)[0];
    ok("신청 저장(조건·추가 구매)", L && L.extras.length === 1 && L.extras[0].qty === 2 && L.extras[0].fee === 2000 && L.conds.length === 1, L ? JSON.stringify([L.extras, L.conds]) : JSON.stringify([U.viol, U.dups]));
    // 내 대여·고치기
    ok("내 대여에 조건 표시", q("main").textContent.includes("조건·추가 구매") && q("main").textContent.includes("필름 추가 2장"));
    await click('[data-act="mine-edit"][data-id="' + L.id + '"]');
    ok("고치기에 필름·앰프 선택 유지", U.form.ex["폴라로이드 카메라"] === 2 && U.form.pairOk === L.pairSkip && q(".condbox .okt"));
    await click('[data-act="edit-cancel"]');
    // 현황판·확정 안내
    await click('[data-act="tab"][data-tab="board"]');
    const row = [...document.querySelectorAll("tr")].find(t => t.textContent.includes(L.id));
    ok("현황판 확인할 것에 조건", row && row.textContent.includes("필름 추가 2장") && row.textContent.includes("앰프 추가 없이"));
    await click(row.querySelector('[data-act="confirm"]'));
    const row2 = [...document.querySelectorAll("tr")].find(t => t.textContent.includes(L.id));
    await click(row2.querySelector('[data-act="copy"]')); await sl(300);
    ok("확정 안내 문구에 조건", q("#toast").textContent.includes("필름 추가 2장"), q("#toast").textContent.slice(0, 200));
    // 장부
    await click('[data-act="tab"][data-tab="ledger"]');
    ok("장부 조건 칸", [...document.querySelectorAll("th")].some(t => t.textContent === "조건·추가 구매") && [...document.querySelectorAll("tr")].some(t => t.textContent.includes(L.id) && t.textContent.includes("필름 추가 2장")));
    // 물품 수정: 정보·조건
    await click('[data-act="tab"][data-tab="items"]');
    await click('[data-act="i-edit"][data-n="앰프"]');
    q("#e-spec").value = "예시 앰프 A-100 · 30×20cm"; q("#e-howto").value = "전원을 켜고 볼륨을 0에서 올립니다."; q("#e-caution").value = "젖은 곳에 두지 마세요."; q("#e-pw").value = "유선마이크, 없는물품";
    await click('[data-act="m-ok"]');
    ok("없는 연결 물품 막음(창 유지)", q("#e-err") && q("#e-err").textContent.includes("없는물품") && q("#e-spec").value.includes("A-100"));
    q("#e-pw").value = "유선마이크, 무선마이크"; await click('[data-act="m-ok"]');
    ok("정보 저장", ITEM["앰프"].spec.includes("A-100") && ITEM["앰프"].caution && !U.modal);
    await click('[data-act="i-edit"][data-n="유선마이크"]'); q("#e-name").value = "유선 마이크"; await click('[data-act="m-ok"]');
    ok("이름 바꾸면 연결 목록도 바뀜", ITEM["앰프"].pair.with.includes("유선 마이크") && !ITEM["앰프"].pair.with.includes("유선마이크"));
    await click('[data-act="i-edit"][data-n="유선 마이크"]'); q("#e-name").value = "유선마이크"; await click('[data-act="m-ok"]');
    await click('[data-act="i-edit"][data-n="폴라로이드 카메라"]'); q("#e-xn").value = ""; await click('[data-act="m-ok"]');
    ok("소모품 비우면 조건 없음", ITEM["폴라로이드 카메라"].extra === null);
    await click('[data-act="i-edit"][data-n="폴라로이드 카메라"]'); q("#e-xn").value = "필름"; q("#e-xf").value = 3; q("#e-xp").value = 1000; q("#e-xu").value = "장"; await click('[data-act="m-ok"]');
    ok("소모품 다시 넣음", ITEM["폴라로이드 카메라"].extra && ITEM["폴라로이드 카메라"].extra.price === 1000);
    // 정보 창에 저장한 내용
    await click('[data-act="tab"][data-tab="apply"]'); await click('[data-act="i-info"][data-n="앰프"]');
    ok("정보 창에 사용법", q("#modal").textContent.includes("볼륨을 0에서"));
    await click('[data-act="m-close"]');
    // 확정 안내 문구에 유의사항
    await click('[data-act="tab"][data-tab="board"]');
    const row3 = [...document.querySelectorAll("tr")].find(t => t.textContent.includes(L.id));
    await click(row3.querySelector('[data-act="copy"]')); await sl(300);
    ok("확정 안내 문구에 유의사항", q("#toast").textContent.includes("젖은 곳에"));
    // 챗봇
    ask("앰프 사용법 알려줘"); await sl(100); for (let _i = 0; _i < 100 && U.chatBusy; _i++) await sl(200);
    ok("챗봇: 사용법", U.chat.slice(-1)[0].t.includes("볼륨을 0에서"));
    ask("폴라로이드 필름 추가하면 얼마야?"); await sl(100); for (let _i = 0; _i < 100 && U.chatBusy; _i++) await sl(200);
    ok("챗봇: 필름 가격", U.chat.slice(-1)[0].t.includes("1,000원"), U.chat.slice(-1)[0].t.slice(0, 80));
    ask("빔프로젝터 사용법은?"); await sl(100); for (let _i = 0; _i < 100 && U.chatBusy; _i++) await sl(200);
    ok("챗봇: 정보 없으면 위원 확인", U.chat.slice(-1)[0].t.includes("위원 확인"));
    U.chatOpen = false; U.chat = []; render();
    // 현장 대여 조건 안내
    await click('[data-act="tab"][data-tab="walkin"]');
    U.wcart = { "앰프": 1, "무선마이크": 2, "폴라로이드 카메라": 1 }; render();
    ok("현장 대여: 물어볼 것 안내", q(".condbox") && q(".condbox").textContent.includes("더 빌릴지 물어보세요") && q(".condbox").textContent.includes("추가 구매 여부"));
    U.wcart = {}; render();
    await click('[data-act="tab"][data-tab="board"]');
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
