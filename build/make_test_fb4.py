# -*- coding: utf-8 -*-
"""deploy/Code.gs의 알림 블록(@@NOTIFY_START~END)을 꺼내 test_fb4.js를 만든다(미리보기 탭에서 실행)."""
import io, os, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
gs = open(os.path.join(HERE, "deploy", "Code.gs"), encoding="utf-8").read()
a, b = gs.index("/* @@NOTIFY_START */"), gs.index("/* @@NOTIFY_END */")
block = gs[a:b]
tpl = open(os.path.join(HERE, "test_fb4_tpl.js"), encoding="utf-8").read()
open(os.path.join(HERE, "test_fb4.js"), "w", encoding="utf-8").write(tpl.replace("__BLOCK__", json.dumps(block, ensure_ascii=False)))
print("ok", len(block))
