# 작업 목록

- [ ] C4 | 공휴일 반영 여부 결정 | 팀 확인 필요: 집행일·결재일·운영위원회가 공휴일(설·추석 연휴 포함)과 겹치면 앞당길지, 미룰지, 그대로 둘지. 규칙이 정해지기 전까지 계산 동작은 바꾸지 않는다 (`web/js/calendar.js`, `ppt_template_generator.py`)
- [ ] PPT 서식 | PowerPoint 렌더링에서 표 테두리와 운영위원회 황금색 강조가 보이지 않고, 헤더의 `YY.MM`이 흰 상자 아래로 조금 나감 (점검 항목 외, 미수정)
- [x] C1·C2·C3·C5·C6·C7 | 2026-12-08 점검 지적 수정 | 증거: WORKLOG.md 2026-12-08
- [x] R8-05 | 웹 폴더의 협업 문서를 상세 문서 폴더로 정리 | `web/협업_가이드.md` → `docs/협업_가이드.md` | 증거: 이동 전후 내용 일치 및 경로 확인
- [x] R8-06 | 실제 폴더 구조와 배치 기준 기록 | `docs/folder-structure.md`, `README.md` | 증거: 추적 파일 목록·문서 경로 대조

- [x] R8-04 | 전역·프로젝트 커밋·push 기본 규칙 기록 및 이번 작업 반영 | AGENTS.md, GitHub | 증거: 전역·저장소 규칙 기록, 원격 커밋·필수 문서 SHA·Description·church Topic 일치 확인

- [x] R8-01 | 문서·자료·보조 스크립트 분류 | docs/, assets/, outputs/, scripts/ | 증거: 18개 이동, 원본 및 기존 결과물 5개 SHA-256 일치
- [x] R8-02 | 경로·실행 안내 갱신 | README.md, 문서, Python | 증거: 상대 링크 확인, 보조 스크립트 4개 외부 작업 폴더에서 실행 성공
- [x] R8-03 | 신규 산출물 분리 | outputs/generated/, .gitignore | 증거: PPT 생성 및 12장 재읽기, git check-ignore 통과
