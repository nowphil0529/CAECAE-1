#!/bin/zsh
# Teams(OneDrive 동기화 폴더)에서 편집 중인 통합안 Word를 GitHub로 가져온다.
#   zsh report/통합안_이재필/sync_from_teams.sh          -> 복사 + 커밋 + push
# 편집 원본은 Teams 쪽이다. 저장소의 docx는 그 사본(스냅숏)이다. 저장소 쪽 docx를 직접 고치지 않는다.
set -e
NAME="CAE_Report_NOVA4_통합안_v1.docx"
SRC="$HOME/Library/CloudStorage/OneDrive-서울과학기술대학교/캡디캡디 - 리포트/$NAME"
REPO="$HOME/Desktop/2026-2/CAE/CAECAE-1"
DST="$REPO/report/통합안_이재필/$NAME"
[ -f "$SRC" ] || { echo "Teams 사본 없음: $SRC"; exit 1; }
cd "$REPO"
git pull -q --rebase origin main
cp "$SRC" "$DST"
if git diff --quiet -- "$DST"; then echo "변경 없음"; exit 0; fi
git add "$DST"
git commit -q -m "Report (통합안): sync Word from Teams $(date '+%Y-%m-%d %H:%M')"
git push -q origin main && echo "push 완료: $(git log --oneline -1)"
