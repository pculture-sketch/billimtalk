(async () => {
  const out = window.__out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(200); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const waitChat = async () => { for (let i = 0; i < 100 && U.chatBusy; i++) await sl(200); };
  try {
    if (!me()) { U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); }
    if (!isStaff()) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); }
    U.confirmReset = true; q('[data-act="reset"]').click(); await sl(400); Object.assign(U, { chat: [], chatOpen: true, tab: "board" }); render();
    const W = "일월화수목금토", nextDow = d => { let x = addDays(d0(S.now), 1); while (new Date(x).getDay() !== d) x = addDays(x, 1); return x; };
    const C = [
      ["금요일에 빔프로젝터 빌릴 수 있어?", a => a.src.includes("AI") && a.t.includes("빔프로젝터") && a.t.includes(md(nextDow(5)))],
      ["MT 가는데 다음주 화요일에 스피커 되나요?", a => a.src.includes("AI") && a.t.includes("블루투스 스피커") && a.t.includes(md(addDays(d0(S.now), 7 - ((new Date(S.now).getDay() + 6) % 7) + 1)))],
      ["이번 주 금요일에 우산 있어?", a => a.src.includes("AI") && a.t.includes("우산") && a.t.includes(md(nextDow(5)))],
      ["마이크 몇 개 있어요?", a => a.src.includes("AI") && a.t.includes("유선마이크") && a.t.includes("무선마이크")],
      ["앰프 어떻게 켜요?", a => a.src.includes("AI") && a.t.includes("CLEAN VOLUME")],
      ["기한 좀 늘릴 수 있나요?", a => a.src.includes("AI") && a.t.startsWith("대여 연장은 안 돼요")],
      ["늦게 갖다주면 돈 내요?", a => a.src.includes("AI") && a.t.includes("연체료")],
      ["폴라로이드 필름 더 사고 싶은데 얼마에요", a => a.src.includes("AI") && a.t.includes("1,000원")],
      ["카메라 렌즈가 깨졌어요", a => a.t.includes("위원 확인") && a.h],
      ["학생회비 환불은 어디서 해요?", a => a.t.includes("위원 확인") && a.h],
      ["친구한테 빌려줘도 돼요?", a => a.t.includes("위원 확인") && a.h],
      ["학교 밖 행사에 가져가도 돼?", a => a.t.includes("위원 확인") && a.h],
    ];
    for (const [qq, f] of C) { ask(qq); await sl(100); await waitChat(); const a = U.chat[U.chat.length - 1]; ok("챗봇: " + qq, f(a), a.src + " | " + a.t.replace(/\n/g, " / ").slice(0, 90)); }
    U.chatOpen = false; render();
    // DM 정리
    const monNext = addDays(d0(S.now), 7 - ((new Date(S.now).getDay() + 6) % 7)), wed = addDays(monNext, 2), thu = addDays(wed, 1);   // 다음 주 수요일
    q("#dm").value = "안녕하세요! 도시공학과 학생회 김가상입니다~ 다음주 수요일 오후 2시에 듀라테이블 큰 거 3개랑 접이식 의자 10개 빌리고 싶어요. 다음날 같은 시간에 반납할게요. 연락처는 010-1234-5678입니다!";
    await click('[data-act="dm-parse"]'); for (let i = 0; i < 100 && !U.modal; i++) await sl(200);
    const d = U.modal && U.modal.data;
    ok("DM(자유 글) → AI 정리", U.modal && U.modal.ai && q("#modal h3").textContent.includes("AI 정리"));
    ok("칸: 이름·단체·연락처", d && d.name === "김가상" && d.org === "도시공학과 학생회" && d.phone === "010-1234-5678", d && [d.name, d.org, d.phone].join("/"));
    ok("칸: 물품(목록 이름으로)", d && JSON.stringify(d.items) === JSON.stringify([{ name: "듀라테이블(대)", qty: 3 }, { name: "접이식 의자", qty: 10 }]), d && JSON.stringify(d.items));
    ok("칸: 다음 주 수요일 14:00 ~ 목요일 14:00", d && d.pd === ymd(wed) && d.ph === 14 && d.rd === ymd(thu) && d.rh === 14, d && [d.pd, d.ph, d.rd, d.rh].join(" "));
    await click('[data-act="m-close"]');
    q("#dm").value = "빔프 하나 빌릴 수 있을까요? 금요일 점심쯤이요";
    await click('[data-act="dm-parse"]'); for (let i = 0; i < 100 && !U.modal; i++) await sl(200);
    const e = U.modal && U.modal.data;
    ok("DM(빠진 정보) → 확인 필요 표시", e && U.modal.ai && e.items[0] && e.items[0].name === "빔프로젝터" && e.check.length >= 3 && q("#modal").textContent.includes("확인 필요"), e && JSON.stringify(e.check));
    await click('[data-act="m-close"]');
    // 키 없을 때: 키워드 방식으로
    const k = localStorage.getItem("__gkey"); localStorage.removeItem("__gkey");
    U.chat = []; U.chatOpen = true; ask("금요일에 빔프로젝터 빌릴 수 있어?"); await sl(100); await waitChat();
    const f = U.chat[U.chat.length - 1];
    ok("AI 연결 실패 → 키워드 방식으로 답", !f.src.includes("AI") && f.t.includes("빔프로젝터"));
    localStorage.setItem("__gkey", k); U.chat = []; U.chatOpen = false; render();
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  window.__done = 1;
  return out.join("\n");
})()
