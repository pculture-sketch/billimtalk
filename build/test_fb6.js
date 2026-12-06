(async () => {
  const out = window.__out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(150); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const row = id => [...document.querySelectorAll("tr")].find(t => t.textContent.includes(id));
  const copyOf = async id => { await click(row(id).querySelector('[data-act="copy"]')); await sl(150); return q("#toast").textContent; };
  const photoFile = async () => { const c = document.createElement("canvas"); c.width = 64; c.height = 48; const g = c.getContext("2d"); g.fillStyle = "#c33"; g.fillRect(0, 0, 64, 48); const b = await new Promise(r => c.toBlob(r, "image/png")); return new File([b], "t.png", { type: "image/png" }); };
  const attach = async p => { const inp = q("#" + p + "-photo-in"), dt = new DataTransfer(); dt.items.add(await photoFile()); inp.files = dt.files; inp.dispatchEvent(new Event("change", { bubbles: true })); await sl(500); };
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    await click('[data-act="reset"]'); await click('[data-act="reset"]'); await sl(300); Object.assign(U, { cart: {}, form: {}, wcart: {}, wform: {}, chat: [], tab: "board", filter: "all" }); render();
    const L = n => S.loans.find(l => l.id.endsWith("-0" + n));
    // 2·7·6 낱말
    const txt = document.body.innerText;
    ok("'내어 줌'·'받을 시간' 없음", !/내어 줌|내어 준|받을 시간/.test(txt) && txt.includes("전달 완료") && txt.includes("수령 시간"));
    ok("좌측 상단 문구", q(".sb-sub").textContent === "서울시립대학교 물품 대여 서비스");
    // 10 신청 시각
    ok("현황판 '신청 시각' 칸", [...document.querySelectorAll("th")].some(t => t.textContent === "신청 시각") && row(L(5).id).textContent.includes(mdhm(L(5).created)));
    // 3·13 안내 문구
    const c3 = await copyOf(L(3).id);
    ok("연체 안내에 연체료", /연체 \d+일, 연체료 [\d,]+원/.test(c3) && c3.includes("연장은 안 됩니다"), c3.slice(0, 160));
    const c2 = await copyOf(L(2).id);
    ok("대여 중 안내에 연체료·연장 불가", c2.includes("연체료(물품별 하루") && c2.includes("연장은 안 됩니다"), c2.slice(-80));
    const c1 = await copyOf(L(1).id);
    ok("확정 안내에 반납 기한·연장 불가", c1.includes("연장 불가") && c1.includes("반납 기한"));
    // 8 사진: 고가 아님(접이식 의자) → 선택
    await click(row(L(1).id).querySelector('[data-act="m-out"]'));
    ok("전달 창: 고가 아니면 사진 선택", q(".photo-pick") && q(".photo-pick").textContent.includes("(선택)") && q("#modal h3").textContent.startsWith("전달 완료"));
    await click('[data-act="m-ok"]');
    ok("사진 없이 전달 완료", L(1).status === "대여 중");
    // 고가(빔프로젝터) 확정 → 전달: 사진 필수
    await click(row(L(4).id).querySelector('[data-act="confirm"]'));
    await click(row(L(4).id).querySelector('[data-act="m-out"]'));
    ok("전달 창: 고가면 사진 필수 표시", q(".photo-pick .flag") && q(".photo-pick .flag").textContent.includes("빔프로젝터"));
    await click('[data-act="m-ok"]');
    ok("사진 없으면 전달 막음", L(4).status === "확정" && !!U.modal && q("#m-photo-st").textContent.includes("사진을 붙여야"));
    await attach("m");
    ok("사진 붙임(미리보기)", !!U.modal.photoUrl && q("#m-photo-prev").style.display !== "none");
    await click('[data-act="m-ok"]');
    ok("사진 붙여 전달 완료", L(4).status === "대여 중" && L(4).photos.length === 1 && L(4).photos[0].kind === "전달");
    ok("현황판 '사진 1장'", row(L(4).id).textContent.includes("사진 1장"));
    await click(row(L(4).id).querySelector('[data-act="ph-view"]'));
    ok("사진 보기 창", q("#modal img.ph-big") && q("#modal").textContent.includes("전달 때"));
    await click('[data-act="m-close"]');
    // 시드 앰프 건(예시 사진) 반납: 사진 필수
    ok("시드 앰프 건 예시 사진", L(2).photos && L(2).photos.length === 1 && L(2).photos[0].url.startsWith("data:image/jpeg"));
    await click(row(L(2).id).querySelector('[data-act="m-return"]')); await click('[data-act="m-ok"]');
    ok("반납도 사진 없으면 막음", L(2).status === "대여 중");
    await attach("m"); await click('[data-act="m-ok"]');
    ok("사진 붙여 반납", L(2).status === "반납 완료" && L(2).photos.length === 2 && L(2).photoIn);
    // 현장 대여: 블루투스 스피커
    await click('[data-act="tab"][data-tab="walkin"]');
    U.wcart = { "블루투스 스피커": 1 }; render(); q("#w-name").value = "사가상"; q("#w-phone").value = "010-9"; await click('[data-act="w-submit"]');
    ok("현장 대여 고가 → 사진 필수", U.wviol.some(v => v.includes("사진")) && !S.loans.some(l => l.name === "사가상"));
    await attach("w"); q("#w-name").value = "사가상"; q("#w-phone").value = "010-9"; await click('[data-act="w-submit"]');
    const W = S.loans.find(l => l.name === "사가상");
    ok("사진 붙여 현장 대여", W && W.photos.length === 1 && W.status === "대여 중");
    // 물품 관리: 고가 체크
    await click('[data-act="tab"][data-tab="items"]');
    await click('[data-act="i-edit"][data-n="우산"]'); ok("수정 창 고가 체크", q("#e-pricey") && !q("#e-pricey").checked);
    q("#e-pricey").checked = true; await click('[data-act="m-ok"]'); ok("우산 고가로", ITEM["우산"].pricey === true);
    await click('[data-act="i-edit"][data-n="우산"]'); q("#e-pricey").checked = false; await click('[data-act="m-ok"]');
    // 9 반납 예정
    await click('[data-act="tab"][data-tab="apply"]');
    U.form.pd = ymd(L(7).pickup); U.form.rd = ymd(L(7).due); U.cat = "행사"; render();
    const bp = [...document.querySelectorAll(".item")].find(e => e.textContent.includes("빔프로젝터") && !e.textContent.includes("스크린"));
    ok("자리 없는 물품에 반납 예정", bp && /반납 (예정|기한 지남)/.test(bp.textContent), bp && bp.querySelector(".left").textContent);
    // 11 대기: 승인·자동 취소 시각
    await click('[data-act="tab"][data-tab="mine"]'); U.sel = L(7).id; render();
    const mt = q("main").textContent;
    ok("대기: 승인·자동 취소 시각·반납 예정", mt.includes("승인(확정) 시각") && mt.includes("자동 취소 시각") && mt.includes(mdhm(L(7).pickup)) && /빔프로젝터 반납/.test(mt), mt.slice(mt.indexOf("대기 "), mt.indexOf("대기 ") + 60));
    // 12 취소 이유
    await click('[data-act="tab"][data-tab="board"]');
    await click(row(L(5).id).querySelector('[data-act="m-reject"]'));
    q("#m-rdetail").value = "같은 날 다른 행사에 나가 있어요"; await click('[data-act="m-ok"]');
    ok("거절 자세한 이유", L(5).status === "거절" && L(5).reason.includes("같은 날 다른 행사"));
    await click('[data-act="tab"][data-tab="apply"]'); U.cart = { "우산": 1 }; U.form = {}; U.cat = "전체"; render();
    q("#f-org").value = "경영학부 학생회"; await click('[data-act="submit"]'); await sl(200);
    const M = S.loans.filter(l => l.email === me().email && l.status === "신청됨").slice(-1)[0];
    await click('[data-act="mine-cancel"][data-id="' + M.id + '"]');
    ok("신청자 취소 이유 칸", !!q("#m-cdetail"));
    q("#m-cdetail").value = "행사가 취소됐어요"; await click('[data-act="m-ok"]');
    ok("신청자 취소 이유 저장", M.status === "취소" && M.reason === "신청자가 취소 · 행사가 취소됐어요" && M.cancelBy === "me");
    await click('[data-act="tab"][data-tab="board"]');
    const cc = [...document.querySelectorAll(".card")].find(c => c.textContent.includes("최근 취소 · 거절"));
    ok("현황판 최근 취소·거절에 이유", cc && cc.textContent.includes("행사가 취소됐어요") && cc.textContent.includes("같은 날 다른 행사") && cc.textContent.includes("신청자가 직접 취소"));
    await click(row(L(6) ? L(1).id : L(1).id).querySelector('[data-act="m-return"]')); await click('[data-act="m-ok"]');
    // 13 규칙 요약·챗봇
    await click('[data-act="tab"][data-tab="apply"]');
    ok("대여 규칙 요약에 연장 불가", q("main").textContent.includes("대여 연장 불가"));
    ask("반납 기한 연장 돼?"); await sl(100); for (let _i = 0; _i < 100 && U.chatBusy; _i++) await sl(200);
    ok("챗봇 연장 질문", U.chat.slice(-1)[0].t.startsWith("대여 연장은 안 돼요"));
    U.chatOpen = false; U.chat = []; render();
    // 14 챗봇 버튼
    const fs = parseFloat(getComputedStyle(q(".fab")).fontSize);
    ok("챗봇 버튼 확대", fs >= 17, fs + "px");
    await click('[data-act="tab"][data-tab="board"]');
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
