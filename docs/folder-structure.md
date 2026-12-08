# 폴더 구조

```text
.
├── .github/workflows/     GitHub Pages 배포 설정
├── assets/                원본 PPT와 참고 이미지
├── docs/                  사용·배포·협업 가이드와 기획·변경 문서
├── outputs/               보관 중인 생성 PPT
├── scripts/               수동 날짜 확인 보조 스크립트 (test_dates.py, test_schedule.py)
├── tests/                 자동 회귀 테스트
├── web/                   GitHub Pages 웹 앱
│   ├── css/               스타일
│   └── js/                일정 계산·이미지 저장 로직
├── ppt_template_generator.py   PPT 생성 실행 파일
├── README.md              프로젝트 소개와 실행 안내
├── TODO.md                작업 목록
├── WORKLOG.md             작업·검증 기록
├── TASKS.md               기존 개선 요구사항 기록
└── AGENTS.md              프로젝트 작업 규칙
```

새 웹 코드와 웹 사용 안내는 `web/`에, 프로젝트 전반의 상세 문서는 `docs/`에 둡니다. 원본 PPT·참고 이미지는 `assets/`, 보관할 생성 PPT는 `outputs/`, 보조 실행 스크립트는 `scripts/`, 자동 테스트는 `tests/`에 둡니다. 메인 PPT 실행 파일은 루트의 `ppt_template_generator.py`입니다.

새 PPT의 기본 저장 위치인 `outputs/generated/`는 로컬 생성물이며 Git 추적에서 제외됩니다. 검증용 가상환경 `.verification/`도 로컬 전용으로 Git에서 제외됩니다. `church-accounting-team-calendar-maker/`는 별도 로컬 Git 폴더로, 이 저장소의 Git 추적 대상이 아닙니다. 의존성·캐시와 `.git/` 내부는 구조 목록에서 생략했습니다.
