<p align="center">
  <img src="assets/repo-logo.svg" alt="github-action-python logo" width="100%">
</p>

# GitHub Actions with Python — github-action-python

> 📊 **Docs & visual dashboard:** [docs/README.md](docs/README.md) — repository dashboard, the 3 workflows and the YES24 crawler pipeline generated from this repository's own files.

YES24 IT 신간 도서 조회, Python 실행, 작업 간 파일 전달을 학습하기 위한 GitHub Actions 예제입니다.

## 현재 워크플로

| 워크플로 | 실행 및 동작 |
| --- | --- |
| `first-github-action.yml` | `main` push/PR, Python 3.11 및 3.12에서 hello 예제와 Python 문법 검사 |
| `python-app.yml` | 매일 한국시간 09:00 예약 설정이 있습니다. 현재 워크플로는 비활성 상태이며 실행 코드에는 `hello.py`만 활성화되어 있습니다. 자동 이슈 게시는 활성화하지 않았습니다. |
| `share-data.yml` | push 시 세 작업이 서로 다른 artifact를 전달하여 (3 + 7) × 9 = 90 검증 |

## 소스

- `hello.py`: Python 실행 예제.
- `main.py`: YES24 조회 결과를 GitHub 이슈로 등록하는 기존 진입점.
- `crawling_yes24.py`: 도서 정보 조회 및 파싱.
- `github_utils.py`: GitHub 저장소 조회 및 이슈 등록.
- `requirements.txt`: 기존 크롤러 의존성.

## 로컬 검증

```sh
python3 hello.py
python3 -m py_compile hello.py main.py crawling_yes24.py github_utils.py
```

위 검사는 네트워크 요청, GitHub 이슈 생성, 비밀 토큰 접근 없이 수행할 수 있습니다.
자동 게시와 관련된 예약 설정 및 기존 의존성은 변경하지 않았습니다.
크롤러는 요청에 15초 타임아웃을 두고 HTTP 오류를 전달하며, 필수 필드가 없는 도서 행과
허용되지 않는 링크를 건너뜁니다. 출력 HTML의 제목, 가격, 링크는 이스케이프 처리합니다.
아래 회귀 검사는 실제 네트워크나 이슈 등록 없이 모의 응답과 도서 행을 사용합니다.

```sh
python3 -m unittest discover -s tests
```
예약 워크플로의 Python 3.7 및 기존 의존성은 별도 호환성 점검이 필요합니다.

artifact 전달은 v4 업로드 및 다운로드를 사용하며, 각 단계는 고유한 이름과
명시적인 다운로드 경로를 사용합니다.
