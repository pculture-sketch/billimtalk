(async () => {
  const out = window.__out = [], errs = [];
  window.addEventListener("error", e => errs.push(e.message));
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const q = s => document.querySelector(s);
  const click = async s => { const b = typeof s === "string" ? q(s) : s; if (!b) throw new Error("없음: " + s); b.click(); await sl(120); };
  const ok = (name, cond, info) => out.push((cond ? "OK  " : "FAIL") + " " + name + (info ? " · " + info : ""));
  const err = () => (q(".err") || {}).textContent || "";
  const step = async (mode) => { U.lmode = mode; U.auth = null; U.authErr = ""; render(); };
  try {
    if (me()) { await click('[data-act="logout"]'); await sl(200); }
    ok("로그인 화면(탭: 로그인·회원가입)", q(".actabs") && q("#ac-email") && q("#ac-pw") && !q("#ac-keep") && q("main").textContent.includes("창을 닫으면 로그아웃"));
    // 로그인 실패
    q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "wrongpass"; await click('[data-act="ac-login"]'); await sl(200);
    ok("틀린 비밀번호", err().includes("비밀번호가 맞지 않아요") && err().includes("남은 기회 4번"), err());
    ok("메일 칸 유지", q("#ac-email").value === "tester@uos.ac.kr");
    q("#ac-email").value = "someone@gmail.com"; q("#ac-pw").value = "x"; await click('[data-act="ac-login"]');
    ok("학교 메일 아니면 막음", err().includes("학교 메일"));
    // 회원가입
    await click('[data-act="ac-mode"][data-m="signup"]');
    ok("가입 1단계", q("#ac-email") && q(".acsteps span.now").textContent.includes("학교 메일"));
    q("#ac-email").value = "tester@uos.ac.kr"; await click('[data-act="ac-send"]'); await sl(200);
    ok("이미 가입한 메일 → 로그인으로", U.lmode === "login" && err().includes("이미 가입한 메일"), err());
    await click('[data-act="ac-mode"][data-m="signup"]');
    const NEW = "new" + Date.now().toString(36) + "@uos.ac.kr";
    q("#ac-email").value = NEW; await click('[data-act="ac-send"]'); await sl(200);
    ok("가입 2단계(코드)", U.auth && U.auth.step === "code" && q("#ac-code"));
    q("#ac-code").value = "111111"; await click('[data-act="ac-verify"]'); await sl(200);
    ok("틀린 코드", err().includes("코드가 맞지 않아요"), err());
    q("#ac-code").value = "123456"; await click('[data-act="ac-verify"]'); await sl(200);
    ok("가입 3단계(정보·비밀번호)", U.auth.step === "set" && q("#ac-name") && q("#ac-pw2"));
    q("#ac-name").value = ""; q("#ac-phone").value = "010-3333-4444"; q("#ac-pw").value = "abcd1234"; q("#ac-pw2").value = "abcd1234"; await click('[data-act="ac-done"]');
    ok("이름 없으면 막음", err().includes("이름과 연락처"));
    q("#ac-name").value = "새가상"; q("#ac-org").value = "풍물패 얼쑤"; q("#ac-pw").value = "abc"; q("#ac-pw2").value = "abc"; await click('[data-act="ac-done"]');
    ok("짧은 비밀번호 막음(입력값 유지)", err().includes("8자 이상") && q("#ac-name").value === "새가상" && q("#ac-org").value === "풍물패 얼쑤");
    q("#ac-pw").value = "abcd1234"; q("#ac-pw2").value = "abcd9999"; await click('[data-act="ac-done"]');
    ok("비밀번호 확인 불일치", err().includes("서로 달라요"));
    ok("동의 칸(필수·항목·목적·보관)", q("#ac-agree") && !q("#ac-agree").checked && ["필수", "항목", "목적", "보관"].every(k => q(".consent").textContent.includes(k)));
    q("#ac-pw").value = "abcd1234"; q("#ac-pw2").value = "abcd1234"; await click('[data-act="ac-done"]'); await sl(200);
    ok("동의 안 하면 가입 막음", !me() && err().includes("동의해 주세요"), err());
    q("#ac-agree").checked = true; q("#ac-pw").value = "abcd1234"; q("#ac-pw2").value = "abcd1234"; await click('[data-act="ac-done"]'); await sl(300);
    ok("가입 완료 → 로그인", me() && me().email === NEW && U.me.profile.name === "새가상", me() && me().email);
    ok("자동 로그인 없음(표는 이 탭에만)", !localStorage.getItem(AKEY) && !!sessionStorage.getItem(AKEY));
    await click('[data-act="tab"][data-tab="apply"]');
    ok("신청서 자동 채움", q("#f-name").value === "새가상" && q("#f-org").value === "풍물패 얼쑤" && q("#f-phone").value === "010-3333-4444");
    // 로그아웃 → 로그인(유지 끔)
    await click('[data-act="logout"]'); await sl(200);
    ok("로그아웃 → 로그인 화면, 메일 칸 비움", !me() && U.lmode === "login" && q("#ac-email").value === "", q("#ac-email") && q("#ac-email").value); q("#ac-email").value = NEW;
    q("#ac-pw").value = "abcd1234"; await click('[data-act="ac-login"]'); await sl(300);
    ok("다시 로그인(직접 입력)", me() && me().email === NEW && !localStorage.getItem(AKEY));
    await click('[data-act="logout"]'); await sl(200);
    // 비밀번호 찾기
    await click('[data-act="ac-mode"][data-m="reset"]');
    q("#ac-email").value = "nobody@uos.ac.kr"; await click('[data-act="ac-send"]'); await sl(200);
    ok("가입 안 한 메일 찾기 막음", err().includes("가입하지 않은 메일"));
    q("#ac-email").value = NEW; await click('[data-act="ac-send"]'); await sl(200);
    q("#ac-code").value = "123456"; await click('[data-act="ac-verify"]'); await sl(200);
    ok("찾기 3단계(이름 칸 없음)", U.auth.step === "set" && !q("#ac-name") && q("#ac-pw"));
    q("#ac-pw").value = "newpass99"; q("#ac-pw2").value = "newpass99"; await click('[data-act="ac-done"]'); await sl(300);
    ok("비밀번호 바꾸고 로그인", me() && me().email === NEW);
    await click('[data-act="logout"]'); await sl(200);
    q("#ac-email").value = NEW; q("#ac-pw").value = "abcd1234"; await click('[data-act="ac-login"]'); await sl(200);
    ok("옛 비밀번호 안 됨", !me() && err().includes("맞지 않아요"));
    q("#ac-pw").value = "newpass99"; await click('[data-act="ac-login"]'); await sl(300);
    ok("새 비밀번호 됨", me() && me().email === NEW);
    // 위원 모드
    await click('[data-act="pw-open"]'); q("#st-pw").value = "1234"; await click('[data-act="staff-login"]'); await sl(300);
    ok("위원 모드 그대로 동작", isStaff() && U.tab === "board");
    // Enter 키
    await click('[data-act="logout"]'); await sl(200);
    q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234";
    q("#ac-pw").dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true })); await sl(400);
    ok("비밀번호 칸에서 Enter로 로그인", me() && me().email === "tester@uos.ac.kr");
    // 잠금(5번)
    await click('[data-act="logout"]'); await sl(200);
    for (let i = 0; i < 5; i++) { q("#ac-email").value = NEW; q("#ac-pw").value = "bad-" + i; await click('[data-act="ac-login"]'); await sl(150); }
    q("#ac-pw").value = "newpass99"; await click('[data-act="ac-login"]'); await sl(200);
    ok("5번 틀리면 잠김(맞는 비밀번호도)", !me() && err().includes("잠겼어요"), err());
    delete window.__DB.fails[NEW];
    q("#ac-email").value = "tester@uos.ac.kr"; q("#ac-pw").value = "test1234"; await click('[data-act="ac-login"]'); await sl(300);
  } catch (e) { out.push("ERROR " + e.message + " " + (e.stack || "").split("\n")[1]); }
  out.push("콘솔 오류: " + (errs.length ? errs.join(" | ") : "0"));
  return out.join("\n");
})()
