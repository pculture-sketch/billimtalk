# -*- coding: utf-8 -*-
"""빌림톡 프로토타입 → A안(Mazer 스타일) 생성. 기능 JS는 그대로, CSS·골격·메뉴 렌더만 바꾼다."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SRC = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트\빌림톡_프로토타입.html"
DST = r"C:\Users\박문화\Obsidian Vault\대학 수업\26년도 2학기 (4-1)\5. 실무활용과 스마트비즈니스(ai)\AI실무활용 기말 프로젝트\빌림톡_프로토타입_A안_Mazer.html"

html = open(SRC, encoding="utf-8").read()

CSS = r"""
:root{--blue:#435ebe;--blue2:#3a51a6;--blue3:#5b74cf;--sky:#57caeb;--navy:#25396f;--line:#e6eaf3;--line2:#eef1f7;--bg:#f2f7ff;--txt:#607080;--head:#25396f;--sub:#8a96ad;--red:#dc3545;--orange:#f59e0b;--green:#198754;--teal:#0dcaf0;--purple:#9694ff;--cardsh:0 .5rem 1rem rgba(37,57,111,.06);--r:.7rem}
*{box-sizing:border-box}
body{margin:0;font-family:"Nunito","Noto Sans KR","Malgun Gothic",sans-serif;color:var(--txt);background:var(--bg);font-size:14px;line-height:1.5}
button,input,select,textarea{font-family:inherit;font-size:inherit}
/* --- 사이드바 (Mazer) --- */
#sidebar{position:fixed;left:0;top:0;bottom:0;width:200px;background:#fff;z-index:15;overflow-y:auto;transition:left .4s cubic-bezier(.22,1,.36,1);box-shadow:0 0 20px rgba(37,57,111,.05)}
.sb-head{padding:1.4rem 1.2rem .4rem;display:flex;align-items:center;gap:10px}
.brand{font-size:22px;font-weight:800;color:var(--head);display:flex;align-items:center;gap:10px}
.brand small{display:none}
.mark{display:inline-flex;gap:2px;align-items:flex-end;height:20px;padding:6px;background:var(--blue);border-radius:8px;box-sizing:content-box}.mark i{width:3px;background:#fff;height:100%;border-radius:1px}
.mark i:nth-child(2){height:70%}.mark i:nth-child(3){height:85%}.mark i:nth-child(4){height:55%}.mark i:nth-child(5){height:95%}
.sb-sub{padding:0 1.2rem;font-size:12px;color:var(--sub);line-height:1.4}
.fake{display:inline-block;margin:10px 1.2rem 0;background:#e0f5fb;color:#0b7a94;border-radius:20px;padding:2px 10px;font-size:12px;font-weight:600}
.menu{list-style:none;margin:1.2rem 0 0;padding:0 .8rem 2rem}
.menu .grp{display:block;padding:0 .8rem;margin:1.4rem 0 .6rem;font-size:12px;font-weight:700;color:var(--sub);letter-spacing:.5px}
.menu .grp:first-child{margin-top:.4rem}
.menu .sep{display:none}
.menu li{margin-top:.35rem}
.tab{width:100%;display:flex;align-items:center;gap:12px;background:none;border:0;border-radius:.5rem;padding:.6rem .8rem;cursor:pointer;color:var(--head);font-weight:600;font-size:14px;text-align:left;transition:background .25s}
.tab svg{width:18px;height:18px;flex:none;color:#7c8db5}
.tab:hover{background:#f0f1f5}
.tab.on{background:var(--blue);color:#fff}.tab.on svg{color:#fff}
.sb-x{display:none;position:absolute;right:14px;top:14px;border:0;background:none;font-size:22px;color:var(--sub);cursor:pointer}
/* --- 본문 영역 --- */
#wrap{margin-left:200px;min-height:100vh;display:flex;flex-direction:column}
.top{background:transparent;color:var(--txt)}
.top-in{max-width:1480px;margin:0 auto;width:100%;padding:16px 20px 0;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.burger{display:none;border:0;background:#fff;border-radius:.5rem;width:38px;height:38px;cursor:pointer;color:var(--head);font-size:20px;box-shadow:var(--cardsh)}
.clock{margin-left:auto;display:flex;align-items:center;gap:6px;font-size:13px;flex-wrap:wrap;background:#fff;border-radius:.6rem;padding:6px 8px 6px 14px;box-shadow:var(--cardsh)}
.clock b{font-weight:700;color:var(--head);margin-right:6px}
.clock button{background:#eef1f7;border:0;color:var(--head);border-radius:.4rem;padding:5px 10px;cursor:pointer;font-weight:600}
.clock button:hover{background:#dfe5f3}
main{max-width:1480px;margin:0 auto;width:100%;padding:16px 20px 40px}
h2{font-size:22px;margin:0 0 4px;color:var(--head);font-weight:800}h2 span{color:var(--head)}
.desc{color:var(--sub);margin:0 0 20px;font-size:13px}
/* KPI → Mazer 통계 카드 */
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:20px}
.kpi{background:#fff;border:2px solid transparent;border-radius:var(--r);padding:18px 18px 16px;cursor:pointer;text-align:left;box-shadow:var(--cardsh);position:relative;display:flex;flex-direction:column;gap:6px;transition:transform .2s,box-shadow .2s}
.kpi:hover{transform:translateY(-2px);box-shadow:0 .8rem 1.4rem rgba(37,57,111,.1)}
.kpi.on{border-color:var(--blue)}
.kpi::before{content:"";width:46px;height:46px;border-radius:.5rem;background:var(--purple) center/22px no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='%23fff'%3E%3Cpath d='M1 2.5A1.5 1.5 0 0 1 2.5 1h3A1.5 1.5 0 0 1 7 2.5v3A1.5 1.5 0 0 1 5.5 7h-3A1.5 1.5 0 0 1 1 5.5v-3zm8 0A1.5 1.5 0 0 1 10.5 1h3A1.5 1.5 0 0 1 15 2.5v3A1.5 1.5 0 0 1 13.5 7h-3A1.5 1.5 0 0 1 9 5.5v-3zm-8 8A1.5 1.5 0 0 1 2.5 9h3A1.5 1.5 0 0 1 7 10.5v3A1.5 1.5 0 0 1 5.5 15h-3A1.5 1.5 0 0 1 1 13.5v-3zm8 0A1.5 1.5 0 0 1 10.5 9h3a1.5 1.5 0 0 1 1.5 1.5v3a1.5 1.5 0 0 1-1.5 1.5h-3A1.5 1.5 0 0 1 9 13.5v-3z'/%3E%3C/svg%3E")}
.kpis .kpi:nth-child(2)::before{background-color:var(--sky)}.kpis .kpi:nth-child(3)::before{background-color:#5ddab4}.kpis .kpi:nth-child(5)::before{background-color:#7c8db5}
.kpi .n{font-size:26px;font-weight:800;color:var(--head);line-height:1.1;order:2}
.kpi .l{color:var(--sub);font-size:13px;font-weight:600;order:1;margin-top:4px}
.kpi.warn::before{background-color:#ff7976}.kpi.warn .n{color:var(--red)}
.kpi.amber::before{background-color:#ffb547}.kpi.amber .n{color:#d97706}
td:first-child{white-space:nowrap}
.cols{display:grid;grid-template-columns:minmax(0,2.6fr) minmax(280px,1fr);gap:16px;align-items:start}
.card{background:#fff;border:0;border-radius:var(--r);margin-bottom:20px;box-shadow:var(--cardsh)}
.card>h3{margin:0;padding:18px 22px 10px;font-size:16px;font-weight:800;color:var(--head);display:flex;align-items:center;gap:8px}
.card>h3 .cnt{color:var(--blue)}
.card>h3 .right{margin-left:auto;font-weight:500;font-size:12px;color:var(--sub)}
.card .body{padding:12px 22px 20px}
table{width:100%;border-collapse:collapse}
th{background:transparent;color:var(--head);font-weight:700;font-size:13px;text-align:left;padding:10px 8px;border-bottom:1px solid #dedede;white-space:nowrap}
td{padding:10px 8px;border-bottom:1px solid var(--line2);vertical-align:middle;font-size:13px}
tr:last-child td{border-bottom:0}
tr.hot td{background:#fff5f5}
.scroll{overflow-x:auto}
.badge{display:inline-block;border-radius:.35rem;padding:3px 9px;font-size:12px;font-weight:700;white-space:nowrap;border:0}
.b-req{color:#b45309;background:#fff3dc}
.b-ok{color:var(--blue);background:#e3e8fb}
.b-out{color:#0f6e4b;background:#dcf5ea}
.b-done{color:#6c757d;background:#eef1f7}
.b-no{color:#b02a37;background:#fde2e4}
.flag{color:var(--red);font-weight:700;font-size:12px}
.note{color:var(--sub);font-size:12px}
.fix{display:inline-block;margin-left:6px;color:#b45309;background:#fff3dc;border-radius:.35rem;padding:0 7px;font-size:11px;white-space:nowrap}
.st{display:inline-block;border-radius:.35rem;padding:3px 9px;font-size:12px;font-weight:700;white-space:nowrap;border:0}
.st.ok{color:#0f6e4b;background:#dcf5ea}.st.warn{color:#b45309;background:#fff3dc}.st.bad{color:#b02a37;background:#fde2e4}.st.na{color:#6c757d;background:#eef1f7}
.row3{display:grid;grid-template-columns:1fr 2fr 1fr;gap:10px}
.btn{border:1px solid var(--blue);background:var(--blue);color:#fff;border-radius:.4rem;padding:6px 14px;cursor:pointer;font-weight:700;white-space:nowrap;transition:background .2s}
.btn:hover{background:var(--blue2);border-color:var(--blue2)}
.btn.line{background:#fff;color:var(--blue)}.btn.line:hover{background:#e3e8fb}
.btn.gray{background:#fff;color:#607080;border-color:#ced4da}.btn.gray:hover{background:#f0f1f5}
.btn.red{background:#fff;color:var(--red);border-color:var(--red)}.btn.red:hover{background:#fde2e4}
.btn.big{padding:11px 22px;font-size:15px;border-radius:.5rem}
.btn.sm{padding:3px 9px;font-size:12px}
.acts{display:flex;gap:6px;flex-wrap:wrap}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{border:1px solid var(--line);background:#fff;border-radius:20px;padding:5px 13px;cursor:pointer;color:var(--txt);font-size:13px;font-weight:600}
.chip.on{background:var(--blue);border-color:var(--blue);color:#fff}
label.f{display:block;font-size:13px;color:var(--head);font-weight:700;margin-bottom:12px}
label.f input,label.f select,label.f textarea{display:block;width:100%;margin-top:5px;border:1px solid #dce7f3;border-radius:.4rem;padding:9px 12px;background:#fff;color:var(--txt);font-weight:400}
input:focus,select:focus,textarea:focus{outline:0;border-color:var(--blue)!important;box-shadow:0 0 0 .2rem rgba(67,94,190,.2)}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.items{max-height:430px;overflow:auto;border-top:1px solid var(--line2)}
.item{display:flex;align-items:center;gap:10px;padding:9px 22px;border-bottom:1px solid var(--line2)}
.item .nm{flex:1;min-width:0;color:var(--head);font-weight:600}.item .cat{font-size:11px;color:var(--sub);margin-right:6px;font-weight:400}
.item .left{font-size:13px;width:92px;text-align:right}
.item .left b{color:var(--blue)}.item.zero .left b{color:var(--red)}.item.zero .nm{color:#aab3c5}
.step{display:flex;align-items:center;gap:4px}
.step button{width:28px;height:28px;border:1px solid #dce7f3;background:#fff;border-radius:.4rem;cursor:pointer;font-weight:700;color:var(--head)}
.step button:disabled{opacity:.35;cursor:default}
.step span{width:24px;text-align:center;font-weight:700;color:var(--head)}
.viol{border:0;background:#fde2e4;color:#8b1e27;border-radius:.5rem;padding:12px 14px;margin-bottom:12px;font-size:13px}
.viol ul{margin:4px 0 0;padding-left:18px}
.info{border:0;background:#e3e8fb;color:var(--navy);border-radius:.5rem;padding:12px 14px;margin-bottom:12px}
.rules{margin:0;padding-left:18px;color:var(--txt);font-size:13px}
.steps{display:flex;margin:6px 0 16px;gap:4px}
.steps div{flex:1;text-align:center;padding:9px 4px;background:#eef1f7;color:var(--sub);font-size:13px;font-weight:700;border-radius:.4rem}
.steps div.did{background:#e3e8fb;color:var(--navy)}.steps div.now{background:var(--blue);color:#fff}
.steps div.rej{background:var(--red);color:#fff}
dl.kv{display:grid;grid-template-columns:110px 1fr;gap:6px 12px;margin:0}
dl.kv dt{color:var(--sub)}dl.kv dd{margin:0;color:var(--head);font-weight:600}
.empty{padding:28px;text-align:center;color:var(--sub)}
.q{border:1px solid var(--line2);border-radius:.5rem;padding:12px 14px;margin-bottom:10px}
.q .qq{font-weight:700;color:var(--head)}.q textarea{width:100%;margin:8px 0 6px;border:1px solid #dce7f3;border-radius:.4rem;padding:6px 8px;min-height:54px}
.q .ans{background:var(--bg);border-radius:.4rem;padding:6px 10px;margin-top:6px}
textarea.dm{width:100%;min-height:120px;border:1px solid #dce7f3;border-radius:.4rem;padding:8px 10px;margin-bottom:8px}
.fab{position:fixed;right:24px;bottom:24px;background:var(--blue);color:#fff;border:0;border-radius:28px;padding:13px 22px;font-weight:800;cursor:pointer;box-shadow:0 8px 20px rgba(67,94,190,.4);z-index:20}
.chat{position:fixed;right:24px;bottom:24px;width:370px;max-width:calc(100vw - 32px);height:540px;max-height:calc(100vh - 48px);background:#fff;border:0;border-radius:var(--r);box-shadow:0 12px 32px rgba(37,57,111,.25);display:flex;flex-direction:column;z-index:21}
.chat header{background:var(--blue);color:#fff;padding:13px 16px;font-weight:800;border-radius:var(--r) var(--r) 0 0;display:flex;align-items:center}
.chat header small{font-weight:400;opacity:.85;margin-left:8px;font-size:12px}
.chat header button{margin-left:auto;background:none;border:0;color:#fff;font-size:18px;cursor:pointer}
.msgs{flex:1;overflow:auto;padding:12px;background:var(--bg)}
.m{max-width:86%;margin-bottom:10px;padding:9px 12px;border-radius:12px;font-size:13px;white-space:pre-line}
.m.u{margin-left:auto;background:var(--blue);color:#fff;border-bottom-right-radius:3px}
.m.b{background:#fff;border:0;box-shadow:var(--cardsh);border-bottom-left-radius:3px}
.m .src{display:block;margin-top:5px;font-size:11px;color:var(--sub)}
.m .src.h{color:var(--red);font-weight:500}
.sugg{padding:8px 10px;display:flex;gap:6px;flex-wrap:wrap;border-top:1px solid var(--line2)}
.sugg button{border:0;background:#e3e8fb;color:var(--navy);border-radius:14px;padding:4px 11px;font-size:12px;cursor:pointer;font-weight:600}
.chat form{display:flex;border-top:1px solid var(--line)}
.chat form input{flex:1;border:0;padding:12px 14px;border-radius:0 0 0 var(--r)}.chat form button{border:0;background:var(--blue);color:#fff;padding:0 18px;font-weight:800;cursor:pointer;border-radius:0 0 var(--r) 0}
.ov{position:fixed;inset:0;background:rgba(37,57,111,.45);display:flex;align-items:center;justify-content:center;z-index:30;padding:16px}
.modal{background:#fff;border-radius:var(--r);width:520px;max-width:100%;max-height:92vh;overflow:auto;box-shadow:0 12px 40px rgba(0,0,0,.25)}
.modal h3{margin:0;padding:16px 20px;background:var(--blue);color:#fff;font-size:16px;font-weight:800;border-radius:var(--r) var(--r) 0 0}
.modal .body{padding:18px 20px}.modal .foot{padding:12px 20px;border-top:1px solid var(--line2);display:flex;justify-content:flex-end;gap:8px}
.toast{position:fixed;left:50%;bottom:32px;transform:translateX(-50%);background:var(--head);color:#fff;padding:11px 20px;border-radius:.5rem;z-index:40;font-size:13px;max-width:90vw;box-shadow:0 8px 20px rgba(0,0,0,.25)}
.radio{display:flex;gap:16px;margin:6px 0 12px}
.subtabs{display:flex;gap:6px;margin-bottom:12px}
@media(max-width:1199px){#sidebar{left:-200px}#sidebar.open{left:0}.sb-x{display:block}#wrap{margin-left:0}.burger{display:inline-flex;align-items:center;justify-content:center}.sb-ov{position:fixed;inset:0;background:rgba(37,57,111,.3);z-index:14}}
@media(max-width:980px){.kpis{grid-template-columns:repeat(2,1fr)}.cols{grid-template-columns:1fr}.clock{margin-left:0}}
"""

# 0) 색: Mazer 파란 계열 → 서울시립대 로고색(#084D9A, 로고 PNG에서 추출) 계열
PALETTE = [
    ("#435ebe", "#084d9a"), ("#3a51a6", "#063b78"), ("#5b74cf", "#2f6cb8"),   # 주색·hover·보조
    ("#25396f", "#0b2a5b"),                                                     # 제목 남색
    ("#e3e8fb", "#e4edf8"), ("#f2f7ff", "#f3f6fb"),                             # 연한 틴트·배경
    ("rgba(67,94,190,", "rgba(8,77,154,"), ("rgba(37,57,111,", "rgba(8,45,100,"),
    ("#9694ff", "#084d9a"), ("#57caeb", "#2a7bd5"), ("#5ddab4", "#3aa6a0"), ("#7c8db5", "#8a9bb8"),  # KPI 아이콘
    ("#e0f5fb", "#e4edf8"), ("#0b7a94", "#084d9a"),                             # '가상 데이터' 배지
    ("#dce7f3", "#cfdcec"),                                                     # 입력란 테두리
]
for a, b in PALETTE:
    CSS = CSS.replace(a, b)
CSS += """
/* 학교 로고 */
.sb-head{padding:1.2rem 1.2rem .3rem;flex-direction:column;align-items:flex-start;gap:8px}
.sb-head img{width:75px;height:auto;display:block}
.brand{font-size:20px;letter-spacing:-.3px}
"""
# 0-2) 밀도·분위기: Wix 템플릿 느낌(흰 바탕, 상자·그림자 최소, 얇은 선, 작은 글자, 좁은 여백)
CSS += """
/* ===== 밀도·Wix풍 평면 디자인 (덮어쓰기) ===== */
:root{--bg:#fff;--line:#e6e6e6;--line2:#efefef;--txt:#333;--head:#111;--sub:#7a7a7a;--cardsh:none;--r:6px}
body{font-size:13px;line-height:1.45;background:#fff;color:var(--txt)}
#sidebar{width:188px;box-shadow:none;border-right:1px solid var(--line)}
#wrap{margin-left:188px}
@media(max-width:1199px){#sidebar{left:-188px}}
.sb-head{padding:1.1rem 1rem .2rem;gap:6px}.sb-head img{width:100px;align-self:center;margin-top:0.63cm;margin-bottom:1.5cm}
.fab,.chat{zoom:1.008}.chat{max-width:calc((100vw - 32px) / 1.008);max-height:calc((100vh - 48px) / 1.008)}
.brand{font-size:17px;font-weight:800;color:var(--head)}
.sb-sub{padding:0 1rem;font-size:11px}
.fake{margin:8px 1rem 0;padding:1px 8px;font-size:11px;background:#f1f1f1;color:#555}
.menu{margin:.8rem 0 0;padding:0 .4rem 1.5rem}
.menu .grp{font-size:11px;margin:1rem 0 .3rem;padding:0 .8rem;color:#9a9a9a;letter-spacing:.3px}
.menu li{margin-top:1px}
.tab{padding:.45rem .8rem;font-size:13px;font-weight:500;border-radius:4px;gap:9px;color:#333;border-left:3px solid transparent}
.tab svg{width:15px;height:15px;color:#9a9a9a}
.tab:hover{background:#f6f6f6}
.tab.on{background:#f1f5fb;color:var(--blue);border-left-color:var(--blue);font-weight:700}.tab.on svg{color:var(--blue)}
.top-in{padding:10px 20px 0}
.clock{padding:3px 4px 3px 10px;font-size:12px;box-shadow:none;border:1px solid var(--line);border-radius:4px;gap:4px}
.clock b{font-weight:600}.clock button{padding:3px 8px;border-radius:3px;font-size:12px;background:#f3f3f3}
main{padding:12px 20px 32px}
h2{font-size:18px;margin:0 0 2px;font-weight:700;letter-spacing:-.2px}
.desc{font-size:12px;margin:0 0 12px}
/* KPI: 상자 5개 → 얇은 선으로 나눈 한 줄 */
.kpis{gap:0;margin-bottom:14px;border:1px solid var(--line);border-radius:var(--r);overflow:hidden;background:#fff}
.kpi{border:0;border-right:1px solid var(--line);border-radius:0;padding:10px 14px;box-shadow:none;flex-direction:row;align-items:center;gap:10px;transition:none}
.kpi:last-child{border-right:0}
.kpi:hover{transform:none;box-shadow:none;background:#fafafa}
.kpi.on{background:#f1f5fb;box-shadow:inset 0 -3px 0 var(--blue)}
.kpi::before{width:30px;height:30px;border-radius:6px;background-size:15px;flex:none}
.kpi .n{font-size:20px;order:1;min-width:26px}
.kpi .l{font-size:12px;order:2;margin:0}
@media(max-width:980px){.kpis{grid-template-columns:repeat(2,1fr)}.kpi{border-bottom:1px solid var(--line)}}
/* 카드: 그림자 없이 얇은 선, 여백 축소 */
.cols{gap:14px}
.card{border:1px solid var(--line);box-shadow:none;margin-bottom:14px}
.card>h3{padding:10px 14px 8px;font-size:14px;font-weight:700;border-bottom:1px solid var(--line2)}
.card .body{padding:10px 14px 12px}
th{font-size:12px;padding:7px 8px;color:#555;font-weight:600;border-bottom:1px solid var(--line)}
td{font-size:12.5px;padding:7px 8px;border-bottom:1px solid var(--line2)}
.badge,.st{padding:1px 7px;font-size:11px;border-radius:3px;font-weight:600}
.btn{padding:4px 11px;font-size:12.5px;border-radius:3px;font-weight:600}
.btn.big{padding:8px 16px;font-size:14px;border-radius:4px}.btn.sm{padding:2px 7px;font-size:11.5px}
.chip{padding:3px 10px;font-size:12px;font-weight:500}
label.f{font-size:12px;margin-bottom:8px}
label.f input,label.f select,label.f textarea{padding:7px 9px;border-radius:3px;font-size:13px}
input:focus,select:focus,textarea:focus{box-shadow:0 0 0 2px rgba(8,77,154,.15)}
.item{padding:6px 14px;gap:8px}.item .nm{font-weight:500;font-size:12.5px}.item .cat{font-size:10.5px}
.step button{width:24px;height:24px;border-radius:3px}
.steps div{padding:6px 4px;font-size:12px;border-radius:3px}
.viol,.info{padding:9px 12px;border-radius:4px;font-size:12.5px}
.q{padding:9px 12px;border-radius:4px}
.fab{padding:10px 18px;font-size:13px;box-shadow:0 4px 14px rgba(8,77,154,.3)}
.chat{border:1px solid var(--line);box-shadow:0 10px 30px rgba(0,0,0,.15)}
.chat header{padding:10px 14px;font-size:14px}
.m{font-size:12.5px;padding:7px 10px}
.modal h3{padding:12px 16px;font-size:15px}.modal .body{padding:14px 16px}
.toast{font-size:12.5px;padding:9px 16px;border-radius:4px}
dl.kv{grid-template-columns:96px 1fr;gap:4px 10px}
"""
import base64
LOGO ="data:image/png;base64," + base64.b64encode(open(r"C:\Users\박문화\report_work\billimtalk\uos_logo_crop.png", "rb").read()).decode()

# 1) 글꼴: Nunito 추가
html = html.replace('family=Noto+Sans+KR:wght@400;500;700&display=swap',
                    'family=Noto+Sans+KR:wght@400;500;700&family=Nunito:wght@400;600;700;800&display=swap')
# 2) CSS 교체
html = re.sub(r"<style>.*?</style>", "<style>" + CSS + "</style>", html, count=1, flags=re.S)

# 3) 골격: 사이드바 + 본문 래퍼
old_body = re.search(r'<body>.*?<main id="main"></main>', html, flags=re.S).group(0)
new_body = '''<body>
<aside id="sidebar">
  <button class="sb-x" data-sb="close" aria-label="닫기">&times;</button>
  <div class="sb-head"><img src="''' + LOGO + '''" alt="서울시립대학교"><div class="brand">빌림톡</div></div>
  <div class="sb-sub">서울시립대학교 물품 대여 서비스</div>
  <span class="fake">가상 데이터 시연</span>
  <ul class="menu" id="nav"></ul>
</aside>
<div id="wrap">
<div class="top"><div class="top-in">
  <button class="burger" data-sb="open" aria-label="메뉴">&#9776;</button>
  <div class="clock" id="clock"></div>
</div></div>
<main id="main"></main>
</div>'''
html = html.replace(old_body, new_body, 1)

# 4) 메뉴 렌더: 사이드바 항목 + 아이콘
ICONS = {
 "board": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M1 2.5A1.5 1.5 0 0 1 2.5 1h3A1.5 1.5 0 0 1 7 2.5v3A1.5 1.5 0 0 1 5.5 7h-3A1.5 1.5 0 0 1 1 5.5v-3zm8 0A1.5 1.5 0 0 1 10.5 1h3A1.5 1.5 0 0 1 15 2.5v3A1.5 1.5 0 0 1 13.5 7h-3A1.5 1.5 0 0 1 9 5.5v-3zm-8 8A1.5 1.5 0 0 1 2.5 9h3A1.5 1.5 0 0 1 7 10.5v3A1.5 1.5 0 0 1 5.5 15h-3A1.5 1.5 0 0 1 1 13.5v-3zm8 0A1.5 1.5 0 0 1 10.5 9h3a1.5 1.5 0 0 1 1.5 1.5v3a1.5 1.5 0 0 1-1.5 1.5h-3A1.5 1.5 0 0 1 9 13.5v-3z"/></svg>',
 "walkin": '<svg viewBox="0 0 16 16" fill="currentColor"><path fill-rule="evenodd" d="M10 12.5a.5.5 0 0 1-.5.5h-8a.5.5 0 0 1-.5-.5v-9a.5.5 0 0 1 .5-.5h8a.5.5 0 0 1 .5.5v2a.5.5 0 0 0 1 0v-2A1.5 1.5 0 0 0 9.5 2h-8A1.5 1.5 0 0 0 0 3.5v9A1.5 1.5 0 0 0 1.5 14h8a1.5 1.5 0 0 0 1.5-1.5v-2a.5.5 0 0 0-1 0v2z"/><path fill-rule="evenodd" d="M15.854 8.354a.5.5 0 0 0 0-.708l-3-3a.5.5 0 0 0-.708.708L14.293 7.5H5.5a.5.5 0 0 0 0 1h8.793l-2.147 2.146a.5.5 0 0 0 .708.708l3-3z"/></svg>',
 "items": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M8.186 1.113a.5.5 0 0 0-.372 0L1.846 3.5 8 5.961 14.154 3.5 8.186 1.113zM15 4.239l-6.5 2.6v7.922l6.5-2.6V4.24zM7.5 14.762V6.838L1 4.239v7.923l6.5 2.6zM7.443.184a1.5 1.5 0 0 1 1.114 0l7.129 2.852A.5.5 0 0 1 16 3.5v8.662a1 1 0 0 1-.629.928l-7.185 2.874a.5.5 0 0 1-.372 0L.63 13.09a1 1 0 0 1-.63-.928V3.5a.5.5 0 0 1 .314-.464L7.443.184z"/></svg>',
 "ledger": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M5 0h8a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-1h1v1a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v1H3V2a2 2 0 0 1 2-2z"/><path d="M1 5v-.5a.5.5 0 0 1 1 0V5h.5a.5.5 0 0 1 0 1h-2a.5.5 0 0 1 0-1H1zm0 3v-.5a.5.5 0 0 1 1 0V8h.5a.5.5 0 0 1 0 1h-2a.5.5 0 0 1 0-1H1zm0 3v-.5a.5.5 0 0 1 1 0v.5h.5a.5.5 0 0 1 0 1h-2a.5.5 0 0 1 0-1H1z"/><path d="M6 4.5a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 0 1h-5a.5.5 0 0 1-.5-.5zm0 3a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 0 1h-5a.5.5 0 0 1-.5-.5zm0 3a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 0 1h-5a.5.5 0 0 1-.5-.5z"/></svg>',
 "rules": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M8 4.754a3.246 3.246 0 1 0 0 6.492 3.246 3.246 0 0 0 0-6.492zM5.754 8a2.246 2.246 0 1 1 4.492 0 2.246 2.246 0 0 1-4.492 0z"/><path d="M9.796 1.343c-.527-1.79-3.065-1.79-3.592 0l-.094.319a.873.873 0 0 1-1.255.52l-.292-.16c-1.64-.892-3.433.902-2.54 2.541l.159.292a.873.873 0 0 1-.52 1.255l-.319.094c-1.79.527-1.79 3.065 0 3.592l.319.094a.873.873 0 0 1 .52 1.255l-.16.292c-.892 1.64.901 3.434 2.541 2.54l.292-.159a.873.873 0 0 1 1.255.52l.094.319c.527 1.79 3.065 1.79 3.592 0l.094-.319a.873.873 0 0 1 1.255-.52l.292.16c1.64.893 3.434-.902 2.54-2.541l-.159-.292a.873.873 0 0 1 .52-1.255l.319-.094c1.79-.527 1.79-3.065 0-3.592l-.319-.094a.873.873 0 0 1-.52-1.255l.16-.292c.893-1.64-.902-3.433-2.541-2.54l-.292.159a.873.873 0 0 1-1.255-.52l-.094-.319zm-2.633.283c.246-.835 1.428-.835 1.674 0l.094.319a1.873 1.873 0 0 0 2.693 1.115l.291-.16c.764-.415 1.6.42 1.184 1.185l-.159.292a1.873 1.873 0 0 0 1.116 2.692l.318.094c.835.246.835 1.428 0 1.674l-.319.094a1.873 1.873 0 0 0-1.115 2.693l.16.291c.415.764-.42 1.6-1.185 1.184l-.291-.159a1.873 1.873 0 0 0-2.693 1.116l-.094.318c-.246.835-1.428.835-1.674 0l-.094-.319a1.873 1.873 0 0 0-2.692-1.115l-.292.16c-.764.415-1.6-.42-1.184-1.185l.159-.291A1.873 1.873 0 0 0 1.945 8.93l-.319-.094c-.835-.246-.835-1.428 0-1.674l.319-.094A1.873 1.873 0 0 0 3.06 4.377l-.16-.292c-.415-.764.42-1.6 1.185-1.184l.292.159a1.873 1.873 0 0 0 2.692-1.115l.094-.319z"/></svg>',
 "apply": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M0 1.5A.5.5 0 0 1 .5 1H2a.5.5 0 0 1 .485.379L2.89 3H14.5a.5.5 0 0 1 .491.592l-1.5 8A.5.5 0 0 1 13 12H4a.5.5 0 0 1-.491-.408L2.01 3.607 1.61 2H.5a.5.5 0 0 1-.5-.5zM3.102 4l1.313 7h8.17l1.313-7H3.102zM5 12a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm7 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm-7 1a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm7 0a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"/></svg>',
 "mine": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M8 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm2-3a2 2 0 1 1-4 0 2 2 0 0 1 4 0zm4 8c0 1-1 1-1 1H3s-1 0-1-1 1-4 6-4 6 3 6 4zm-1-.004c-.001-.246-.154-.986-.832-1.664C11.516 10.68 10.289 10 8 10c-2.29 0-3.516.68-4.168 1.332-.678.678-.83 1.418-.832 1.664h10z"/></svg>',
}
icon_js = "const NAVICON=" + __import__("json").dumps(ICONS, ensure_ascii=False) + ";\n"
old_nav = '''  $("nav").innerHTML = tabs.map(([k, l]) => k === "g" ? '<span class="grp">' + l + "</span>" : k === "s" ? '<span class="sep"></span>' :
    '<button class="tab' + (U.tab === k ? " on" : "") + '" data-act="tab" data-tab="' + k + '">' + l + "</button>").join("");'''
new_nav = '''  $("nav").innerHTML = tabs.map(([k, l]) => k === "g" ? '<li class="grp">' + l + "</li>" : k === "s" ? "" :
    '<li><button class="tab' + (U.tab === k ? " on" : "") + '" data-act="tab" data-tab="' + k + '">' + (NAVICON[k] || "") + "<span>" + l + "</span></button></li>").join("");'''
assert old_nav in html, "renderTop nav 코드를 찾지 못함"
html = html.replace(old_nav, new_nav, 1)
html = html.replace("function renderTop() {", icon_js + "function renderTop() {", 1)

# 5) 모바일 사이드바 열기/닫기 (탭 누르면 닫힘)
sb_js = '''
/* --- A안: 모바일 사이드바 --- */
document.addEventListener("click", e => {
  const sb = document.getElementById("sidebar"), t = e.target.closest("[data-sb]");
  const open = () => { sb.classList.add("open"); if (!document.querySelector(".sb-ov")) { const o = document.createElement("div"); o.className = "sb-ov"; o.dataset.sb = "close"; document.body.appendChild(o); } };
  const close = () => { sb.classList.remove("open"); const o = document.querySelector(".sb-ov"); if (o) o.remove(); };
  if (t) { t.dataset.sb === "open" ? open() : close(); return; }
  if (e.target.closest('[data-act="tab"]') && window.innerWidth < 1200) close();
});
</script>'''
html = html.replace("</script>", sb_js, 1) if html.count("</script>") == 1 else html[:html.rfind("</script>")] + sb_js + html[html.rfind("</script>") + len("</script>"):]

# 6) 표 안 줄바꿈: 단어 중간에서 끊지 않음(keep-all), 물품·단체·이름·전화번호는 의미 단위로 한 줄
html = html.replace("</style>", """
td,th,dd,dt,.item .nm,.info,.viol,.note,.kv{word-break:keep-all;overflow-wrap:normal}
.nb{white-space:nowrap}
</style>""", 1)
helper = '''const itemsText = l => l.items.map(i => i.name + " " + i.qty).join(", ");
const nb = s => '<span class="nb">' + esc(s) + "</span>";
const itemsHtml = (l, sep) => l.items.map(i => nb(i.name + " " + i.qty)).join(sep || "<br>");
const listHtml = (arr, sep) => arr.map(nb).join(sep || "<br>");'''
assert html.count('const itemsText = l => l.items.map(i => i.name + " " + i.qty).join(", ");') == 1
html = html.replace('const itemsText = l => l.items.map(i => i.name + " " + i.qty).join(", ");', helper, 1)
reps = [
    ('esc(itemsText(l))', 'itemsHtml(l)'),                 # 표·상세·모달: 물품 하나 = 한 줄
    ('esc(itemsText(x))', 'itemsHtml(x, ", ")'),           # 중복 안내 목록: 한 줄 안에서 단위만 보호
    ('esc(shortOf(l).join(", "))', 'listHtml(shortOf(l))'),  # 모자란 것
    ('esc(l.org) + "<br>" + esc(l.name)', 'nb(l.org) + "<br>" + nb(l.name)'),
    ('esc(l.org) + " · " + esc(l.name)', 'nb(l.org) + " · " + nb(l.name)'),
    ("'<span class=\"note\">' + esc(l.phone) + \"</span>\"", "'<span class=\"note nb\">' + esc(l.phone) + \"</span>\""),
    ("'<span class=\"note\">승인 단체</span>'", "'<span class=\"note nb\">승인 단체</span>'"),
    ("'<span class=\"flag\">명단에 없음</span>'", "'<span class=\"flag nb\">명단에 없음</span>'"),
    ('mdhm(l.deadline) + "까지 처리</span>"', '"<span class=\\"nb\\">" + mdhm(l.deadline) + "까지 처리</span></span>"'),
    ('mdhm(l.deadline) + "까지였음</span>"', '"<span class=\\"nb\\">" + mdhm(l.deadline) + "까지였음</span></span>"'),
]
for a, b in reps:
    n = html.count(a); assert n, "못 찾음: " + a
    html = html.replace(a, b); print("  치환", n, "곳:", a[:40])

open(DST, "w", encoding="utf-8").write(html)
print("written:", DST, len(html), "bytes")
