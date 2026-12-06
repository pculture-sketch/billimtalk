# -*- coding: utf-8 -*-
"""레드팀 ① 대응(12/07 사용자 승인): 학생 세션은
- 받을 때: 남의 신청은 물품·날짜·상태만 남기고 이름·단체·연락처·메모 등을 가린 장부를 받음(문의는 자기 것만, 위원 명단·알림 주소 비움)
- 보낼 때: 서버가 자기 신청의 추가·고치기·취소와 자기 문의만 받아 서버 장부에 합침(규칙·물품·남의 건·위원 전용 칸은 무시)
위원 세션은 지금처럼 전체. patch_fb7 다음(build_fb.py가 부름). 서버 블록은 @@SEC_START~END로 표시해 미리보기 가짜 서버도 같은 코드를 씀."""
import io, os, sys, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트\빌림톡_배포판"
HTML = os.path.join(HERE, "deploy", "index.html"); GS = os.path.join(HERE, "deploy", "Code.gs")

def patcher(text):
    box = {"t": text}
    def rep(old, new, count=1):
        n = box["t"].count(old)
        assert n == count, f"anchor {n}회(기대 {count}): {old[:80]!r}"
        box["t"] = box["t"].replace(old, new)
    return box, rep

SEC = r'''/* @@SEC_START — 학생에게 보내는 장부 / 학생이 보낸 장부 합치기 */
const STAFF_ONLY_ = ["outAt", "returnedAt", "cond", "photos", "photoOut", "photoIn", "lateDays", "lateFee", "rejectedAt"];
function viewFor_(json, sess) {   // 학생: 남의 개인정보를 가린 장부
  if (!json || !sess || sess.role === "staff") return json;
  const S = JSON.parse(json), me = sess.email;
  S.loans = (S.loans || []).map(l => l.email === me ? l : { id: l.id, hidden: true, email: "", org: "", name: "", phone: "", items: l.items, pickup: l.pickup, due: l.due, status: l.status, created: l.created, deadline: l.deadline, source: l.source, outAt: l.outAt, returnedAt: 0, promotedAt: l.promotedAt, memo: "", msg: "", reason: "", cond: "", photos: [], extras: [], conds: [], lateDays: 0, lateFee: 0 });
  S.inquiries = (S.inquiries || []).filter(q => q.email === me);
  S.rules = Object.assign({}, S.rules, { staff: [], alertMails: [] });
  return JSON.stringify(S);
}
function mergeStudent_(curJson, incJson, me) {   // 학생 저장: 자기 신청(추가·고치기·취소)·자기 문의만 반영. {json, dropped}
  const C = JSON.parse(curJson), I = JSON.parse(incJson), byId = {}, ids = {};
  let dropped = 0;
  (C.loans || []).forEach(l => byId[l.id] = l);
  const R = C.rules || {}, autoOk = n => R.autoOn && (n.items || []).every(i => { const it = (C.items || []).find(x => x.name === i.name); return it && (R.autoCats || []).includes(it.cat); });
  const loans = (C.loans || []).map(o => {
    const n = (I.loans || []).find(x => x.id === o.id);
    if (!n) { dropped++; return o; }   // 학생 화면에는 모든 건(가린 건 포함)이 있으므로 빠졌다면 지우려 한 것
    if (n.hidden || JSON.stringify(n) === JSON.stringify(o)) return o;
    if (o.email !== me || !["대기", "신청됨", "확정"].includes(o.status)) { dropped++; return o; }   // 남의 건, 이미 전달·반납된 건
    const ok = n.status === o.status || n.status === "신청됨" || (n.status === "취소" && /^신청자가 취소/.test(n.reason || ""));   // 그대로 고치기 · 다시 확인 받기(확정→신청됨) · 대기에서 올라감 · 직접 취소
    if (!ok) { dropped++; return o; }
    const m = Object.assign({}, n, { id: o.id, email: me, source: o.source, created: o.created });
    STAFF_ONLY_.forEach(k => { m[k] = o[k]; });
    return m;
  });
  (I.loans || []).forEach(n => {
    if (n.hidden || byId[n.id] || ids[n.id]) return; ids[n.id] = 1;
    if (n.email !== me || n.source !== "웹" || !(["신청됨", "대기"].includes(n.status) || n.status === "확정" && autoOk(n))) { dropped++; return; }
    const m = Object.assign({}, n); STAFF_ONLY_.forEach(k => { delete m[k]; }); m.photos = []; loans.push(m);
  });
  const qIds = {}; (C.inquiries || []).forEach(q => qIds[q.id] = 1);
  const inq = (C.inquiries || []).concat((I.inquiries || []).filter(q => !qIds[q.id] && q.email === me && !q.answer));
  const out = Object.assign({}, C, { loans, inquiries: inq, seq: Math.max(+C.seq || 1, +I.seq || 1), qseq: Math.max(+C.qseq || 1, +I.qseq || 1) });
  return { json: JSON.stringify(out), dropped };
}
/* @@SEC_END */
'''

# ---------- 서버 ----------
box, rep = patcher(open(GS, encoding="utf-8").read())
assert "uploadPhoto" in box["t"] and "@@SEC_START" not in box["t"], "fb7 결과에서 시작해야 함"
rep('''/* ---------- 상태 ---------- */''', SEC + '''/* ---------- 상태 ---------- */''')
rep('''  if (me) { const st = readState_(); r.state = st.json; r.ver = st.ver; r.profile = profile_(findUser_(s.email)); }''',
    '''  if (me) { const st = readState_(); r.state = viewFor_(st.json, s); r.ver = st.ver; r.profile = profile_(findUser_(s.email)); }''')
rep('''  return { ok: true, ver: st.ver, state: st.json };
}''', '''  return { ok: true, ver: st.ver, state: viewFor_(st.json, s) };
}''')
rep('''    if (cur.json && cur.ver !== +ver) return { ok: false, conflict: true, state: cur.json, ver: cur.ver };
    let obj; try { obj = JSON.parse(json); } catch (e) { return { ok: false, error: "저장 형식 오류" }; }
    const newVer = writeState_(json);''', '''    if (cur.json && cur.ver !== +ver) return { ok: false, conflict: true, state: viewFor_(cur.json, s), ver: cur.ver };
    let obj, dropped = 0; try { obj = JSON.parse(json); } catch (e) { return { ok: false, error: "저장 형식 오류" }; }
    if (s.role !== "staff" && cur.json) { const mg = mergeStudent_(cur.json, json, s.email); json = mg.json; dropped = mg.dropped; obj = JSON.parse(json); }   // 학생은 자기 신청만
    const newVer = writeState_(json);''')
rep('''    return { ok: true, ver: newVer };
  } finally { lock.releaseLock(); }''', '''    return dropped ? { ok: true, ver: newVer, fixed: true, state: viewFor_(json, s) } : { ok: true, ver: newVer };
  } finally { lock.releaseLock(); }''')
rep('''  return { ok: true, token, email, role, profile: profile_(u), state: st.json, ver: st.ver, cfg: cfg_({ email, role }) };''',
    '''  return { ok: true, token, email, role, profile: profile_(u), state: viewFor_(st.json, { email, role }), ver: st.ver, cfg: cfg_({ email, role }) };''')
rep('''  return { ok: true, role: "staff", cfg: cfg_({ role: "staff" }) };''',
    '''  const st = readState_();
  return { ok: true, role: "staff", cfg: cfg_({ role: "staff" }), state: st.json, ver: st.ver };   // 위원 모드가 되면 가리지 않은 전체 장부''')
open(GS, "w", encoding="utf-8").write(box["t"])

# ---------- 화면 ----------
box, rep = patcher(open(HTML, encoding="utf-8").read())
rep('if (r.ok) { U.me.role = "staff"; if (r.cfg) CFG = r.cfg;', 'if (r.ok) { U.me.role = "staff"; if (r.cfg) CFG = r.cfg; if (r.state) applyState(JSON.parse(r.state), r.ver);')
rep('if (r.ok) { VER = r.ver; if (dirty) flush(); }',
    'if (r.ok) { VER = r.ver; if (r.fixed && r.state && !dirty) { applyState(JSON.parse(r.state), r.ver); render(); toast("내 신청이 아닌 변경은 저장되지 않았어요."); } if (dirty) flush(); }')
open(HTML, "w", encoding="utf-8").write(box["t"])
for fn in ["index.html", "Code.gs"]:
    shutil.copy(os.path.join(HERE, "deploy", fn), os.path.join(VAULT_DIR, fn))
print("patched fb9: 학생 장부 가리기·합치기")
