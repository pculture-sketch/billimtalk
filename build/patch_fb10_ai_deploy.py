# -*- coding: utf-8 -*-
"""레드팀 ② 대응: 실제 AI(Gemini) 연결 — 서버(Code.gs)와 배포판 화면. patch_fb9 다음.
키는 코드에 넣지 않고 Apps Script '스크립트 속성' GEMINI_KEY에 둔다. 프롬프트·스키마는 @@AI_START~END 블록(미리보기 가짜 서버도 같은 코드 사용)."""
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

AI = r'''/* @@AI_START — Gemini에 보낼 지시문·응답 형식(AI는 '이해'만, 숫자는 장부가 계산) */
const AI_MODEL = "gemini-3.5-flash-lite";   // 12/07: 2.5 계열은 새 키에서 404
function aiCtx_(nowMs, names) {   // nowMs = 한국 시각만큼 더한 값(화면이 S.now + 9시간을 보냄) → UTC 값으로 읽어 서버 시간대와 상관없이 한국 날짜
  const k = new Date(+nowMs || Date.now() + 9 * 36e5), p = n => String(n).padStart(2, "0"), W = "일월화수목금토";
  const f = t => { const x = new Date(t); return x.getUTCFullYear() + "-" + p(x.getUTCMonth() + 1) + "-" + p(x.getUTCDate()) + "(" + W[x.getUTCDay()] + ")"; };
  const mon = k.getTime() - ((k.getUTCDay() + 6) % 7) * 864e5, cal = [];   // 이번 주 월요일부터 3주 달력
  for (let i = 0; i < 21; i++) cal.push((i % 7 === 0 ? (i === 0 ? "이번 주: " : i === 7 ? " / 다음 주: " : " / 다다음 주: ") : " ") + f(mon + i * 864e5).slice(5));
  return { today: f(k.getTime()), cal: cal.join(""), names: names || [] };
}
const AI_CHAT_SCHEMA = { type: "OBJECT", properties: {
  intent: { type: "STRING", enum: ["availability", "item_info", "rule", "broken", "other"] },
  items: { type: "ARRAY", items: { type: "STRING" } }, date: { type: "STRING" },
  rule: { type: "STRING", enum: ["연장", "연체료", "당일", "시간", "자격", "신청기간", "위치", "없음"] } }, required: ["intent", "items", "date", "rule"] };
const AI_DM_SCHEMA = { type: "OBJECT", properties: {
  name: { type: "STRING" }, org: { type: "STRING" }, phone: { type: "STRING" },
  items: { type: "ARRAY", items: { type: "OBJECT", properties: { catalog: { type: "STRING" }, asked: { type: "STRING" }, qty: { type: "INTEGER" } }, required: ["catalog", "asked", "qty"] } },
  pickupDate: { type: "STRING" }, pickupTime: { type: "STRING" }, returnDate: { type: "STRING" }, returnTime: { type: "STRING" },
  check: { type: "ARRAY", items: { type: "STRING" } } }, required: ["name", "org", "phone", "items", "pickupDate", "pickupTime", "returnDate", "returnTime", "check"] };
function aiChatPrompt_(q, c) {
  return "너는 서울시립대학교 물품 대여 서비스 '빌림톡' 챗봇의 '질문 이해' 단계다. 답을 쓰지 말고, 학생의 질문을 정해진 JSON으로 분류만 한다.\n" +
    "오늘: " + c.today + "\n달력(주는 월~일): " + c.cal + "\n날짜 규칙: \'X요일\'만 있으면 오늘 이후 가장 가까운 X요일, \'이번 주 X요일\'은 이번 주 줄, \'다음 주 X요일\'은 다음 주 줄의 X요일, \'내일\'·\'모레\'는 오늘 기준\n물품 목록(이 이름 그대로만 씀): " + c.names.join(", ") + "\n\n" +
    "- intent: availability(어떤 날 빌릴 수 있는지, 남은 개수, 몇 개 있는지) / item_info(사용법, 규격·크기·모델, 유의사항, 연결 조건, 필름 가격) / rule(대여 규칙 질문) / broken(고장·파손·분실 알림) / other(그 밖, 물품·규칙으로 답할 수 없는 것)\n" +
    "- items: 질문이 가리키는 물품을 목록의 정확한 이름으로. '마이크'처럼 여러 물품에 해당하면 해당하는 것을 모두(최대 4개). 목록에 없으면 빈 배열. 지어내지 말 것\n" +
    "- date: 날짜가 나오면 YYYY-MM-DD('내일', '이번 주 금요일', '12/9', '다음 주 화요일'을 오늘 기준으로 해석). 없으면 빈 문자열\n" +
    "- rule: intent가 rule일 때 하나(연장=대여 기간 늘리기, 연체료=늦은 반납, 당일=오늘 신청해서 오늘 받기, 시간=받기·반납 가능한 시간·요일, 자격=누가 빌릴 수 있나, 신청기간=며칠 전에 신청하나, 위치=어디서 받나). 아니면 '없음'\n- rule은 질문이 위 7가지 중 하나와 정확히 같은 것을 물을 때만 고른다. 비슷해 보여도 다른 질문(친구에게 다시 빌려주기, 학교 밖으로 가져가기, 환불, 예약 변경 방법 등)은 intent를 other로 한다. 애매하면 other\n\n" +
    "질문: " + String(q).slice(0, 300);
}
function aiDMPrompt_(text, c) {
  return "너는 '빌림톡' 위원 화면의 'DM 신청서 정리' 단계다. 인스타그램 DM 글에서 대여 신청서 칸을 뽑아 정해진 JSON으로만 답한다.\n" +
    "오늘: " + c.today + "\n달력(주는 월~일): " + c.cal + "\n날짜 규칙: \'X요일\'만 있으면 오늘 이후 가장 가까운 X요일, \'이번 주 X요일\'은 이번 주 줄, \'다음 주 X요일\'은 다음 주 줄의 X요일, \'내일\'·\'모레\'는 오늘 기준\n물품 목록: " + c.names.join(", ") + "\n\n" +
    "- 글에 없는 값은 지어내지 말고 빈 문자열로 두고, check에 빠진 것(예: '연락처', '반납 시각')을 적는다\n" +
    "- name: 신청자 이름, org: 단체명, phone: 연락처(글에 쓴 그대로)\n" +
    "- items: 물품마다 catalog(목록의 정확한 이름, 맞는 것이 없으면 빈 문자열), asked(DM에 쓴 말), qty(개수, 없으면 1이고 check에 '물품 개수')\n" +
    "- 날짜는 오늘 이후 가장 가까운 날로 해석해 YYYY-MM-DD, 시각은 24시간 HH:MM('오후 2시'=14:00, '2시 반'=14:30, '점심'처럼 모호하면 빈 문자열과 check)\n" +
    "- pickup = 받는(대여) 날짜·시각, return = 반납 날짜·시각. '하루'·'다음 날' 같은 표현은 받는 날 기준으로 계산\n\nDM 글:\n" + String(text).slice(0, 2000);
}
function aiCleanChat_(o, names) { o = o || {}; return { intent: o.intent || "other", items: (o.items || []).filter(n => names.includes(n)).slice(0, 4), date: /^\d{4}-\d{2}-\d{2}$/.test(o.date || "") ? o.date : "", rule: o.rule || "없음" }; }
function aiCleanDM_(o, names) { o = o || {}; const s = v => String(v || "").slice(0, 80);
  return { name: s(o.name), org: s(o.org), phone: s(o.phone), items: (o.items || []).slice(0, 15).map(i => ({ catalog: names.includes(i.catalog) ? i.catalog : "", asked: s(i.asked || i.catalog), qty: Math.max(1, Math.min(99, +i.qty || 1)) })),
    pickupDate: /^\d{4}-\d{2}-\d{2}$/.test(o.pickupDate || "") ? o.pickupDate : "", pickupTime: /^\d{1,2}:\d{2}$/.test(o.pickupTime || "") ? o.pickupTime : "",
    returnDate: /^\d{4}-\d{2}-\d{2}$/.test(o.returnDate || "") ? o.returnDate : "", returnTime: /^\d{1,2}:\d{2}$/.test(o.returnTime || "") ? o.returnTime : "", check: (o.check || []).map(s).slice(0, 10) }; }
const aiBody_ = (prompt, schema) => JSON.stringify({ contents: [{ role: "user", parts: [{ text: prompt }] }], generationConfig: { responseMimeType: "application/json", responseSchema: schema, temperature: 0, thinkingConfig: { thinkingLevel: "minimal" } } });
/* @@AI_END */
'''
SERVER = r'''/* ---------- AI(Gemini): 챗봇 질문 이해 · DM 정리 ---------- */
function gemini_(prompt, schema) {
  const key = PROPS.getProperty("GEMINI_KEY"); if (!key) throw new Error("AI 키가 없어요(스크립트 속성 GEMINI_KEY)");
  let r;
  for (const wait of [0, 2000, 4000]) {   // 무료 사용량 한도(429)·일시 오류(5xx)면 2초, 4초 뒤 다시
    if (wait) Utilities.sleep(wait);
    r = UrlFetchApp.fetch("https://generativelanguage.googleapis.com/v1beta/models/" + AI_MODEL + ":generateContent",
      { method: "post", contentType: "application/json", headers: { "x-goog-api-key": key }, muteHttpExceptions: true, payload: aiBody_(prompt, schema) });
    const c = r.getResponseCode(); if (c !== 429 && c < 500) break;
  }
  if (r.getResponseCode() !== 200) throw new Error("AI 응답 " + r.getResponseCode());
  return JSON.parse(JSON.parse(r.getContentText()).candidates[0].content.parts[0].text);
}
function aiLimit_(email, n) { const c = CacheService.getScriptCache(), k = "ai:" + email, v = +(c.get(k) || 0); if (v >= n) return false; c.put(k, String(v + 1), 600); return true; }
function itemNames_() { try { const j = readState_().json; return j ? (JSON.parse(j).items || []).map(i => i.name) : []; } catch (e) { return []; } }
function aiChat(token, q, nowMs) {   // 로그인한 누구나. 10분에 30번까지
  try { const s = findSession_(token); if (!s) return { ok: false, relogin: true };
    if (!aiLimit_(s.email, 30)) return { ok: false, error: "잠시 뒤에 다시 물어봐 주세요." };
    const names = itemNames_(); return { ok: true, data: aiCleanChat_(gemini_(aiChatPrompt_(q, aiCtx_(nowMs, names)), AI_CHAT_SCHEMA), names) };
  } catch (e) { return { ok: false, error: e.message }; }
}
function aiParseDM(token, text, nowMs) {   // 위원만
  try { const s = findSession_(token); if (!s) return { ok: false, relogin: true }; if (s.role !== "staff") return { ok: false, error: "위원만 쓸 수 있어요." };
    if (!aiLimit_(s.email, 60)) return { ok: false, error: "잠시 뒤에 다시 해 주세요." };
    const names = itemNames_(); return { ok: true, data: aiCleanDM_(gemini_(aiDMPrompt_(text, aiCtx_(nowMs, names)), AI_DM_SCHEMA), names) };
  } catch (e) { return { ok: false, error: e.message }; }
}
function testAI() {   // 편집기에서 실행: AI 키·연결 확인
  Logger.log(JSON.stringify(gemini_(aiChatPrompt_("금요일에 빔프로젝터 빌릴 수 있어?", aiCtx_(Date.now() + 9 * 36e5, itemNames_())), AI_CHAT_SCHEMA)));
}

/* ---------- 사람이 읽는 시트 ---------- */'''

box, rep = patcher(open(GS, encoding="utf-8").read())
assert "@@SEC_START" in box["t"] and "@@AI_START" not in box["t"], "fb9 결과에서 시작해야 함"
rep('''/* ---------- 사람이 읽는 시트 ---------- */''', AI + SERVER)
rep(''' * 위원 비밀번호: 프로젝트 설정 > 스크립트 속성 STAFF_PW (없으면 1234)''',
    ''' * 위원 비밀번호: 프로젝트 설정 > 스크립트 속성 STAFF_PW (없으면 1234)
 * AI(Gemini) 키: 프로젝트 설정 > 스크립트 속성 GEMINI_KEY (없으면 챗봇·DM 정리가 키워드 방식으로 동작)''')
open(GS, "w", encoding="utf-8").write(box["t"])

box, rep = patcher(open(HTML, encoding="utf-8").read())
rep('function aiCall(fn, arg, cb) { cb(null); }   // 배포판: 서버(Gemini)에 물음. 실패하면 null → 키워드 방식',
    'function aiCall(fn, arg, cb) {   // 서버(Gemini)에 물음. 실패·키 없음이면 null → 키워드 방식으로 답함\n  if (!srv() || !U.me) { cb(null); return; }\n  srv().withSuccessHandler(r => cb(r && r.ok ? r.data : null)).withFailureHandler(() => cb(null))[fn](U.me.token, arg, S.now + 9 * 36e5);\n}')
open(HTML, "w", encoding="utf-8").write(box["t"])
for fn in ["index.html", "Code.gs"]:
    shutil.copy(os.path.join(HERE, "deploy", fn), os.path.join(VAULT_DIR, fn))
print("patched fb10 deploy: AI 연결")
