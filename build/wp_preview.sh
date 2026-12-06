#!/usr/bin/env bash
# 미리보기(_deploy_test.html) 탭 번호를 주소로 찾아 그 탭에만 wp.sh를 실행한다. 못 찾으면 아무것도 하지 않음.
# 사용: wp_preview.sh js code="..." | wp_preview.sh shot | wp_preview.sh focus
W=C:/Users/박문화/.claude/scripts/webpane/wp.sh
n=$(bash $W tabs | awk -F'\t' '$3 ~ /_deploy_test\.html/ {gsub(/ /,"",$1); print $1; exit}')
if [ -z "$n" ]; then echo "미리보기 탭 없음 — 실행 안 함"; exit 2; fi
do="$1"; shift
bash $W "$do" tab="$n" "$@"
