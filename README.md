# CAECAE-1

팀 노트북 여러 대에서 ANSYS 해석을 병렬로, 무인으로 돌리고 결과를 이 저장소에 모으는 프로젝트.

- 상태: 작업자 v0 시범 운영 완료 (이 노트북). 설치·사용: [docs/WORKER_GUIDE.md](docs/WORKER_GUIDE.md)
- 설계 문서: [docs/SYSTEM_DESIGN.md](docs/SYSTEM_DESIGN.md)
- 교훈 모음: [docs/LESSONS.md](docs/LESSONS.md), 이전 프로젝트 문서: [docs/caecae/](docs/caecae/)
- 이전 프로젝트(CAECAE)의 검증된 스크립트: [reference/CAECAE/](reference/CAECAE/README.md) (원본 그대로, 고치지 않음)

## 규칙 (처음부터 지킬 것)

- 해석 결과 원본(.rst, .cas/.dat, .db, wb_project 등)은 올리지 않는다. `.gitignore`에 있다.
- 비밀번호나 서버 정보 파일(server_info.txt 등)은 올리지 않는다.
- 결과는 작업 id별 폴더에 쓴다. 다른 사람의 결과 폴더는 건드리지 않는다.
