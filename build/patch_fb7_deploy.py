# -*- coding: utf-8 -*-
"""12/07 2차 수정의 배포판 쪽: 사진을 Google Drive에 올리기(서버 uploadPhoto + 화면 putPhoto), Code.gs 낱말(수령 시간·전달 시각).
patch_fb5 다음(build_fb.py가 부름). 입력 파일은 매번 새로 만들어짐."""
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

# 서버
box, rep = patcher(open(GS, encoding="utf-8").read())
assert "loginPw" in box["t"] and "uploadPhoto" not in box["t"], "fb5 결과에서 시작해야 함"
rep('"받을 시간 ~ 반납 기한: "', '"수령 시간 ~ 반납 기한: "')
rep('"받을 시간", "반납 기한"', '"수령 시간", "반납 기한"')
rep('"내어 준 시각"', '"전달 시각"')
rep('''/* ---------- 사람이 읽는 시트 ---------- */''', r'''/* ---------- 사진(고가 물품 전달·반납) ---------- */
function photoFolder_() {
  let id = PROPS.getProperty("PHOTO_DIR"), f = null;
  if (id) { try { f = DriveApp.getFolderById(id); if (f.isTrashed()) f = null; } catch (e) { f = null; } }
  if (!f) { f = DriveApp.createFolder("빌림톡_사진"); PROPS.setProperty("PHOTO_DIR", f.getId()); }
  return f;
}
function uploadPhoto(token, dataUrl, name) {   // 위원만. 1280px로 줄인 JPEG를 받아 Drive 폴더에 저장, 링크가 있는 사람 보기 → 썸네일 주소를 돌려줌
  try {
    const s = findSession_(token); if (!s) return { ok: false, relogin: true, error: "로그인이 풀렸어요." };
    if (s.role !== "staff") return { ok: false, error: "위원만 사진을 올릴 수 있어요." };
    const m = /^data:(image\/(?:jpeg|png|webp));base64,(.+)$/.exec(String(dataUrl || "")); if (!m) return { ok: false, error: "사진 형식이 아니에요." };
    const bytes = Utilities.base64Decode(m[2]); if (bytes.length > 4e6) return { ok: false, error: "사진이 너무 커요(4MB 넘음)." };
    const file = photoFolder_().createFile(Utilities.newBlob(bytes, m[1], String(name || "photo.jpg").replace(/[\\/:*?"<>|]/g, "_").slice(0, 80)));
    file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
    return { ok: true, id: file.getId(), url: "https://drive.google.com/thumbnail?id=" + file.getId() + "&sz=w1280" };
  } catch (e) { return { ok: false, error: e.message }; }
}

/* ---------- 사람이 읽는 시트 ---------- */''')
open(GS, "w", encoding="utf-8").write(box["t"])

# 화면
box, rep = patcher(open(HTML, encoding="utf-8").read())
rep('function putPhoto(dataUrl, name, ok, fail) { ok(dataUrl); }   // 배포판에서는 서버(Google Drive)에 올리고 주소를 받음',
    'function putPhoto(dataUrl, name, ok, fail) {   // 서버(Google Drive 빌림톡_사진 폴더)에 올리고 주소를 받음\n  srv().withSuccessHandler(r => { if (r.ok) ok(r.url); else if (r.relogin) doLogout(true); else fail(r.error || "실패"); }).withFailureHandler(e => fail(e.message)).uploadPhoto(U.me.token, dataUrl, name);\n}')
open(HTML, "w", encoding="utf-8").write(box["t"])
for fn in ["index.html", "Code.gs"]:
    shutil.copy(os.path.join(HERE, "deploy", fn), os.path.join(VAULT_DIR, fn))
print("patched fb7: 사진 업로드·낱말 (볼트 복사)")
