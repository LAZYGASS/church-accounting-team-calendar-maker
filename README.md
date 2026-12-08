# 재정회계팀 일정 캘린더

`web/index.html`을 브라우저에서 열어 연도를 선택하고 월별 이미지를 저장합니다.
Python PPT 생성기는 `ppt_template_generator.py`입니다.

## 현재 일정 기준

- 집행일: 2026년 5월까지 두 번째·네 번째 화요일, 2026년 6월부터 두 번째·네 번째 토요일(기존 시범 운영 규칙). 달력 행이 아닌 요일 등장 순서입니다.
- 결재일: 화요일 집행은 4·3일 전 금·토요일, 토요일 집행은 8·7일 전 금·토요일. 마감은 전 주 토요일 24:00(일요일 00:00)입니다. 월을 넘는 결재일은 해당 월 날짜 목록에서 제외하는 기존 동작을 유지합니다(1일이 토요일인 달은 1일 한 칸만 결재일로 표시). 공휴일은 반영하지 않습니다.
- 운영위원회: 마지막 일요일에서 7일 전. 단, 2026년 3·4월은 기존 예외에 따라 마지막 일요일입니다.
- 2026년 1월: 집행 13·27일, 결재 9·10·23·24일, 운영위원회 18일.

이 기준이 과거 기획 문서·예시보다 우선합니다. 기존 PPT 파일은 재생성하지 않았습니다.

## 검증

```sh
node --test tests/calendar.test.cjs
python -B tests/test_python_schedule.py
python -B tests/test_ppt_calendar.py
```

앞의 두 테스트는 추가 패키지 없이 2000~2100년 날짜 규칙을 검증합니다(웹 테스트는 결재일 표시도 확인).
마지막 테스트와 PPT 파일 생성에는 기존 의존성인 `python-pptx`가 필요합니다.

# 🗓️ 재정집행일정 캘린더

교회 재정팀을 위한 예산집행일정 캘린더 자동생성 도구입니다.

## 📌 빠른 시작

### 🌐 웹사이트 접속
```
https://lazygass.github.io/church-accounting-team-calendar-maker/
```

### 📖 사용방법
자세한 사용방법은 **[USAGE.md](./docs/USAGE.md)** 를 참고하세요.
- 웹사이트 사용 방법
- 캘린더 일정 해석
- 이미지 다운로드
- 문제 해결

## 🔧 기술 정보

배포 및 기술 구현 방법은 **[DEPLOYMENT_GUIDE.md](./docs/DEPLOYMENT_GUIDE.md)** 를 참고하세요.

## 폴더 구성

전체 구조와 새 파일을 둘 위치는 [폴더 구조 안내](./docs/folder-structure.md)를 참고하세요.

| 경로 | 용도 |
| --- | --- |
| `web/` | 웹 앱 및 GitHub Pages 배포 대상 |
| `ppt_template_generator.py` | PPT 생성 실행 파일 |
| `docs/` | 사용·배포·협업 가이드, 요구사항, 변경 이력, 학습 자료 |
| `assets/` | 원본 PPT 및 참고 이미지 |
| `outputs/` | 기존에 보관한 생성 PPT |
| `outputs/generated/` | 새로 생성되는 로컬 PPT (Git 제외) |
| `scripts/` | 날짜 확인 보조 스크립트 |
| `tests/` | 자동 회귀 테스트 |

## Python 실행

프로젝트 루트에서 실행합니다. 상세 안내: [Windows 가이드](./docs/WINDOWS_GUIDE.md).

```powershell
python ppt_template_generator.py        # 올해
python ppt_template_generator.py 2027   # 연도 지정
python scripts/test_schedule.py
python scripts/test_dates.py
```

새 PPT는 실행 위치와 관계없이 프로젝트의 `outputs/generated/`에 저장됩니다.
`save(filename)`을 직접 호출하는 경우에는 지정한 경로를 그대로 사용합니다.

## 작업 규칙

변경 작업은 검증과 문서 갱신 후 커밋·push까지 진행합니다. 상세 규칙은 [AGENTS.md](./AGENTS.md)를 참고하세요.
