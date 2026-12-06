# -*- coding: utf-8 -*-
"""학복위 피드백 반영 전체 다시 만들기: 원본 백업(before_fb1)에서 시작해 패치를 순서대로 → A안 → 배포판 → 시험 페이지."""
import io, os, sys, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["patch_fb1_walkin.py", "patch_fb2_info.py", "patch_fb3_time_msg.py", "patch_fb4_alert.py", "patch_fb6_round2.py", "patch_fb8_board.py", "patch_fb10_ai_html.py", "build_deploy.py", "patch_fb5_account.py", "patch_fb7_deploy.py", "patch_fb9_security.py", "patch_fb10_ai_deploy.py", "make_mock_test.py"]
for s in STEPS:
    if not os.path.exists(os.path.join(HERE, s)):
        continue
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, s)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    last = (r.stdout.strip().splitlines() or [""])[-1]
    print(f"{s}: {'OK' if r.returncode == 0 else 'FAIL'} {last[:100]}")
    if r.returncode:
        print(r.stderr[-1500:]); sys.exit(1)
