(async () => {
  const out = window.__out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(200); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const DBS = () => JSON.parse(window.__DB.state);
  const login = async (pw) => { if (me()) { await click('[data-act="logout"]'); await sl(200); } U.lmode = "login"; render(); q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300); if (pw) { await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300); } };
  try {
    // 위원으로 시드 장부 만들기
    await login(true);
    U.confirmReset = true; q('[data-act="reset"]').click(); await sl(400);
    const full = DBS(), L4 = full.loans.find(l => l.id.endsWith("-04")), bpStaff = avail("빔프로젝터", L4.pickup, L4.due), ver0 = window.__DB.ver;
    ok("위원은 전체 연락처를 봄", JSON.stringify(S).includes("010-0000-0003"));
    // 학생으로 로그인
    await login(false);
    ok("학생 로그인", me() && !isStaff());
    const sj = JSON.stringify(S);
    ok("학생 장부에 남의 연락처·이름 없음", !sj.includes("010-0000-0003") && !sj.includes("박가상") && !sj.includes("park.gasang"));
    ok("남의 건은 가려진 채 물품·날짜만", S.loans.filter(l => l.hidden).length === full.loans.length && S.loans.every(l => l.items && l.pickup));
    ok("위원 명단·알림 주소 비움, 남의 문의 없음", S.rules.staff.length === 0 && S.rules.alertMails.length === 0 && S.inquiries.length === 0);
    ok("남은 개수 계산은 위원과 같음", avail("빔프로젝터", L4.pickup, L4.due) === bpStaff, bpStaff + "");
    // 정상 신청·고치기·취소
    await click('[data-act="tab"][data-tab="apply"]'); U.cart = { "우산": 1 }; U.form = {}; render(); await click('[data-act="submit"]'); await sl(400);
    let mine = DBS().loans.filter(l => l.email === "tester@uos.ac.kr");
    ok("학생 신청이 서버에 저장", mine.length === 1 && mine[0].status === "신청됨" && mine[0].name === "테스터", mine.length + "");
    const id = mine[0].id;
    await click('[data-act="mine-edit"][data-id="' + id + '"]'); U.cart["우산"] = 2; render(); await click('[data-act="submit"]'); await sl(400);
    ok("자기 신청 고치기 저장", DBS().loans.find(l => l.id === id).items[0].qty === 2);
    // 공격 1: 남의 연체 건을 반납 완료로
    const L3 = S.loans.find(l => l.id.endsWith("-03")); Object.assign(L3, { hidden: false, status: "반납 완료", email: "tester@uos.ac.kr" }); save(); await sl(800);
    ok("공격: 남의 건 반납 처리 → 무시", DBS().loans.find(l => l.id === L3.id).status === "대여 중");
    ok("화면도 서버 값으로 되돌림", S.loans.find(l => l.id === L3.id).status === "대여 중" && q("#toast").textContent.includes("저장되지 않았어요"));
    // 공격 2: 위원 명단에 자기 넣기
    S.rules.staff = ["tester@uos.ac.kr"]; S.rules.fee = 0; save(); await sl(800);
    ok("공격: 위원 명단·연체료 바꾸기 → 무시", !DBS().rules.staff.includes("tester@uos.ac.kr") && DBS().rules.fee === 1000);
    // 공격 3: 자기 신청을 스스로 확정·대여 중으로
    S.loans.find(l => l.id === id).status = "확정"; save(); await sl(800);
    ok("공격: 스스로 확정 → 무시", DBS().loans.find(l => l.id === id).status === "신청됨");
    // 공격 4: 남의 이름으로 새 건, 대여 중 상태로 새 건
    S.loans.push({ id: "R-HACK-01", email: "victim@uos.ac.kr", source: "웹", status: "신청됨", items: [{ name: "앰프", qty: 1 }], pickup: S.now + 864e5, due: S.now + 2 * 864e5, created: S.now, name: "x", org: "x", phone: "x" });
    S.loans.push({ id: "R-HACK-02", email: "tester@uos.ac.kr", source: "웹", status: "대여 중", items: [{ name: "앰프", qty: 1 }], pickup: S.now, due: S.now + 864e5, created: S.now, name: "x", org: "x", phone: "x" });
    save(); await sl(800);
    ok("공격: 남의 메일로 새 건·대여 중 새 건 → 무시", !DBS().loans.some(l => l.id.startsWith("R-HACK")));
    // 공격 5: 장부 통째 지우기
    S.loans = []; S.items = []; save(); await sl(800);
    ok("공격: 장부 비우기 → 무시", DBS().loans.length === full.loans.length + 1 && DBS().items.length === full.items.length);
    // 정상 취소
    await sl(300); await click('[data-act="tab"][data-tab="mine"]'); U.sel = id; render();
    await click('[data-act="mine-cancel"][data-id="' + id + '"]'); q("#m-cdetail").value = "행사 취소"; await click('[data-act="m-ok"]'); await sl(500);
    ok("자기 신청 취소 저장", DBS().loans.find(l => l.id === id).status === "취소" && DBS().loans.find(l => l.id === id).reason === "신청자가 취소 · 행사 취소");
    // 위원 모드로 바꾸면 전체
    await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(400);
    ok("위원 모드 전환 → 전체 장부", isStaff() && JSON.stringify(S).includes("010-0000-0003") && !S.loans.some(l => l.hidden));
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
