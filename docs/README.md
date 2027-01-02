# github-action-python docs

> `docs/` 진입점. **GitHub Actions with Python** — YES24 IT 신간 도서 조회, Python 실행, 작업 간 파일 전달을 학습하기 위한 예제 저장소입니다. `main.py`(YES24 신간 → GitHub 이슈)와 크롤러·이슈 생성 모듈, 3개 워크플로, 오프라인 회귀 테스트를 담고 있습니다.

![github-action-python 저장소 현황: 저장소 파일 12, Python 모듈 4개 109줄(main 26·crawling 56·utils 26·hello 1), 오프라인 테스트 3개(69줄), 워크플로 3개, 고정 의존성 4개, 09:00 KST cron, 테스트 Python 3.11·3.12, GitHub stars 0](figures/github-action-python-dashboard.svg)

<sub>📊 그림은 [`figures/make_figures.py`](figures/make_figures.py)가 저장소 파일을 읽어 생성합니다.</sub>

## 한눈에 보기

| 항목 | 값 | 근거 |
| --- | --: | --- |
| 저장소 파일 | **12** (`docs/`·`.git` 제외) | 파일 목록 실측 |
| Python 모듈 | **4개 · 109줄** (`main.py` 26 · `crawling_yes24.py` 56 · `github_utils.py` 26 · `hello.py` 1) | `wc -l` |
| 오프라인 단위 테스트 | **3개** (`tests/test_crawler.py` 69줄) | `grep 'def test_'` |
| 워크플로 | **3개** — 패키지 테스트 · 예약 실행 · job 간 artifact 전달 | `.github/workflows/` |
| 고정 의존성 | **4** — `beautifulsoup4==4.7.1`, `requests==2.22.0`, `PyGithub==1.51`, `pytz==2019.1` | `requirements.txt` |
| 예약 cron | **`0 0 * * *`** (UTC 00:00 = KST 09:00) — README에 따르면 현재 비활성 | `python-app.yml`; `README.md` |
| 테스트 Python | **3.11 · 3.12** 매트릭스 | `first-github-action.yml` |
| GitHub stars | **0** | `gh repo view leemgs/github-action-python` |

## 워크플로 3개

![워크플로 3개: first-github-action.yml(main push/PR, Python 3.11·3.12, checkout@v4 setup-python@v5, hello.py와 py_compile), python-app.yml(cron 0 0 * * * UTC 00:00=KST 09:00, Python 3.7, main.py 주석 처리 후 hello.py 실행, MY_GITHUB_TOKEN), share-data.yml(push 시 job_1 ubuntu 3+7 → job_2 windows ×9 → job_3 macos 90 검증, artifact v4, if-no-files-found: error)](figures/github-action-python-workflows.svg)

| 워크플로 | 트리거 | 동작 |
| --- | --- | --- |
| `first-github-action.yml` | `main` push · pull_request | `ubuntu-latest`, Python `['3.11', '3.12']` 매트릭스 · `checkout@v4` → `setup-python@v5` → `python3 hello.py` → `python -m py_compile hello.py main.py crawling_yes24.py github_utils.py` |
| `python-app.yml` | `schedule: '0 0 * * *'` (UTC) | `ubuntu-latest` · Python 3.7 · `checkout@v2`·`setup-python@v2` → `pip install -r requirements.txt` → `# python main.py`(주석 처리) · `echo` + `python3 hello.py` · `env MY_GITHUB_TOKEN: secrets.MY_GITHUB_TOKEN` |
| `share-data.yml` | `push` · `permissions: contents: read` | `job_1`(ubuntu) `expr 3 + 7` → artifact `homework-add`; `job_2`(windows, needs job_1) 다운로드 후 `×9` → `homework-multiply`; `job_3`(macos, needs job_2) 다운로드 후 `test "$value" = 90` 검증 |

<sub>근거: `.github/workflows/*.yml`, `README.md` §현재 워크플로. README는 "현재 워크플로는 비활성 상태이며 실행 코드에는 hello.py만 활성화되어 있습니다. 자동 이슈 게시는 활성화하지 않았습니다"라고 적고 있고, 파일에는 예약 cron과 호출 환경변수가 그대로 남아 있습니다. artifact 업로드·다운로드는 `actions/upload-artifact@v4` / `download-artifact@v4`, 각 단계는 고유한 이름과 명시적인 다운로드 경로를 사용합니다.</sub>

## 크롤러 → 이슈 생성 흐름

![YES24 IT 신간 수집 흐름: MY_GITHUB_TOKEN·pytz Asia/Seoul 날짜로 제목 생성, parsing_beautifulsoup(timeout=15, raise_for_status), .goodsTxtInfo 행에서 링크 2개 이상과 .priceB 확인, urljoin https://www.yes24.com과 hostname www.yes24.com·yes24.com 검증, html.escape, get_github_repo로 github-action-python 저장소 조회, upload_github_issue로 create_issue](figures/github-action-python-pipeline.svg)

| 단계 | 함수 (파일) | 실제 처리 |
| --- | --- | --- |
| 환경·제목 | `main.py` | `os.environ["MY_GITHUB_TOKEN"]` · `pytz.timezone('Asia/Seoul')`의 오늘 날짜로 `YES24 IT 신간 도서 알림(YYYY년 MM월 DD일)` |
| 요청 | `parsing_beautifulsoup` (`crawling_yes24.py`) | `requests.get(url, timeout=15)` → `raise_for_status()` → `BeautifulSoup(html, 'html.parser')` · URL은 `http://www.yes24.com/24/Category/NewProductList/001001003?sumGb=01` |
| 행 추출 | `extract_book_data` | `soup.select(".goodsTxtInfo")` 행마다 `a` 링크 2개 이상·`.priceB` 가격 존재 확인, `links[1].attrs.get("href")`의 `href`가 없으면 건너뜀 |
| 링크 검증·이스케이프 | `extract_book_data` | `urljoin("https://www.yes24.com", href)` → `scheme in ("http", "https")`이고 `hostname in ("www.yes24.com", "yes24.com")`만 허용 · `html.escape`로 책 제목·가격·href 이스케이프 |
| 이슈 생성 | `get_github_repo` / `upload_github_issue` (`github_utils.py`) | `Github(token).get_user().get_repo("github-action-python")` → `repo.create_issue(title=..., body=...)` |

<sub>근거: `main.py`, `crawling_yes24.py`, `github_utils.py`, `tests/test_crawler.py`. 요청에 15초 타임아웃을 두고 HTTP 오류는 `raise_for_status`로 전달하며, 필수 필드가 없는 도서 행과 허용되지 않는 링크는 건너뜁니다 (`README.md` §로컬 검증).</sub>

## 로컬 검증

```bash
python3 hello.py
python3 -m py_compile hello.py main.py crawling_yes24.py github_utils.py

python3 -m unittest discover -s tests    # tests/test_crawler.py 3개
```

- `tests/test_crawler.py` 3개는 실제 네트워크·이슈 등록 없이 모의 응답으로 `test_request_timeout_and_status`(timeout 15·상태 코드 확인), `test_http_error_does_not_parse`(HTTP 오류 시 파싱 안 함), `test_multiple_rows_skip_missing_fields_and_escape`(필수 필드 누락 행 건너뜀·이스케이프)를 검증합니다.
- README는 예약 워크플로의 Python 3.7과 기존 의존성은 별도 호환성 점검이 필요하다고 적고 있습니다.

## 그림 목록

| 그림 | 보여 주는 내용 | 근거 |
| --- | --- | --- |
| [저장소 현황](figures/github-action-python-dashboard.svg) | 파일·모듈·테스트·워크플로·의존성 실측 | 파일 목록; `wc -l`; `tests/`; `.github/workflows/`; `requirements.txt` |
| [워크플로](figures/github-action-python-workflows.svg) | 워크플로 3개의 트리거와 동작 | `.github/workflows/*.yml`; `README.md` |
| [크롤러 흐름](figures/github-action-python-pipeline.svg) | 수집·검증·이슈 생성 6단계 | `main.py`; `crawling_yes24.py`; `github_utils.py` |

```bash
python3 docs/figures/make_figures.py
```

## 참고 (정확성 메모)

- `python-app.yml`의 cron은 `0 0 * * *`(UTC 00:00)로 한국 시간 오전 9시입니다. 파일 안에서는 `# python main.py`가 주석 처리되어 있고 `python3 hello.py`만 실행됩니다.
- `github_utils.py`의 `get_github_repo`는 `g.get_user().get_repo("github-action-python")`를 쓰므로, 토큰 주인의 저장소에 이 이름의 저장소가 있어야 합니다.
- `first-github-action.yml`은 `actions/checkout@v4`·`actions/setup-python@v5`를, `python-app.yml`은 `@v2`를 사용합니다(워크플로별 버전이 다름, 원본 그대로).
- 원본 코드·워크플로·README 내용은 수정하지 않았고, `docs/`와 루트 `README.md` 링크 1줄만 추가했습니다.
